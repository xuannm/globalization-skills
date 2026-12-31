# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/globalization.md`: locale, variables, printf, ICU, numbers, RTL, translation memory.
- `references/figma-fit.md`: which languages to look at, and how to measure fit in Figma.
- `references/quality.md`: kinds of faults, severity, gates, the meaning element by element, quick, standard and high, what a picture shows.
- `references/quality-model.md`: the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.
- `references/visual-review.md`: the page on which a designer looks through all screens and languages and decides.
- `references/options.md`: two or three right versions of an important text, each with its literal meaning, for a user who does not know the language; slogans made anew from a brief.
- `references/handoff.md`: the four steps of a batch, separate sessions, how much is done, blind mode, the row-count gate.

## Scripts
- `scripts/screen_fit.py` draws exported frames with translations on this computer and measures the room.
- `scripts/figma_context.py` reads place, part, neighbours, way on and room of each text from exported design data.
- `scripts/figma_context.js` fetches that data in the design tool; it changes nothing.
- `scripts/figma_variant.js` puts translations into copies of frames in the design tool; it writes, so only with a yes.
- `scripts/review_page.py` writes one HTML file with every screen beside the original in each language, marks and versions in their place.
- `scripts/l10n_options.py` checks a table of versions to choose from, and puts decisions into the translations.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.
- `scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard whose figures are formulas, one row for each string, and the list of findings to work through.
- `scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.
- `scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
