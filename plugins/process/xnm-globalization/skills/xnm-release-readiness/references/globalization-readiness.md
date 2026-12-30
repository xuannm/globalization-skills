# Languages and markets: what is known, and on what basis

Language and market are two things. German in Germany, Austria and Switzerland; a market with three languages; a language without a market.

## Basis of a statement
| Basis | For example |
|---|---|
| Standard | CLDR says: decimal comma, week begins on Monday. With version |
| Rule of the project | "we say du", with file and row |
| Verified | somebody of this market, with name and date |
| Source | official page, with date |
| **Assumption** | everything an assistant concludes. Marked, and with the question that would settle it |

## Adding a language
1. Read the configuration: languages, markets, what is there for them.
2. `l10n_project.py add`, then `l10n_locale.py profile <tag> --out profile.csv`: what a standard knows is filled in, the rest is open.
3. Propose the open points (address, politeness, capitals, marks, words that stay in English), each as PROPOSED with a reason. Another session checks them without seeing the reasons.
4. `l10n_locale.py samples <tag>`: numbers, dates, money, one number for each plural form. Try them in the product, and in five real texts.
5. Put the rows into the sheet Languages of the project, after a yes, as drafts (`xnm-project-knowledge`).
6. Say what is not known. A draft translation does not wait for it.

| State | Needs |
|---|---|
| `GENERATED` | the script ran |
| `PROVISIONAL` | the open points have proposals |
| `AI_REVIEWED` | another session checked them, findings settled |
| `VALIDATED` | samples right in the product, a person who knows the language looked at real texts |
| `PROJECT_APPROVED` | the project said so: name, date |

A state is never reached by time or by use.

## Questions for a market
For what people expect, with basis and test: xnm-market-culture. The short list here is for a first look.
What the standard says about a country: `l10n_market.py show`. The rest is asked:
How people are addressed, and by whom · directness in errors, thanks, warnings · order and form of names, titles · addresses, postcodes, telephone · money: position, decimals, which currency · measures in daily life · first day of the week, holidays, seasons · colours, hands, animals, religious signs, flags, maps · people, clothes, food in pictures · symbols that mean something else · humour, proverbs, references to films or sport: write anew instead of translating · what stands from right to left, and what never turns (numbers, players, clocks, vehicles, places in the world) · payments and forms people expect.

Do not write "people in X like ...". Write what is unusual, uncertain or known, with its basis. What the law asks for goes to the people responsible, with the official source if one was read.

## Readiness
`readiness.json`: `{"rows": [{"market": "DE", "locale": "de-DE", "linguistic": {"state": "done", "evidence": "run-de"}, "cultural": {"state": "in work"}, ..., "open": ["..."]}]}`. Parts: linguistic, terminology, formatting, cultural, visual, technical, domain. States: not started, in work, done, blocked, not needed. The table says "ready" for nobody; the last row says what is left, or that the people who release can decide.
