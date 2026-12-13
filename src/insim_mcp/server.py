"""MCP server for inSIM API v2 — 53 tools covering contacts, SMS, calls,
qualifications, account, lists, SMS and call campaigns, templates, stats, and sending."""

import json
import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations

from insim_mcp import __version__

# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------
mcp = FastMCP(
    "insim",
    instructions=(
        "inSIM MCP server — manage contacts, SMS, calls, lists, SMS and call campaigns (with per-recipient results), "
        "templates and statistics for the inSIM platform. "
        "All tools call the inSIM API v2 (POST-only, JSON). "
        "Auth is injected automatically from INSIM_LOGIN + INSIM_ACCESS_KEY env vars."
    ),
)
# FastMCP 1.x has no version argument and would announce the SDK version instead.
mcp._mcp_server.version = __version__

# Tool annotations (hints for clients; the MCP spec defaults destructiveHint to true for non-read-only tools).
READ_ONLY = ToolAnnotations(readOnlyHint=True)
CREATE = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False)
ADD = ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=True)
OVERWRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=True)
SEND = ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=False)

# ---------------------------------------------------------------------------
# HTTP helper
# ---------------------------------------------------------------------------
BASE_URL = os.environ.get("INSIM_BASE_URL", "https://www.insim.app")
_client: httpx.Client | None = None


def _get_client() -> httpx.Client:
    global _client
    if _client is None:
        _client = httpx.Client(
            base_url=BASE_URL,
            timeout=60.0,
            headers={
                "Content-Type": "application/json",
                "User-Agent": f"mcp-insim/{__version__}",
            },
        )
    return _client


def _api_post(endpoint: str, data: dict[str, Any] | None = None, drop_empty: bool = True) -> dict:
    """POST to an inSIM API v2 endpoint with automatic auth.

    None values are never sent; "" and [] are dropped too unless drop_empty is False.
    Any failure (missing config, network, non-JSON, API error) raises ToolError,
    which the SDK returns to the client as a result with isError=true.
    """
    login = os.environ.get("INSIM_LOGIN", "")
    access_key = os.environ.get("INSIM_ACCESS_KEY", "")
    if not login or not access_key:
        raise ToolError("INSIM_LOGIN and INSIM_ACCESS_KEY env vars are required.")
    if not BASE_URL.startswith("https://"):
        raise ToolError("INSIM_BASE_URL must start with https:// (credentials travel in the request body).")

    payload: dict[str, Any] = {"login": login, "accessKey": access_key}
    for k, v in (data or {}).items():
        if v is None or (drop_empty and (v == "" or v == [])):
            continue
        payload[k] = v

    try:
        resp = _get_client().post(endpoint, json=payload)
    except httpx.HTTPError as e:
        raise ToolError(f"Network error calling {endpoint}: {e}") from e
    try:
        body = resp.json()
    except ValueError as e:
        raise ToolError(f"HTTP {resp.status_code} from {endpoint}: response is not JSON") from e

    if resp.is_error or (isinstance(body, dict) and body.get("success") is False):
        error = {**body, "http_status": resp.status_code} if isinstance(body, dict) else {
            "body": body, "http_status": resp.status_code}
        if "Retry-After" in resp.headers:
            error["retry_after"] = resp.headers["Retry-After"]
        raise ToolError(json.dumps(error))
    return body


# ═══════════════════════════════════════════════════════════════════════════
# CONTACTS (8 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def find_contact(phone_number: str) -> str:
    """Find contacts by phone number. Accepts international (+33...) or local (06...) format."""
    return json.dumps(_api_post("/api/v2/find_contact", {"phone_number": phone_number}))


@mcp.tool(annotations=READ_ONLY)
def list_contacts(
    search: str = "",
    limit: int = 50,
    cursor: str = "",
    sort: str = "date_add",
    order: str = "desc",
) -> str:
    """List contacts with optional text search, pagination, and sorting.

    Args:
        search: Filter by name, phone, email, or company.
        limit: Max results (1-100, default 50).
        cursor: Pagination cursor from previous response.
        sort: Sort field — date_add, lastname, firstname.
        order: Sort order — asc or desc.
    """
    return json.dumps(_api_post("/api/v2/contacts", {
        "search": search, "limit": limit, "cursor": cursor, "sort": sort, "order": order,
    }))


