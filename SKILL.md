---
name: insim-mcp
description: >-
  MCP server connecting AI agents to real mobile telephony — send SMS, make calls,
  qualify leads, manage contacts and campaigns through a real phone number.
  53 tools across 11 domains. Works with any MCP client that can launch a local stdio server.
---

# insim-mcp

Connect any AI agent to real mobile telephony. One local MCP server (stdio) for any MCP client.

## Installation

```bash
pip install insim-mcp
```

Or run it without installing, with uv: `uvx insim-mcp`.

## Configuration (Claude Code)

```json
{
  "mcpServers": {
    "insim": {
      "command": "uvx",
      "args": ["insim-mcp"],
      "env": {
        "INSIM_LOGIN": "your@email.com",
        "INSIM_ACCESS_KEY": "your-access-key"
      }
    }
  }
}
```

## Tools by Domain

### Contacts (8 tools)
`find_contact`, `list_contacts`, `contact_detail`, `search_contacts`, `switch_contact_pro`, `delete_contact`, `manage_contact_tags`, `list_custom_fields`

### SMS (4 tools)
`list_sms`, `sms_detail`, `sms_conversation`, `sms_delivery_status`

### Calls (2 tools)
`list_calls`, `qualify_call`

### Qualifications (6 tools)
`list_qualifications`, `list_qualification_options`, `create_qualification_option`, `update_qualification_option`, `delete_qualification_option`, `qualification_stats`

### Account (2 tools)
`account_info`, `manage_webhooks`

### Lists (8 tools)
`list_lists`, `create_list`, `list_detail`, `update_list`, `delete_list`, `add_contacts_to_list`, `remove_contacts_from_list`, `add_all_contacts_to_list`

### Campaigns (6 tools)
`list_campaigns`, `create_campaign`, `campaign_detail`, `cancel_campaign`, `start_campaign`, `campaign_stats`

### Call campaigns (6 tools)
`list_call_campaigns`, `create_call_campaign`, `call_campaign_detail`, `update_call_campaign`, `delete_call_campaign`, `call_campaign_stats`

### Templates (5 tools)
`list_templates`, `create_template`, `update_template`, `delete_template`, `send_template`

### Stats (2 tools)
`stats_overview`, `stats_clicks`

### Sending (4 tools)
`send_sms`, `send_sms_batch`, `add_contacts`, `click_to_call`

## Tips for AI Agents

1. Check credits with `account_info` before sending SMS
2. Use `search_contacts` for fuzzy name matching — handles typos and inversions
3. Always confirm with the user before `send_sms` or `start_campaign`
4. Campaign status: 0=ready, 1=launched, 2=draft without recipients, 3=completed. Only status 0 can be started; 0 and 2 can be cancelled.
5. Use `sms_conversation` to get full context before replying
6. After a campaign, `campaign_stats` with a `filter` (e.g. `clicked_no_reply`) gives the people to follow up; never re-target rows with `stopped=true`
