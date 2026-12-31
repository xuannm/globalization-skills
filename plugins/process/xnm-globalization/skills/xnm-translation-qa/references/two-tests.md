# Two tests: Localization QA and Functional QA

"Localization testing" hides two jobs. They ask different questions, are done by different people, and are repaired in different places. One never stands for the other: perfect wording in a form that refuses a comma is no working product, and a product that runs is no proof of a single sentence.

| | Localization QA | Functional QA |
|---|---|---|
| Question | Is it right and natural for the people who read it here? | Does the running product work in this language and region? |
| Object | Words, terms, tone, pictures, culture, the text in its place | A build on a device, with settings, data, keyboard, services |
| Done by | Somebody at home in the language and the market; native readers for what must be understood | A tester; the language is not needed for most cases, but known signs of wrong text are passed on |
| Needs | Source, context, glossary, locale pack, screens | Build, devices, accounts, test data of the market, list of cases |
| Typical faults | wrong meaning, wrong term, tone, not translated, misleading in place, too long for its place | wrong language after a restart, letters lost, wrong date or money, sorting, wrong plural form chosen, page not mirrored, search finds nothing, mail in the server's language |
| Severity says | how far the text is from what it should say | how far the task is from being done |
| Repaired in | translation, glossary, source, design | code, configuration, content system, a service |
| Skills | xnm-translation-qa (meaning), xnm-translation-check (spreadsheet), xnm-consistency-checker, xnm-visual-qa (fit and meaning in place), xnm-market-culture, xnm-reader-test | xnm-functional-qa; before there is a build xnm-i18n-readiness, for the repair xnm-i18n-engineering |
| Result | one row for each string | one row for each case and language |

## Where they touch
| Seen | Which test, and what is known by then |
|---|---|
| "1 Dateien" | The form is missing in the file: Localization QA, translation. The form is there: Functional QA, cause open; the product may take another form, or an older file |
| A cut word | Cut in the design with the real text: fit, Localization QA. Fits there and is cut on the device (font, text size): Functional QA |
| English in the middle of a German page | No translation in the file of this build: Localization QA, translation. It is there: Functional QA, cause open: key, settings, build, service, old copy or code |
| "03/04/2026" | The text holds a fixed date: source. The product formats it: code |
| A sentence that is right alone and wrong after pressing the button | Localization QA; the tester only passes it on |

**In doubt** look at the file as it was for this build: is what should be shown in it? No: language. Yes: function. This decides **which test** counts the fault, **not who repairs it**: a right file rules out the translation and proves nothing about the code. Nobody can look at the file: the fault stands under Functional QA with the cause not known, and moves if the file shows otherwise. It is counted once; the other result only names it.

**Before a developer or a translator gets it,** the cause is shown, not guessed: `fault-cause.md` of xnm-functional-qa. Until then it goes to whoever divides the faults, at once and with all that was seen.

## Order
Look at code and texts before translation (xnm-i18n-readiness, a pseudo language). Then Localization QA on files and design, then a build, then Functional QA, then Localization QA once more on pictures of the build for the texts that matter. A repaired text is read again; repaired code is run again in **all** languages, because one repair for Arabic can break German.

## Reporting
Two results side by side for each language, never one figure over both. "Localization QA: 3 Major, 40 of 600 texts read. Functional QA: 2 of 14 cases failed, 5 not run." What was not run is said. Whether a language goes out is a third question: `release-decision.md` of xnm-release-readiness.