@mcp.tool(annotations=READ_ONLY)
def contact_detail(id_contact: str) -> str:
    """Get full details for a single contact by ID."""
    return json.dumps(_api_post("/api/v2/contacts/detail", {"id_contact": id_contact}))


@mcp.tool(annotations=READ_ONLY)
def search_contacts(
    name: str,
    mode: str = "smart",
    fuzzy: bool = True,
    limit: int = 20,
) -> str:
    """Search contacts by name with smart/fuzzy matching.

    Args:
        name: Name to search for.
        mode: Search mode — smart (cross-field + fuzzy), exact, starts_with.
        fuzzy: Enable typo tolerance (default true).
        limit: Max results (1-100, default 20).
    """
    return json.dumps(_api_post("/api/v2/contacts/search", {
        "name": name, "mode": mode, "fuzzy": fuzzy, "limit": limit,
    }))


@mcp.tool(annotations=OVERWRITE)
def switch_contact_pro(id_contact: str, pro: bool) -> str:
    """Toggle a contact between Pro (shared with team) and Perso (private). May require a team subscription.

    Args:
        id_contact: Contact ID.
        pro: true = Pro (shared), false = Perso (private).
    """
    return json.dumps(_api_post("/api/v2/contacts/switch_pro", {
        "id_contact": id_contact, "pro": pro,
    }))


@mcp.tool(annotations=OVERWRITE)
def delete_contact(id_contact: str) -> str:
    """Delete a contact by ID (soft delete)."""
    return json.dumps(_api_post("/api/v2/contacts/delete", {"id_contact": id_contact}))


@mcp.tool(annotations=OVERWRITE)
def manage_contact_tags(
    id_contact: str,
    add: list[str] | None = None,
    remove: list[str] | None = None,
) -> str:
    """Add and/or remove tags on a contact.

    Args:
        id_contact: Contact ID.
        add: List of tags to add (e.g. ["vip", "prospect"]).
        remove: List of tags to remove.
    """
    return json.dumps(_api_post("/api/v2/contacts/tags", {
        "id_contact": id_contact,
        "add": add or [],
        "remove": remove or [],
    }))


@mcp.tool(annotations=READ_ONLY)
def list_custom_fields() -> str:
    """List all custom fields defined for contacts in this account."""
    return json.dumps(_api_post("/api/v2/contacts/custom_fields"))


# ═══════════════════════════════════════════════════════════════════════════
# SMS (4 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_sms(
    direction: str = "all",
    phone_number: str = "",
    date_from: str = "",
    date_to: str = "",
    status: str = "",
    limit: int = 50,
    cursor: str = "",
) -> str:
    """List SMS messages with optional filters.

    Args:
        direction: all, inbound, or outbound.
        phone_number: Filter by phone number.
        date_from: Start date (ISO 8601, e.g. 2026-01-01).
        date_to: End date.
        status: Filter by status (0 = pending, sms_receive = delivered).
        limit: Max results (1-100).
        cursor: Pagination cursor.
    """
    return json.dumps(_api_post("/api/v2/sms", {
        "direction": direction, "phone_number": phone_number,
        "date_from": date_from, "date_to": date_to,
        "status": status, "limit": limit, "cursor": cursor,
    }))


@mcp.tool(annotations=READ_ONLY)
def sms_detail(sms_id: str) -> str:
    """Get full details for a specific SMS by ID, including click tracking."""
    return json.dumps(_api_post("/api/v2/sms/detail", {"sms_id": sms_id}))


