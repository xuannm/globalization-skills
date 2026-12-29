---
name: xnm-release-readiness
description: "Report where a translation project stands before release. Use for 'are we ready', 'what is blocking', 'show the history of this ID', or 'run demo'. It reports and never authorizes a release; it does not translate or fix anything (use xnm-translation). Whether the product itself can take another language: xnm-i18n-readiness. What is left before a market opens: xnm-market-launch."
---

## When to report what

- When the user asks for a demo, use references/demo.md and state that the data is fictitious.
- When asked about progress, take the most recent run that has evidence.
- When tracing an ID, show the source, node, version, candidates, checks, errors, fixes and approvals.
- Do not start a retranslation when only a report is asked for.

## How to count

- Take the source inventory as the denominator.
- Count IDs, positions and locales separately, including groups with no result.
- Choose exactly one overall status per item in the priority order of references/evidence.md: OUT_OF_SCOPE with a reason, BLOCKED, STALE, NOT_CHECKED, PENDING_REVIEW, CHECKED, AI_CHECKED, APPROVED with evidence.
- A row whose `Target_Status` is `CHECKED` (a check ran in the same session as translation) is counted as `CHECKED`; it is never raised to `AI_CHECKED`.
- Review old translations, missing locales, functional errors, visual/audio, variables, terminology and rechecks.
- An unresolved Critical/Major blocks.
- Distinguish a writer approving intent from a language expert approving wording, the feature owner and the release authority.

## Output

Output Coverage, Blockers, ReviewQueue, ChangeLog and Approvals, and summarize the decisions that need a person. Do not conclude that anything is safe or legally compliant.
When reporting on a whole project, merge Coverage, Blockers, ReviewQueue, Approvals, ChangeLog and the Translations tables of every batch into one workbook with `scripts/export_xlsx.py`, one sheet per table, plus a first sheet `Summary` giving counts by status, locale and risk level. Use Python to merge and count; do not copy by hand.

## Files for developers
`python scripts/l10n_files.py package <their file> translations.csv --locales all --project P --out delivery --statuses APPROVED` writes one file for each language with a report of what is missing, blocked or broken. Never write blocked or unchecked texts in silence. With a record: `scripts/l10n_state.py release state.db --locale de-DE`. Forms and limits: references/delivery.md.

## For another team
- A report that goes to another tool or library is a file of the contract `localization-release/1`, checked with `scripts/l10n_contract.py check`. The field `decided_by` stays empty until a person fills it in.
- Count each language by itself. One figure over all languages hides the one that is not ready.
- An accepted translation says nothing about the rules of a field, such as safety or law. Strings with `domain_context` go back to whoever owns the field.

## By market
A market is ready in parts: language, terms, formats, culture, look, technology, field. Table with evidence for each: `scripts/l10n_locale.py matrix`, references/globalization-readiness.md. What nobody showed is "not shown", never "done".

For people who decide, from closed runs: `scripts/l10n_report.py make` writes results, faults, comparison, readiness and terms as five workbooks. A language is READY only if all gates of the chosen level are passed; a gate nobody went through says `NOT_RUN`.

## What to state separately

- Count `CHECKED`, `AI_CHECKED` and `APPROVED` separately; never merge them.
- State separately the number of Risk 1 strings that are only `AI_CHECKED`, the number of rows with `Isolation = SAME_SESSION`, and whether the project has run xnm-competitor-benchmark and xnm-pipeline-eval, with the latest measurement if any.
- This is information for the person with authority to decide; the skill does not decide for them.
- Table columns are in references/schemas.md.
