---
name: xnm-reader-test
description: "Prepare and read a comprehension test of translated texts with native readers: which texts, a script in their language to read, retell and act, open questions, what counts as understood, where a misreading comes from, and which texts it stops from going out. Use for do people in Thailand understand this warning, questions for five Korean readers, a script for a colleague who tests our German texts, here are the notes of the sessions. Not for judging a translation without readers (xnm-translation-qa), what people of a market expect (xnm-market-culture), or planning a whole usability study."
user-invocable: false
---

## What it is for
The last question about a translation can be answered only by somebody who reads it for the first time. This skill makes the language part of such a test and reads its results. It does not find people, promise payment, write consent forms or plan a study: name these as open and leave them to whoever does the research.

It never plays the reader. Answers made up by an assistant are no test, not even as an example in a report. A rehearsal is called a rehearsal and leaves no result.

Read `references/reader-test.md` first.

## Prepare
1. Language, market, readers, place of the texts. If the language is known and the market is not, ask once: German in Austria is another test.
2. **Choose 6 to 12 texts** from `translations.csv`, `review_queue.csv`, `causes.csv` or the message: Risk 1 first, then doubts of the review, then what the locale pack marks as judgement. Say why each one is in, and what was left out.
3. For each text write **before the test** what a right answer has to contain: who, what, how many, when, condition, can it be undone.
4. **Write the script in the language of the readers**, and beside it in the language of the team: opening, practice, find, read, tell, act, limits, words. Take questions in other words than the text. One page for each three texts at most.
5. Read the questions once more: no yes or no, no word of the text explained, no praise asked for, no hint in the order.
6. The script is itself a translation: it is `DRAFT` until a native speaker has read it aloud once. Say so.
7. Give the empty `reader_test.csv` with one row for each text and reader.

## Read the results
1. Take the notes as they are. Do not fill gaps; what was not asked is `NOT_ASKED`.
2. Compare each answer with what was fixed before. `RIGHT`, `PARTLY`, `WRONG`, `NOT_FOUND`.
3. Find the kind: translation, source, term, layout, market, reader. The same stumble in two languages is a sign to read the source first, no proof. It is `source` only when the source, read alone, shows the fault (references/shared-causes.md). Until then: the kind this language shows, or `none`, with the suspicion named.
4. One `WRONG` on a text of Risk 1 makes it `BLOCKED` for this language and these words. For the others two alike are a pattern.
5. **Hand the result over.** `python scripts/l10n_readers.py gate reader_test.csv translations.csv --context context.csv --out gate` sets the status and writes Blockers with owner, way back by kind, and what lifts it. The rules stand in references/reader-test.md, "From the result to the status". Fill `Version` with the words that were read. Without it a misreading still stops the text, but a `RIGHT` proves nothing for the present words.
6. With fewer than ten readers write counts, "4 of 5", never percent.

## Answer
Preparing: the script, the sheet for right answers, the table, and what the person has to arrange. Results: texts that are blocked first, with who has them now; then texts that change, each with the words of a reader; then what passed, for which language, version and readers; then what the test cannot say. New wording comes from xnm-translation and is tested again.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Question | "Is the warning understandable?" | "You press the red button. What is there tomorrow, and what is not?" |
| Result | "Readers liked version B" | "Version B: 4 of 5 said the photos stay on the phone. They do not. WRONG, translation: 'entfernen' read as 'remove from the list'" |
| A stopped text | "One reader misread the warning, please have a look" | "BLOCKED, de-DE, r12: R3 read 'photos stay on the phone'. Translator, xnm-translation. Lifted by new words and a round of 5 readers, all RIGHT" |
| Reach | "German is tested" | "Texts 1 to 8, version r12, de-DE, 5 readers of 30 to 60. Austria not tested" |
| Small group | "80 % understood" | "4 of 5" |
