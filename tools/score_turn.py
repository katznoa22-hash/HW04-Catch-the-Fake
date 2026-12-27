# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers==6.3.0", "transformers==5.27.1", "torch==2.15.0"]
# ///
"""Score one turn: uv run score_turn.py KEY.json ANSWER.json [--approvals A.json] [--out R.json]

Cosine similarity comes from judge_tools.py (local embedding model); no LLM is involved.
Exit codes: 0 scored, 2 invalid input.
"""
import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

import judge_tools
from keyhash import sha256_file
from score_core import CORRECT, DETECT, InputError, check_answer, check_key, load_json, score_turn


def model_revision():
    ref = (Path.home() / ".cache/huggingface/hub"
           / f"models--sentence-transformers--{judge_tools.MODEL_NAME}" / "refs/main")
    return ref.read_text().strip() if ref.is_file() else "unknown"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score one turn of Catch the Fake.")
    ap.add_argument("key")
    ap.add_argument("answer")
    ap.add_argument("--approvals", help="faker's written approvals of corrections")
    ap.add_argument("--out", help="also save the result to this file")
    args = ap.parse_args(argv)
    try:
        key, answer = load_json(args.key), load_json(args.answer)
        approvals = load_json(args.approvals) if args.approvals else []
        check_key(key)
        check_answer(answer)
        if not isinstance(approvals, list) or not all(isinstance(a, dict) for a in approvals):
            raise InputError("approvals: must be a list of {claim_index, fake_id, reason}")
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    result = score_turn(key, answer, lru_cache(maxsize=None)(judge_tools.cosine_sim), approvals)
    result["audit"] = {"key_sha256": sha256_file(args.key), "answer_sha256": sha256_file(args.answer),
                       "model": judge_tools.MODEL_NAME, "model_revision": model_revision(),
                       "detect_threshold": DETECT, "correct_threshold": CORRECT,
                       "approvals": approvals}
    result["scoreboard_row"] = ",".join(str(result[c]) for c in (
        "round", "faker", "detector", "N", "caught", "half", "missed", "fp", "score")) + ","
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
