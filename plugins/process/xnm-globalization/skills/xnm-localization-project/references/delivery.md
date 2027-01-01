# What is translated, files for developers, changes, large jobs

Use the part the request needs. A short text needs none of it.

## What stays as it is
`python scripts/l10n_policy.py classify strings.csv --project P --locale de-DE --out policy.csv` gives each text a class with its reason: translate, keep, keep a part, binding words, form of a number, adapt freely, needs context, needs an answer. The project decides on its sheet Translation policy (one text by code or by words, a part of a text, a kind of content); the script adds only what can be seen: variables, tags, addresses, codes, numbers. A name nobody has listed is not recognised.
- Locked texts never reach a translator, locked parts are named to them, and a translated name is a fault.
- Policy against glossary, two policies, or an earlier translation of what is locked now: a question with the texts it touches, never a choice by the script.
- Class and risk are two things.

## Texts that belong together
`l10n_flow.py review strings.csv translations.csv --project P --out consistency.csv` compares button and message, command and state, start and stop, short and long, display and voice, inside one language. Relations come from the sheet Relations, the design and codes; those guessed from words are marked. Another part, display or concept is a reason to differ and is named. `pack` puts each flow in order for a session that reads it from beginning to end; only that finds a break in tone or sense.

## Files for developers
| Step | Command |
|---|---|
| Take the texts out | `l10n_files.py take values/strings.xml --locale vi --out strings.csv` |
| Put translations back into a new file | `l10n_files.py give values/strings.xml translations.csv --locale vi --out out/values-vi/strings.xml` |
| All languages with report | `l10n_files.py package app_en.arb translations.csv --locales all --project P --out delivery` |
| Do two files say the same, also in two forms | `l10n_files.py same en.json values/strings.xml`; for a target language its two files. Names of keys that differ: `--keys keys.csv` with From and To |
| From Excel to another form | `take Texts.xlsx`, translate, then `give` into the developers' own file of that form |

`l10n_files.py formats` says for each form what is carried and what is not. The original is never changed. Written are only texts with an allowed status, and only if variables, tags and plural forms hold; the rest stands in `mapping.csv` with its reason. Half a plural or half a list is not written. A form is not made up: without a file of the developers in Qt TS there is no Qt TS, ask for it.

## Something has changed
`l10n_state.py record` keeps for each translation what it was made from; `impact` says after a change what has to be looked at again, for each of eight checks apart. Another width asks for a picture, not for a translation. A word that is new in the glossary is searched in all texts. What was never recorded counts as not checked. `release` lists what may go out and what stands in the way.

## Large jobs
Above about 150 texts: `l10n_batch.py plan job.db strings.csv --locales all --project P`, then for each batch `next`, a run as in rounds.md, `take`. Screens stay together, and words settled in one batch are told to the next. After a stop `resume`: done stays done. A wrong answer fails for its own text only, three times at most. `status` keeps translated, checked and approved apart; `export` writes a second file with everything that is open. Never put a whole large workbook into one conversation.

`job.db` and `state.db` belong to one project and stay in its folder.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
