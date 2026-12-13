"""Tests for the inSIM MCP server. The API is mocked with httpx.MockTransport: no network, fake credentials."""

import json

import httpx
import pytest
from mcp.server.fastmcp.exceptions import ToolError
from mcp.shared.memory import create_connected_server_and_client_session

from insim_mcp import __version__, server

READ_TOOLS = {
    "find_contact", "list_contacts", "contact_detail", "search_contacts", "list_custom_fields",
    "list_sms", "sms_detail", "sms_conversation", "sms_delivery_status", "list_calls",
    "list_qualifications", "list_qualification_options", "qualification_stats", "account_info",
    "list_lists", "list_detail", "list_campaigns", "campaign_detail", "list_templates",
    "stats_overview", "stats_clicks", "campaign_stats", "list_call_campaigns",
    "call_campaign_detail", "call_campaign_stats",
}
SEND_TOOLS = {"send_sms", "send_sms_batch", "send_template", "start_campaign", "click_to_call"}
DESTRUCTIVE_TOOLS = SEND_TOOLS | {
    "delete_contact", "delete_list", "delete_template", "delete_qualification_option", "delete_call_campaign",
    "cancel_campaign", "remove_contacts_from_list", "manage_webhooks", "manage_contact_tags", "switch_contact_pro",
    "add_contacts", "qualify_call", "update_list", "update_template", "update_qualification_option",
    "update_call_campaign",
}


@pytest.fixture
def api(monkeypatch):
    """Route every API call to a fake; returns the list of (path, json body) sent."""
    class Calls(list):
        response = httpx.Response(200, json={"success": True})

        def respond(self, resp):
            self.response = resp

    calls = Calls()

    def handler(request):
        calls.append((request.url.path, json.loads(request.content)))
        r = calls.response
        return r(request) if callable(r) else r

    monkeypatch.setenv("INSIM_LOGIN", "test-login")
    monkeypatch.setenv("INSIM_ACCESS_KEY", "test-key")
    monkeypatch.setattr(server, "_client", httpx.Client(
        base_url=server.BASE_URL, transport=httpx.MockTransport(handler)))
    return calls


def sent(calls):
    """Body of the last call, without credentials."""
    body = dict(calls[-1][1])
    assert body.pop("login") == "test-login" and body.pop("accessKey") == "test-key"
    return body


# --- TLS / config -----------------------------------------------------------

def test_client_verifies_tls(monkeypatch):
    seen = {}
    monkeypatch.setattr(server, "_client", None)
    monkeypatch.setattr(server.httpx, "Client", lambda **kw: seen.update(kw) or object())
    server._get_client()
    assert seen.get("verify", True) is True


def test_http_base_url_refused(api, monkeypatch):
    monkeypatch.setattr(server, "BASE_URL", "http://www.insim.app")
    with pytest.raises(ToolError, match="https"):
        server.account_info()
    assert api == []


def test_missing_credentials_is_error(api, monkeypatch):
    monkeypatch.delenv("INSIM_ACCESS_KEY")
    with pytest.raises(ToolError, match="INSIM_ACCESS_KEY"):
        server.account_info()
    assert api == []


def test_server_announces_its_own_version():
    assert server.mcp._mcp_server.version == __version__


# --- errors -----------------------------------------------------------------

def test_api_error_raises_with_code_status_and_retry_after(api):
    api.respond(httpx.Response(429, headers={"Retry-After": "30"},
                               json={"success": False, "error_code": "RATE_LIMITED", "error": "slow down"}))
    with pytest.raises(ToolError) as exc:
        server.list_contacts()
    err = json.loads(str(exc.value))
    assert err["error_code"] == "RATE_LIMITED"
    assert err["http_status"] == 429
    assert err["retry_after"] == "30"


def test_success_false_with_200_is_error(api):
    api.respond(httpx.Response(200, json={"success": False, "error": "nope"}))
    with pytest.raises(ToolError, match="nope"):
        server.account_info()


def test_non_json_response_is_error(api):
    api.respond(httpx.Response(502, text="<html>Bad Gateway</html>"))
    with pytest.raises(ToolError, match="502"):
        server.account_info()


def test_network_error_is_error(api):
    def boom(request):
        raise httpx.ConnectError("refused", request=request)
    api.respond(boom)
    with pytest.raises(ToolError, match="Network error"):
        server.account_info()


@pytest.mark.anyio
async def test_api_error_reaches_client_as_is_error(api):
    api.respond(httpx.Response(403, json={"success": False, "error_code": "LICENSE_REQUIRED", "error": "x"}))
    async with create_connected_server_and_client_session(server.mcp._mcp_server) as client:
        result = await client.call_tool("stats_clicks", {})
    assert result.isError is True
    assert "LICENSE_REQUIRED" in result.content[0].text


