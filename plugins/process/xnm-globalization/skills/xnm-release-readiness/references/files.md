# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/report.md`: a result as an HTML report: overview, figures as charts, problems in short, detail; kinds, charts, the file, the check. Read before the first line of a report.
- `references/two-tests.md`: Localization QA and Functional QA: what each asks, who does it, which one a fault belongs to, order and report. Read when both are concerned or only "localization testing" was said.
- `references/release-decision.md`: translation severity and product risk as two judgements, the table that joins them, who decides what. Read before saying what blocks a release.
- `references/demo.md`: a rehearsal with known answers, used only when the user says run demo.
- `references/reader-test.md`: testing texts with native readers: choice, script, questions, judging, what a result does to the status and what lifts a block, gap test.
- `references/quality-model.md`: the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.
- `references/quality-report.md`: the report that explains a score: its pages, the places of repair, when languages and versions may be compared. Read before making it or answering from it.
- `references/quality-models.json`: seven models to start from, read by `l10n_quality.py`. A project copies one and changes the copy.
- `references/globalization-readiness.md`: languages and markets: the basis of a statement, adding a language, states of a profile, questions for a market, readiness.
- `references/contracts/`: the eight formats for files between teams, as JSON Schema.
- `references/parameters.md`: what a request can carry (languages in any form, project, check, output) and what is known about a language. Read at the start of a job.
- `references/delivery.md`: what stays untranslated, texts that belong together, files for developers, what a change reaches, large jobs.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.

## Scripts
- `scripts/release_decision.py` weighs each fault against the product risk of its place: STOP, DECIDE, FIX_LATER, NOTE for each language.
- `scripts/l10n_readers.py` turns the results of a reader test into statuses, blockers and what lifts them.
- `scripts/l10n_quality.py` keeps the quality model of a project, draws the sample, and scores a delivery by language and scope.
- `scripts/l10n_quality_report.py` writes a short HTML report: where to repair first, languages, kinds, change since the last version, source, faults that came back.
- `scripts/export_xlsx.py` merges the CSV tables into one Excel file.
- `scripts/l10n_contract.py` checks files between teams and turns them into tables and back.
- `scripts/l10n_project.py` keeps the languages of a project and lists what is left to do for each.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_locale.py` prepares a language profile from CLDR data (package babel, if installed), samples to try, and the readiness table.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/l10n_report.py` writes five workbooks for people who decide, with sums and charts.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.
- `scripts/l10n_rounds.py` leads a batch through separate sessions: folders with only what each role may see, repair, second check, record.
- `scripts/l10n_benchmark.py` compares translations of different origin without names and counts with intervals.
- `scripts/l10n_memory.py` finds earlier translations and says what each still needs.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_guard.py` keeps the best checked version of a text: compares before and after, brings back an earlier one that still holds, shows the history.
- `scripts/l10n_files.py` takes texts out of resource files and tables and puts translations back: Excel, CSV, JSON, Android, Qt TS, XLIFF, ARB, .strings, .xcstrings, PO, YAML, .resx; `same` compares two files, also of two forms.
- `scripts/l10n_state.py` records what each translation was made from and says which checks a change reaches.
- `scripts/l10n_batch.py` leads a large job in batches that can stop and go on.
- `scripts/l10n_policy.py` says which texts and parts stay as they are, and finds contradictions between policy, glossary and earlier translations.
- `scripts/l10n_flow.py` compares texts that belong together: command and state, start and stop, short and long, display and voice.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard whose figures are formulas, one row for each string, and the list of findings to work through.
- `scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
