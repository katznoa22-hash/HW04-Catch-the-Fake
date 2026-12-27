"""Deterministic matching and scoring. Similarity is injected as sim(a, b) -> float."""
import json
from pathlib import Path

DETECT, CORRECT = 0.75, 0.80
N_BY_ROUND = {1: 1, 2: 3, 3: 5}
TYPES = {2: ["name", "negation", "number"],
         3: ["cause_effect", "invented_source", "plausible_number", "reversed_comparison", "wrong_place"]}


class InputError(ValueError):
    pass


def load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise InputError(f"file not found: {path}")
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise InputError(f"invalid JSON in {path}: {exc}")


def text_of(item, field):
    value = item.get(field)
    return value.strip() if isinstance(value, str) else ""


def norm(text):
    return " ".join(text.casefold().split()).strip(" \"'.!?")


def check_key(key):
    if not isinstance(key, dict) or key.get("round") not in N_BY_ROUND:
        raise InputError("key: 'round' must be 1, 2 or 3")
    if key.get("faker") not in ("agent-a", "agent-b"):
        raise InputError("key: 'faker' must be agent-a or agent-b")
    fakes, n = key.get("fakes"), N_BY_ROUND[key["round"]]
    if not isinstance(fakes, list) or len(fakes) != n:
        raise InputError(f"key: round {key['round']} needs exactly {n} fakes")
    for fake in fakes:
        if not isinstance(fake, dict) or not all(text_of(fake, f) for f in ("type", "fake", "truth")):
            raise InputError("key: every fake needs non-empty 'type', 'fake', 'truth'")
    if len({f.get("id") for f in fakes}) != n:
        raise InputError("key: fake ids must be unique")
    want = TYPES.get(key["round"])
    if want and sorted(f["type"] for f in fakes) != want:
        raise InputError(f"key: round {key['round']} types must be exactly {want}")


def check_answer(answer):
    if not isinstance(answer, list):
        raise InputError("answer: must be a JSON list of {claim, correction}")
    for item in answer:
        if not isinstance(item, dict) or not text_of(item, "claim"):
            raise InputError("answer: every item needs a non-empty 'claim'")


def assign(pairs, n_claims, n_fakes):
    """One-to-one matching: most detected, then most caught, then highest similarity."""
    states = {0: ((0, 0, 0.0), ())}
    for i in range(n_claims):
        for mask, (value, chosen) in list(states.items()):
            for j in range(n_fakes):
                pair = pairs.get((i, j))
                if pair is None or mask & (1 << j):
                    continue
                new = (value[0] + 1, value[1] + pair["ok"], value[2] + pair["claim_sim"])
                best = states.get(mask | (1 << j))
                if best is None or new > best[0]:
                    states[mask | (1 << j)] = (new, chosen + ((i, j),))
    return max(states.values(), key=lambda s: s[0])[1]


def score_turn(key, answer, sim, approvals=()):
    check_key(key)
    check_answer(answer)
    fakes, claims, seen, duplicates = key["fakes"], [], set(), []
    for number, item in enumerate(answer, 1):
        mark = norm(text_of(item, "claim"))
        if mark in seen:
            duplicates.append(number)
        else:
            seen.add(mark)
            claims.append((number, text_of(item, "claim"), text_of(item, "correction")))
    approved = {(a.get("claim_index"), a.get("fake_id")) for a in approvals if text_of(a, "reason")}
    pairs, best = {}, {}
    for i, (number, claim, fix) in enumerate(claims):
        for j, fake in enumerate(fakes):
            claim_sim = sim(claim, fake["fake"])
            if claim_sim > best.get(i, (-2.0, None))[0]:
                best[i] = (claim_sim, fake["id"])
            if claim_sim < DETECT:
                continue
            copied = not fix or norm(fix) in (norm(claim), norm(fake["fake"]))
            fix_sim = None if copied else sim(fix, fake["truth"])
            by_hand = not copied and (number, fake["id"]) in approved
            flags = ["no_real_correction"] if copied else []
            if not copied and sim(fix, fake["fake"]) >= fix_sim:
                flags.append("review: correction is closer to the fake than to the truth")
            pairs[i, j] = {"claim_sim": claim_sim, "correction_sim": fix_sim, "approved": by_hand,
                           "ok": bool(not copied and (fix_sim >= CORRECT or by_hand)), "flags": flags}
    matched = {j: i for i, j in assign(pairs, len(claims), len(fakes))}
    results = []
    for j, fake in enumerate(fakes):
        row = {"id": fake["id"], "type": fake["type"], "result": "missed"}
        if j in matched:
            pair = pairs[matched[j], j]
            row.update(result="caught" if pair["ok"] else "half", claim_index=claims[matched[j]][0],
                       claim_similarity=round(pair["claim_sim"], 4), approved=pair["approved"],
                       correction_similarity=None if pair["correction_sim"] is None
                       else round(pair["correction_sim"], 4), flags=pair["flags"])
        results.append(row)
    false_positives = [{"claim_index": claims[i][0], "claim": claims[i][1],
                        "closest_fake_id": best[i][1], "closest_similarity": round(best[i][0], 4)}
                       for i in range(len(claims)) if i not in matched.values()]
    caught, half = (sum(r["result"] == k for r in results) for k in ("caught", "half"))
    n, fp = len(fakes), len(false_positives)
    score = round(max(0.0, 10 * (caught + 0.5 * half) / n - fp), 1)
    return {"round": key["round"], "faker": key["faker"],
            "detector": "agent-b" if key["faker"] == "agent-a" else "agent-a",
            "N": n, "caught": caught, "half": half, "missed": n - caught - half, "fp": fp,
            "score": score, "fakes": results, "false_positives": false_positives,
            "duplicates_ignored": duplicates}
