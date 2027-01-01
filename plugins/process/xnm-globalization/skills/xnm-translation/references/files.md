# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/channels.md`: rules by channel (device display, mobile, web, voice) and the checks against real conditions.
- `references/globalization.md`: locale, variables, printf, ICU, numbers, RTL, translation memory.
- `references/handoff.md`: the four steps of a batch, separate sessions, how much is done, blind mode, the row-count gate.
- `references/rounds.md`: a batch in separate sessions led by a script: who sees what, how to start them, the record of the context.
- `references/quality.md`: kinds of faults, severity, gates, the meaning element by element, quick, standard and high, what a picture shows.
- `references/lessons.md`: the learning loop from errors: collect recurring error patterns in `lessons.csv`, propose rules, wait for the user to accept.
- `references/locales/`: one pack for each locale (ar-SA, de-DE, en-GB, en-US, es-ES, fa-IR, fr-CA, fr-FR, he-IL, id-ID, it-IT, ja-JP, ko-KR, th-TH, ur-PK, vi-VN, zh-CN, zh-TW): address, wording by kind of text with good and weak examples, marks, numbers, signs of a translated text with before and after, what the scripts check. Read the pack of the language in hand and no other. `_template.md` explains the marks of the lines and serves for a new locale.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.
- `references/parameters.md`: what a request can carry (languages in any form, project, check, output) and what is known about a language. Read at the start of a job.
- `references/delivery.md`: what stays untranslated, texts that belong together, files for developers, what a change reaches, large jobs.
- `references/source-check.md`: the wording of the source before translation: two readings, missing facts, what is asked and what is only noted.
- `references/options.md`: two or three right versions of an important text, each with its literal meaning, for a user who does not know the language; slogans made anew from a brief.
- `references/quality-model.md`: the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.
- `references/quality-models.json`: seven models to start from, read by `l10n_quality.py`. A project copies one and changes the copy.

## Scripts
- `scripts/l10n_readers.py` turns the results of a reader test into statuses, blockers and what lifts them.
- `scripts/l10n_quality.py` keeps the quality model of a project, draws the sample, and scores a delivery by language and scope.
- `scripts/source_check.py` lists source texts that can be read in two ways, and puts the answers into the context.
- `scripts/l10n_options.py` checks a table of versions to choose from, and puts decisions into the translations.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_memory.py` finds earlier translations and says what each still needs.
- `scripts/l10n_project.py` keeps the languages of a project and lists what is left to do for each.
- `scripts/export_xlsx.py` merges the CSV tables into one Excel file.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/l10n_rounds.py` leads a batch through separate sessions: folders with only what each role may see, repair, second check, record.
- `scripts/figma_context.py` reads place, part, neighbours, way on and room of each text from exported design data.
- `scripts/l10n_report.py` writes five workbooks for people who decide, with sums and charts.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.
- `scripts/l10n_benchmark.py` compares translations of different origin without names and counts with intervals.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_guard.py` keeps the best checked version of a text: compares before and after, brings back an earlier one that still holds, shows the history.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/l10n_policy.py` says which texts and parts stay as they are, and finds contradictions between policy, glossary and earlier translations.
- `scripts/l10n_batch.py` leads a large job in batches that can stop and go on.
- `scripts/l10n_files.py` takes texts out of resource files and tables and puts translations back: Excel, CSV, JSON, Android, Qt TS, XLIFF, ARB, .strings, .xcstrings, PO, YAML, .resx; `same` compares two files, also of two forms.
- `scripts/l10n_flow.py` compares texts that belong together: command and state, start and stop, short and long, display and voice.
- `scripts/l10n_state.py` records what each translation was made from and says which checks a change reaches.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard whose figures are formulas, one row for each string, and the list of findings to work through.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
