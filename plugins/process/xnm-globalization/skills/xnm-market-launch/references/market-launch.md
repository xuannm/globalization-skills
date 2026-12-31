# Before a market opens: questions for each topic

The questions are a start for any product [assumption from practice]. They ask, they do not claim that something is required. Drop what does not concern the product, add your own topics in the table of the project. Notes about single markets with source and date: `l10n_market.py show <market>`.

| Topic | Ask | Proof is, for example | Settled by |
|---|---|---|---|
| languages | Which languages are offered; which does the market expect or require; what happens with the others | decision with name and date | product owner; law: people responsible |
| formats | Number, date, clock, week, units, money, digits in the running product | record of samples | tester |
| function | Switching, input, formats, search, mail, payment in this language | results of functional QA with build and evidence | tester |
| interface | Longest texts, direction, fonts, text size | pictures of real screens | tester, designer |
| wording | Translated, checked, nothing old left | release status for this language; for warnings and consequences a test with readers (xnm-reader-test) | language reviewer |
| names | One name for each feature in all places; name looked at for this market | register of names | brand owner, person of the market |
| content | Pictures, symbols, examples, holidays; is something open that may harm somebody | `culture.csv` and `market-design.csv` (xnm-market-culture) and a remark of a person who knows the market. An open row that may harm is `blocked` | person of the market |
| store | Listing, pictures, age rating, address of support and of the privacy text, countries switched on | check of the listing, picture of the store page | who runs the store account |
| account | Which way to sign in works there: telephone codes, mail, other accounts; age; more than one user | test with a number of this market | tester |
| payment | Money, ways to pay, tax in the price, bill, refund, subscriptions | test payment, answer of finance | finance |
| privacy | Consent, privacy text in the language, export and deletion, where data lie | release with name and date | people responsible for privacy |
| access | Accessibility: which rules hold there; screen reader in this language | report | people responsible, tester |
| services | Does each service work there: maps, messages, voice, sign-in, updates; which functions are switched off, and do the texts say so | test in the market | technical owner |
| support | Language, hours, telephone, help pages, answers for the first questions | plan with a name | support |
| field | Rules of the industry of this product | release by the owner of the field | owner of the field |

## A listing in an app store
Fields and limits change. The numbers known to `store_check.py` carry the day on which they were read, and the pages they come from.
- App Store: name, subtitle, keywords, description, promotional text and what's new for each language; keywords are counted in bytes, so the same words in Arabic, Hindi or Thai need more. A keyword is longer than two characters; names of other apps and companies do not belong there. A privacy address is asked for. [Apple, App Store Connect help: App information; Platform version information. Read 2026-12-29]
- Google Play: name, short and full description; letters of full and half width count the same. [Google, Play Console help 9859152. Read 2026-12-29]
- Keywords are chosen anew for each market, not translated: people search with other words. Whether a word is searched for shows only in data of the store. [assumption from practice]
- The words of the listing are the words of the product: take feature names from the register. [assumption from practice]

## Several markets at once
Bring together what is the same for all, then list what differs. Order by what stops: blocked first, then what takes longest to get (reviews by people, contracts, tests on site). Do not give a date nobody has named.
