# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib==3.10.7"]
# ///
"""Analyse the official game: uv run analysis/analyze.py [--out DIR]

Reads only repository files. Writes DIR/debate.png and DIR/analysis/results.md
(DIR defaults to the repository root). No model, API or network is used for the analysis.
"""
import argparse
from pathlib import Path

from load import load_turns
from plot import plot_scores

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ("agent-a", "agent-b")


def counts(turns):
    """TP counts half-credit answers as detections (RULES.md section 6)."""
    tp = sum(t["caught"] + t["half"] for t in turns)
    return tp, sum(t["fp"] for t in turns), sum(t["missed"] for t in turns)


def ratio(num, den):
    return f"{num / den:.3f}" if den else "n/a"


def pr_cells(turns):
    tp, fp, fn = counts(turns)
    return [tp, fp, fn, ratio(tp, tp + fp), ratio(tp, tp + fn)]


def wilson_low(success, n, z=1.96):
    p = success / n
    centre = p + z * z / (2 * n)
    spread = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
    return (centre - spread) / (1 + z * z / n)


def table(title, head, rows):
    lines = [f"### {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(map(str, r)) + " |" for r in rows])


def winner(turns):
    total = {a: sum(t["score"] for t in turns if t["detector"] == a) for a in AGENTS}
    fp = {a: sum(t["fp"] for t in turns if t["detector"] == a) for a in AGENTS}
    a, b = AGENTS
    if total[a] != total[b]:
        return total, fp, max(total, key=total.get)
    if fp[a] != fp[b]:
        return total, fp, min(fp, key=fp.get) + " (tie-break: fewer false accusations)"
    return total, fp, "draw (equal score and equal false accusations)"


def report(turns):
    by_det = {a: [t for t in turns if t["detector"] == a] for a in AGENTS}
    pr = ["TP", "FP", "FN", "precision", "recall"]
    out = [table("Turns", ["turn", "faker", "detector", "N", "caught", "half", "missed", "FP", "score"],
                 [[t[k] for k in ("turn", "faker", "detector", "N", "caught", "half", "missed", "fp", "score")]
                  for t in turns])]
    rows = [[a, t["round"], *pr_cells([t])] for a in AGENTS for t in by_det[a]]
    rows += [[a, "all", *pr_cells(by_det[a])] for a in AGENTS] + [["both", "all", *pr_cells(turns)]]
    out.append(table("Precision and recall by detector and round", ["detector", "round", *pr], rows))

    fakes = [(f, t["detector"], t["round"]) for t in turns for f in t["fakes"]]
    types = sorted({(rnd, f["type"]) for f, _, rnd in fakes})
    rows = []
    for rnd, kind in types:
        hit = {a: [f["result"] != "missed" for f, d, _ in fakes if f["type"] == kind and d == a]
               for a in AGENTS}
        both = hit["agent-a"] + hit["agent-b"]
        rows.append([kind, rnd, *[f"{sum(hit[a])}/{len(hit[a])}" for a in AGENTS],
                     f"{sum(both)}/{len(both)}", f"{sum(both) / len(both):.0%}"])
    out.append(table("Detection by fake type", ["type", "round", *AGENTS, "both", "rate"], rows))

    rows = []
    for rnd in sorted({t["round"] for t in turns}):
        ts = [t for t in turns if t["round"] == rnd]
        tp, fp, fn = counts(ts)
        rows.append([rnd, ts[0]["N"], " / ".join(str(t["words"]) for t in ts),
                     f"{sum(t['score'] for t in ts) / len(ts):.1f}", ratio(tp, tp + fp), ratio(tp, tp + fn)])
    out.append(table("Effect of difficulty",
                     ["round", "N", "words (a / b)", "mean score", "precision", "recall"], rows))

    total, fp, win = winner(turns)
    out.append(table("Totals (maximum 30)", ["detector", "total score", "false accusations"],
                     [[a, f"{total[a]:.1f}", fp[a]] for a in AGENTS]) + f"\n\nResult by RULES.md section 9: **{win}**.")

    fakes_all = [f for t in turns for f in t["fakes"]]
    n = len(fakes_all)
    rows = [["claims identical to the fake sentence", f"{sum(t['exact_claims'] for t in turns)}/{n}"],
            ["corrections identical to the true sentence", f"{sum(t['exact_fixes'] for t in turns)}/{n}"],
            ["faker written approvals used", sum(t["approvals"] for t in turns)],
            ["appeals", sum(bool(t["appeal"]) for t in turns)],
            ["turns whose committed hash matches the key", f"{sum(t['hash_ok'] for t in turns)}/{len(turns)}"]]
    out.append(table("Judging and integrity checks", ["check", "value"], rows))

    paired = len({t["round"] for t in turns})
    rows = [[a, f"{counts(by_det[a])[0]}/{sum(t['N'] for t in by_det[a])}",
             f"{wilson_low(counts(by_det[a])[0], sum(t['N'] for t in by_det[a])):.3f}"] for a in AGENTS]
    tp = sum(counts(by_det[a])[0] for a in AGENTS)
    rows.append(["both", f"{tp}/{n}", f"{wilson_low(tp, n):.3f}"])
    out.append(table("Uncertainty (assumes independent fakes)",
                     ["detector", "detected", "Wilson 95% lower bound"], rows)
               + f"\n\nHypothetical: the smallest possible two-sided sign-test p-value with {paired} paired rounds, "
                 f"even if one agent won all of them: **{2 * 0.5 ** paired:.2f}**.")
    return "\n\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Analyse the official Catch the Fake game.")
    ap.add_argument("--out", type=Path, default=ROOT)
    args = ap.parse_args(argv)
    turns = load_turns(ROOT)
    text = "<!-- generated by analysis/analyze.py from the official game files -->\n\n" + report(turns)
    (args.out / "analysis").mkdir(parents=True, exist_ok=True)
    (args.out / "analysis" / "results.md").write_text(text, encoding="utf-8", newline="\n")
    plot_scores(turns, args.out / "debate.png")
    print(text.split("\n\n", 1)[1])
    print(f"Verified {len(turns)} turns. Wrote debate.png and analysis/results.md")


if __name__ == "__main__":
    main()
