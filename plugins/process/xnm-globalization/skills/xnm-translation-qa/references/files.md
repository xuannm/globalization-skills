# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/two-tests.md`: Localization QA and Functional QA: what each asks, who does it, which one a fault belongs to, order and report. Read when both are concerned or only "localization testing" was said.
- `references/channels.md`: rules by channel (device display, mobile, web, voice) and the checks against real conditions.
- `references/globalization.md`: locale, variables, printf, ICU, numbers, RTL, translation memory.
- `references/handoff.md`: the four steps of a batch, separate sessions, how much is done, blind mode, the row-count gate.
- `references/quality.md`: kinds of faults, severity, gates, the meaning element by element, quick, standard and high, what a picture shows.
- `references/quality-model.md`: the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.
- `references/quality-report.md`: the report that explains a score: its pages, the places of repair, when languages and versions may be compared. Read before making it or answering from it.
- `references/quality-models.json`: seven models to start from, read by `l10n_quality.py`. A project copies one and changes the copy.
- `references/lessons.md`: the learning loop from errors: collect recurring error patterns in `lessons.csv`, propose rules, wait for the user to accept.
- `references/shared-causes.md`: one text wrong in several languages: deciding the cause and repairing it once.
- `references/locales/`: one pack for each locale (ar-SA, de-DE, en-GB, en-US, es-ES, fa-IR, fr-CA, fr-FR, he-IL, id-ID, it-IT, ja-JP, ko-KR, th-TH, ur-PK, vi-VN, zh-CN, zh-TW): address, wording by kind of text with good and weak examples, marks, numbers, signs of a translated text with before and after, what the scripts check. Read the pack of the language in hand and no other. `_template.md` explains the marks of the lines and serves for a new locale.
- `references/parameters.md`: what a request can carry (languages in any form, project, check, output) and what is known about a language. Read at the start of a job.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.

## Scripts
- `scripts/l10n_quality.py` keeps the quality model of a project, draws the sample, and scores a delivery by language and scope.
- `scripts/l10n_quality_report.py` writes a short HTML report: where to repair first, languages, kinds, change since the last version, source, faults that came back.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/l10n_causes.py` lists texts that go wrong in several languages, and what to look at first.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard with charts and problems in short, and one row for each string with everything that is wrong with it.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
