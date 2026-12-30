# Two or three versions to choose from

For an important text there is often more than one right translation, and which one fits is a decision about the product, not about grammar. Somebody who does not know the language can take it, if the versions are explained.

## For which texts
- What people see first or often: the main title, the main action, the name of a feature (names in several channels: xnm-feature-naming).
- Risk 1, where two right versions differ in urgency or directness.
- Where the tone is open: formal or familiar, warm or matter-of-fact.
- Where the full version does not fit and the short one says less.
- Where reviewers disagree and both are right.

Not for ordinary labels, not where the glossary has settled the word. As a rule at most ten texts for a language in one go: more questions get worse answers. Say which texts were chosen and why.

## The versions
1. Two or three that are **all right**: each keeps action, condition, negation, numbers and variables, and passes `scripts/qa_check.py`. Never add a weak one so that another looks better. If only one is right, hand it over and say so.
2. They differ in something the user can judge: tone, directness, length, what is stressed. A difference that only a speaker can judge (two equal synonyms) is no choice for the user: decide it, with the reason.
3. For risk 1, candidates A and B of the translation step are the natural versions, after their review.

## What stands with each version (`options.csv`)
| Column | Holds |
|---|---|
| `Literal` | what it says word for word, in the language **of the user**, also when it sounds odd. Not polished, not the source copied |
| `Literal_By` | who made it: `CROSS_MODEL`, `SAME_MODEL_ISOLATED`, `SAME_CONTEXT`, `PERSON` |
| `Differs` | what this one says or leaves out that the others do not |
| `Effect` | how it comes across to a reader there: polite, short, urgent, dated |
| `Basis` | term, locale pack, published text with its address, or `assumption` |
| `Recommended`, `Reason` | exactly one `yes`, with the reason in the terms of the product |

`Literal` is best written in a session that sees neither the source nor the other versions (references/handoff.md, blind mode): who knows what was meant reads it into the words. A close back translation shows more than a smooth one; the good practice for translated questionnaires says the same ([ISPOR, translation and cultural adaptation](https://baasis.nursing.unibas.ch/data/ISPOR-translation-guidelines.pdf)). Politeness, gender and region are often lost in it: they go into `Differs`.

`python scripts/l10n_options.py check options.csv --context context.csv --terms terms.csv` finds missing explanations, equal versions and broken variables. Show the table only when it has no fault.

## In an answer
> **Hold** (button, German). I recommend 1: it fits the button, and people know it from shops.
> 1. *Vormerken*: "note down for later". Short, matter-of-fact. Does not say that it is free of charge.
> 2. *Reservieren*: "reserve". Clear, sounds more binding.
>
> Is the renter already bound when they press it? If so, take 2.

End with one question about the product or its users, never about the language. On the review page the same versions can be tried in their place (xnm-visual-qa).

## After the choice
- `python scripts/l10n_options.py take translations.csv decisions.csv --options options.csv --out translations-2.csv` puts the words in. A row whose words change becomes `DRAFT`, and goes through its checks again.
- A choice is **no approval of the language**. `APPROVED` still needs a person who can judge it.
- The same reason chosen twice is a rule for the voice of the brand: propose it once, in the project's own file. It holds when the user accepts it.
- No answer: the recommended version goes on, listed as open.
