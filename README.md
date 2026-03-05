# 🎯 Slack Emoji → Todoist Task

**React with an emoji in Slack → auto-create a Todoist task.**
Zero-friction task capture from any Slack message.

---

## How It Works

1. You react to a Slack message with a specific emoji (e.g. ✅)
2. This script picks up the reaction, extracts the message text and context
3. A Todoist task is created with the message content, channel name, and permalink
4. Deduplication ensures the same message is never captured twice

No Slack app install required — uses your existing bot token and the Reactions API.

## Setup

### 1. Clone

```bash
git clone https://github.com/sarahevansai/slack-emoji-to-todoist.git
cd slack-emoji-to-todoist
```

### 2. Set Environment Variables

```bash
export SLACK_BOT_TOKEN="xoxb-your-slack-bot-token"
export SLACK_USER_ID="U0YOUR_ID"          # Your Slack user ID
export TODOIST_API_TOKEN="your-todoist-api-token"
export TRIGGER_EMOJI="white_check_mark"   # The emoji that triggers task creation
```

**Optional:**

```bash
export TODOIST_DUE_STRING="today"         # Default due date
export TODOIST_PRIORITY="3"              # 1=normal, 4=urgent
export TODOIST_LABEL="slack-flagged"     # Label applied to created tasks
export STATE_FILE="~/.slack-emoji-todoist-state.json"
```

### 3. Run

```bash
python3 slack-emoji-to-todoist.py
```

### 4. Automate

Run on a schedule with cron:

```bash
# Every 5 minutes
*/5 * * * * cd /path/to/repo && python3 slack-emoji-to-todoist.py >> /tmp/slack-emoji.log 2>&1
```

## Getting Your Tokens

| Token | Where |
|-------|-------|
| `SLACK_BOT_TOKEN` | [Slack API → Your Apps → OAuth](https://api.slack.com/apps) — needs `reactions:read`, `users:read`, `channels:read` scopes |
| `SLACK_USER_ID` | Click your name in Slack → Profile → ⋮ → Copy member ID |
| `TODOIST_API_TOKEN` | [Todoist Settings → Integrations → Developer](https://todoist.com/app/settings/integrations/developer) |

## How Tasks Look in Todoist

Each task includes:
- **Title:** `[Slack] First 100 chars of the message...`
- **Description:** Channel name, permalink back to Slack, full message text
- **Label:** `slack-flagged` (configurable)
- **Priority:** P2 by default (configurable)
- **Due:** Today (configurable)

## Requirements

- Python 3.7+
- No external dependencies (stdlib only)

## License

MIT
