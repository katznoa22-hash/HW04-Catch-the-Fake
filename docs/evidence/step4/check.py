"""Consistency check of the six official turns, from committed files only (standard library).

    uv run docs/evidence/step4/check.py      -> prints a report, exit code 1 if a check fails
It does not analyse detection performance; it only checks that the artifacts agree.
"""
import base64
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TYPES = {1: [["capital"], ["year"]], 2: [["name", "negation", "number"]],
         3: [["cause_effect", "invented_source", "plausible_number", "reversed_comparison", "wrong_place"]]}
TARGET_WORDS = {1: 100, 2: 150, 3: 200}
failures = []


def check(ok, what):
    if not ok:
        failures.append(what)
    return "ok" if ok else "FAIL"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


log = read("docs/evidence/step3/messages.md")
messages = [(sender, body) for sender, body in
            re.findall(r"^## \d+\. [\d:]+ (agent-[ab]) → agent-[ab]\n```\n(.*?)\n```$", log, re.M | re.S)]


def find(sender, start, test):
    return next((i for i in range(start, len(messages))
                 if messages[i][0] == sender and test(messages[i][1])), None)


def as_json(body):
    try:
        return json.loads(body[body.index("["):body.rindex("]") + 1])
    except ValueError:
        return None


def decodes_to(body, data):
    # the sender may wrap the Base64 over several lines: join consecutive Base64-only lines
    blocks = [""]
    for line in body.split("\n"):
        if re.fullmatch(r"[A-Za-z0-9+/=]+", line.strip()):
            blocks[-1] += line.strip()
        elif blocks[-1]:
            blocks.append("")
    try:
        return any(base64.b64decode(b) == data for b in blocks if len(b) >= 100)
    except ValueError:
        return False


rows = list(csv.DictReader(read("scoreboard.csv").splitlines()))
print(f"messages in transcript: {len(messages)}; scoreboard rows: {len(rows)}", check(len(rows) == 6, "6 rows"))
position = 0
for r in (1, 2, 3):
    topics = set()
    for x, y in (("a", "b"), ("b", "a")):
        turn, faker, detector = f"r{r}-{x}", f"agent-{x}", f"agent-{y}"
        text = read(f"{faker}/turns/{turn}.md").strip()
        raw = (ROOT / f"{faker}/keys/{turn}.json").read_bytes()
        key = json.loads(raw)
        answer = json.loads(read(f"{detector}/turns/{turn}.answer.json"))
        digest = hashlib.sha256(raw).hexdigest()
        fakes = key["fakes"]
        sentences = re.split(r"(?<=[.!?])\s+", text)
        topics.add(key["topic"])
        results = [json.loads(read(f"{a}/turns/{turn}.result.json")) for a in (faker, detector)]
        res = results[0]
        row = [q for q in rows if q["round"] == str(r) and q["faker"] == faker]
        row_text = ",".join(row[0].values()) if len(row) == 1 else "?"
        score = max(0, 10 * (res["caught"] + 0.5 * res["half"]) / res["N"] - res["fp"])
        items = {
            "words": len(text.split()),
            "types": check(sorted(f["type"] for f in fakes) in TYPES[r], f"{turn} types"),
            "one fake per sentence": check(sum(f["fake"] in sentences for f in fakes) == len(fakes)
                                           and len({f["fake"] for f in fakes}) == len(fakes)
                                           and all(f["fake"] != f["truth"] for f in fakes), f"{turn} fakes"),
            "answer copies of both agents equal": check(answer == json.loads(read(f"{faker}/turns/{turn}.answer.json")),
                                                       f"{turn} answer"),
            "hash": check(read(f"{detector}/turns/{turn}.sha256").strip() == digest
                          == res["audit"]["key_sha256"], f"{turn} hash"),
            "received key identical": check((ROOT / f"{detector}/keys/{turn}.received.json").read_bytes() == raw,
                                            f"{turn} received key"),
            "results agree": check(all(results[0][k] == results[1][k] for k in ("caught", "half", "missed", "fp", "score")),
                                   f"{turn} results"),
            "formula and row": check(abs(score - res["score"]) < 0.05 and row_text == res["scoreboard_row"].rstrip(",") + ","
                                     and row[0]["detector"] == detector, f"{turn} row"),
        }
        sha = find(faker, position, lambda m: digest in m)
        sent_text = find(faker, (sha or 0) + 1, lambda m: text in m)
        replied = find(detector, (sent_text or 0) + 1, lambda m: as_json(m) == answer)
        scored = find(faker, (replied or 0) + 1, lambda m: turn in m and "score" in m.lower())
        revealed = find(faker, scored or 0,  # score and key may share one message
                        lambda m: decodes_to(m, raw))
        verified = find(detector, (revealed or 0) + 1, lambda m: turn in m and "MATCH" in m)
        steps = [sha, sent_text, replied, scored, revealed, verified]
        in_order = None not in steps and steps == sorted(steps)
        items["message order hash<text<answer<score<key<verify"] = check(in_order, f"{turn} order {steps}")
        position = verified or position
        print(f"\n{turn} (target ~{TARGET_WORDS[r]} words, score {res['score']})")
        for name, value in items.items():
            print(f"  {name}: {value}")
    print(f"round {r} same topic in both turns:", check(len(topics) == 1, f"round {r} topic"))
print("\nFAILURES:", failures or "none")
sys.exit(1 if failures else 0)
