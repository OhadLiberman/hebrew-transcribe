---
name: hebrew-transcribe
description: Transcribe Hebrew audio or video files (lectures, courses, meetings, podcasts) to text with the ivrit.ai Whisper model, proofread the transcript, and deliver right-to-left Word documents. Use when the user asks to transcribe, תמלל, or make a תמלול of Hebrew recordings.
---

# Hebrew transcription with proofreading

This skill takes Hebrew recordings and returns a proofread transcript for each
one, with timestamps, as a `.docx` file (RTL) and a `.txt` file.

It works in three stages:

1. **Automatic transcription:** `scripts/transcribe.py` runs faster-whisper
   with the `ivrit-ai/whisper-large-v3-turbo-ct2` model, which is tuned for
   Hebrew. The audio is split into 10-minute chunks.
2. **Fixed dictionary:** `scripts/fix.py dict` applies the known corrections
   from `dictionaries/*.json`.
3. **Proofreading by you (Claude):** you read each chunk and write a
   corrections list for it, and `scripts/fix.py chunk` applies the list.

`SKILL_DIR` below is the folder that contains this file.

## Step 0: settle the task with the user

- **Which files.** Ask which files or folder to use, if that isn't clear yet.
- **Where results go.** The default is a `transcripts/` folder next to the
  recordings.
- **Document title and file name.** Choose them from the content (for
  example "מפגש 3 – מדדים וקרנות סל"). Ask only if the user cares.
- **Topic.** If the content is not about investing, there is no need for
  `finance-he.json`; pass `--dict` with only the relevant dictionaries. You
  may also create a new dictionary for the topic.

## Step 1: dependencies

```bash
python3 -m pip install -r SKILL_DIR/requirements.txt
```

- No separate ffmpeg is needed, because PyAV brings its own decoder.
- On the first run, about 1.6GB of model files download from Hugging Face.
- If the machine has an NVIDIA GPU with CUDA, the script uses it
  automatically and runs much faster.

Check with `python3 -c "import faster_whisper, av, docx"`.

If installation fails because of the Python version, suggest a virtual
environment with Python 3.10–3.12.

## Step 2: transcription (long, run it in the background)

```bash
python3 SKILL_DIR/scripts/transcribe.py <files-or-folder> --out <WORK_ROOT> > <WORK_ROOT>/transcribe.log 2>&1
```

- **Run it in the background** and follow the log.
- **Speed on a CPU:** roughly real time, so an hour of audio takes about an
  hour. On a GPU it takes a few minutes.
- **Tell the user up front** how long this will take.
- **Memory:** about 2–3GB. On a weak machine, add `--threads 2`.
- **Resuming after a stop:** run the same command again. Chunks that are
  already done are skipped.
- **The log** prints one line per chunk, and `DONE <name>` at the end of
  each file.

You can start proofreading a file's chunks as soon as they are ready, while
the transcription moves on.

## Step 3: dictionary

For every recording (`WORK=<WORK_ROOT>/<file name without extension>`):

```bash
python3 SKILL_DIR/scripts/fix.py dict "$WORK"
```

This creates `clean/CCC.txt`.

## Step 4: proofreading, chunk by chunk (the core of the skill)

Read **one chunk at a time** (`$WORK/clean/CCC.txt`, about 10 minutes of
speech). For each chunk, write `$WORK/fixes/CCC.json` as a list of
`[wrong text, correct text]` pairs, then run:

```bash
python3 SKILL_DIR/scripts/fix.py chunk "$WORK" CCC
```

### What to fix

- **Words the model heard wrong.** The speaker meant something else, and the
  context makes it clear. Examples: "אימנות" → "נאמנות", "מחכה" → "מחקה",
  "צורה" → "תשואה" when the subject is returns.
- **Professional terms and names that are easy to spot.** Examples: "תל בונד",
  "ביזפורטל", "S&P 500".
- **Acronyms with gershayim (״).** Examples: אג״ח, מח״ם, נדל״ן, ש״ח.
- **Spelling mistakes, broken words, and words repeated by mistake.**

### What not to do

- **Don't change what the speaker said or how they said it.** Leave out
  rephrasing, polish, filler-word removal and summarizing. The result is a
  faithful transcript.
- **Don't guess.** If a word is unclear and no option is clear-cut, leave it
  as it is. This applies especially to names of people.
- **Don't fix content.** Even if the speaker said something factually wrong,
  leave it.

### Technical rules (from experience)

- **One line only.** Each "wrong text" must appear exactly as written, inside
  a single line. Never write a pattern that crosses a line break or runs into
  the next chunk.
- **Unique and long enough.** Add a few words of context so you don't
  replace a correct word somewhere else. Replacement is global within the
  chunk.
- **Order matters.** Pairs run in order, and an earlier fix changes the text
  that later pairs see.
- **Check the output.** Look for `NOT FOUND` lines. Fix the pattern and run
  the step again.
- **Grow the dictionary.** If the same error appears in several chunks, add
  it to a dictionary in `dictionaries/` so future runs fix it on their own.
  Do this only if the fix is safe in any context.

Track progress with `python3 SKILL_DIR/scripts/fix.py status "$WORK"`.

## Step 5: merge and build the document

```bash
python3 SKILL_DIR/scripts/fix.py merge "$WORK"
python3 SKILL_DIR/scripts/make_docx.py "$WORK/transcript.txt" "<output folder>/<name>.docx" --title "<title>"
```

Copy `transcript.txt` to the output folder as well, as a `.txt` file. If the
user wants text without timestamps, add `--no-timestamps`.

## Wrapping up

Report briefly:
- which files were created and where;
- what kinds of corrections were made;
- any places that stayed unclear.

Offer to delete the work folder (`raw/`, `clean/`, `final/`), and delete
only after the user confirms.