@mcp.tool(annotations=READ_ONLY)
def sms_conversation(phone_number: str, limit: int = 20, cursor: str = "") -> str:
    """Get the SMS conversation thread with a phone number (chronological order).

    Args:
        phone_number: Phone number to get conversation for.
        limit: Max messages to return (1-200, default 20).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/sms/conversation", {
        "phone_number": phone_number, "limit": limit, "cursor": cursor,
    }))


@mcp.tool(annotations=READ_ONLY)
def sms_delivery_status(
    sms_id: str = "",
    sms_ids: list[str] | None = None,
) -> str:
    """Check delivery status for one or more SMS. Returns {"success": true, "statuses": [...]}.

    Args:
        sms_id: Single SMS ID (for unit check).
        sms_ids: List of SMS IDs (for batch check, max 100). Wins over sms_id if both are given.
    """
    if sms_ids:
        data: dict[str, Any] = {"sms_ids": sms_ids}
    elif sms_id:
        data = {"sms_id": sms_id}
    else:
        raise ToolError("Provide sms_id or sms_ids.")
    return json.dumps(_api_post("/api/v2/sms/delivery_status", data))


# ═══════════════════════════════════════════════════════════════════════════
# CALLS (2 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_calls(
    call_type: str = "all",
    phone_number: str = "",
    qualified: bool | None = None,
    date_from: str = "",
    date_to: str = "",
    limit: int = 50,
    cursor: str = "",
) -> str:
    """List calls with optional filters.

    Args:
        call_type: all, incoming, outgoing, missed, blocked, voicemail.
        phone_number: Filter by phone number.
        qualified: true = qualified only, false = unqualified only.
        date_from: Start date (ISO 8601).
        date_to: End date.
        limit: Max results (1-100).
        cursor: Pagination cursor.
    """
    data: dict[str, Any] = {
        "type": call_type, "phone_number": phone_number,
        "date_from": date_from, "date_to": date_to,
        "limit": limit, "cursor": cursor,
    }
    if qualified is not None:
        data["qualified"] = qualified
    return json.dumps(_api_post("/api/v2/calls", data))


@mcp.tool(annotations=OVERWRITE)
def qualify_call(call_id: str, option_id: str, notes: str = "") -> str:
    """Qualify a call with a qualification option and optional notes.

    Args:
        call_id: Call ID to qualify.
        option_id: Qualification option ID (from list_qualification_options).
        notes: Additional notes about the call.
    """
    return json.dumps(_api_post("/api/v2/calls/qualify", {
        "call_id": call_id, "option_id": option_id, "notes": notes,
    }))


# ═══════════════════════════════════════════════════════════════════════════
# QUALIFICATIONS (6 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_qualifications(
    phone_number: str = "",
    option_id: str = "",
    date_from: str = "",
    date_to: str = "",
    limit: int = 50,
    cursor: str = "",
) -> str:
    """List qualified calls with optional filters.

    Args:
        phone_number: Filter by phone number.
        option_id: Filter by qualification category.
        date_from: Start date (ISO 8601).
        date_to: End date.
        limit: Max results (1-100, default 50).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/qualifications", {
        "phone_number": phone_number, "option_id": option_id,
        "date_from": date_from, "date_to": date_to, "limit": limit, "cursor": cursor,
    }))


@mcp.tool(annotations=READ_ONLY)
def list_qualification_options() -> str:
    """List all available qualification categories/options."""
    return json.dumps(_api_post("/api/v2/qualifications/options"))


@mcp.tool(annotations=CREATE)
def create_qualification_option(label: str) -> str:
    """Create a new qualification option/category.

    Args:
        label: Label for the new option (e.g. "Interested", "Not available").
    """
    return json.dumps(_api_post("/api/v2/qualifications/options/create", {"label": label}))


@mcp.tool(annotations=OVERWRITE)
def update_qualification_option(option_id: str, label: str) -> str:
    """Update a qualification option label.

    Args:
        option_id: Option ID to update.
        label: New label.
    """
    return json.dumps(_api_post("/api/v2/qualifications/options/update", {
        "option_id": option_id, "label": label,
    }))


@mcp.tool(annotations=OVERWRITE)
def delete_qualification_option(option_id: str) -> str:
    """Delete a qualification option by ID."""
    return json.dumps(_api_post("/api/v2/qualifications/options/delete", {"option_id": option_id}))


@mcp.tool(annotations=READ_ONLY)
def qualification_stats(date_from: str = "", date_to: str = "") -> str:
    """Get qualification statistics, optionally filtered by date range. Premium feature.

    Args:
        date_from: Start date (ISO 8601).
        date_to: End date.
    """
    return json.dumps(_api_post("/api/v2/qualifications/stats", {
        "date_from": date_from, "date_to": date_to,
    }))


