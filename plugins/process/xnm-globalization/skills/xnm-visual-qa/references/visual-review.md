# The page for looking through translations

One HTML file for the designer: each screen beside the original, language by language, with numbered marks where a text does not fit, is doubtful, has versions to choose from, or is missing. It opens by double click, needs no server and no account, loads nothing and sends nothing.

```
python scripts/review_page.py labels --out labels.json
python scripts/review_page.py make translations.csv --context context.csv --design design.json --findings visual.csv --findings review_queue.csv --options options.csv --labels labels.json --out review.html
python scripts/l10n_options.py take translations.csv decisions.csv --options options.csv --out translations-2.csv
```

## Before making it
1. **What the screens are drawn from.** Best: `design.json`, the structure of the design (`scripts/figma_context.py` says how it is read; no picture is exported). `context.csv` then needs `Node_ID`. Else pictures the user supplies, in a table `Screen, Locale, File`. Else the texts alone, grouped by screen. The page says for each column which of the three it is.
2. **A literal meaning for each translation** (`Back_EN`), in a language the reader knows. Without it nobody who does not speak the language can judge, and the script counts those rows.
3. **What was found so far:** any table with `Key`, `Locale` and a finding. For a table without `Locale` write `open.csv@de-DE`.
4. **The words of the page** in the language of the reader: fill `labels.json` once for the project. Keep the names and each `{}`.
5. Up to about 30 screens in one file; more in several, by flow (`--screens "Cart|Payment"`).

## What the reader can do
- Overview first: which screen has marks in which language. Then one screen a page, no long scrolling; Page Up and Page Down turn the pages.
- Select a mark or any text: original, translation, literal meaning, what was found, versions with their reasons.
- Try a version: it stands in the drawing at once and is measured again.
- Decide: leave, take a version, ask for a change, ask somebody who knows the language, with a comment. `Save decisions` writes `decisions.csv`; the browser keeps a copy meanwhile, where it allows that.
- `Print or PDF`: landscape pages, two languages a page beside the original, with meaning and finding under each screen.

## What it proves
| Column says | Evidence |
|---|---|
| Drawn from design data | `RENDERED_FROM_EXPORT`, measured in the browser of the reader. With the font of the design on that computer it is close; without it widths can differ, and the page says so. Icons, pictures and effects are missing or grey |
| Picture you supplied | one state on one device; nothing is measured |
| Text only | nothing about fit |

- Never `PASS` in FitMatrix because of this page. No mark means that nothing was found, not that the text is right.
- A finding of the design tool or of the running product (references/figma-fit.md) weighs more than the drawing.
- Where the original does not fit either, it is a question for design.
- The file holds the texts of the project. It stays with the user, who decides whom to give it to. Do not upload it.

## When it cannot be made
No Python: give the overview and the marked texts as a table (`Screen, Locale, Text, Literal meaning, Found, Versions`), and say that nobody looked at the screens.

## Afterwards
Read `decisions.csv` back with `take`. `change` and `ask` become open rows with their comment. Changed words go through their checks again. Then make the page anew: old decisions about words that have changed since are not taken over.
