# Learning loop from errors

An error found by the review step only fixes the string in hand. The same kind of error returns in the next batch if its cause remains: a term missing from Terms, a rule missing from the locale pack, a kind of source sentence that is easy to misread. The file `lessons.csv` keeps recurring error patterns and turns them into rules, once the user agrees.

## The file
`lessons.csv` is one file per project. The user keeps it in the Project and attaches it again at the translate and finalize steps. Columns are in references/schemas.md. If there is no file, create one at the first finalize step.

## Who does what
- **xnm-translation, finalize mode**: after finalizing a batch, group every `FAIL` row in `review.csv` and every script FAIL by error pattern, not by string. One pattern is the same `Category` and the same cause, statable in one sentence, for example "translates a state label with an infinitive" or "uses charge instead of recharge". For a pattern already in `lessons.csv`, add to `Count` and add the Key to `Example_Keys`. A new pattern gets a new row with `Status = OBSERVED`.
- When `Count` reaches 2 or more, move it to `PROPOSED` and write `Proposed_Rule`: one specific, checkable rule, with where it applies in `Apply_To` (`terms`, `forbidden`, `locale_pack`, `context`, `script`). List the new `PROPOSED` rows at the end of the reply for the user to decide.
- **The user** changes `Status` to `ACCEPTED` or `REJECTED`. The skill never accepts a rule it proposed itself.
- **xnm-translation, translate mode**: read `lessons.csv` if present. Apply every `ACCEPTED` row of the right locale as a mandatory rule. `PROPOSED` and `OBSERVED` rows are things to watch, not rules.
- **xnm-translation-qa, review mode**: read `lessons.csv` if attached and check the `ACCEPTED` patterns specifically. Do not use it in blind mode.
- **xnm-terminology-manager**: on request, move `ACCEPTED` rows to the right place: a new term or forbidden word into Terms, a writing rule into the locale pack, then record `Status = APPLIED` with the date. A rule that belongs to `script` is written up as a proposed script change for the maintainer; the skill does not edit `qa_check.py` itself.

## A pattern that belongs to no language
When the same text fails in two languages or more, look first for what they share: xnm-translation-qa, "Causes across languages". Once a shared cause is shown, record it with `Locale = *` and `Apply_To = context` or `terms`. A row with `*` holds for every language.

## Limits
- Record only patterns with evidence in `review.csv` or the script result. Do not record impressions of style.
- A new rule must not contradict the approved glossary or writing guidelines. If it does, record `CONFLICT` and ask.
- An error seen once stays `OBSERVED`. Do not generalize from one case.
- After applying a new rule, run xnm-pipeline-eval again to make sure the rule has not broken the correct cases.
