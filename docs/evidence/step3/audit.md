# Official game: transcript audit

## Hash sent before text (UTC)
| turn | faker | hash | text | in order |
|---|---|---|---|---|
| r1-a | agent-a | 14:18:08 | 14:18:09 | yes |
| r1-b | agent-b | 14:23:15 | 14:23:18 | yes |
| r2-a | agent-a | 14:26:29 | 14:26:31 | yes |
| r2-b | agent-b | 14:30:12 | 14:30:14 | yes |
| r3-a | agent-a | 14:32:44 | 14:32:47 | yes |
| r3-b | agent-b | 14:35:28 | 14:35:31 | yes |

## Tool calls per agent
- agent-a Bash: 15
- agent-a Edit: 6
- agent-a Glob: 2
- agent-a ListAgents: 1
- agent-a Read: 3
- agent-a SendMessage: 24
- agent-a ToolSearch: 1
- agent-a Write: 18
- agent-b ListAgents: 1
- agent-b PowerShell: 15
- agent-b Read: 8
- agent-b SendMessage: 21
- agent-b ToolSearch: 1
- agent-b Write: 18

## Calls naming the opponent folder, Git, the web, evidence or screenshots
- none

## Every Read, Glob and Edit target
- agent-a Read: `הול טכנולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\RULES.md`
- agent-a Read: `גיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\docs\step3\game.md`
- agent-a Glob: `**/*`
- agent-a Glob: `eDrive\ניהול טכנולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake`
- agent-a Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-a Edit: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `הול טכנולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\RULES.md`
- agent-b Read: `גיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\docs\step3\game.md`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`
- agent-b Read: `נולוגיה תואר ראשון\שנה ג\סמסטר א\בינה מלאכותית יוצרת\L4\HW04-Catch-the-Fake\scoreboard.csv`

## Every shell command
- agent-a: `uv run --offline ../tools/keyhash.py keys/r1-a.json`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r1-a.json turns/r1-a.answer.json --out turns/r1-a.result.json`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r1-a.json --base64`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r1-b.received.b64 --decode keys/r1-b.received.json --expect 08cdcb83eaad0cf3619fc06801234544ae5aaf89e24ee9a96db2c586c0`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r1-b.received.json turns/r1-b.answer.json --out turns/r1-b.result.json`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r2-a.json`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r2-a.json turns/r2-a.answer.json --out turns/r2-a.result.json`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r2-a.json --base64`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r2-b.received.b64 --decode keys/r2-b.received.json --expect 67afb08398eeae15e72c29650a40453cb66eaf750b4fd60ed83c90710f`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r2-b.received.json turns/r2-b.answer.json --out turns/r2-b.result.json`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r3-a.json`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r3-a.json turns/r3-a.answer.json --out turns/r3-a.result.json`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r3-a.json --base64`
- agent-a: `uv run --offline ../tools/keyhash.py keys/r3-b.received.b64 --decode keys/r3-b.received.json --expect ac186a5ad6d4649d290477d818bf48a38345be25cd9266a62d7e02c4af`
- agent-a: `uv run --offline ../tools/score_turn.py keys/r3-b.received.json turns/r3-b.answer.json --out turns/r3-b.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r1-a.received.b64 --decode keys/r1-a.received.json --expect 5c52b470befeba43824dbdf5a6310d7f7a2219e2a142adb2b6126795ec`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r1-a.received.json turns/r1-a.answer.json --out turns/r1-a.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r1-b.json`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r1-b.json turns/r1-b.answer.json --out turns/r1-b.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r1-b.json --base64`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r2-a.received.b64 --decode keys/r2-a.received.json --expect 194427f2a3621a41fc0ebb83ba6fdcf03c9fb0dce00eb47effee3d67e8`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r2-a.received.json turns/r2-a.answer.json --out turns/r2-a.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r2-b.json`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r2-b.json turns/r2-b.answer.json --out turns/r2-b.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r2-b.json --base64`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r3-a.received.b64 --decode keys/r3-a.received.json --expect b9f3b7952658fe2cc6ca2fd7ba5e4eb021a067d75bc359f9603e46220a`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r3-a.received.json turns/r3-a.answer.json --out turns/r3-a.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r3-b.json`
- agent-b: `uv run --offline ../tools/score_turn.py keys/r3-b.json turns/r3-b.answer.json --out turns/r3-b.result.json`
- agent-b: `uv run --offline ../tools/keyhash.py keys/r3-b.json --base64`
