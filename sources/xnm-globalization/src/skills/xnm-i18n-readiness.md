---
name: xnm-i18n-readiness
description: "Find what in the code and files stands in the way of other languages, before or beside the translation: fixed texts, sentences put together, plurals by hand, broken letters, right to left, formats, sorting, page language; and prepare what is known about a new language. Use for is our app ready for German, check the code for translation, which texts are hard coded, make a test language. Not for testing a build (xnm-functional-qa), repairing the code, architecture or checks in CI (xnm-i18n-engineering), whether a translation is right (xnm-translation-qa) or fits on a screen (xnm-visual-qa), rules for designing screens (xnm-global-ui), what is left before a market opens (xnm-market-launch) or the release of finished translations (xnm-release-readiness)."
user-invocable: false
---

## Two questions, kept apart
| Question | Looks at | Shows not |
|---|---|---|
| Can the product take other languages? | source code, text files | what happens while it runs |
| Is the text right for these people? | wording, examples, pictures, forms | what a market allows by law |

## The code and the text files
1. `python scripts/i18n_check.py code src/` gives signs with their lines: fixed texts, sentences from pieces, plurals by hand, fixed formats, capitals by code, left and right, sorting by code, text cut by units, days counted in hours, rules that let only English letters pass. It reads web, Android, Apple, Flutter, Qt, Java and Python. A sign is no fault: read the line, drop what is right, join what has one cause.
2. `python scripts/i18n_check.py texts en.json de.json --locale de`: missing and old keys, variables in every branch of a message, names of branches, plural forms this language needs, broken or split letters, direction marks.
   Built pages: `python scripts/i18n_check.py pages dist/ --base https://example.com` for the language of the page and the links between the languages.
3. `python scripts/i18n_check.py pseudo en.json --out en-XA.json`: a test language that is longer and stands in brackets. Load it into the product: text without brackets is fixed in the code, a missing last bracket is cut text. With `--rtl` for the other direction.
4. What needs the running product is listed as not checked: cut text, fallback, real formats, fonts; its test is xnm-functional-qa. A look into a spreadsheet or into code is never called a test of the product.

## Is it right for these people
`references/globalization-readiness.md` holds the questions: address, tone, names, addresses, telephone, money, units, symbols, pictures, holidays, reading direction. Every statement has its basis: a standard, a rule of the project, a person of this market, a source, or **an assumption to be checked there**. No people is described by habits. No rule of law without an official source and its date; without one it is a question for the people responsible.

## Languages and parts
A table by language: language, terms, formats, culture, look, technology, field, with evidence: `python scripts/l10n_locale.py matrix readiness.json --out matrix.csv`. Done counts only with evidence; culture and field only with a person. Whether a market can open asks more than that (store, payment, privacy, support): `xnm-market-launch`.

A new language: `python scripts/l10n_locale.py profile th-TH --out profile.csv` and `samples`, as described in `references/globalization-readiness.md`.

## Answer
First whether something stops the plan, and what. Then the points in the order of repair: cause, place, example, what to do. When the code is to be changed or kept clean with every change: `xnm-i18n-engineering`. Then what was not checked and what it needs.
