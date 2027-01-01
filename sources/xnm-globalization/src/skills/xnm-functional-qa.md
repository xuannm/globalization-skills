---
name: xnm-functional-qa
description: "Test a running product in each language, the plan and the results: switching language, fallback, input and keyboard, dates and money, plural forms, sorting and search, right to left, fonts, mail and push, payment. Makes the cases for each language and reads the results with evidence. Use for functional QA, i18n or localization testing of a build, test cases for our Arabic version, what do we test before German goes live. Not for whether a translation is right (xnm-translation-qa), text that does not fit in the design (xnm-visual-qa), signs in the code before there is a build (xnm-i18n-readiness) or the repair (xnm-i18n-engineering)."
user-invocable: false
---

## What it answers
Does the product **work** in this language and region. Whether the words are right is the other test, Localization QA; the line between them: `references/two-tests.md`. Read it first when both were asked for, or when somebody says only "localization testing". Then give two results, never one.

It runs nothing by itself. A case counts as tested when a person or a test tool did it in a build and left evidence. A browser, a simulator or a device that can be driven here may be used, and then the build, the device and what was seen are named. Reading code or a design is no functional test.

## Prepare
1. Build, devices, languages with their region, what the product has (payment, mail, search, voice, offline), which tasks matter. Take it from the material; ask once for what is missing.
2. `python scripts/functional_qa.py start --locales "de-DE, ar-SA" --has payment,mail --places "Payment, Sign-up" --out functional.csv`. Direction is added for languages from right to left, the keyboard where words are composed.
3. Adapt the cases to the product: real screens, real data of the market (a name with its own letters, an address without a postcode, an amount with its comma). Leave out what the product does not have, with the reason. Add what the technical side fears.
4. **A plan that people start from in the morning** fits their hours: minutes for each block with setting up, changing the build and writing down, their sum beside the hours there are, and an order in which things are dropped. Accounts, codes, devices and the reader of the language are asked for the day before; look at the days off of everybody who is needed. A case is written so that a tester can do it without asking: what to do, with which data, what is right.
5. Order: places with high product risk first, then what all languages share, then the rest. One language from right to left, one with long words and one with composed letters find most faults of a first round; it is a start and proves nothing for the others.

## Read the results
1. `python scripts/functional_qa.py read functional.csv --faults faults.csv`. A PASS without evidence, build and tester is NOT_SHOWN.
2. Severity says how far the **task** is from being done: Critical, it cannot be done or stores something wrong; Major, only with a detour or help; Minor, seen without effect. How much the product risks there is another judgement and is not mixed in (xnm-release-readiness).
3. Same fault in several languages: look for one cause first; it is a sign, no proof. Shown to be one: one repair, all languages run again.
4. **What was seen, why, and who repairs it are three things.** Before a fault goes to a developer or a translator, its cause is shown by evidence: `references/fault-cause.md`. A right text in the file rules out the translation; it does not prove a fault in the code. Not shown: `SUSPECTED` or `UNKNOWN`, `Goes_To` = triage, with the next look and who can do it. Report it at once; never wait for the cause.
5. Wording goes to Localization QA (`Goes_To` = translation) and is not counted here.
6. Never fill in a result or a cause nobody has seen, not even as an example.

## Answer
For each language: what fails and which task it stops; what was not run; then what passed, in which build. Beside it, one line on Localization QA: done, open, or not asked for. Then the repairs with their owner, for confirmed causes only; beside them the faults whose cause is open, each with its next look.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Result | "German tested, OK" | "de-DE, build 2.0.14, Pixel 8: 11 of 14 passed, 1 failed, 2 not run (mail, refund)" |
| Fault | "Numbers are wrong" | "FQ-de-DE-04: '1,5' in the amount is stored as 15. Critical. Video 3. Code" |
| Border | "Bad plural, translator" | "The file of this build holds the form for 2; the log shows that the product takes the one for 1. Code" |
| Cause | "German is in the file, so code" | "German is in the file. Package not looked at. Cause not known, to triage; next look: whoever builds" |
| Reach | "Works in all languages" | "Run in de-DE and ar-SA. Six languages not run" |
