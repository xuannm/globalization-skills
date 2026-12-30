---
description: "Check translated interface texts against the source and the design."
argument-hint: "[translation file, languages, design link]"
---

Material: $ARGUMENTS

Use the skill `xnm-translation-check`; when the question is whether a translation means the same as its source, `xnm-translation-qa`. For right-to-left languages, name the layout as not reviewed unless a design library did it.

1. If no translation file is attached, ask for it in one question and stop.
2. Report missing translations, changed placeholders, wrong terms or units, and texts too long for their place.
3. Return one row per finding: text ID, language, problem, evidence, proposed text.
4. Mark proposed texts that a native speaker must confirm. List the languages that were not checked.

Close with one next step, as a sentence the user can send back, for example "Repair the texts marked as wrong and keep the rest."

Reply in the user's language. Write nothing to a design file, spreadsheet or tracker without approval.
