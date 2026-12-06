# תמלול עברית עם הגהה – Plugin ל-Claude Code

כלי שמקבל הקלטות בעברית (שיעורים, קורסים, פגישות, פודקאסטים, סרטונים) ומחזיר **תמלול מוגה עם חותמות זמן**, כמסמך Word מיושר לימין וכקובץ טקסט.

- **תמלול:** [Whisper](https://github.com/openai/whisper) בגרסה של [ivrit.ai](https://huggingface.co/ivrit-ai) שכווננה לעברית (`ivrit-ai/whisper-large-v3-turbo-ct2`), דרך [faster-whisper](https://github.com/SYSTRAN/faster-whisper). רץ מקומית, בחינם, בלי לשלוח את ההקלטות לשום שירות.
- **הגהה:** קודם מילון תיקונים קבוע, ואחר כך Claude קורא כל 10 דקות של תמלול ומתקן שגיאות זיהוי: מונחים מקצועיים, ראשי תיבות (אג״ח, נדל״ן), מילים ששובשו. הוא לא משנה את מה שהדובר אמר.
- **פלט:** `.docx` בעברית מימין לשמאל, וגם `.txt`.

## מה צריך

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview)
- ‏Python 3.10–3.12
- כ-3GB זיכרון פנוי וכ-2GB מקום בדיסק בשביל המודל
- חיבור לאינטרנט בהרצה הראשונה (הורדת המודל מ-Hugging Face)

## התקנה (מתוך Claude Code, בלי להוריד כלום ידנית)

הריפו הזה הוא גם plugin marketplace של Claude Code, אז ההתקנה נעשית ישירות מ-GitHub.

**אפשרות א': פקודה אחת** (בגרסה 2.1.275 של Claude Code ואילך). פותחים Claude Code וכותבים:

```
/plugin install hebrew-transcribe --marketplace OhadLiberman/hebrew-transcribe
```

**אפשרות ב': שתי פקודות** (בכל גרסה שתומכת ב-plugins):

```
/plugin marketplace add OhadLiberman/hebrew-transcribe
/plugin install hebrew-transcribe@ohadliberman-hebrew-tools
```

ב-`/plugin install` נפתח חלון עם פרטי ה-plugin, ושם מאשרים את ההתקנה. כדי שהכלי ייטען, מתחילים session חדש או מריצים `/reload-plugins`.

**מהטרמינל, מחוץ ל-Claude Code:** אותן פקודות עובדות גם כך:

```bash
claude plugin marketplace add OhadLiberman/hebrew-transcribe
claude plugin install hebrew-transcribe@ohadliberman-hebrew-tools
```

לא צריך להתקין את ספריות ה-Python מראש. בשימוש הראשון Claude בודק אם הן מותקנות, ואם לא, מתקין אותן בעצמו (`faster-whisper`, `av`, `python-docx`).

### עדכון והסרה

```bash
claude plugin marketplace update ohadliberman-hebrew-tools          # למשוך את הגרסה האחרונה
claude plugin marketplace remove ohadliberman-hebrew-tools          # להסיר את הכלי ואת ה-marketplace
```

### התקנה ידנית (בלי מערכת ה-plugins)

מעתיקים את תיקיית ה-Skill לתיקיית ה-Skills האישית:

```bash
git clone https://github.com/OhadLiberman/hebrew-transcribe.git
mkdir -p ~/.claude/skills
cp -r hebrew-transcribe/plugins/hebrew-transcribe/skills/hebrew-transcribe ~/.claude/skills/
```

ב-Windows (PowerShell):

```powershell
git clone https://github.com/OhadLiberman/hebrew-transcribe.git
Copy-Item -Recurse hebrew-transcribe\plugins\hebrew-transcribe\skills\hebrew-transcribe "$env:USERPROFILE\.claude\skills\"
```

## שימוש

פותחים Claude Code וכותבים בשפה חופשית, למשל:

> תמלל את כל ההקלטות בתיקייה `C:\Users\me\Downloads\קורס` ותעשה הגהה

Claude מזהה את הבקשה ומפעיל את הכלי לבד. אפשר גם להפעיל אותו במפורש:

```
/hebrew-transcribe:hebrew-transcribe תמלל את C:\Users\me\Downloads\קורס
```

Claude מריץ את התמלול ברקע, מגיה כל קטע ושומר את המסמכים בתיקייה `transcripts` ליד ההקלטות. הכלי עובד גם על קבצי וידאו (mp4, mkv, mov ועוד), ומתמלל את ערוץ השמע שלהם.

> הכלי מיועד ל-Claude Code שרץ על המחשב שלכם. ב-Claude באתר או באפליקציה הוא לא יעבוד, כי הסביבה שם לא מאפשרת להוריד את המודל ולהריץ תמלול ארוך.

### כמה זמן זה לוקח?

| חומרה | שעת הקלטה |
|---|---|
| מעבד רגיל (CPU, 4 ליבות) | בערך שעה |
| כרטיס מסך NVIDIA עם CUDA | כמה דקות |

אם התמלול נעצר באמצע, מריצים שוב והוא ממשיך מהמקום שבו עצר.

## שימוש בלי Claude (רק תמלול)

אפשר להריץ את הסקריפטים ישירות:

```bash
git clone https://github.com/OhadLiberman/hebrew-transcribe.git
cd hebrew-transcribe/plugins/hebrew-transcribe/skills/hebrew-transcribe
pip install -r requirements.txt
cd scripts
python transcribe.py "/path/to/recordings" --out work
python fix.py dict work/lesson1          # מילון תיקונים
python fix.py merge work/lesson1
python make_docx.py work/lesson1/transcript.txt lesson1.docx --title "שיעור 1"
```

## התאמה לנושא שלכם

בתיקייה `plugins/hebrew-transcribe/skills/hebrew-transcribe/dictionaries/` יש קובצי JSON של תיקונים קבועים, בפורמט `[טקסט שגוי, טקסט נכון]`:

- `general-he.json`: תיקונים כלליים.
- `finance-he.json`: מונחים משוק ההון. נבנה מהגהה של כ-9 שעות של קורס השקעות.

אפשר להוסיף קובץ משלכם, למשל `medicine-he.json` או `law-he.json`. כל הקבצים בתיקייה נטענים אוטומטית. הוסיפו רק תיקונים חד-משמעיים, כי ההחלפה נעשית בכל מקום בטקסט.

## מבנה

```
.claude-plugin/marketplace.json           הגדרת ה-marketplace
plugins/hebrew-transcribe/
├── .claude-plugin/plugin.json            הגדרת ה-plugin
└── skills/hebrew-transcribe/
    ├── SKILL.md            ההוראות ש-Claude עוקב אחריהן
    ├── requirements.txt
    ├── scripts/
    │   ├── transcribe.py   תמלול בקטעים (faster-whisper)
    │   ├── fix.py          מילון, תיקונים לפי קטע, איחוד
    │   └── make_docx.py    יצירת מסמך Word מימין לשמאל
    └── dictionaries/       מילוני תיקונים
```

אחרי התקנה כ-plugin, המילונים נמצאים בעותק המקומי של ה-plugin. אפשר גם לבקש מ-Claude: "תוסיף למילון תיקון X → Y".

## רישיון

MIT. המודל של ivrit.ai כפוף לרישיון שלו ב-Hugging Face.
