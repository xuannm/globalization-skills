# Adding a language

Languages belong to your project. Nothing here has to be changed, and there is no list of allowed ones.

## In words
"Add Polish and Turkish." The assistant writes them into `l10n-project.json`, lists what is missing, and translates only that.

**Vietnamese:** "Thêm tiếng Nhật và tiếng Hàn, chỉ kiểm tra hai ngôn ngữ mới."

## The same with the script
```
python l10n_project.py init l10n-project.json --id garden --source en-US --targets "vi-VN, fr-FR, de-DE"
python l10n_project.py add l10n-project.json Polish Turkish
python l10n_project.py work l10n-project.json strings.csv translations.csv --only pl,tr
python l10n_project.py disable l10n-project.json German
python l10n_project.py enable l10n-project.json German
```
The numbers of `work` add up to all texts for every language, also for one that is switched off. This very sequence is a test: `test_l10n.py`, "the life of a project".

## What a new language has, and what not
Six points, each for itself. None follows from another.

| Point | Raised by |
| --- | --- |
| Recognised | A well-formed tag (BCP 47) of a language the script knows |
| Guidance | A pack for this very region, or one drafted for the project |
| Automatic checks | Always variables, numbers, units, length, terms; more with declared rules |
| Measured | A run with planted errors in this language |
| Confirmed by a native speaker | A person with a name |
| Approved for the project | The person responsible |

Writing a profile raises none of the last three. A result in French says nothing about Polish.

## Rules as data
```json
{"decimal": "comma", "plural": ["one", "few", "many"], "avoid": ["e-mail"]}
```
Save it as a file and hand it over: `python l10n_project.py rules l10n-project.json pl rules.json`. Known rules: `decimal`, `plural`, `ordinal`, `no_space_before`, `nbsp_before`, `script`, `avoid`, `forbidden_characters`. They are read as data and never run. Take them from CLDR or your guide, and note where from.

## Good to know
- `de` and `de-DE` are two entries. Without a region none is made up.
- `fr-FR` and `fr-CA`, or Simplified and Traditional Chinese, share no approval.
- `zh-TW` and `zh-Hant-TW` are the same written language; the second is not added.
- The language of the interface says nothing about country, units or currency.
- Changing the source language keeps everything and marks each translation for a new check.
- Removing a language takes it out of the project file. Its translations stay until you delete them.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
