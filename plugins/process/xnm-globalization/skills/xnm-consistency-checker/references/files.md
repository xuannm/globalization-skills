# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/channels.md`: rules by channel (device display, mobile, web, voice) and the checks against real conditions.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.

## Scripts
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_impact.py` says which translations a change of the project's knowledge touches, finds one text with several translations, and proposes words for the glossary.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_flow.py` compares texts that belong together: command and state, start and stop, short and long, display and voice.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard with charts and problems in short, and one row for each string with everything that is wrong with it.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