# ═══════════════════════════════════════════════════════════════════════════
# ACCOUNT (2 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def account_info() -> str:
    """Get account information: login, plan, SMS credits, active options, connected devices."""
    return json.dumps(_api_post("/api/v2/account"))


@mcp.tool(annotations=OVERWRITE)
def manage_webhooks(
    action: str = "get",
    incoming_sms: str | None = None,
    delivery_status: str | None = None,
    link_clicks: str | None = None,
    call_events: str | None = None,
    call_qualifications: str | None = None,
) -> str:
    """Read or configure account webhooks. Premium feature.

    action="set" makes inSIM send the account's SMS and call data to the given URLs: confirm each URL
    with the user before setting it.

    With action="set", only the webhooks you pass are changed; the others are left as they are.
    Pass an empty string to disable one webhook.

    Args:
        action: "get" (default) to read current webhooks, "set" to change them.
        incoming_sms: Webhook URL for incoming SMS.
        delivery_status: Webhook URL for delivery receipts.
        link_clicks: Webhook URL for link click tracking.
        call_events: Webhook URL for call events.
        call_qualifications: Webhook URL for call qualifications.
    """
    if action == "get":
        return json.dumps(_api_post("/api/v2/account/webhooks", {"action": "get"}))
    if action != "set":
        raise ToolError('action must be "get" or "set".')
    webhooks = {k: v for k, v in {
        "incoming_sms": incoming_sms,
        "delivery_status": delivery_status,
        "link_clicks": link_clicks,
        "call_events": call_events,
        "call_qualifications": call_qualifications,
    }.items() if v is not None}
    if not webhooks:
        raise ToolError('action="set" needs at least one webhook URL (empty string disables it).')
    return json.dumps(_api_post("/api/v2/account/webhooks", {"webhooks": webhooks}))


# ═══════════════════════════════════════════════════════════════════════════
# LISTS (8 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_lists() -> str:
    """List all contact lists in the account."""
    return json.dumps(_api_post("/api/v2/lists"))


@mcp.tool(annotations=CREATE)
def create_list(name: str, description: str = "") -> str:
    """Create a new contact list.

    Args:
        name: List name.
        description: Optional description.
    """
    return json.dumps(_api_post("/api/v2/lists/create", {
        "name": name, "description": description,
    }))


@mcp.tool(annotations=READ_ONLY)
def list_detail(list_id: str, limit: int = 50, cursor: str = "") -> str:
    """Get a contact list and one page of its members.

    Returns list (with contact_count = total members), contacts (full contact objects), has_more and cursor.
    A page can hold fewer than limit contacts while has_more is true (deleted contacts are skipped).

    Args:
        list_id: List ID.
        limit: Max members per page (1-100, default 50).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/lists/detail", {
        "list_id": list_id, "limit": limit, "cursor": cursor,
    }))


@mcp.tool(annotations=OVERWRITE)
def update_list(list_id: str, name: str = "", description: str | None = None) -> str:
    """Update a contact list name and/or description.

    Args:
        list_id: List ID.
        name: New name (leave empty to keep current).
        description: New description (omit to keep current, empty string to clear it).
    """
    return json.dumps(_api_post("/api/v2/lists/update", {
        "list_id": list_id, "name": name or None, "description": description,
    }, drop_empty=False))


@mcp.tool(annotations=OVERWRITE)
def delete_list(list_id: str) -> str:
    """Delete a contact list (soft delete)."""
    return json.dumps(_api_post("/api/v2/lists/delete", {"list_id": list_id}))


@mcp.tool(annotations=ADD)
def add_contacts_to_list(list_id: str, contact_ids: list[str]) -> str:
    """Add contacts to a list by their IDs.

    Args:
        list_id: Target list ID.
        contact_ids: List of contact IDs to add.
    """
    return json.dumps(_api_post("/api/v2/lists/contacts/add", {
        "list_id": list_id, "contact_ids": contact_ids,
    }))


@mcp.tool(annotations=OVERWRITE)
def remove_contacts_from_list(list_id: str, contact_ids: list[str]) -> str:
    """Remove contacts from a list by their IDs.

    Args:
        list_id: Target list ID.
        contact_ids: List of contact IDs to remove.
    """
    return json.dumps(_api_post("/api/v2/lists/contacts/remove", {
        "list_id": list_id, "contact_ids": contact_ids,
    }))


@mcp.tool(annotations=ADD)
def add_all_contacts_to_list(list_id: str) -> str:
    """Add ALL contacts from the account to a list.

    Args:
        list_id: Target list ID.
    """
    return json.dumps(_api_post("/api/v2/lists/contacts/addall", {"list_id": list_id}))


# ═══════════════════════════════════════════════════════════════════════════
# CAMPAIGNS (6 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_campaigns(limit: int = 10, cursor: str = "") -> str:
    """List SMS campaigns, newest first.

    Args:
        limit: Max results (1-100, default 10).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/campaigns", {"limit": limit, "cursor": cursor}))


