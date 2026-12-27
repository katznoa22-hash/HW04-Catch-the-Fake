"""debate.png: detector score per round. Overlapping series are offset and use different shapes."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (colour, marker, line style, horizontal offset, label side)
STYLE = {"agent-a": ("#2a78d6", "o", "-", -0.06, "right"),
         "agent-b": ("#eb6834", "s", "--", 0.06, "left")}
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"


def plot_scores(turns, path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK})
    fig, ax = plt.subplots(figsize=(8, 5.2), dpi=160)
    rounds = sorted({t["round"] for t in turns})
    for agent, (colour, marker, line, dx, side) in STYLE.items():
        mine = sorted((t for t in turns if t["detector"] == agent), key=lambda t: t["round"])
        xs = [t["round"] + dx for t in mine]
        ys = [t["score"] for t in mine]
        ax.plot(xs, ys, color=colour, marker=marker, linestyle=line, linewidth=2, markersize=10,
                markeredgecolor="white", markeredgewidth=1.5, label=f"{agent} (as detector)", clip_on=False)
        for x, y in zip(xs, ys):
            ax.annotate(f"{y:g}", (x, y), xytext=(0, 10), textcoords="offset points",
                        ha=side, fontsize=10, color=INK)
    n = {t["round"]: t["N"] for t in turns}
    ax.set_xticks(rounds, [f"Round {r}\nN = {n[r]} fake{'s' if n[r] > 1 else ''}" for r in rounds])
    ax.set_xlim(rounds[0] - 0.3, rounds[-1] + 0.3)
    ax.set_ylim(0, 10.9)
    ax.set_yticks(range(11))
    ax.set_xlabel("Round (difficulty rises)", color=MUTED)
    ax.set_ylabel("Detector score (0-10)", color=MUTED)
    ax.set_title("Catch the Fake: official game, 6 turns", loc="left", fontsize=13, pad=14)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, length=0)
    for name in ("top", "right", "left"):
        ax.spines[name].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.legend(loc="lower left", frameon=False, handlelength=3)
    fig.text(0.99, 0.01, "Points are offset horizontally so that equal scores stay visible.",
             ha="right", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)
