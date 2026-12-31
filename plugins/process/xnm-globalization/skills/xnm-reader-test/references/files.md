# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/report.md`: a result as an HTML report: overview, figures as charts, problems in short, detail; kinds, charts, the file, the check. Read before the first line of a report.
- `references/reader-test.md`: testing texts with native readers: choice, script, questions, judging, what a result does to the status and what lifts a block, gap test.
- `references/shared-causes.md`: one text wrong in several languages: deciding the cause and repairing it once.
- `references/locales/`: one pack for each locale (ar-SA, de-DE, en-GB, en-US, es-ES, fa-IR, fr-CA, fr-FR, he-IL, id-ID, it-IT, ja-JP, ko-KR, th-TH, ur-PK, vi-VN, zh-CN, zh-TW): address, wording by kind of text with good and weak examples, marks, numbers, signs of a translated text with before and after, what the scripts check. Read the pack of the language in hand and no other. `_template.md` explains the marks of the lines and serves for a new locale.

## Scripts
- `scripts/l10n_readers.py` turns the results of a reader test into statuses, blockers and what lifts them.
- `scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