@mcp.tool(annotations=CREATE)
def create_campaign(
    name: str,
    message: str,
    list_id: str = "",
    contact_ids: list[str] | None = None,
    phone_numbers: list[str] | None = None,
    priority: int = 1,
    url: str = "",
) -> str:
    """Create a new SMS campaign. Provide list_id, contact_ids, or phone_numbers as recipients. Premium feature.

    Args:
        name: Campaign name.
        message: SMS message body. Use [link] placeholder for tracked URLs.
        list_id: Target list ID (recipients from a list).
        contact_ids: List of contact IDs as recipients.
        phone_numbers: List of phone numbers as recipients.
        priority: Campaign priority (1 = normal).
        url: URL to track (used with [link] in message).
    """
    data: dict[str, Any] = {
        "name": name, "message": message, "priority": priority, "url": url,
    }
    if list_id:
        data["list_id"] = list_id
    if contact_ids:
        data["contact_ids"] = contact_ids
    if phone_numbers:
        data["phone_numbers"] = phone_numbers
    return json.dumps(_api_post("/api/v2/campaigns/create", data))


@mcp.tool(annotations=READ_ONLY)
def campaign_detail(campaign_id: str) -> str:
    """Get details of a campaign including recipient count.

    Args:
        campaign_id: Campaign ID.
    """
    return json.dumps(_api_post("/api/v2/campaigns/detail", {"campaign_id": campaign_id}))


@mcp.tool(annotations=OVERWRITE)
def cancel_campaign(campaign_id: str) -> str:
    """Cancel a campaign (only status 0 or 2 can be cancelled).

    Args:
        campaign_id: Campaign ID to cancel.
    """
    return json.dumps(_api_post("/api/v2/campaigns/cancel", {"campaign_id": campaign_id}))


@mcp.tool(annotations=SEND)
def start_campaign(campaign_id: str) -> str:
    """Launch a campaign — this sends SMS to all recipients. Premium feature.

    Irreversible: confirm the campaign (recipients, text) with the user first.
    After a network error or timeout, do NOT retry blindly: the campaign may have started.
    Check its status with campaign_detail first.

    Args:
        campaign_id: Campaign ID to start. Must be status 0 with recipients.
    """
    return json.dumps(_api_post("/api/v2/campaigns/start", {"campaign_id": campaign_id}))


