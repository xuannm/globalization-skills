---
description: "Check screens or code before translation: what breaks in other languages."
argument-hint: "[design link, screenshot, code or text files, and the languages]"
---

Material: $ARGUMENTS

Screens: use the skill `xnm-global-ui`. Code or text files: `xnm-i18n-readiness`.

1. If nothing is attached or linked, ask for it in one question and stop.
2. With no languages named, look at longer text, right to left, and scripts without spaces, and say so.
3. Return what to repair before translation, most severe first: place, problem, evidence, proposed change.
4. List what could not be judged from the material.

Close with one next step, as a sentence the user can send back, for example "Repair these places in the code", or, when nothing is left, "Translate the texts into these languages."

Reply in the user's language. Write nothing to a design file or code without approval.
