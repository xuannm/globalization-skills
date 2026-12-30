---
name: xnm-localization-project
description: "Set up a localization project and keep its languages: choose the source language, add, switch off, remove or change target languages, see what is left to translate for each, reuse earlier translations, and take in or hand out files between teams and resource files for developers (Excel, Android, Qt TS, XLIFF, JSON and others); go on with a large job. Use for add Polish, do not translate product names, only these languages, what is missing in German, or export for the developers. Not for producing translations (use xnm-translation), judging them (use xnm-translation-qa), choosing or comparing markets (use xnm-market-profile), the next step of a running batch (use xnm-glob) or a workbook of terms, voice and languages kept by the team (use xnm-project-knowledge)."
user-invocable: false
---

## What it keeps
One file, `l10n-project.json`, in the workspace of the project: source language, target languages with their state, rules that the project declares, and a history. It is never stored in this library. Without Python, keep the same facts in a table and say that nothing was checked by script.

## Languages
Any language can be the source and any can be a target. There is no list of allowed ones.

| The user says | Do |
|---|---|
| "Translate into Vietnamese, German and Thai" | `python scripts/l10n_project.py init l10n-project.json --id <project> --source <language> --targets "vi-VN, de-DE, Thai"`. The source language comes from the material or the user, never by default |
| "Add Polish and Turkish" | `add`. What exists stays untouched. Then `work` for these two only |
| "Leave German out of this release" | `disable`: its translations stay, and it can come back with `enable` |
| "Take Spanish out" | `remove`: it leaves the project, its translations stay in the files. Deleting them is a step of its own and needs a clear yes |
| "Canadian French as well" | `add fr-CA`. Nothing approved for France counts for Canada; it is offered as a candidate |
| "Portuguese should be Brazilian Portuguese" | `add pt-BR`, `disable pt`. Earlier texts become candidates and are checked again. Never relabel them |
| "The source is Vietnamese from now on" | `source`. `work` lists every translation made from the old source |
| "What is missing?" | `work l10n-project.json strings.csv translations.csv`, then one line for each language |

- A name without a region ("German") stays without one. Ask for the region only when it changes the text: form of address, spelling, units, law.
- The language of an interface says nothing about country, units, currency or law. Those are separate decisions.
- Say for a new language what is there and what is not: `show l10n-project.json pl`. Six points stand apart: recognised, guidance, automatic checks, measured, confirmed by a native speaker, approved for the project. A profile that was just written raises none of the last three.
- Rules for a language are data: `rules l10n-project.json pl rules.json` with decimal separator, plural categories, spacing before marks, writing system, words to avoid. Take them from CLDR or the project's guide and note the source. What nobody knows stays "not known", and its checks are reported as not made. A first profile from CLDR and samples to try: xnm-i18n-readiness.
- When the team keeps languages and markets in its own workbook, that file leads; `l10n-project.json` follows it (xnm-project-knowledge).

## Earlier translations
`python scripts/l10n_memory.py find tm.csv strings.csv --project <id> --locale vi-VN` says for each string: use, check again, candidate, similar, conflict or none. The same words are not enough; role, channel, concept and condition have to agree. The memory of another project is never read. After terms changed: `affected`.

## Files between teams
A request can come from any tool or library as a JSON file with the field `contract`; a spreadsheet does as well. Contracts: `references/contracts/`.

| Task | Command |
|---|---|
| Look at an incoming file | `python scripts/l10n_contract.py check request.json` |
| Request to the table of the project | `strings request.json` |
| Table to a request | `request context.csv --id <project> --source en-US --targets vi-VN,de-DE` |
| Hand back the result | `result request.json translations.csv`, then `compare request.json result.json` |
| Nested resource files | `nested en.json`; back with `nested translations.csv --locale de-DE --like en.json` |

- Unknown fields and `domain_context` are kept and returned. Whether the rules of a field are met is decided by whoever sent the request.
- The original file is never overwritten. A string that is blocked or missing is named in the result, not left out.
- One workbook for people: `scripts/export_xlsx.py`. Cells are text, so nothing in a string is run as a formula.

## Files, large jobs, what stays untranslated
| The user says | Do (references/delivery.md) |
|---|---|
| "Export the XML for Android", "from Excel to Qt TS", "import this XLIFF, what is open?" | `scripts/l10n_files.py take`, `give`, `package`, always into new files |
| "Do not translate product names and error codes" | the sheet Translation policy, then `scripts/l10n_policy.py classify` |
| "Go on with yesterday's batch", "only the ones that failed" | `scripts/l10n_batch.py resume`, `status`, `again` |
| "Add Korean and Thai", "a profile for Japanese" | `add` as above; `scripts/l10n_language.py show ja`, `add ja --out Languages.csv` |

Languages may be written as in the headings of a team: `vi_Vietnamese`, `fr_CA (French Canada)`, `en_English (Final)`; references/parameters.md.

## Answer
What changed or what is there, one line for each language with numbers that add up, then the next step. Name what could not be checked.
