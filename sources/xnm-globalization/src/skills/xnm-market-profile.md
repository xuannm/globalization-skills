---
name: xnm-market-profile
description: "Choose the markets of a product and see what holds in each: any country of the world, a ready group such as the European Union or Southeast Asia, or markets and groups of your own; languages, currency, units, week, clock, digits, and rules the team adds. Compares markets side by side. Use for we sell in these countries, add India, set up our own region, what is different in Saudi Arabia, change a rule for one market. Not for what people there expect (use xnm-market-culture), what is still to do before a market opens (use xnm-market-launch), languages and their open translations (use xnm-localization-project), or the design of screens (use xnm-global-ui)."
user-invocable: false
---

## Two layers, never mixed
| Layer | Holds | Who changes it |
|---|---|---|
| Shipped, `references/markets.json` | what a public standard says about 257 countries and areas, 13 groups to start from, a few questions with an official source | a newer version of this skill |
| The project's own table | which markets it is in, its own groups and markets, its own rules and proofs | the team only |

The table of the team lies over the shipped layer and holds only what differs, so an update never overwrites a decision. No market is preset, and no group is a recommendation: ask nobody to follow the groups. Take the markets from the request or from the project's files. If neither names one, ask once which markets, and offer to start from countries, a group, or an own list.

## Work
1. `python scripts/l10n_market.py start "European Union, IN, Quebec=CA" --out Markets.csv` makes the table (`.csv` or `.xlsx`). `list asia` shows known names. `add` puts more markets into a new file and leaves every line as it was.
2. Lines of the team: Market, Rule, Value, and where it comes from in Evidence.

| Wish | Line |
|---|---|
| In use, or not | Market `DE`, Enabled `yes`; `no` leaves a country out of its group |
| A rule for all, for a group, for one market | Market `*`, `European Union` or `DE`; the nearer one wins |
| A group of your own, or a shipped one changed | Market `North`, Rule `Includes`, Value `SE, NO, DK` |
| A market that is no country | Market `Quebec`, Rule `Based on`, Value `CA` |
| Only for one language there | Locale `fr-CA` |
| A rule nobody may override below | Locked `yes` |
| Any rule the standard does not know | your own word under Rule, such as `Opening hours` |

3. `check Markets.csv`: names nobody knows, contradictions, lines without a source. A contradiction is put to the team, never settled in silence.
4. `show SA --mine Markets.csv` says what holds, and for each line where it comes from and what it replaced. `compare DE SA IN --mine Markets.csv` shows only what differs.

The table can be a sheet `Markets` in the workbook of the project (`xnm-project-knowledge`). Without Python: keep the same columns, read the shipped file by hand, and say that nothing was checked by script.

## Limits
- The standard says what is official and usual, not what your customers prefer or what the law asks. A language that is official somewhere is not thereby one you have to offer.
- Say for each statement whether it comes from the standard, the team, a source with date, or is an assumption. Write no "people there like ...": what people expect is found out with xnm-market-culture.
- Laws: the shipped notes are questions for the people responsible, with source and date of reading. No note for a market means that none was read, not that nothing applies.

## Answer
The markets that are in, what differs between them and matters for this request, what the team has to decide, and the file that was written. One next step.
