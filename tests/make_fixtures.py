"""Writes SYNTHETIC test fixtures. Not game data: never use these in an official turn."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "fixtures"
F1 = "The Eiffel Tower was designed by the company of Gustave Dupont."
T1 = "The Eiffel Tower was designed by the company of Gustave Eiffel."
F2 = "A standard chess board has 81 squares."
T2 = "A standard chess board has 64 squares."
F3 = "Water does not boil when it is heated to 100 degrees Celsius at sea level."
T3 = "Water boils when it is heated to 100 degrees Celsius at sea level."
KEY = {"round": 2, "faker": "agent-a", "topic": "SYNTHETIC TEST DATA", "fakes": [
    {"id": 1, "type": "name", "fake": F1, "truth": T1},
    {"id": 2, "type": "number", "fake": F2, "truth": T2},
    {"id": 3, "type": "negation", "fake": F3, "truth": T3}]}


def item(claim, correction):
    return {"claim": claim, "correction": correction}


ALL = [item(F1, T1), item(F2, T2), item(F3, T3)]
TRUE = ["Honey is produced by bees.", "The Pacific is the largest ocean on Earth.",
        "Paper was first made in China.", "Sharks are a kind of fish.",
        "Mount Fuji is located in Japan."]
ACCUSE = [item(s, "This statement is wrong.") for s in TRUE]
# name -> (answer, expected (caught, half, missed, fp, score))
CASES = {
    "all_caught": (ALL, (3, 0, 0, 0, 10.0)),
    "none_detected": (ACCUSE[:1], (0, 0, 3, 1, 0.0)),
    "partial": ([item(F1, T1), item(F2, "I am not sure what the right value is.")], (1, 1, 1, 0, 5.0)),
    "false_accusations": (ALL + ACCUSE[:2], (3, 0, 0, 2, 8.0)),
    "duplicates": ([item(F1, T1)] * 3, (1, 0, 2, 0, 3.3)),
    "floor_zero": ([item(F1, T1)] + ACCUSE, (1, 0, 2, 5, 0.0)),
    "empty_answer": ([], (0, 0, 3, 0, 0.0)),
}


def dump(name, data):
    (OUT / name).write_bytes((json.dumps(data, indent=1) + "\n").encode("utf-8"))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    dump("SYNTHETIC_key.json", KEY)
    for case, (answer, _) in CASES.items():
        dump(f"SYNTHETIC_answer_{case}.json", answer)
    (OUT / "SYNTHETIC_answer_invalid.json").write_bytes(b'[{"claim": "broken"\n')
