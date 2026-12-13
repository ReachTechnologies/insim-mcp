# insim-mcp

> **Connect any AI agent to real mobile telephony.**
> One local MCP server (stdio) for any MCP client.

[![MCP](https://img.shields.io/badge/MCP-compatible-brightgreen.svg)](https://modelcontextprotocol.io)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

## The problem

AI agents are powerful but phoneless. They can search the web, write code, query databases — but they can't call a real person or text a real phone number.

VoIP and virtual numbers don't work: customers don't pick up unknown numbers, and they can't call back.

## The solution

`insim-mcp` is a Model Context Protocol server that gives any AI agent the ability to send SMS, make calls, qualify leads, and manage contacts — all through a real mobile phone with a real number.

```bash
pip install git+https://github.com/ReachTechnologies/insim-mcp.git
```

One install. 53 tools. Your agent gets a real phone.

## Compatible clients

The server speaks the **stdio** transport only: the client starts `insim-mcp` as a local process.
Any MCP client or agent framework that can launch a local stdio server can use it (Claude Code, Claude Desktop,
Cursor, Windsurf, VS Code, Cline, and the MCP adapters of LangChain, Pydantic AI and others).
Clients that only accept a remote HTTP URL (for example ChatGPT connectors) cannot use it as is.

## Quickstart

### Install

`insim-mcp` is not published on PyPI yet. Install it from GitHub:

```bash
pip install git+https://github.com/ReachTechnologies/insim-mcp.git
```

Get your API credentials from your [inSIM account settings](https://www.insim.app) under API.

### Claude Code

Add to your `.mcp.json`:

```json
{
  "mcpServers": {
    "insim": {
      "command": "insim-mcp",
      "env": {
        "INSIM_LOGIN": "your@email.com",
        "INSIM_ACCESS_KEY": "your-access-key"
      }
    }
  }
}
```

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "insim": {
      "command": "insim-mcp",
      "env": {
        "INSIM_LOGIN": "your@email.com",
        "INSIM_ACCESS_KEY": "your-access-key"
      }
    }
  }
}
```

### Cursor

Add to `.cursor/mcp.json` in your project:

```json
{
  "mcpServers": {
    "insim": {
      "command": "insim-mcp",
      "args": [],
      "env": {
        "INSIM_LOGIN": "your@email.com",
        "INSIM_ACCESS_KEY": "your-access-key"
      }
    }
  }
}
```

### Other clients

Use the same stdio entry: command `insim-mcp`, no arguments, and the two environment variables below.

### Environment Variables

For any client, you can also set credentials as environment variables:

```bash
export INSIM_LOGIN="your@email.com"
export INSIM_ACCESS_KEY="your-access-key"
```

Optional: `INSIM_BASE_URL` (default `https://www.insim.app`). It must start with `https://`, because the
credentials travel in each request body. TLS certificates are always verified.

### Errors

When the API refuses a call (for example `LICENSE_REQUIRED` on a free plan, or a rate limit), the tool returns an
MCP error (`isError: true`) whose text is the API's JSON error plus `http_status` and, when the API sends one,
`retry_after`.

Tools marked *premium* below need a paid inSIM plan.

## Available tools

### Contacts (8 tools)

| Tool | Description |
|------|-------------|
| `find_contact` | Find contacts by phone number |
| `list_contacts` | List contacts with search, pagination, sorting |
| `contact_detail` | Get full contact details by ID |
| `search_contacts` | Smart search by name (handles typos, inversions) |
| `switch_contact_pro` | Share or privatize a contact |
| `delete_contact` | Delete a contact |
| `manage_contact_tags` | Add or remove tags on a contact |
| `list_custom_fields` | List custom contact fields |

### SMS (4 tools)

| Tool | Description |
|------|-------------|
| `list_sms` | List SMS with filters (direction, phone, date) |
| `sms_detail` | Get full SMS details with click tracking |
| `sms_conversation` | Get conversation thread with a phone number |
| `sms_delivery_status` | Check SMS delivery status |

### Calls (2 tools)

| Tool | Description |
|------|-------------|
| `list_calls` | Call log with type and phone filters |
| `qualify_call` | Qualify a call with category and notes |

### Qualifications (6 tools)

| Tool | Description |
|------|-------------|
| `list_qualifications` | List qualified calls |
| `list_qualification_options` | List qualification categories |
| `create_qualification_option` | Create a qualification category |
| `update_qualification_option` | Rename a category |
| `delete_qualification_option` | Delete a category |
| `qualification_stats` | Qualification statistics (premium) |

### Account (2 tools)

| Tool | Description |
|------|-------------|
| `account_info` | Account details, credits, connected devices |
| `manage_webhooks` | Read webhook URLs, or set only the ones you pass (premium) |

### Lists (8 tools)

| Tool | Description |
|------|-------------|
| `list_lists` | List all contact lists |
| `create_list` | Create a new contact list |
| `list_detail` | Get list details and members, paginated |
| `update_list` | Rename a list or change its description |
| `delete_list` | Delete a list |
| `add_contacts_to_list` | Add specific contacts to a list |
| `remove_contacts_from_list` | Remove contacts from a list |
| `add_all_contacts_to_list` | Add all contacts to a list |

### Campaigns (6 tools)

| Tool | Description |
|------|-------------|
| `list_campaigns` | List campaigns, paginated |
| `create_campaign` | Create an SMS campaign (premium) |
| `campaign_detail` | Get campaign details and stats |
| `cancel_campaign` | Cancel a pending campaign |
| `start_campaign` | Launch a campaign (sends real SMS, premium) |
| `campaign_stats` | Campaign results: delivery, clicks, replies, opt-outs, one row per recipient with filters (premium) |

### Call campaigns (6 tools)

| Tool | Description |
|------|-------------|
| `list_call_campaigns` | List call campaigns, paginated |
| `create_call_campaign` | Create a call campaign on a contact list (premium) |
| `call_campaign_detail` | Members with their call state (called, called back, SMS sent/received), paginated |
| `update_call_campaign` | Change only the fields you pass |
| `delete_call_campaign` | Delete a call campaign |
| `call_campaign_stats` | Call campaign totals and rates (premium) |

### Templates (5 tools)

| Tool | Description |
|------|-------------|
| `list_templates` | List message templates |
| `create_template` | Create a template with variables |
| `update_template` | Update template content |
| `delete_template` | Delete a template |
| `send_template` | Send SMS using a template (premium) |

### Stats (2 tools)

| Tool | Description |
|------|-------------|
| `stats_overview` | SMS, calls, clicks, contacts summary |
| `stats_clicks` | Link click tracking details, paginated (premium) |

### Sending (4 tools)

| Tool | Description |
|------|-------------|
| `send_sms` | Send an SMS now or at a set time, with your own correlation id (premium) |
| `send_sms_batch` | Send SMS to multiple recipients (premium) |
| `add_contacts` | Create or update contacts in bulk |
| `click_to_call` | Initiate a call via connected device (premium) |

## What agents can do with insim-mcp

- **Answer incoming SMS** — read conversations, draft replies, send responses
- **Qualify leads** — check missed calls, send follow-up SMS, tag contacts
- **Run campaigns** — create lists, compose messages, launch SMS campaigns
- **Follow up on results** — see who clicked or replied, read their replies, answer them or re-target a segment
- **Morning briefing** — summarize overnight SMS, missed calls, delivery reports
- **CRM operations** — search contacts, manage tags, track engagement stats

## Authentication

All tools use the `INSIM_LOGIN` and `INSIM_ACCESS_KEY` environment variables. Set them in your MCP client config or export them in your shell.

Get your credentials from your [inSIM account](https://www.insim.app) under Settings > API.

## Requirements

- Python 3.10+
- An inSIM account with API access
- The [inSIM Android app](https://play.google.com/store/apps/details?id=com.wstechnologies.ardarysolo) installed on your phone

## Study cases

| Sector | Use Case | Description |
|--------|----------|-------------|
| E-commerce | [Night support AI agent](./docs/use-cases/ecommerce-night-support.md) | AI triages SMS, auto-replies simple questions, flags complex ones |
| Recruitment | [Autonomous prospecting agent](./docs/use-cases/autonomous-prospecting-agent.md) | AI contacts 50 candidates/day, qualifies responses, builds pipeline |
| SaaS | [SMS onboarding](./docs/use-cases/saas-sms-onboarding.md) | AI sends personalized nudges at key onboarding moments |
| Healthcare | [Appointment reminders](./docs/use-cases/healthtech-appointment-reminders.md) | AI sends reminders, handles rescheduling via SMS |
| Logistics | [Delivery notifications](./docs/use-cases/logistics-delivery-notifications.md) | AI proactively updates customers on package status |
| Finance | [Debt collection agent](./docs/use-cases/debt-collection-followup.md) | AI sends graduated payment reminders, tracks responses |
| Product | [Competitive intelligence alerts](./docs/use-cases/competitive-intelligence-alerts.md) | AI monitors competitors, sends concise SMS alerts |

> See also: [insim-cli study cases](https://github.com/ReachTechnologies/insim-cli#study-cases) (terminal scripts) and [n8n-nodes-insim study cases](https://github.com/ReachTechnologies/n8n-nodes-insim#study-cases) (no-code workflows).

## Changelog

### 1.1.0

- **New tools (7):** `campaign_stats` (per-recipient delivery, clicks, replies, opt-outs, with filters and
  pagination) and call campaigns (`list_call_campaigns`, `create_call_campaign`, `call_campaign_detail`,
  `update_call_campaign`, `delete_call_campaign`, `call_campaign_stats`). 53 tools in total.
- **Audit fixes:** TLS certificates are verified and `INSIM_BASE_URL` must be https; API, network and non-JSON
  failures come back as MCP errors (`isError`) with `error_code`, `http_status` and `retry_after`;
  `manage_webhooks` only changes the URLs you pass; `send_sms` accepts `date_to_send` and `id_sms_api` and no
  longer forces the host's local time; `cursor` pagination on every paginated tool; `update_list` can clear a
  description; `add_contacts` reports saved and rejected numbers.
- **Safety:** every tool carries MCP annotations (read-only, destructive, idempotent hints). Send and call tools
  say they are irreversible, must be confirmed with the user, and must not be retried blindly after a network
  error; `manage_webhooks` asks to confirm the URL.
- The server announces its own version; requires `mcp>=1.7.0,<2`; test suite added (API mocked).

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for development setup and guidelines.

## License

Apache 2.0 — see [LICENSE](./LICENSE).

---

Built by [Reach Technologies](https://www.insim.app) — the company behind inSIM.
