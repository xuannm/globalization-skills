---
name: xnm-change-detection
description: "Compare two versions of Figma files, functional specs, glossaries, copy or translation files and work out what must be retranslated and retested. Use after a new design or spec drop, or for 'what changed' and 'what do we need to redo'. Not for judging the quality of the new text (xnm-translation-qa)."
user-invocable: false
---

## What is needed

- Two identified baselines are needed, or a change log with grounds.
- With only one, record a baseline and state that no comparison is possible yet.
- Join by ID and position, and confirm a rename before treating it as a deletion.
- Distinguish added, removed, moved, text, behavior, locale rule, term, layout, voice slot, unchanged.
- Do not conclude a deletion while part of the source is still unread.

## How to classify a change

- A logic change, even with identical wording, reopens the intent and the related locales.
- A change of font or container only reruns the UI check.
- A terminology change is searched by concept and variant; `scripts/l10n_memory.py affected` lists the entries of the memory it touches.
- When terms, voice, tone, limits or languages changed in the files of the project: `python scripts/l10n_impact.py change <old file> <new file> strings.csv translations.csv --out impact.csv`. The backup beside the file is the old one. Only what is touched is listed, with action, check to repeat, priority, and whether an approval has to be asked for again.
- With a record of the project, `python scripts/l10n_state.py impact state.db strings.csv --project P --report Impact.xlsx` says for each translation which of eight checks no longer holds: a narrower part asks for a picture, not for a translation; a new word of the glossary is searched in all texts. First time: `record`. Nothing changes without `--apply`.
- What is not in the list stays as it is. Never translate everything again because one word changed.
- Keep earlier approval evidence as history.
- Output Diff, Impact by ID × locale × channel, Recheck, the new Baseline and what remains unverified.

## A word or its meaning changes: what people get
The list of touched texts is the working, not the answer. The answer is what each person can start with.
- **A swap of the word is tested on every text first:** still true under the new meaning, still grammatical in each language, still told apart from other uses of the word? Say at the top whether it may run, and stop it today if not. Count what the change does (how many people, rows, prices fall on the other side): that number decides more than the wording.
- **While an older release is in use,** a text that is right only in the new one gets a key of its own and the old key keeps its text until the old release ends. Mails, help, reports and texts from the server reach both: one text true for both, or one for each.
- **Three groups, never mixed:** ready now; waits for a decision (which, by whom, until when); stays, with the reason in two words. A text that becomes false in every case is rewritten now, with what is open left out of it.
- **Each brief can be sent as it is:** one table with key, text today, new text, what it means where it stands, limit. The keys are the same for developers and translators. One draft for a text, for the way you advise; not A and B side by side. What nobody has decided is never written there as a fact, nor left to the translator.
- **The term list first,** its rows written out: word, meaning, not for what, in each language. Then translation, then a second reader, then a day in reserve; the dates are checked against each other.
- Only these files were searched: name the other places where the word will stand (help, store, mails, print, support).

## Output

With a project file, `scripts/l10n_project.py work` lists for every language which strings are new, changed or missing, and its numbers add up to all strings.

Columns of Diff and Impact are in references/schemas.md. `ChangeClass` follows references/workflow.md.
