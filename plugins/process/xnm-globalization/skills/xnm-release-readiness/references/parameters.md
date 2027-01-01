# What a request can carry

Every part may be said in a sentence, given as `name=value`, or stand in the project's workbook (sheet Project). A sentence in the request goes before the workbook, the workbook before the usual value. Nothing here names a product or a fixed list of languages.

```
/xnm-translate Texts.xlsx to="vi_Vietnamese, fr_CA (French Canada), hr" project=Project-Config.xlsx check=high out=android
"Translate Texts.xlsx into Dutch, Finnish and Uzbek, only what is new, check everything in full"
```

| Parameter | Values | Without it |
|---|---|---|
| `from` | any language | the column marked Final or Source, the project, then the question |
| `to` | a list in any form: `hr`, `hr-HR`, `Croatian`, `hr_Croatian`, `fr_CA (French Canada)`; `all` for those of the project | asked once |
| `project` | the workbook or folder of the project | general rules; the answer says what was assumed |
| `only` | `new`, `changed`, `failed`, a feature, a screen, codes | everything that is open |
| `keep` | `approved` | always so; an approved text changes only on request, and then loses the approval |
| `check` | `adaptive`, `standard`, `high`, `quick` | asked once (`depth.md` of `xnm-glob`); nobody to ask: `standard`, for risky texts `high`, see rounds.md |
| `address` | how people are addressed, for each language: `de=Sie, fr=vous` | the project; otherwise asked with the rest for a file or several languages; for a few strings one form for all, named in the answer |
| `out` | `xlsx`, `csv`, `json`, `android`, `qt`, `xliff`, `arb`, `strings`, `xcstrings`, `po`, `yaml`, `resx` | the form the texts came in |
| `status` | which texts may go into a file: `APPROVED`, `AI_CHECKED` | both; blocked and unchecked ones are listed, never written |
| `size` | texts in a batch | 60 |

1. Read the parameters and repeat them in one line. What is missing, cannot be found and would change the result is asked all together, however many questions, each with choices; wait for the answer. Nothing open: go on.
2. A language name nobody knows stops that language and is named. It is never left out in silence, and the others go on.
3. A word behind the name in brackets is a remark: `en_English (Final)` is the finished original the others come from. `(Final)` on a translation is no approval by a person.
4. A name without a region stays without one: `es`, `pt`, `ar`. Ask for the region only where it changes the text.

## What is known about a language
`references/languages.json` holds short general guidance in layers (all languages, language, script, region) for ar, de, en, es, fa, fi, fr, fr-CA, he, hi, hr, id, it, ja, ko, nl, pl, pt, ru, sl, th, tr, ur, uz, vi, zh. `python scripts/l10n_language.py show hr` prints what holds and where from; `look translations.csv` lists places to look at. RULE: a breach is a fault. ADVICE: a reason to look. Basis: STANDARD, GUIDE or ASSISTANT; **no speaker has confirmed any line**. The locale packs in the translation skills go further for eighteen locales. The project's sheet Languages goes before all of it, and a locked line of the brand before a narrower one.

Any other language works as well: `l10n_language.py add sw-KE --out Languages.csv` gives a table of proposals to correct, in Excel, without a change of code. Drafts never wait for it; say that the language is not described.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
