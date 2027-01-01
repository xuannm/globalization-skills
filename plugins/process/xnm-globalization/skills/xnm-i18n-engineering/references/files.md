# What the files of this skill hold

Look up the line you need.

## Documents
- `references/contract.md`: the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.
- `references/workflow.md`: choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.
- `references/menu.md`: the list of functions with example prompts. Read when asked how to use this.
- `references/evidence.md`: error severity, risk level of a string, the status table, rules when there is no human reviewer.
- `references/schemas.md`: column names of every table. Search it for the table in hand; do not read it whole.
- `references/i18n-web.md`: React, i18next and plain web: before and after, choice of language, direction, commands. Run.
- `references/i18n-android.md`: Android views and Compose: before and after, language of the app, lint. From the documentation, not run.
- `references/i18n-apple.md`: SwiftUI, UIKit and String Catalogs: before and after, formats, export. From the documentation, not run.
- `references/i18n-flutter.md`: Flutter: setup, ARB, plural, formats, direction, tests. Run.
- `references/i18n-qt.md`: Qt and QML: texts, formats, change of language, mirroring, build. QML run, C++ and CMake not.
- `references/i18n-server.md`: Java, Python, errors of an interface, mail and push: language of the request, not of the machine.
- `references/i18n-architecture.md`: keys, message formats, choice of language, fallback, loading, addresses and search engines, with sources. Read before deciding a structure.
- `references/i18n-data.md`: time zones, sorting, search, length, names, addresses, money, both directions, with sources.
- `references/i18n-change.md`: a key, text or variable that changes, one file format into another with what is lost, another library, which old fault first.
- `references/i18n-pipeline.md`: checks in CI, a baseline for old code, the way of a text, the rule for switching a language on, numbers.

## Scripts
- `scripts/i18n_check.py` looks for what is hard to translate in source code, text files and built pages, compares the keys of the code with the file, shows only new signs beside a baseline, and makes a pseudo language.
- `scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.
- `scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
