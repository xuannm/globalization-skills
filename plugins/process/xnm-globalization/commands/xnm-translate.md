---
description: "Translate texts, or check a translation against its source and the design."
argument-hint: "[texts or file* · languages* · design link]"
---

Material: $ARGUMENTS

Needs: texts or file* · languages* · design link. A part missing, or "help": "Help with a form" in `references/discovery.md` of `xnm-glob`.

Translate: a few texts `xnm-translation`; a file, several languages or texts with consequences first `xnm-localization-project`, then `xnm-translation` and `xnm-translation-qa`. Check what is there: `xnm-translation-check` against the design, `xnm-translation-qa` for the meaning. Glossary and voice: `xnm-project-knowledge`.

1. Keep IDs, variables, order and approved translations.
2. Return the texts, or one row for each fault: text, problem, evidence, proposal. What does not fit its place gets a shorter wording first.
3. Say which checks ran, which did not, and what a native speaker has to confirm.

Close with one next step, as a sentence the user can send back, for example "Check these translations against the design."

Reply in the user's language. Never overwrite the original file.
