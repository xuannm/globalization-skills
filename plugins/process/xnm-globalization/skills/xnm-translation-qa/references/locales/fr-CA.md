# fr-CA locale pack (Canada)

Records only the differences from `fr-FR.md`. Everything not mentioned here applies as in fr-FR. Do not inherit translations or approval status from fr-FR: translate and check separately.

## Punctuation
Following the spacing table of the Office québécois de la langue française:
- No space before `; ! ?`.
- No-break space before `:` (except numeric times such as `13:52`), and inside `« »`.
- No-break space between a number and `%`, and between a number and a unit.

## Numbers, units, time
- The decimal separator is a comma; the thousands separator is a no-break space.
- Metric units for speed, distance and temperature. Tyre pressure and some other values may use different units in this market; follow the spec and never convert on your own.
- 24-hour clock as `14 h 30` in running text; on screen, follow the project guidelines.
- Currency: number first, symbol after, with a no-break space: `49 990 $`.

## Wording
- Product terminology in Canada often differs from France. Do not reuse the fr-FR Terms; run xnm-competitor-benchmark with the brands' `.ca` sources and build separate Terms.
- Prefer a French word over an English loanword, even where France uses the loanword: `courriel`, `stationnement`, `fin de semaine`.
- Address the user as vous, as in fr-FR.

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| a word taken from English | Sauver les changements | Enregistrer les modifications |
| canceller for annuler | Canceller la commande | Annuler la commande |
| "on" as sur | Vous êtes sur l’appel | Vous êtes en communication |
| adresser un problème | Nous adressons ce problème. | Nous nous occupons de ce problème. |

The other signs stand in `fr-FR.md` and hold here too. English is near in Canada, so words copied from it are the first thing to look for. Basis: [J]. A sign is a place to look, no fault by itself.

## What the QA script applies for this locale
`scripts/qa_check.py` with `locale="fr-CA"`: flags and removes a space before `; ! ?`; requires a no-break space before `:`, inside `« »`, and between number and unit; does not warn about Canadian wording.