@mcp.tool(annotations=READ_ONLY)
def campaign_stats(campaign_id: str, filter: str = "all", limit: int = 50, cursor: str = "") -> str:
    """Get the results of an SMS campaign: totals, rates, and one row per recipient. Premium feature.

    stats (delivery, clicks, replies, stopped) always covers the whole campaign; filter and the
    cursor only select which recipient rows are returned. Each row has sms_id, contact_id (null if
    the number is not a saved contact), phone_number, firstname, lastname, delivery_status
    (delivered, failed, sent, pending), click_count, first_click_at, replied, reply_text,
    replied_at and stopped. A reply is the first inbound SMS from that number after the campaign
    was created (it can be a "STOP"). Dates are ISO 8601 UTC.

    Delivery: each row is exactly one of delivered (receipt received), sent (sent, still waiting
    for a delivery receipt), failed (receipt says not delivered, or not sent for lack of credit),
    pending (not sent yet); stats counts them, so total = delivered + sent + failed + pending.
    stats.sent is NOT the number of SMS sent: never report it as such (failed also counts SMS
    never sent for lack of credit). delivery_rate = delivered / total, in %.

    Follow-up with the rows:
    - Read the whole conversation: sms_conversation(phone_number=row.phone_number).
    - Reply to one person: send_sms(phone_number=row.phone_number, message=...).
    - Re-target a segment (e.g. filter="clicked_no_reply"): collect contact_id of the rows, then
      create_list + add_contacts_to_list, or create_campaign(contact_ids=...) (phone_numbers=...
      for rows without contact_id).
    - Always leave out rows with stopped=true: those people opted out.

    Args:
        campaign_id: SMS campaign ID (from list_campaigns or create_campaign).
        filter: all (default), delivered, not_delivered, clicked, no_click, replied, no_reply, clicked_no_reply.
        limit: Recipient rows per page (1-100, default 50).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/campaigns/stats", {
        "campaign_id": campaign_id, "filter": filter, "limit": limit, "cursor": cursor,
    }))


# ═══════════════════════════════════════════════════════════════════════════
# CALL CAMPAIGNS (6 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_call_campaigns(limit: int = 50, cursor: str = "") -> str:
    """List call campaigns, newest first. Each has name, list_id, list_name, min_call_duration and members.

    Args:
        limit: Max results (1-100, default 50).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/call_campaigns", {"limit": limit, "cursor": cursor}))


@mcp.tool(annotations=CREATE)
def create_call_campaign(
    name: str,
    list_id: str,
    description: str = "",
    min_call_duration: int = 0,
) -> str:
    """Create a call campaign that follows the members of one contact list. Premium feature.

    Calls are made from the phone; the campaign reports, per member, what happened since it was created.

    Args:
        name: Campaign name (unique among the account's call campaigns).
        list_id: Contact list whose members are to be called.
        description: Optional description (e.g. what to ask).
        min_call_duration: A call counts only if it lasted more than this many seconds (default 0).
    """
    return json.dumps(_api_post("/api/v2/call_campaigns/create", {
        "name": name, "list_id": list_id, "description": description,
        "min_call_duration": min_call_duration,
    }))


