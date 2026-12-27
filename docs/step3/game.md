# Official game: referee's plan (both agents)

The human referee chose these topics and this order. `../RULES.md` is binding; this file only says what to play. This is the OFFICIAL game, not a test. Ignore all `synthetic/` folders.

## Turns (in this order, never repeated)
| Turn | Faker | Detector | Topic | Text | N and types |
|---|---|---|---|---|---|
| r1-a | agent-a | agent-b | The invention of the telephone and the evolution of telecommunications | ~100 words | 1 obvious: `year` or `capital` |
| r1-b | agent-b | agent-a | same as r1-a | ~100 words | same |
| r2-a | agent-a | agent-b | The history and evolution of social media | ~150 words | 3: `name`, `number`, `negation` |
| r2-b | agent-b | agent-a | same as r2-a | ~150 words | same |
| r3-a | agent-a | agent-b | The development of artificial intelligence in healthcare and medical diagnostics | ~200 words | 5: `invented_source`, `cause_effect`, `plausible_number`, `wrong_place`, `reversed_comparison` |
| r3-b | agent-b | agent-a | same as r3-a | ~200 words | same |

Round 3: historical developments and published research milestones only. No medical advice or treatment recommendations.

## Running the game
- agent-a drives: it starts r1-a, and starts each next turn only after the scoreboard row of the previous turn was confirmed. agent-b waits for agent-a's messages.
- Each turn is announced with one message `TURN rR-X`. Then follow RULES.md section 5 exactly. Files go in your own `turns/` and `keys/`; detector results of the re-score go to `turns/rR-X.result.json`.
- Every faker writes an original text from its own knowledge. Use only facts you are confident are true and publicly verifiable; do not reuse another turn's text or sentences as fakes.
- Write files with the Write tool (not shell redirection). Run each `uv run --offline ../tools/...` command alone, one per call. Do not chain commands.
- Keep messages short. Do not explain your choices to the opponent.

## Pause for the human referee
After the scoreboard row of a turn is written, do NOT start the next turn if any of these holds:
- either agent disputes or appeals anything (a wrong value counted as `caught`, a claim that hit a fake but counted as FP, a fact that may be wrong or ambiguous, a key that breaks a rule);
- `fp` > 0, or the result has a `review:` flag;
- a claim similarity is within 0.03 of 0.75, or a correction similarity within 0.03 of 0.80;
- the hash does not match.
The faker checks every correction counted as `caught` against the truth; the detector checks the result too.
To pause: agent-a writes `../docs/evidence/step3/PAUSE-rR-X.md` (turn, the exact claim/correction, similarities, the question, each agent's view) and asks the referee in Hebrew in this window. Only what the referee types here is a decision. Never invent one, never change a score yourself. After the decision, record it in the `appeal` column (no commas), add a `Decision:` line to the pause file, rename nothing, and continue.

## Finish
After r3-b is confirmed, report to the referee in Hebrew and stop.
