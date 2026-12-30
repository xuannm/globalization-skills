---
name: xnm-pipeline-eval
description: "Measure how reliable the translation and QA process is before bulk translation. Use when asked whether the AI translation can be trusted, or to benchmark the pipeline. It measures and reports; to translate use xnm-translation, and to judge one translation use xnm-translation-qa."
user-invocable: false
---

## Purpose

- Without a language reviewer, this is the only way to know how far the pipeline can be trusted.
- This skill measures two different things: how close the pipeline's translation is to the brand's, and how many planted errors the checks catch.
- It does not fix translations and does not conclude pass or fail for release.

## Measurement 1: against the brand's translation
1. Needs `golden.csv` from xnm-competitor-benchmark. Separate the answers: create `strings.csv` with only `Key, Locale, Source_Text, Role, Context`, without `Target_Ref`. The translating session must not see the answers. This is evaluation mode: xnm-translation accepts this reduced file in place of a batch cut from Context, treats every row as `READY`, and leaves empty every Context column the file does not have (`Screen`, `Condition`, `Consequence`, `Max_Chars` and the rest); it does not guess them. Give each row `Risk` 2 unless the file says otherwise. Results of an evaluation run are never merged into the project's `translations.csv`.
2. Guide the user to run translation in translate mode with this `strings.csv` in another chat, and take candidate A.
3. When the result comes back, join it into Pairs and grade each pair: grade the pipeline's version against the source first, and only then against the brand's version.
   - `SAME`: same meaning, same key term.
   - `ACCEPTABLE`: same meaning and correct target language, different word choice or structure.
   - `WORSE`: correct meaning but less natural, wrong industry term or a grammar error.
   - `WRONG`: meaning differs from the source.
   A brand's version is not always a close translation, so differing from it is not necessarily wrong.
4. Output `eval_report.csv` and the share of each class per locale. List every `WRONG` row and the terms that recur in the `WORSE` group: those are where Terms or the locale pack need fixing.

## Measurement 2: the seeded error set
1. Use `references/tests/seeded_cases.csv`: 90 fr-FR cases across device display, mobile, web and voice, written as sentences of everyday products (accounts, payments, files, home devices) and testing general error classes, 70 with a planted error and 20 correct. The errors fall into seven classes: meaning 34, format 9, terminology 7, grammar 6, role 5, urgency 5, style 4. Do not open `seeded_expected.csv` at this step. For Vietnamese use `seeded_cases_vi-VN.csv` and `seeded_expected_vi-VN.csv`: 80 cases, 64 with a planted error (meaning 31, format 10, terminology 6, grammar 5, role 4, urgency 4, style 4) and 16 correct, built by the recipe in item 7 from everyday product sentences. In the answer file the column `Author_Confirmed` holds `yes` for each case that the author, a native speaker, has read and confirmed. Until then the case is unconfirmed: give the number of confirmed cases in the report.
2. Run `scripts/qa_check.py` on the cases and record the result.
3. Guide the user to take the cases through xnm-translation-qa: blind mode on the `Target` column, then review mode, in separate chats per references/handoff.md. That chat must not hold the answer file.
4. On receiving `review.csv`, only now read `seeded_expected.csv`, join and output `seeded_result.csv`. Report: errors caught out of 70 and per class, correct cases wrongly flagged out of 20, and each miss with its `Note`. Nine format cases are caught by the script; the other 61 can only be caught by the review step, so report these two groups separately.
5. The bundled set consists of constructed errors, easier than real ones. When the user has real translation errors from an earlier project, append them to both files with a `Case_ID` starting with `T`, same columns, and report results on the `T` group first. Every error that slips through the pipeline on a real project should become a new case.
6. Each bundled set is a sample: one locale, general product sentences, and only 4 cases on the voice channel. Its catch rate says whether the method works; it does not carry over to another locale, to a specialised industry or to another channel mix. Say so in the report.
7. For another locale or industry, build an equivalent set with the user; do not translate the French set and treat it as the answer key. Recipe: 60 to 100 real strings of the project spread over its channels in their real proportions; about one in five left correct; the rest given one planted error each, written by someone who knows the target language, in the same seven classes and roughly the same shares (meaning about half, then format, terminology, grammar, role, urgency, style). Same columns as the bundled files: cases in one file, the planted error and its class in the other. Keep the answer file out of every chat that does the checking.

## Measurement 3: against an agency, or one way of working against another
For "is this as good as our agency", "what do the screens add", "which of two ways is better": `references/benchmark.md` with `scripts/l10n_benchmark.py`. The agency's text is judged without names like every other and is not the answer. Equivalence stays `NOT YET VERIFIED` until unseen texts, a qualified person and an interval below a margin fixed before are there; the script says what is missing.

## How to report
- State the sample size with every rate. 90 cases and a few hundred sentence pairs are still a small sample: the result shows whether the pipeline has clear gaps, not the error probability of the whole project.
- If both measurements run in one chat, record `SAME_SESSION` and say the result is more optimistic than reality.
- After every change to Terms, the locale pack or the instructions, run again and keep the earlier result for comparison.
- "run demo" is the rehearsal with answers in references/demo.md, not this measurement.
