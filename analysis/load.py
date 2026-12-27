"""Load the official turns listed in scoreboard.csv and cross-check them against the evidence files."""
import csv
import hashlib
import json
from pathlib import Path

COUNTS = ("N", "caught", "half", "missed", "fp")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise SystemExit(f"data check failed: {message}")


def load_turn(root: Path, row):
    faker, detector = row["faker"], row["detector"]
    turn = f"r{row['round']}-{faker[-1]}"
    key_path = root / faker / "keys" / f"{turn}.json"
    answer_path = root / detector / "turns" / f"{turn}.answer.json"
    result = read_json(root / faker / "turns" / f"{turn}.result.json")
    key, answer = read_json(key_path), read_json(answer_path)
    data = {"turn": turn, "round": int(row["round"]), "faker": faker, "detector": detector,
            "score": float(row["score"]), "appeal": (row["appeal"] or "").strip()}
    for name in COUNTS:
        data[name] = int(row[name])
        require(data[name] == result[name], f"{turn}: {name} differs from result.json")
    require(data["score"] == result["score"], f"{turn}: score differs from result.json")
    formula = max(0.0, 10 * (data["caught"] + 0.5 * data["half"]) / data["N"] - data["fp"])
    require(data["score"] == round(formula, 1), f"{turn}: score does not follow the formula")
    require(data["caught"] + data["half"] + data["missed"] == data["N"], f"{turn}: counts do not sum to N")
    require([(f["id"], f["type"]) for f in result["fakes"]] == [(f["id"], f["type"]) for f in key["fakes"]],
            f"{turn}: fake types differ between key and result")

    committed = (root / detector / "turns" / f"{turn}.sha256").read_text(encoding="utf-8-sig").split()[0].lower()
    data["hash_ok"] = sha256(key_path) == committed == result["audit"]["key_sha256"]
    require(data["hash_ok"], f"{turn}: key does not match the committed hash")

    claims = {item["claim"] for item in answer}
    fixes = {item["correction"] for item in answer}
    data["exact_claims"] = sum(f["fake"] in claims for f in key["fakes"])
    data["exact_fixes"] = sum(f["truth"] in fixes for f in key["fakes"])
    data["approvals"] = len(result["audit"]["approvals"])
    data["fakes"] = result["fakes"]
    data["words"] = len((root / faker / "turns" / f"{turn}.md").read_text(encoding="utf-8-sig").split())
    return data


def load_turns(root: Path):
    with (root / "scoreboard.csv").open(encoding="utf-8-sig", newline="") as handle:
        turns = [load_turn(root, row) for row in csv.DictReader(handle)]
    require(len(turns) == 6 and len({t["turn"] for t in turns}) == 6, "expected six distinct turns")
    return sorted(turns, key=lambda t: t["turn"])
