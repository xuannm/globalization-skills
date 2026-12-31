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
- `references/fault-cause.md`: from what was seen to who repairs it: sign, cause and repair apart, how sure a cause is, the links from file to screen with who can look at each. Read before a fault gets an owner.

## Scripts
- `scripts/functional_qa.py` makes the test cases for a running product in each language and reads the results; a pass without evidence does not count, nor does a cause.
- `scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
