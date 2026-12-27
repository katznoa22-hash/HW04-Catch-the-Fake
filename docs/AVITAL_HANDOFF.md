# מדריך מסירה לאביטל

## המטלה בקצרה
"תפוס את הזיוף" (חלק ד', סעיפים 17–18). שני סשנים של Claude Code משחקים 3 סבבים, 6 תורות. בכל תור אחד משתיל N זיופים בטקסט, והשני מאתר ומתקן. ציון 0–10 מחושב ב-Python. מגישים מאגר GitHub פרטי, **ושתי השותפות חייבות לדחוף קוד**: היסטוריית ה-commits נבדקת. המועד המדויק במערכת ההגשות.

## מה כבר נעשה (נועה)
- `RULES.md`, כלי ה-hash והניקוד ובדיקות.
- הגדרת שני הסוכנים ובדיקת תקשורת סינתטית.
- המשחק הרשמי: 6 תורות, מפתחות, תשובות, `scoreboard.csv`, תמלול הודעות, צילומים.
- ביקורת עקביות ([audit.md](evidence/step4/audit.md)) ו-README.

המשחק **סגור**: לא מריצים אותו שוב, ולא משנים קבצים ב-`agent-a/`, `agent-b/`, `scoreboard.csv`, `screens/` או `docs/evidence/`.

## המשימות שלך
1. **סקריפט ניתוח ב-Python** (עד 150 שורות לקובץ, הרצה עם `uv`).
2. **precision ו-recall לכל סוכן כבלש, בכל סבב.** TP = זיופים שנתפסו, FN = שהוחמצו, FP = האשמות שווא. החלטת הפרויקט: `half` נחשב זיהוי (TP).
3. **ניתוח לפי סוג זיוף:** טבלה שמראה איזה סוג נתפס הכי פחות.
4. **`debate.png`:** ציון לכל תור לכל סוכן, והסבב (הקושי) בציר x.
5. **תרומה ל-`debate.md`:** הטבלאות, הגרף, וכל ערעור והכרעתו (במשחק הזה לא היו).
6. **רפלקציה ופרשנות.** השאלות מדף ההנחיות:
   - אילו סוגי זיוף הכי קשה לתפוס, והאם זה מתאים לסוגי הטעויות מחלק א'?
   - האם המזייף שפט בהגינות, ומה היה קורה בלי ה-hash?
   - האם הציון ירד עם הקושי?
   - האם שש תורות מספיקות כדי לטעון ש"סוכן B בלש טוב יותר"? (רמז: השערת האפס)
   - מה למדתן על שופט שהוא צד במשחק?

המסקנות צריכות להישען על מספרים ועל השוואה. שימי לב למגבלות שבדוח הביקורת לפני שמסיקים. הממצא על סף ה-cosine (0.80) הוא מבדיקה **סינתטית** ולא מהמשחק, ואם מזכירים אותו צריך לומר זאת.

## איפה הדברים
| מה | קובץ (`x` = המזייף, `y` = הבלש, `rR-x` = למשל `r2-a`) |
|---|---|
| טבלת התוצאות | `scoreboard.csv` |
| טקסט מקורי | `agent-x/turns/rR-x.md` |
| מפתח (זיופים, אמת, סוג) | `agent-x/keys/rR-x.json` |
| תשובת הבלש | `agent-y/turns/rR-x.answer.json` |
| תוצאה לכל זיוף (`type`, `result`, דמיון) | `agent-x/turns/rR-x.result.json` |
| הודעות בין הסוכנים | `docs/evidence/step3/messages.md` |
| בדיקת עובדות | `docs/evidence/step3/facts-r1.md` עד `facts-r3.md` |

**לא לכלול בניתוח** (נתונים סינתטיים): `tests/fixtures/`, `agent-*/synthetic/`, `docs/evidence/SYNTHETIC_*`, `docs/evidence/step2/`.

## עמודות `scoreboard.csv`
| עמודה | משמעות |
|---|---|
| `round` | מספר הסבב, 1–3 |
| `faker` | הסוכן שכתב את הזיופים |
| `detector` | הסוכן שאיתר |
| `N` | מספר הזיופים בטקסט |
| `caught` | זוהו ותוקנו נכון |
| `half` | זוהו, והתיקון שגוי או חסר |
| `missed` | לא זוהו |
| `fp` | משפטים נכונים שהואשמו כזיוף |
| `score` | `max(0, 10*(caught+0.5*half)/N - fp)` |
| `appeal` | הכרעת ערעור; ריק אם לא היה |

## תוצרים מצופים
- `analysis/` עם הסקריפט שלך (שם הקובץ לבחירתך), שקורא רק קבצים מהמאגר, בנתיבים יחסיים.
- `debate.png` ו-`debate.md` בשורש המאגר.
- עדכון קצר ב-README: איך מריצים את הניתוח.

לניתוח אין צורך ב-Claude, במפתח API, במודל ה-embedding או בקבצים מהמחשב של נועה. כל הנתונים במאגר. חבילות כמו `matplotlib` מצהירים בראש הסקריפט, ו-uv מתקין אותן:
```python
# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
```

## שיבוט המאגר
המאגר פרטי. שלחי לנועה את שם המשתמש שלך ב-GitHub, קבלי את ההזמנה, והתקיני Git ו-[uv](https://docs.astral.sh/uv/).

```powershell
git clone https://github.com/katznoa22-hash/HW04-Catch-the-Fake.git
```
```powershell
cd HW04-Catch-the-Fake
```
```powershell
uv run docs/evidence/step4/check.py
```
הבדיקה צריכה להסתיים ב-`FAILURES: none`.

## עבודה בענף נפרד
```powershell
git switch -c avital/analysis
```

## commit ודחיפה מהחשבון שלך
הגדירי את הזהות **שלך** במאגר הזה בלבד. את כתובת ה-noreply מוצאים ב-GitHub תחת Settings ← Emails:
```powershell
git config user.name "<שם המשתמש שלך>"
```
```powershell
git config user.email "<כתובת ה-noreply שלך>"
```
בדקי שאת מחוברת ב-GitHub לחשבון שלך (בדחיפה הראשונה ייפתח חלון התחברות). ואז:
```powershell
git add analysis debate.png debate.md README.md
```
```powershell
git commit -m "Add game analysis"
```
```powershell
git push -u origin avital/analysis
```
לאחר מכן פתחי Pull Request אל `main`. מזגו אותו במיזוג רגיל (לא squash), כדי שה-commits שלך יישארו בהיסטוריה תחת שמך.