@pytest.mark.anyio
async def test_success_reaches_client_as_normal_result(api):
    api.respond(httpx.Response(200, json={"success": True, "login": "x"}))
    async with create_connected_server_and_client_session(server.mcp._mcp_server) as client:
        result = await client.call_tool("account_info", {})
    assert result.isError is False
    assert json.loads(result.content[0].text)["success"] is True


@pytest.fixture
def anyio_backend():
    return "asyncio"


# --- annotations --------------------------------------------------------------

def test_every_tool_has_annotations():
    tools = server.mcp._tool_manager.list_tools()
    assert len(tools) == 53
    for t in tools:
        a = t.annotations
        assert a is not None, t.name
        assert a.readOnlyHint is (t.name in READ_TOOLS), t.name
        if not a.readOnlyHint:
            assert a.destructiveHint is not None and a.idempotentHint is not None, t.name
        if t.name in SEND_TOOLS:
            assert a.destructiveHint is True and a.idempotentHint is False, t.name
        if not a.readOnlyHint:
            assert a.destructiveHint is (t.name in DESTRUCTIVE_TOOLS), t.name


# --- webhooks -----------------------------------------------------------------

def test_webhooks_get(api):
    server.manage_webhooks()
    assert sent(api) == {"action": "get"}


def test_webhooks_set_only_sends_given_fields(api):
    server.manage_webhooks(action="set", incoming_sms="https://example.com/in", link_clicks="")
    assert sent(api) == {"webhooks": {"incoming_sms": "https://example.com/in", "link_clicks": ""}}


def test_webhooks_set_without_fields_is_refused(api):
    with pytest.raises(ToolError):
        server.manage_webhooks(action="set")
    assert api == []


def test_webhooks_unknown_action_is_refused(api):
    with pytest.raises(ToolError):
        server.manage_webhooks(action="update", incoming_sms="https://example.com/in")
    assert api == []


# --- sending ------------------------------------------------------------------

def test_send_sms_lets_api_choose_send_date_and_id(api):
    server.send_sms("+33600000000", "hi")
    assert sent(api) == {"messages": [{"phone_number": "+33600000000", "message": "hi", "priority": 1}]}


def test_send_sms_passes_schedule_and_correlation_id(api):
    server.send_sms("+33600000000", "hi", date_to_send="2026-12-24 09:00:00", id_sms_api="order-42")
    msg = sent(api)["messages"][0]
    assert msg["date_to_send"] == "2026-12-24 09:00:00"
    assert msg["id_sms_api"] == "order-42"


def test_send_sms_batch_does_not_mutate_or_add_date(api):
    messages = [{"phone_number": "+33600000000", "message": "hi", "id_sms_api": "a"}]
    server.send_sms_batch(messages)
    assert messages == [{"phone_number": "+33600000000", "message": "hi", "id_sms_api": "a"}]
    assert sent(api)["messages"] == messages


# --- pagination ---------------------------------------------------------------

@pytest.mark.parametrize("call, path", [
    (lambda: server.list_campaigns(cursor="c1"), "/api/v2/campaigns"),
    (lambda: server.list_qualifications(cursor="c1"), "/api/v2/qualifications"),
    (lambda: server.list_detail("l1", cursor="c1"), "/api/v2/lists/detail"),
    (lambda: server.stats_clicks(cursor="c1"), "/api/v2/stats/clicks"),
    (lambda: server.sms_conversation("+33600000000", cursor="c1"), "/api/v2/sms/conversation"),
    (lambda: server.list_contacts(cursor="c1"), "/api/v2/contacts"),
    (lambda: server.list_sms(cursor="c1"), "/api/v2/sms"),
    (lambda: server.list_calls(cursor="c1"), "/api/v2/calls"),
])
def test_paginated_tools_send_cursor_and_limit(api, call, path):
    call()
    assert api[-1][0] == path
    body = sent(api)
    assert body["cursor"] == "c1" and "limit" in body


def test_empty_cursor_not_sent(api):
    server.list_campaigns()
    assert "cursor" not in sent(api)


# --- misc ---------------------------------------------------------------------

def test_delivery_status_returns_statuses(api):
    api.respond(httpx.Response(200, json={"success": True, "statuses": [{"sms_id": "a", "status": "delivered"}]}))
    out = json.loads(server.sms_delivery_status(sms_ids=["a"]))
    assert out["statuses"][0]["status"] == "delivered"
    assert sent(api) == {"sms_ids": ["a"]}


