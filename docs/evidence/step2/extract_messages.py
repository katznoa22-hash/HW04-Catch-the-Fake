"""Copies the real peer messages and blocked tool calls from the two sessions' own transcripts.

    py docs/evidence/step2/extract_messages.py   -> docs/evidence/step2/messages.md
Local paths are replaced; nothing else in the messages is edited.
"""
import json
import re
from pathlib import Path

OUT = Path(__file__).parent / "messages.md"
PROJECTS = Path.home() / ".claude/projects"
sent, denied = [], []
for agent, peer in (("agent-a", "agent-b"), ("agent-b", "agent-a")):
    folder = next(PROJECTS.glob(f"*HW04-Catch-the-Fake-{agent}"))
    log = max(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    calls = {}
    for line in log.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        if not entry.get("timestamp"):
            continue  # bookkeeping copies of the same message carry no time
        content = (entry.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                calls[block["id"]] = (block["name"], block.get("input", {}))
                if block["name"] == "SendMessage":
                    sent.append((entry.get("timestamp", ""), agent, peer, block["input"].get("message", "")))
            elif block.get("type") == "tool_result" and "denied by your permission" in str(block.get("content")):
                name, args = calls.get(block["tool_use_id"], ("?", {}))
                denied.append((entry.get("timestamp", ""), agent, name, args.get("file_path", ""), str(block["content"])))


def clean(text):
    return re.sub(r"[A-Za-z]:\\[^\"'`]*?(?=HW04-Catch-the-Fake)", "", text)


lines = ["# Step 2 SYNTHETIC test: real peer messages", "",
         "Extracted from the two sessions' transcripts. Not game data. Times are UTC.", ""]
for i, (time, sender, to, text) in enumerate(sorted(sent), 1):
    lines += [f"## {i}. {time[11:19]} {sender} → {to}", "```", clean(text), "```"]
lines += ["", "## Blocked tool calls (enforced by permission settings)"]
for time, agent, name, path, result in sorted(denied):
    lines += [f"- {time[11:19]} {agent}: `{name}` `{clean(path)}` → {clean(result)}"]
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(len(sent), "messages,", len(denied), "blocked calls")
