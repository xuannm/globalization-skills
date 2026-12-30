---
description: "Translate texts into one or more languages, with checks."
argument-hint: "[texts or file] to=vi,fr-CA,hr project=... check=adaptive out=android"
---

Material: $ARGUMENTS

A few harmless strings: use the skill `xnm-translation`, short route. A file, several languages or strings with consequences: use `xnm-localization-project` first, then `xnm-translation` and `xnm-translation-qa`.

1. Read the parameters: to (languages in any form, or all of the project), from, project, only, check, address, out, status; a plain sentence does as well. Ask in one message for all that is missing and would change the result, with choices, and wait.
2. Keep IDs, variables, order and approved translations.
3. Say which checks ran, in which session, and which did not. Never call a check independent that ran in this session.
4. Show open decisions apart, each with the question and who can answer it.

Close with one next step, as a sentence the user can send back, for example "Check these translations against the design."

Reply in the user's language. Never overwrite the original file.