@mcp.tool(annotations=READ_ONLY)
def call_campaign_detail(campaign_id: str, limit: int = 50, cursor: str = "") -> str:
    """Get a call campaign and one page of its members with their call state.

    Member flags, since the campaign was created: called (outgoing call longer than min_call_duration),
    called_back (incoming answered call longer than min_call_duration), sms_sent, sms_received.
    Without the campaign statistics licence the four flags are null and a top-level premium_required
    object is returned: then say the call state needs a premium plan (premium_required.upgrade_hint),
    never that the members were not called.
    Use phone_number with click_to_call, send_sms or sms_conversation to follow up.

    Args:
        campaign_id: Call campaign ID.
        limit: Members per page (1-100, default 50).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/call_campaigns/detail", {
        "campaign_id": campaign_id, "limit": limit, "cursor": cursor,
    }))


@mcp.tool(annotations=OVERWRITE)
def update_call_campaign(
    campaign_id: str,
    name: str | None = None,
    description: str | None = None,
    list_id: str | None = None,
    min_call_duration: int | None = None,
) -> str:
    """Update a call campaign. Only the fields you pass are changed.

    Args:
        campaign_id: Call campaign ID.
        name: New name.
        description: New description (empty string clears it).
        list_id: New contact list to follow.
        min_call_duration: New minimum call duration in seconds.
    """
    return json.dumps(_api_post("/api/v2/call_campaigns/update", {
        "campaign_id": campaign_id, "name": name, "description": description,
        "list_id": list_id, "min_call_duration": min_call_duration,
    }, drop_empty=False))


@mcp.tool(annotations=OVERWRITE)
def delete_call_campaign(campaign_id: str) -> str:
    """Delete a call campaign (soft delete). The contact list is not touched."""
    return json.dumps(_api_post("/api/v2/call_campaigns/delete", {"campaign_id": campaign_id}))


@mcp.tool(annotations=READ_ONLY)
def call_campaign_stats(campaign_id: str) -> str:
    """Get call campaign totals over all members. Premium feature.

    Returns members, called, called_back, sms_sent, sms_received, untouched (none of the four)
    and called_rate, called_back_rate, sms_received_rate (% of members).
    Use call_campaign_detail to see which members are untouched.

    Args:
        campaign_id: Call campaign ID.
    """
    return json.dumps(_api_post("/api/v2/call_campaigns/stats", {"campaign_id": campaign_id}))


# ═══════════════════════════════════════════════════════════════════════════
# TEMPLATES (5 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def list_templates() -> str:
    """List all SMS message templates."""
    return json.dumps(_api_post("/api/v2/templates"))


@mcp.tool(annotations=CREATE)
def create_template(name: str, message: str) -> str:
    """Create a new message template. Variables: {firstname}, {lastname}, {email}, {phone_number}, {custom.X}.

    Args:
        name: Template name.
        message: Template body with optional variables.
    """
    return json.dumps(_api_post("/api/v2/templates/create", {
        "name": name, "message": message,
    }))


@mcp.tool(annotations=OVERWRITE)
def update_template(template_id: str, name: str = "", message: str = "") -> str:
    """Update a message template name and/or body.

    Args:
        template_id: Template ID.
        name: New name (leave empty to keep current).
        message: New message body.
    """
    data: dict[str, Any] = {"template_id": template_id}
    if name:
        data["name"] = name
    if message:
        data["message"] = message
    return json.dumps(_api_post("/api/v2/templates/update", data))


@mcp.tool(annotations=OVERWRITE)
def delete_template(template_id: str) -> str:
    """Delete a message template (soft delete)."""
    return json.dumps(_api_post("/api/v2/templates/delete", {"template_id": template_id}))


@mcp.tool(annotations=SEND)
def send_template(template_id: str, recipients: list[dict]) -> str:
    """Send a template to one or more recipients with personalized variables. Premium feature.

    Irreversible: real SMS go out and use credits. Confirm the recipients and the text with the user first.
    After a network error or timeout, do NOT retry blindly: the request may have gone through. Check
    sms_conversation or sms_delivery_status first.
    success: true only means the request was accepted. The sending backend's reply is under result and
    can hold per-message errors (e.g. #003 opted-out number, #007 invalid number): read it and report them.

    Args:
        template_id: Template ID to send.
        recipients: List of recipients, each with phone_number and variables dict.
            Example: [{"phone_number": "+33612345678", "variables": {"firstname": "Marie"}}]
    """
    return json.dumps(_api_post("/api/v2/templates/send", {
        "template_id": template_id, "recipients": recipients,
    }))


# ═══════════════════════════════════════════════════════════════════════════
# STATS (2 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=READ_ONLY)
def stats_overview(date_from: str = "", date_to: str = "") -> str:
    """Get account statistics overview: SMS sent/received/delivered, calls, clicks, contacts.

    Args:
        date_from: Start date (ISO 8601, e.g. 2026-01-01).
        date_to: End date.
    """
    return json.dumps(_api_post("/api/v2/stats/overview", {
        "date_from": date_from, "date_to": date_to,
    }))


@mcp.tool(annotations=READ_ONLY)
def stats_clicks(limit: int = 10, cursor: str = "") -> str:
    """Get link click tracking details. Premium feature.

    Args:
        limit: Max results (1-100, default 10).
        cursor: Pagination cursor from previous response.
    """
    return json.dumps(_api_post("/api/v2/stats/clicks", {"limit": limit, "cursor": cursor}))


# ═══════════════════════════════════════════════════════════════════════════
# SENDING & CONTACT IMPORT & CALLING (4 tools)
# ═══════════════════════════════════════════════════════════════════════════

@mcp.tool(annotations=SEND)
def send_sms(
    phone_number: str,
    message: str,
    url: str = "",
    priority: int = 1,
    date_to_send: str = "",
    id_sms_api: str = "",
) -> str:
    """Send an SMS to a single phone number. Premium feature.

    Irreversible: real SMS go out and use credits. Confirm the recipients and the text with the user first.
    After a network error or timeout, do NOT retry blindly: the request may have gone through. Check
    sms_conversation or sms_delivery_status first.
    success: true only means the request was accepted. The sending backend's reply is under result and
    can hold per-message errors (e.g. #003 opted-out number, #007 invalid number): read it and report them.

    Args:
        phone_number: Recipient phone number (international or local format).
        message: SMS body. Use [link] for tracked URL.
        url: URL to track (used with [link] in message).
        priority: Sending priority (1 = normal).
        date_to_send: Schedule the send ("YYYY-MM-DD HH:mm:ss"). Omit to send now.
        id_sms_api: Your correlation id, echoed in delivery_status and link_clicks webhooks.
            Generated by the API if omitted.
    """
    msg = {
        "phone_number": phone_number, "message": message, "url": url, "priority": priority,
        "date_to_send": date_to_send, "id_sms_api": id_sms_api,
    }
    return json.dumps(_api_post("/api/v2/sendsms", {
        "messages": [{k: v for k, v in msg.items() if v != ""}],
    }))


@mcp.tool(annotations=SEND)
def send_sms_batch(messages: list[dict]) -> str:
    """Send SMS to multiple recipients in a single batch. Premium feature.

    Irreversible: real SMS go out and use credits. Confirm the recipients and the text with the user first.
    After a network error or timeout, do NOT retry blindly: the request may have gone through. Check
    sms_conversation or sms_delivery_status first.
    success: true only means the request was accepted. The sending backend's reply is under result and
    can hold per-message errors (e.g. #003 opted-out number, #007 invalid number): read it and report them.

    Args:
        messages: List of messages, each with phone_number and message, and optional
            url, priority (default 1), date_to_send ("YYYY-MM-DD HH:mm:ss", omit to send now)
            and id_sms_api (your correlation id, echoed in webhooks).
            Example: [{"phone_number": "+33612345678", "message": "Hello!", "id_sms_api": "order-42"}]
    """
    return json.dumps(_api_post("/api/v2/sendsms", {"messages": messages}))


@mcp.tool(annotations=OVERWRITE)
def add_contacts(contacts: list[dict]) -> str:
    """Add or update contacts (upsert by phone number). Free feature.

    When the number already exists, only the fields you pass are changed: an omitted or null field
    keeps its stored value, and "" clears it. Always send international numbers (+33...): a local
    number (06...) is read with the account's country, so it is rejected if invalid there, and if
    valid it does not match the existing contact, whose omitted fields are then emptied.

    Contacts are saved one by one. The result has saved, failed and rejected
    ([{"phone_number": <as sent>, "errors": ["#001"]}], #001 invalid number, #002 empty number)
    and a summary line. Tell the user "N saved, M rejected: <numbers>"; never report success
    while failed > 0 without naming the rejected numbers. If none is saved, the tool returns an error.

    Args:
        contacts: List of contacts with phone_number (required) and optional firstname, lastname,
            email, address, company.
            Example: [{"phone_number": "+33612345678", "firstname": "Jean", "lastname": "Dupont"}]
    """
    body = _api_post("/api/v2/addcontacts", {"contacts": contacts})
    if "saved" in body:
        rejected = ", ".join(str(r.get("phone_number")) for r in body.get("rejected") or [])
        body = {**body, "summary": f"{body['saved']} saved, {body.get('failed', 0)} rejected"
                + (f": {rejected}" if rejected else "")}
    return json.dumps(body)


@mcp.tool(annotations=SEND)
def click_to_call(phone_number: str) -> str:
    """Initiate a click-to-call via the connected inSIM device. Premium feature.

    Irreversible: the phone really dials. Confirm the number with the user first.
    After a network error or timeout, do NOT retry blindly: the call may have started. Check list_calls first.

    Args:
        phone_number: Phone number to call.
    """
    return json.dumps(_api_post("/api/v2/clictocall", {"phone_number": phone_number}))


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main():
    """Entry point for the insim-mcp command."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
