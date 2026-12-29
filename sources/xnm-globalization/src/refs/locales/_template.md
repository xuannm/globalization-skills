# Template for a new locale pack

Copy this file to `<locale>.md` (BCP 47 code, for example `de-DE.md`) and fill in each section. xnm-terminology-manager builds the locale pack at the preparation step; when it is missing, xnm-translation builds it first. A new pack says in its first line that it is provisional. The user accepts it before the first batch, every line without a source is marked as an assumption, and no translation made with it gets a status above `CHECKED` until a person who knows the locale has confirmed the pack. Without any pack nothing is translated in the four-step route, and xnm-translation-qa records the checks that need a pack as `NOT_CHECKED`.

## Form of address and sentence form
Person used to address the user. Verb form for buttons and commands, for states, for titles and labels, for instructions in warnings. How to handle one source string used for both a button and a state.

## Spelling and punctuation
Spacing around punctuation, quotation marks, apostrophes, capitalization rules, final full stop.

## Numbers, units, time
Decimal separator, thousands separator, space between number and unit, unit system, 12/24-hour clock, date format.

## Wording
Regional variants to avoid, order of preference for terminology sources, policy on loanwords.

## Points easily missed when translating into this language
Gender and number agreement, case, variable position, plurals per CLDR, writing direction, word breaking, typical length compared with the source.

## What the QA script applies for this locale
`scripts/qa_check.py` has punctuation rules for fr-FR and fr-CA, and two for vi-VN. A project can declare rules for any other locale (`l10n_project.py rules`): decimal separator, plural categories, spacing before marks, writing system, words to avoid. Beyond these it checks variables, tags, numbers, units, length, terminology, the decimal separator and the ICU plural branches of CLDR, and warns when the target equals the source. The punctuation rules of a new locale must be checked by the reviewer against this pack, and recorded as `NOT_CHECKED` if they were not.
