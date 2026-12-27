# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers==6.3.0", "transformers==5.27.1", "torch==2.15.0"]
# ///
"""SYNTHETIC probe: how well does the 0.80 correction threshold reject WRONG corrections?"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from judge_tools import cosine_sim

# (label, truth, a correction that is still WRONG)
CASES = [
    ("wrong year", "The first Moon landing took place in 1969.", "The first Moon landing took place in 1972."),
    ("wrong capital", "The capital of Australia is Canberra.", "The capital of Australia is Melbourne."),
    ("wrong number", "A standard chess board has 64 squares.", "A standard chess board has 72 squares."),
    ("negation kept", "Sound cannot travel through a vacuum.", "Sound can travel through a vacuum."),
    ("unrelated", "A standard chess board has 64 squares.", "I am not sure what the right value is."),
]
for label, truth, wrong in CASES:
    s = cosine_sim(wrong, truth)
    print(f"{label:<14} cosine={s:.4f}  {'PASSES 0.80 (wrong answer accepted)' if s >= 0.80 else 'rejected'}")
