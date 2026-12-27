# HW04: תפוס את הזיוף (Catch the Fake)

מטלת זוגות בקורס בינה מלאכותית יוצרת: נועה ואביטל.

שני סשנים של Claude Code משחקים 3 סבבים (6 תורות): האחד משתיל מידע כוזב בטקסט, השני מאתר ומתקן. המזייף מתחייב למפתח עם SHA-256, והניקוד מחושב בקוד Python, בלי מודל שפה.

## סטטוס
| שלב | מצב |
|---|---|
| 0. אתחול, PRD, מבנה | הושלם |
| 1. `RULES.md`, כלי hash וניקוד, בדיקות | הושלם |
| 2. הגדרת סוכנים ותקשורת | טרם התחיל |
| 3. משחק (6 תורות) | טרם התחיל. אין עדיין תוצאות |
| 4–5. ניתוח ומסקנות | טרם התחיל |
| 6. תיעוד סופי והגשה | טרם התחיל |

## הכלים
| קובץ | תפקיד |
|---|---|
| `tools/keyhash.py` | SHA-256 על הבתים המדויקים של המפתח, אימות, ומסירה ב-Base64 |
| `tools/score_turn.py` | `KEY.json ANSWER.json` ← caught / half / missed / FP וציון |
| `tools/score_core.py` | התאמה אחד-לאחד ונוסחת הניקוד |
| `tools/judge_tools.py` | cosine similarity; עותק ללא שינוי מתרגיל הכיתה |

`score = max(0, 10 × (caught + 0.5 × half) / N − FP)` · זיהוי: cosine ≥ 0.75 · תיקון: cosine ≥ 0.80 או אישור בכתב של המזייף.

**מודל:** `paraphrase-multilingual-MiniLM-L12-v2` (384 ממדים, מקומי), revision ‏`e8f8c211226b894fcb81acc59f3b34ba3efd5f42`; ‏`sentence-transformers` 6.3.0, ‏`transformers` 5.27.1, ‏`torch` 2.15.0.

## הרצה
```powershell
uv run tools/keyhash.py <key.json>
```
```powershell
uv run tools/score_turn.py <key.json> <answer.json> --out <result.json>
```
```powershell
uv run tests/run_tests.py
```

## ראיות משלב 1
כל הנתונים כאן **סינתטיים** (`tests/fixtures/SYNTHETIC_*`) ואינם תוצאות משחק. הפלט המלא ב-`docs/evidence/`.

13 בדיקות עברו, כולל ציון צפוי מול בפועל:

![tests](screens/step1-tests.png)

ניקוד תור (זיהוי חלקי, תצוגה מסוננת):

![scoring](screens/step1-scoring.png)

אימות hash וזיהוי שינוי של תו אחד:

![hash](screens/step1-hash.png)

## מגבלה ידועה
סף התיקון שקבע המרצה (0.80) מקבל גם חלק מהתיקונים השגויים. בבדיקה סינתטית (`tests/probe_limits.py`):

| תיקון שגוי | cosine | |
|---|---|---|
| שנה שגויה | 0.89 | עובר |
| בירה שגויה | 0.81 | עובר |
| מספר שגוי | 0.88 | עובר |
| שלילה שלא תוקנה | 0.74 | נדחה |

הסף לא שונה. המזייף בודק כל `caught` ומערער במקרה של ערך שגוי, והשופט האנושי מכריע.

## מבנה
`PRD.md` דרישות · `RULES.md` חוקים · `tools/` · `tests/` · `agent-a/`, `agent-b/` · `revealed/` גיבוי למסירת מפתח · `scoreboard.csv` · `screens/` · `docs/` · `ai-usage.md`
