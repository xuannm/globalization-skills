# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/globalization.md`: locale, variables, printf, ICU, numbers, RTL, translation memory.
- `references/contracts/`: the eight formats for files between teams, as JSON Schema.
- `references/parameters.md`: what a request can carry (languages in any form, project, check, output) and what is known about a language. Read at the start of a job.
- `references/delivery.md`: what stays untranslated, texts that belong together, files for developers, what a change reaches, large jobs.
- `references/languages.json`: general guidance for each language in layers, read by `l10n_language.py`.

## Scripts
- `scripts/l10n_project.py` keeps the languages of a project and lists what is left to do for each.
- `scripts/l10n_memory.py` finds earlier translations and says what each still needs.
- `scripts/l10n_contract.py` checks files between teams and turns them into tables and back.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/export_xlsx.py` merges the CSV tables into one Excel file.
- `scripts/context_check.py` audits the Context table before translation.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.
- `scripts/l10n_policy.py` says which texts and parts stay as they are, and finds contradictions between policy, glossary and earlier translations.
- `scripts/l10n_batch.py` leads a large job in batches that can stop and go on.
- `scripts/l10n_files.py` takes texts out of resource files and tables and puts translations back: Excel, CSV, JSON, Android, Qt TS, XLIFF, ARB, .strings, .xcstrings, PO, YAML, .resx; `same` compares two files, also of two forms.
- `scripts/l10n_flow.py` compares texts that belong together: command and state, start and stop, short and long, display and voice.
- `scripts/l10n_state.py` records what each translation was made from and says which checks a change reaches.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
