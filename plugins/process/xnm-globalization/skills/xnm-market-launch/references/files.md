# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/report.md`: a result as an HTML report: overview, figures as charts, problems in short, detail; kinds, charts, the file, the check. Read before the first line of a report.
- `references/market-entry.md`: opening a market from the first look to go or not: the steps, their skills, the order of repair, what is handed on. Read when somebody wants to be led.
- `references/market-launch.md`: questions for each topic before a market opens, what counts as proof, and the listing in an app store.
- `references/globalization-readiness.md`: languages and markets: the basis of a statement, adding a language, states of a profile, questions for a market, readiness.
- `references/markets.json`: what a public standard says about every country, groups to start from, questions with an official source; read by `l10n_market.py`. Never edited by a project.
- `references/store-limits.json`: how long the texts of a store listing may be, with source and day; read by `store_check.py`.

## Scripts
- `scripts/l10n_market.py` keeps the markets of a project: shows and compares what holds, adds markets and groups, finds contradictions, lists what is left before a launch.
- `scripts/store_check.py` checks the texts of a store listing for length, missing languages and texts left in the source language.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.
- `scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
