<div align="center">

# 📊 Звіти КМП — Grade Reports

**A desktop app that scans a class gradebook (Excel) and builds debt / failing-grade reports in seconds — replacing a hand-pasted Excel VBA macro.**

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white&style=for-the-badge)](requirements.txt)
[![pywebview](https://img.shields.io/badge/pywebview-desktop%20GUI-2C2C2C?style=for-the-badge)](app.py)
[![openpyxl](https://img.shields.io/badge/openpyxl-xlsx-1D6F42?style=for-the-badge)](core/)
[![tests](https://img.shields.io/badge/pytest-7%2F7%20passing-brightgreen?style=for-the-badge)](tests/)
[![License: PolyForm NC](https://img.shields.io/badge/license-PolyForm%20Noncommercial-blue?style=for-the-badge)](LICENSE)
<sub>📖 Read this in: <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a></sub>

</div>

A small desktop app that scans a class gradebook (an Excel file exported from
Google Classroom/Sheets) and automatically builds two reports:

- **Debts ("Борги")** — students who have missing, ungraded, or "redo" (♻) work,
  or any grade below the passing threshold, listed per subject.
- **Bad grades ("Погані оцінки")** — students with failing grades (below the
  passing threshold), with the exact grade for each piece of work.

It replaces an older workflow where a teacher had to paste a VBA macro into
every single gradebook file by hand. Now you just open the app, point it at a
file, and get the report — no code, no Excel macros, no copy-pasting.

## Who this is for

Teachers / group curators (in colleges, vocational schools, universities) who
keep a class gradebook as a multi-sheet Excel/Google Sheets file — one sheet
per subject, with student names in column A and assignment grades in the
columns to the right. If you currently re-check every subject sheet by hand to
see who owes work or is failing, this tool does that scan for you in seconds.

## How it works

1. **Open the app** (double-click the executable, or run it from a terminal —
   see "Running" below if you don't have a packaged build yet).
2. **Add your file(s):** drag and drop the `.xlsx` gradebook into the window,
   or click "Обрати файл(и)..." to pick one or several files at once (several
   files = batch mode, e.g. for processing multiple groups in one go).
3. **Check the settings** ("Налаштування аналізу"): a checklist of the sheets
   found in the file lets you exclude any sheet that isn't a real subject
   (summary sheets, attendance sheets, etc. are unchecked by default), and a
   "passing grade" field (default `3`) controls the threshold used for both
   reports.
4. **Pick an action:** "Борги" or "Погані оцінки", and whether to save the
   result **into the same file** (adds/refreshes a report sheet inside your
   gradebook) or **into a new file** (a small standalone file with just the
   report — handy for sharing without exposing the whole gradebook).
5. **Review the preview** (single-file mode only): a table of everything the
   app found, plus quick stats (how many students are clean, top subjects by
   number of issues). Nothing is written to disk until you click "Підтвердити
   та зберегти" — you can also "Скасувати" and nothing changes.
6. **Safety net:** every time the app writes "into the same file", it first
   makes a timestamped backup copy right next to the original — so a save
   never destroys your only copy.
7. **For parents:** in the preview, pick one student from the dropdown and
   click "Експортувати PNG" to get a small image with just *that* student's
   issues — easy to send privately without sharing the whole class's data.

Batch mode (multiple files selected) skips the per-file preview and applies
the chosen action to every file at once, then shows a per-file result list
(done / error) — backups are still made automatically for "same file" runs.

## Requirements

- Windows (primary target) or macOS. No need to install Python, Excel macros,
  or anything else — the packaged build is a single self-contained app.
- Your gradebook should follow the same layout the app expects: subject names
  as sheet names, headers in row 2, student names from row 5 down in column A.
  This matches a typical Google Classroom/Sheets export.

## Try it with sample data

`sample_data/КМП-22-2_9_anonymized.xlsx` is a real-world-shaped gradebook with
all student and instructor names replaced by random fake ones (see
`tools/anonymize_sample.py` for exactly how) — drag it into the app to see a
full run without needing your own file first.

## Running from source (for developers)

Commands run from the repository root, inside a virtual environment:

```
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt
./.venv/bin/python app.py                  # run the app
./.venv/bin/python -m pytest tests/ -q     # tests for core/*
./.venv/bin/pip install pyinstaller            # only needed for builds
./.venv/bin/python -m PyInstaller build/app.spec --noconfirm   # build into dist/
```

PyInstaller does not cross-compile: a macOS build gives a macOS app, the Windows
`.exe` is built on Windows (see `.github/workflows/build-windows.yml`).

## License

Licensed under [PolyForm Noncommercial 1.0.0](LICENSE) — free for personal,
educational, and other noncommercial use. Commercial use requires a separate
license; contact damir.brera.eb@gmail.com.
