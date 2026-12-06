# תמלול עברית עם הגהה – Skill ל-Claude Code

כלי שמקבל הקלטות בעברית (שיעורים, קורסים, פגישות, פודקאסטים, סרטונים) ומחזיר **תמלול מוגה עם חותמות זמן**, כמסמך Word מיושר לימין וכקובץ טקסט.

- **תמלול:** [Whisper](https://github.com/openai/whisper) בגרסה של [ivrit.ai](https://huggingface.co/ivrit-ai) שכווננה לעברית (`ivrit-ai/whisper-large-v3-turbo-ct2`), דרך [faster-whisper](https://github.com/SYSTRAN/faster-whisper). רץ מקומית, בחינם, בלי לשלוח את ההקלטות לשום שירות.
- **הגהה:** קודם מילון תיקונים קבוע, ואחר כך Claude קורא כל 10 דקות של תמלול ומתקן שגיאות זיהוי: מונחים מקצועיים, ראשי תיבות (אג״ח, נדל״ן), מילים ששובשו. הוא לא משנה את מה שהדובר אמר.
- **פלט:** `.docx` בעברית מימין לשמאל, וגם `.txt`.

## מה צריך

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview)
- ‏Python 3.10–3.12
- כ-3GB זיכרון פנוי וכ-2GB מקום בדיסק בשביל המודל
- חיבור לאינטרנט בהרצה הראשונה (הורדת המודל מ-Hugging Face)

## התקנה

```bash
git clone https://github.com/OhadLiberman/hebrew-transcribe.git
mkdir -p ~/.claude/skills
cp -r hebrew-transcribe/skills/hebrew-transcribe ~/.claude/skills/
pip install -r ~/.claude/skills/hebrew-transcribe/requirements.txt
```

ב-Windows (PowerShell):

```powershell
git clone https://github.com/OhadLiberman/hebrew-transcribe.git
Copy-Item -Recurse hebrew-transcribe\skills\hebrew-transcribe "$env:USERPROFILE\.claude\skills\"
pip install -r "$env:USERPROFILE\.claude\skills\hebrew-transcribe\requirements.txt"
```

## שימוש

פותחים Claude Code וכותבים, למשל:

> תמלל את כל ההקלטות בתיקייה `C:\Users\me\Downloads\קורס` ותעשה הגהה

Claude מריץ את התמלול ברקע, מגיה כל קטע ושומר את המסמכים בתיקייה `transcripts` ליד ההקלטות.

### כמה זמן זה לוקח?

| חומרה | שעת הקלטה |
|---|---|
| מעבד רגיל (CPU, 4 ליבות) | בערך שעה |
| כרטיס מסך NVIDIA עם CUDA | כמה דקות |

אם התמלול נעצר באמצע, מריצים שוב והוא ממשיך מהמקום שבו עצר.

## שימוש בלי Claude (רק תמלול)

אפשר להריץ את הסקריפטים ישירות:

```bash
cd ~/.claude/skills/hebrew-transcribe/scripts
python transcribe.py "/path/to/recordings" --out work
python fix.py dict work/lesson1          # מילון תיקונים
python fix.py merge work/lesson1
python make_docx.py work/lesson1/transcript.txt lesson1.docx --title "שיעור 1"
```

## התאמה לנושא שלכם

בתיקייה `dictionaries/` יש קובצי JSON של תיקונים קבועים, בפורמט `[טקסט שגוי, טקסט נכון]`:

- `general-he.json`: תיקונים כלליים.
- `finance-he.json`: מונחים משוק ההון. נבנה מהגהה של כ-9 שעות של קורס השקעות.

אפשר להוסיף קובץ משלכם, למשל `medicine-he.json` או `law-he.json`. כל הקבצים בתיקייה נטענים אוטומטית. הוסיפו רק תיקונים חד-משמעיים, כי ההחלפה נעשית בכל מקום בטקסט.

## מבנה

```
skills/hebrew-transcribe/
├── SKILL.md            ההוראות ש-Claude עוקב אחריהן
├── requirements.txt
├── scripts/
│   ├── transcribe.py   תמלול בקטעים (faster-whisper)
│   ├── fix.py          מילון, תיקונים לפי קטע, איחוד
│   └── make_docx.py    יצירת מסמך Word מימין לשמאל
└── dictionaries/       מילוני תיקונים
```

## רישיון

MIT. המודל של ivrit.ai כפוף לרישיון שלו ב-Hugging Face.
