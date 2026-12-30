# en-US locale pack (United States)

Meaning of the marks [C] [S] [G] [L] [J] and which status is possible: `_template.md`. Confirmed by a person: none.
**[C]** CLDR 48, formatted by ICU 78. **[G]** Apple Human Interface Guidelines, Writing, https://developer.apple.com/design/human-interface-guidelines/writing (read December 2026).

## Form of address and sentence form
- Speak to **you**. Avoid "we" for the product: say what happened, not who feels sorry. [G]
- Buttons: a verb that names the outcome, `Send`, `Delete photo`. Not `Yes`, `OK` where the outcome can be named. [G for the verb, J for the rest]
- States: adjective or participle without a verb: `Off`, `Connected`, `Saved`. [J]
- `your` only where whose it is matters. [G]
- Contractions (`can't`, `you're`) fit an everyday product; keep `cannot` and `do not` in legal text and warnings where the "not" must be seen. [J]

## By kind of text
| Kind | Meant | Good | Weak | Why |
|---|---|---|---|---|
| Button | keep the changes | Save changes | Saving; Change save | a command is a bare verb, the object follows |
| State | is switched off | Off | Turn off; Was turned off | reads as a button; a label needs no sentence |
| Progress | copy is on its way | Downloading… | Is being downloaded | -ing form alone is the usual label |
| Error | did not save, no network | Couldn't save your changes. Check your connection and try again. | Oops! Save is failed. | say what happened and what helps, no blame, no "oops" [G] |
| Warning | deletion is final | This deletes your account and all its files. You can't undo this. | Your account will be deleted permanently forever. | the consequence stands in plain words |
| Form help | length of a password | Use at least 8 characters | The password must to have minimum 8 characters | tells what to do; "must" takes no "to" |
| Question | before deleting | Delete 3 photos? | Do you really want to delete the 3 photo? | short; the plural has its s |
| Notification | parcel has left | Your order has shipped | Your order was sent successfully | "successfully" adds nothing |

## Spelling and punctuation
- American spelling: `color`, `organize`, `center`, `canceled`, `license` (noun and verb). [L]
- Sentence case or title case, one of them for each kind of element throughout. [G] Without a guideline: sentence case. [J]
- Double quotation marks “ ”, a period or comma stands inside them. [L] No full stop on labels, buttons and titles. [J]
- List with a comma before "and": `A, B, and C`. [C]
- Abbreviations are explained or avoided; no `e.g.` in the interface. [J]

## Numbers, units, time
- `1,234,567.5`, `80%`, `$1,250.00`, `21.5°C`, `21.5 kg`. [C]
- Date month first: `12/21/26`, `Dec 21, 2026`. [C] In a product used in several countries write the month as a word: `03/04` is read in two ways. [L]
- `2:30 PM`. [C] Never convert units or values on your own.

## Signs of a translated text
| Sign | Sounds translated | Written here |
|---|---|---|
| "successfully", "please", "kindly" everywhere [J] | Your file has been successfully saved. | File saved |
| a noun for the verb [J] | Perform the deletion of the photo | Delete the photo |
| an article missing or wrong [L] | Open Wi-Fi settings of phone. | Open the phone’s Wi-Fi settings. |
| present perfect with a past date [L] | The code has been sent yesterday. | The code was sent yesterday. |
| "allows to do" [L] | This option allows to change the name. | This option lets you change the name. |
| a plural that does not exist [L] | Download informations | Download information |
| the condition with its commas from elsewhere [J] | In case of you lose the connection, please retry. | If you lose the connection, try again. |
| "the" and "of" chains [J] | The change of the password of the account | Change the account password |

"Please" is right where the product asks a favour or is at fault. Basis: [J] except where marked. A sign is a place to look, no fault by itself.

## Points easily missed when translating into English
- The source may leave out the subject, number or tense (Vietnamese, Japanese, Korean, Chinese). English has to name them: take them from the context, or ask. Never invent an actor.
- Singular and plural differ, also after a variable: `{count, plural, one {# file} other {# files}}`. Never `file(s)`. Ordinals have four forms: 1st, 2nd, 3rd, 4th. [C]
- `a` or `an` depends on the sound after it: do not put an article before a variable. [L]
- One word is noun and verb: `Order`, `Record`, `Open`. Say which it is in the notes for other languages.
- English is mostly shorter than the source. A gap is no fault.

## Ask a native speaker
Tone of errors and notifications; contractions; whether one phrase is too informal for the brand.

## What the scripts apply for this locale
`l10n_language.py look`: "successfully", "kindly", a singular or plural that does not fit the number 1, `(s)`, British spelling of common words; `drift` finds two spellings in one language. Articles, tense and tone are read, not computed.