def test_delivery_status_needs_an_id(api):
    with pytest.raises(ToolError):
        server.sms_delivery_status()
    assert api == []


def test_update_list_can_clear_description(api):
    server.update_list("l1", description="")
    assert sent(api) == {"list_id": "l1", "description": ""}


def test_update_list_keeps_description_when_omitted(api):
    server.update_list("l1", name="New")
    assert sent(api) == {"list_id": "l1", "name": "New"}


# --- campaign results and call campaigns ----------------------------------------

def test_campaign_stats_sends_filter_and_pagination(api):
    server.campaign_stats("c1", filter="clicked_no_reply", limit=20, cursor="k")
    assert api[-1][0] == "/api/v2/campaigns/stats"
    assert sent(api) == {"campaign_id": "c1", "filter": "clicked_no_reply", "limit": 20, "cursor": "k"}


def test_campaign_stats_docstring_explains_follow_up():
    doc = server.campaign_stats.__doc__
    for hint in ("sms_conversation", "send_sms", "create_list", "create_campaign", "stopped"):
        assert hint in doc


@pytest.mark.parametrize("call, path, body", [
    (lambda: server.list_call_campaigns(cursor="k"), "/api/v2/call_campaigns", {"limit": 50, "cursor": "k"}),
    (lambda: server.create_call_campaign("Leads", "l1"), "/api/v2/call_campaigns/create",
     {"name": "Leads", "list_id": "l1", "min_call_duration": 0}),
    (lambda: server.call_campaign_detail("c1", cursor="k"), "/api/v2/call_campaigns/detail",
     {"campaign_id": "c1", "limit": 50, "cursor": "k"}),
    (lambda: server.delete_call_campaign("c1"), "/api/v2/call_campaigns/delete", {"campaign_id": "c1"}),
    (lambda: server.call_campaign_stats("c1"), "/api/v2/call_campaigns/stats", {"campaign_id": "c1"}),
])
def test_call_campaign_tools(api, call, path, body):
    call()
    assert api[-1][0] == path
    assert sent(api) == body


def test_update_call_campaign_sends_only_given_fields(api):
    server.update_call_campaign("c1", min_call_duration=0, description="")
    assert sent(api) == {"campaign_id": "c1", "description": "", "min_call_duration": 0}


def test_campaign_stats_docstring_warns_sent_is_not_all_sent():
    doc = server.campaign_stats.__doc__
    assert "total = delivered + sent + failed + pending" in doc
    assert "stats.sent is NOT the number of SMS sent" in doc


def test_add_contacts_passes_null_and_empty_fields_through(api):
    contacts = [{"phone_number": "+33600000000", "firstname": None, "company": ""}]
    server.add_contacts(contacts)
    assert sent(api) == {"contacts": contacts}


def test_add_contacts_partial_failure_is_summarised(api):
    api.respond(httpx.Response(200, json={"success": True, "saved": 1, "failed": 1,
                                          "rejected": [{"phone_number": "0600000000", "errors": ["#001"]}]}))
    out = json.loads(server.add_contacts([{"phone_number": "+33612345678"}, {"phone_number": "0600000000"}]))
    assert out["summary"] == "1 saved, 1 rejected: 0600000000"
    assert out["failed"] == 1


def test_add_contacts_nothing_saved_is_error(api):
    api.respond(httpx.Response(422, json={"success": False, "error_code": "VALIDATION_ERROR", "field": "contacts",
                                          "saved": 0, "failed": 1,
                                          "rejected": [{"phone_number": "0600000000", "errors": ["#001"]}]}))
    with pytest.raises(ToolError) as exc:
        server.add_contacts([{"phone_number": "0600000000"}])
    err = json.loads(str(exc.value))
    assert err["rejected"][0]["phone_number"] == "0600000000" and err["http_status"] == 422


def test_add_contacts_summary_not_overwritten_by_api(api):
    api.respond(httpx.Response(200, json={"success": True, "saved": 1, "failed": 0, "rejected": [], "summary": "api"}))
    assert json.loads(server.add_contacts([{"phone_number": "+33612345678"}]))["summary"] == "1 saved, 0 rejected"


def test_irreversible_tools_warn_against_blind_retry():
    for name in ("send_sms", "send_sms_batch", "send_template", "start_campaign", "click_to_call"):
        doc = getattr(server, name).__doc__
        assert "Irreversible" in doc and "do NOT retry blindly" in doc, name
    assert "confirm each URL" in server.manage_webhooks.__doc__


def test_call_campaign_detail_explains_null_flags():
    doc = server.call_campaign_detail.__doc__
    assert "premium_required" in doc and "never that the members were not called" in doc
