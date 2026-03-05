#!/usr/bin/env python3
"""
Slack Emoji → Todoist Task Pipeline
React with a specific emoji in Slack → auto-create a Todoist task.
Zero-friction task capture from any Slack message.
"""

import json
import os
import sys
import re
import urllib.request
import urllib.parse
from datetime import datetime

# ─── Configuration (use environment variables) ───────────────────────────────
STATE_FILE = os.environ.get("STATE_FILE", os.path.expanduser("~/.slack-emoji-todoist-state.json"))
TODOIST_TOKEN = os.environ["TODOIST_API_TOKEN"]        # Your Todoist API token
SLACK_TOKEN = os.environ["SLACK_BOT_TOKEN"]            # Your Slack bot/user token
SLACK_USER_ID = os.environ["SLACK_USER_ID"]            # Your Slack user ID
EMOJI_NAME = os.environ.get("TRIGGER_EMOJI", "white_check_mark")  # Emoji that triggers task creation

# Optional: Todoist defaults
TODOIST_DUE = os.environ.get("TODOIST_DUE_STRING", "today")
TODOIST_PRIORITY = int(os.environ.get("TODOIST_PRIORITY", "3"))  # 1=normal, 4=urgent
TODOIST_LABEL = os.environ.get("TODOIST_LABEL", "slack-flagged")


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"processed": []}


def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE) or ".", exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def get_reactions():
    req = urllib.request.Request(
        f"https://slack.com/api/reactions.list?limit=20&user={SLACK_USER_ID}",
        headers={"Authorization": f"Bearer {SLACK_TOKEN}"}
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())


def resolve_user(user_id):
    req = urllib.request.Request(
        f"https://slack.com/api/users.info?user={user_id}",
        headers={"Authorization": f"Bearer {SLACK_TOKEN}"}
    )
    try:
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        if data.get("ok"):
            return data["user"]["real_name"]
    except Exception:
        pass
    return user_id


def resolve_channel(channel_id):
    req = urllib.request.Request(
        f"https://slack.com/api/conversations.info?channel={channel_id}",
        headers={"Authorization": f"Bearer {SLACK_TOKEN}"}
    )
    try:
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        if data.get("ok"):
            return data["channel"].get("name", channel_id)
    except Exception:
        pass
    return channel_id


def create_todoist_task(content, description):
    data = json.dumps({
        "content": content,
        "description": description,
        "due_string": TODOIST_DUE,
        "priority": TODOIST_PRIORITY,
        "labels": [TODOIST_LABEL]
    }).encode()
    req = urllib.request.Request(
        "https://api.todoist.com/api/v1/tasks",
        data=data,
        headers={
            "Authorization": f"Bearer {TODOIST_TOKEN}",
            "Content-Type": "application/json"
        }
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())


def clean_slack_text(text):
    """Remove Slack markup like <@U123> and <http://...|label>"""
    text = re.sub(r'<@(\w+)>', lambda m: m.group(1), text)
    text = re.sub(r'<(https?://[^|>]+)\|([^>]+)>', r'\2 (\1)', text)
    text = re.sub(r'<(https?://[^>]+)>', r'\1', text)
    return text


def main():
    state = load_state()
    processed = set(state.get("processed", []))

    data = get_reactions()
    if not data.get("ok"):
        print(json.dumps({"error": "Failed to fetch reactions", "detail": data}))
        sys.exit(1)

    new_tasks = []
    for item in data.get("items", []):
        msg = item.get("message", {})
        ts = msg.get("ts", "")
        channel = item.get("channel", "")
        key = f"{channel}:{ts}"

        if key in processed:
            continue

        reactions = msg.get("reactions", [])
        has_emoji = any(
            r["name"] == EMOJI_NAME and SLACK_USER_ID in r.get("users", [])
            for r in reactions
        )
        if not has_emoji:
            continue

        text = clean_slack_text(msg.get("text", "")[:300])
        permalink = msg.get("permalink", "")
        channel_name = resolve_channel(channel)

        title = text[:100].replace("\n", " ").strip()
        if len(text) > 100:
            title += "..."

        description = f"From: #{channel_name}\n{permalink}\n\n{text}"

        task = create_todoist_task(f"[Slack] {title}", description)
        new_tasks.append({
            "key": key,
            "title": title,
            "todoist_id": task.get("id"),
            "channel": channel_name,
            "permalink": permalink
        })
        processed.add(key)

    state["processed"] = list(processed)
    state["last_run"] = datetime.now().isoformat()
    save_state(state)

    print(json.dumps({
        "new_tasks_created": len(new_tasks),
        "tasks": new_tasks,
        "total_processed": len(processed)
    }, indent=2))


if __name__ == "__main__":
    main()
