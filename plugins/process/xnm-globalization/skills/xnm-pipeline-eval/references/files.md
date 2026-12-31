# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/report.md`: a result as an HTML report: overview, figures as charts, problems in short, detail; kinds, charts, the file, the check. Read before the first line of a report.
- `references/handoff.md`: the four steps of a batch, separate sessions, how much is done, blind mode, the row-count gate.
- `references/demo.md`: a rehearsal with known answers, used only when the user says run demo.
- `references/benchmark.md`: comparing with an agency or with an earlier way of working, without names, with a margin fixed before; what may be said afterwards.
- `references/quality.md`: kinds of faults, severity, gates, the meaning element by element, quick, standard and high, what a picture shows.
- `references/quality-model.md`: the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.
- `references/quality-models.json`: seven models to start from, read by `l10n_quality.py`. A project copies one and changes the copy.
- `references/tests/`: the set of 90 seeded fr-FR cases: `seeded_cases.csv` and the answers `seeded_expected.csv`; 80 vi-VN cases in the files ending in `_vi-VN`.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.

## Scripts
- `scripts/l10n_readers.py` turns the results of a reader test into statuses, blockers and what lifts them.
- `scripts/l10n_quality.py` keeps the quality model of a project, draws the sample, and scores a delivery by language and scope.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/context_check.py` audits the Context table before translation.
- `scripts/l10n_benchmark.py` compares translations of different origin without names and counts with intervals.
- `scripts/l10n_report.py` writes five workbooks for people who decide, with sums and charts.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.
- `scripts/l10n_rounds.py` leads a batch through separate sessions: folders with only what each role may see, repair, second check, record.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/l10n_memory.py` finds earlier translations and says what each still needs.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/figma_context.py` reads place, part, neighbours, way on and room of each text from exported design data.
- `scripts/screen_fit.py` draws exported frames with translations on this computer and measures the room.
- `scripts/l10n_evidence.py` says which source settles which question, lists contradictions, and keeps back only the texts they concern.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_guard.py` keeps the best checked version of a text: compares before and after, brings back an earlier one that still holds, shows the history.
- `scripts/l10n_project.py` keeps the languages of a project and lists what is left to do for each.
- `scripts/l10n_policy.py` says which texts and parts stay as they are, and finds contradictions between policy, glossary and earlier translations.
- `scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard with charts and problems in short, and one row for each string with everything that is wrong with it.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
