---
name: xnm-release-readiness
description: "Report where a translation project stands before release. Use for 'are we ready', 'what is blocking', 'is this error bad enough to stop the release', 'show the history of this ID', or 'run demo'. It reports and never authorizes a release; it does not translate or fix anything (xnm-translation). Whether the product itself can take another language: xnm-i18n-readiness. Testing the running product: xnm-functional-qa. What is left before a market opens: xnm-market-launch."
user-invocable: false
---

## When to report what

- When the user asks for a demo, use references/demo.md and state that the data is fictitious.
- When asked about progress, take the most recent run that has evidence.
- When tracing an ID, show the source, node, version, candidates, checks, errors, fixes and approvals.
- Do not start a retranslation when only a report is asked for.

## Two judgements, one decision
**Translation severity** says how wrong a text is; the check of the language gives it. **Product risk** says what happens at that place if something is wrong; the owner of the product gives it. Never work one out from the other: a Critical fault on a harmless page and a Minor one beside the payment button are both real. Read `references/release-decision.md` before saying what blocks, then:
1. `python scripts/release_decision.py start context.csv --out product_risk.csv`; propose, let the owner decide.
2. `... decide findings.csv --risks product_risk.csv --context context.csv --functional functional.csv --out decision.csv` gives STOP, DECIDE, FIX_LATER or NOTE for each fault and each language, and the order of repair (`Priority`) apart from both judgements.
3. Show both beside each other: a heat map of severity by product risk, the STOPs, then who has to decide what by when.

No product risk decided: say so first. Every open Critical or Major is then held, and the next step is the table for the owner.
**Localization QA and Functional QA** are two lines for each language (`references/two-tests.md`). Good words are no working product; a language nobody ran is not shown to work.

## How to count

- Take the source inventory as the denominator.
- Count IDs, positions and locales separately, including groups with no result.
- Choose exactly one overall status per item in the priority order of references/evidence.md: OUT_OF_SCOPE with a reason, BLOCKED, STALE, NOT_CHECKED, PENDING_REVIEW, CHECKED, AI_CHECKED, APPROVED with evidence.
- A row whose `Target_Status` is `CHECKED` (a check ran in the same session as translation) is counted as `CHECKED`; it is never raised to `AI_CHECKED`.
- Review old translations, missing locales, functional errors, visual/audio, variables, terminology and rechecks.
- An unresolved Critical or Major keeps the **text** `BLOCKED`. Whether it keeps the **language** from going out is the table above; nobody calls the text checked because of it.
- **Reader tests.** If the project has a `reader_test.csv`, run `python scripts/l10n_readers.py gate reader_test.csv translations.csv --context context.csv --out gate` before counting, and count from the tables it writes. One `WRONG` on a text of Risk 1 is `BLOCKED`, over an earlier `APPROVED`, until new words have passed a later round; new words not yet read are `PENDING_REVIEW` (references/reader-test.md, "From the result to the status"). Run it again before each release: a check that passes later does not lift what a reader stopped. With `l10n_state.py`, hand in `gate/checks.csv` with `checked`, last.
- A text of Risk 1 that no reader has read blocks nothing. State the number.
- **Quality score.** If the project has a `quality-model.json`, `scripts/l10n_quality.py score` gives one line for each language and scope (references/quality-model.md). Show gate and result side by side. A score opens no gate; a `FAIL` is a finding about the delivery for the person who decides, `UNDECIDED` waits for findings to be confirmed or withdrawn. An unconfirmed Critical or Major blocks like a confirmed one.
- **Why it is so.** For people who decide, `python scripts/l10n_quality_report.py make quality.csv --before <last version>/quality.csv --out report.html` explains the score: where to repair first, languages, kinds, change since the last version, source, faults that came back (references/quality-report.md). A repaired fault that came back is named in the report on readiness, with its version. The report changes no status and opens no gate.
- Distinguish a writer approving intent from a language expert approving wording, the feature owner and the release authority.

## Output

Output Coverage, the decision table, Blockers, ReviewQueue, ChangeLog and Approvals, and summarize the decisions that need a person. Do not conclude that anything is safe or legally compliant.
When reporting on a whole project, merge Coverage, Blockers, ReviewQueue, Quality, Approvals, ChangeLog and the Translations tables of every batch into one workbook with `scripts/export_xlsx.py`: first `Summary` with counts by status, locale and risk level, then the tables. What is wrong with single strings is not spread over them: it stands in the workbook of `scripts/findings_book.py`, one row for each string. Use Python to merge and count; do not copy by hand.

## Files for developers
`python scripts/l10n_files.py package <their file> translations.csv --locales all --project P --out delivery --statuses APPROVED` writes one file for each language with a report of what is missing, blocked or broken. Never write blocked or unchecked texts in silence. With a record: `scripts/l10n_state.py release state.db --locale de-DE`. Forms and limits: references/delivery.md.

## For another team
- A report that goes to another tool or library is a file of the contract `localization-release/1`, checked with `scripts/l10n_contract.py check`. The field `decided_by` stays empty until a person fills it in. A text that readers stopped counts under `open_critical` and stands in `decisions_needed`.
- Count each language by itself. One figure over all languages hides the one that is not ready.
- An accepted translation says nothing about the rules of a field, such as safety or law. Strings with `domain_context` go back to whoever owns the field.

## By market
A market is ready in parts: language, terms, formats, culture, look, technology, field. Table with evidence for each: `scripts/l10n_locale.py matrix`, references/globalization-readiness.md. What nobody showed is "not shown", never "done".

For people who decide, from closed runs: `scripts/l10n_report.py make` writes results, faults, comparison, readiness and terms as five workbooks. A language is READY only if all gates of the chosen level are passed; a gate nobody went through says `NOT_RUN`. With `--decision decision.csv` a text that is `BLOCKED` no longer holds its language if the product risk lets it go out or a named person accepted it, and a STOP holds it at every level. With `--readers reader_test.csv` a text a reader stopped makes its language NOT READY at every level.

## What to state separately

- Count `CHECKED`, `AI_CHECKED` and `APPROVED` separately; never merge them.
- State separately the number of Risk 1 strings that are only `AI_CHECKED`, the number of rows with `Isolation = SAME_SESSION`, and whether the project has run xnm-competitor-benchmark and xnm-pipeline-eval, with the latest measurement if any.
- This is information for the person with authority to decide; the skill does not decide for them.
- Table columns are in references/schemas.md.
