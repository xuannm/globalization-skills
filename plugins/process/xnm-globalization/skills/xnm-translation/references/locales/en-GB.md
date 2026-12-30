# en-GB locale pack (United Kingdom)

Holds what differs from `en-US.md`; everything not named here applies as there. Translations and approval are not inherited. Meaning of the marks: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** GOV.UK style guide A to Z, https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/style-guides/a-to-z-style-guide/ (read December 2026). It is written for public services: a consumer product may be less strict.

## Form of address and sentence form
- `Sign in`, not `log in`, for the call to action; and no `login` as a noun. [G]
- `please` is usually left out. [G] In a request that costs the reader something it may stay. [J]
- GOV.UK avoids negative contractions (`cannot`, `do not`), because the "not" is easily overlooked. [G] Follow this in warnings and errors; elsewhere the project decides. [J]

## By kind of text
| Kind | Meant | Good | Weak | Why |
|---|---|---|---|---|
| Button | cancel the booking | Cancel booking | Cancelling | bare verb |
| State | booking was called off | Cancelled | Canceled | British spelling doubles the l [L] |
| Error | date is missing | Enter a date of birth | Please enter a valid date of birth! | says what to do, no please, no exclamation mark |
| Warning | cannot go back | You cannot undo this | You can't undo this! | the "not" stays visible [G] |
| Form help | how to write the date | For example, 27 3 1985 | MM/DD/YYYY | day first [C] |
| Notification | parcel | Your order has been dispatched; Your order is on its way | Your order has shipped | "shipped" is understood but sounds American [J] |

## Spelling and punctuation
- British spelling: `colour`, `centre`, `cancelled`, `licence` (noun) and `license` (verb), `organise`. [G for -ise, L for the rest] `-ize` is also British (Oxford), but one of the two throughout. [L]
- Sentence case, also in titles. [G]
- Quotation marks: ‘ ’ for names of buttons and unusual terms, “ ” for what somebody said. [G] A full stop stands inside only when it belongs to the quotation. [L]
- List without a comma before "and": `A, B and C`. [C] No full stops in abbreviations: `BBC`. [G]

## Numbers, units, time
- `1,234,567.5`, `80%`, `£1,250.00`. [C] Whole pounds without decimals in text: `£75`. [G]
- Day first: `21/12/2026`, `21 December 2026`, no `21st`, no comma before the year. [C, G]
- CLDR writes `14:30` [C]; GOV.UK writes `2:30pm` [G]. One of them for the project.
- Ranges in running text with "to": `10am to 11am`, `500 to 900`. [G]
- Distances and speeds on roads are in miles; most other things are metric. Never convert on your own; ask. [L]

## Wording
`postcode`, `mobile`, `basket`, `lift`, `flat`, `autumn`, `car park`, not zip code, cell phone, cart, elevator, apartment, fall, parking lot. [L; `basket` against `cart` J]

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| the English of the US pack, unchanged | Your file has been successfully saved. | File saved |
| "actual" for "current" [L] | See the actual version | See the current version |
| "until" for "by" [L] | Pay until Friday to avoid a fee. | Pay by Friday to avoid a fee. |
| "make a photo" [L] | Make a photo of your card | Take a photo of your card |
| a US date inside a UK sentence [L] | Closed on December 25th, 2026 | Closed on 25 December 2026 |

The other signs stand in `en-US.md` and hold here too. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Ask a native speaker
Politeness in errors and requests; whether an American phrase in the source should stay for a worldwide brand.

## What the scripts apply for this locale
As for en-US, and American spelling of common words in place of British.
