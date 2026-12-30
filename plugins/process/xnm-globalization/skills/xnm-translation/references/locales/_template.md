# Template for a new locale pack

Copy this file to `<locale>.md` (BCP 47 code, for example `pl-PL.md`) and fill in each section. xnm-terminology-manager builds the locale pack at the preparation step; when it is missing, xnm-translation builds it first. Without any pack nothing is translated in the four-step route, and xnm-translation-qa records the checks that need a pack as `NOT_CHECKED`.

## What each line rests on
Every line, or the table it stands in, carries a mark. The marks are the same in all packs that ship.

| Mark | Means | Needs a native speaker |
|---|---|---|
| **[C]** | CLDR, with its version | no |
| **[S]** | a published standard or official spelling rule, named in the head of the pack | no |
| **[G]** | a published style guide of a product team, named in the head. A convention, not a law: another team may decide otherwise | no; the project may choose differently |
| **[L]** | a plain rule of grammar or spelling, or the meaning of a word, that a grammar or dictionary of the language states. Written from general knowledge, no page was read | only when somebody disputes it |
| **[J]** | judgement: naturalness, tone, which of two correct wordings is usual | yes |

Examples are invented. Their grammar is [L], their choice of words is [J], unless a mark says otherwise.

## Using a pack nobody has confirmed
- [C], [S], [G] and [L] lines are applied without waiting for anybody. A breach of [C], [S] or [L] is a fault.
- [J] lines are applied too. Breaking one is at most a `Suggestion`, and the report names the [J] lines that decided a wording.
- Texts of Risk 2 and 3 may reach `AI_CHECKED` with such a pack when all their steps passed. Texts of **Risk 1 stay at `CHECKED`** until a person who knows the language has confirmed the pack or read these texts.
- A pack drafted for a project (this template filled in) is shown to the user before the first batch. Until the user has accepted it, nothing made with it gets a status above `CHECKED`.
- A line that a person has read and confirmed ends with **[confirmed]**, with name and date in the head of the pack. No assistant sets this mark.
- The project's approved glossary or writing guidelines win over every line of a pack.

## Form of address and sentence form
Person used to address the user. Verb form for buttons and commands, for states, for titles and labels, for instructions in warnings. How to handle one source string used for both a button and a state.

## By kind of text
A table: kind, source, good, weak, why. At least: button, state, progress, error, warning, form field and its help, question before an action, notification.

## Spelling and punctuation
Spacing around punctuation, quotation marks, apostrophes, capitalization rules, final full stop.

## Numbers, units, time
Decimal separator, thousands separator, space between number and unit, unit system, 12/24-hour clock, date format.

## Wording
Regional variants to avoid, order of preference for terminology sources, policy on loanwords.

## Signs of a translated text
What shows that the sentence was built in another language, and what a writer of this language would do. A table, at least six rows of the most frequent signs:

| Sign | Sounds translated | Written here |
|---|---|---|

Below it where the same words are right, so that nobody hunts for words. A sign is a place to look, no fault by itself; at most a `Suggestion`. The sentence in the second column is correct or nearly so: what is plainly wrong belongs under spelling or grammar.

## Points easily missed when translating into this language
Gender and number agreement, case, variable position, plurals per CLDR, writing direction, word breaking, typical length compared with the source.

## Ask a native speaker
Only the questions that stay open: the [J] lines that change many texts.

## What the scripts apply for this locale
`scripts/qa_check.py` has punctuation rules for fr-FR and fr-CA, and two for vi-VN. A project can declare rules for any other locale (`l10n_project.py rules`): decimal separator, plural categories, spacing before marks, writing system, words to avoid. Beyond these it checks variables, tags, numbers, units, length, terminology, the decimal separator and the ICU plural branches of CLDR, and warns when the target equals the source. `scripts/l10n_language.py look` finds breaches and signs of translation for the languages it knows. What neither finds is checked by the reviewer against this pack, and recorded as `NOT_CHECKED` if it was not.
