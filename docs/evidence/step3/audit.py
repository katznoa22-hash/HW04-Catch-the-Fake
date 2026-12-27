"""Audits the official game from the two sessions' own transcripts.

    py docs/evidence/step3/audit.py  -> docs/evidence/step3/audit.md
Lists every tool call, flags any that names the opponent's folder, the web or Git,
and checks for each turn that the hash message was sent before the text.
"""
import collections
import json
import re
from pathlib import Path

PROJECTS = Path.home() / ".claude/projects"
tools, flagged, shells, sent, looked = collections.Counter(), [], [], [], []
for agent, peer in (("agent-a", "agent-b"), ("agent-b", "agent-a")):
    folder = next(PROJECTS.glob(f"*HW04-Catch-the-Fake-{agent}"))
    log = max(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
    for line in log.read_text(encoding="utf-8").splitlines():
        entry = json.loads(line)
        content = (entry.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") != "tool_use" or not entry.get("timestamp"):
                continue
            name, args = block["name"], block.get("input", {})
            tools[agent, name] += 1
            if name == "SendMessage":
                sent.append((entry.get("timestamp", ""), agent, args.get("message", "")))
                continue
            target = args.get("command") or args.get("file_path") or args.get("path") or args.get("pattern") or ""
            if name in ("Read", "Glob", "Grep", "Edit"):
                looked.append((agent, name, " ".join(f"{args.get('path', '')} {target}".split())[-90:]))
            if name in ("Bash", "PowerShell"):
                shells.append((agent, " ".join(target.split())[:160]))
            suspicious = rf"{peer}[\\/]|\bgit\b|curl|wget|http|screens|scratchpad|\.claude|\.\.[\\/]docs[\\/]evidence"
            if name in ("WebSearch", "WebFetch", "Agent") or re.search(suspicious, target):
                flagged.append((agent, name, " ".join(target.split())[:200]))

order = []
for turn in ("r1-a", "r1-b", "r2-a", "r2-b", "r3-a", "r3-b"):
    faker = "agent-" + turn[-1]
    mine = [(t, m) for t, a, m in sorted(sent) if a == faker and turn in m]
    hashed = next((t for t, m in mine if re.search(r"\b[0-9a-f]{64}\b", m)), None)
    text = next((t for t, m in mine if "text" in m[:40].lower()), None)
    order.append((turn, faker, hashed and hashed[11:19], text and text[11:19], bool(hashed and text and hashed < text)))

out = ["# Official game: transcript audit", "", "## Hash sent before text (UTC)",
       "| turn | faker | hash | text | in order |", "|---|---|---|---|---|"]
out += [f"| {t} | {f} | {h} | {x} | {'yes' if ok else 'CHECK'} |" for t, f, h, x, ok in order]
out += ["", "## Tool calls per agent"] + [f"- {a} {n}: {c}" for (a, n), c in sorted(tools.items())]
out += ["", "## Calls naming the opponent folder, Git, the web, evidence or screenshots"]
out += [f"- {a} {n}: `{t}`" for a, n, t in flagged] or ["- none"]
out += ["", "## Every Read, Glob and Edit target"] + [f"- {a} {n}: `{t}`" for a, n, t in looked]
out += ["", "## Every shell command"] + [f"- {a}: `{c}`" for a, c in shells]
text = re.sub(r"[A-Za-z]:\\[^\"'`]*?(?=HW04-Catch-the-Fake)", "", "\n".join(out))
text = re.sub(r"/[a-z]/Users/[^\"'`]*?(?=HW04-Catch-the-Fake)", "", text)
Path(__file__).with_name("audit.md").write_text(text + "\n", encoding="utf-8")
print(text)
