# Working with other tools and libraries

A request is a file. Whoever writes it does not need this library, and this library does not need to know the sender.

## Contracts
| Contract | Holds |
| --- | --- |
| [localization-request/1](../contracts/localization-request.schema.json) | texts, languages, context, limits, facts of a field |
| [localization-result/1](../contracts/localization-result.schema.json) | what became of each text in each language, with a count |
| [localization-context/1](../contracts/localization-context.schema.json) | product, audience, tone, documents |
| [locale-profile/1](../contracts/locale-profile.schema.json) | rules for one language in one project |
| [terminology/1](../contracts/terminology.schema.json) | terms by concept, language and use |
| [translation-memory/1](../contracts/translation-memory.schema.json) | earlier translations of one project |
| [translation-qa-report/1](../contracts/translation-qa-report.schema.json) | findings, which of them are confirmed defects, and which checks really ran |
| [localization-release/1](../contracts/localization-release.schema.json) | where each language stands |

- The number changes only when readers would break. A reader refuses a number it does not know.
- Fields that are not known are kept and returned. `extensions` is free for the sender.
- `domain_context` holds facts of a field. They help to understand a text; nobody here judges whether the rules of the field are met. The result says `domain_validation: required` for such texts.

## An example
```json
{"contract": "localization-request/1", "project_id": "garden", "source_locale": "en-US",
 "target_locales": ["vi-VN", "de-DE"], "domain": "home",
 "strings": [{"string_id": "pump.off", "source_text": "Pump off", "risk": "2",
   "context": {"role": "state", "screen": "Watering"},
   "domain_context": {"reported_by_device": true}}]}
```
```
python l10n_contract.py check request.json
python l10n_contract.py strings request.json --out strings.csv
python l10n_contract.py result request.json translations.csv --out result.json
python l10n_contract.py compare request.json result.json
```
The table and back is without loss. The tables of the former handoff (`Key, Target` and so on) are read as before; new files use `Source_Text` with `Source_Locale` where `EN` stood.

## Who does what
```mermaid
flowchart TD
  F["Files of your project"] --> W["A design library: writes texts<br/>with your voice"]
  F --> L["This library: terms, translation,<br/>checks, languages"]
  F --> V["Any other tool or team:<br/>its words, its rules"]
  W -- "request" --> L
  L -- "result" --> W
  V -- "request with facts of the field" --> L
  L -- "result, field not judged" --> V
```

All read the same files of your project and none needs another. This library knows neither of the others.

## With and without
```mermaid
flowchart TD
  D["A design library has texts"] --> Q{"Is this library installed"}
  Q -- "yes" --> L["Translation and checks here,<br/>result back"]
  Q -- "no" --> F["A request file is ready,<br/>nothing is called translated or checked"]
  L --> V["Whoever owns the rules of a field judges them"]
```

How a companion finds out: it looks whether the skill `xnm-localization-project` can be loaded. A name in a list is no proof.

## A part of a larger job
Texts travel as `localization-request/1`. When a job has other parts too, or its results have to become one answer, two small forms go around it: `handoff/1` for what is asked and `handoff-result/1` for what came of it. They are explained, with an example each, in [working with other installed libraries](../plugins/process/xnm-globalization/skills/xnm-glob/references/together.md).
```
python together.py check handover.json
python together.py join handover.json result-1.json result-2.json --markdown
```

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
