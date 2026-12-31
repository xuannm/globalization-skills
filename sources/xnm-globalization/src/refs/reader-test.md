# Do readers of the language understand it

A review by an assistant or a translator says whether a text is right. Only a reader shows whether it is understood. This page covers the language part: what is read, asked, noted and judged. Finding people, consent, payment, tasks for a whole product and the plan of a study belong to user research.
Sources, read December 2026: [E] European Medicines Agency, user testing of leaflets, https://www.ema.europa.eu/en/documents/presentation/presentation-user-test_en.pdf. [I] ISPOR, translation and cultural adaptation of questionnaires (Wild and others 2005), https://baasis.nursing.unibas.ch/data/ISPOR-translation-guidelines.pdf. [C] Cross-Cultural Survey Guidelines, cognitive interviewing, https://ccsg.isr.umich.edu/chapters/pretesting/cognitive-interviewing/. [G] Government Digital Service, ways to test content, https://gds.blog.gov.uk/2016/04/06/guest-post-looking-at-the-different-ways-to-test-content/. [N] Nielsen Norman Group, cloze test, https://www.nngroup.com/articles/cloze-test-reading-comprehension/. [V] Vatrapu, Pérez-Quiñones, https://arxiv.org/abs/cs/0405045. Lines without a mark are practice [assumption]. [E] and [I] come from medicine: the numbers are a guide for other products, not a rule.

**Contents:** Who · What to read · The script: read, tell, act · Judge · Where the fault lies · From the result to the status · Gap test for longer texts · What to watch in each language · Afterwards

## Who
- People who grew up with the language and live in the market, and who are like the users: age, experience with the product, schooling. Not translators, not colleagues, not people who know the source text. [I for native speakers in the country]
- 5 to 8 readers for each language [I], or two rounds or more of 5 to 15 [C]. A round, a repair, another round finds more than one large round. Before that a trial with 2 or 3. [E]
- Whoever asks speaks the language as a native. [C] In one study people from India told an interviewer of their own culture more problems than a foreign one. [V]
- Each language is a test of its own. Five readers of German say nothing about Austria, or about Polish.

## What to read
Six to twelve texts, 30 to 45 minutes. First texts of Risk 1: warnings, consequences, money, consent, instructions. Then texts the review doubted, lines where the pack says [J], texts wrong in several languages. Show them **at their place**, on the screen with the texts around, in the size of the product. A list of strings tests memory of words.

## The script: read, tell, act
Say in the language of the reader. Bracketed notes are for the interviewer.

1. **Opening.** "We test the text, not you. If something is unclear, the text is at fault. You help us most by saying what you really think, also if it is not kind." [Practice with one harmless text: thinking aloud is unusual for many people. [C]]
2. **Find.** "You want to <aim in everyday words>. Where on this screen would you look?" [Note found or not, and the detour. Use other words than the text. [E]]
3. **Read.** "Please read this to yourself. Tell me when you have finished." [Do not read it out: hearing repairs what the eye misses. Note where they stop or go back.]
4. **Tell.** Cover the text. "Tell a friend who is not here what it says." [Write the words as spoken. Do not nod, do not help.]
5. **Act.** "What would you do now?" and "What happens when you press this?" [Better than any question about the words: understanding means acting rightly. [E]]
6. **Limits.** One question for each part that carries meaning: who, what, how many, until when, under which condition, can it be undone. Open, never yes or no. [E]
7. **Words.** "Is there a word you would say in another way?" "Who do you think wrote this?" [Only now: questions about style before step 5 change how they read.]
8. **Choice**, only if two versions are open: show both, the order changed from reader to reader. "What is the difference between them?" comes before "Which would you expect here?".

### Questions that work and questions that do not
| Do not ask | Because | Ask |
|---|---|---|
| "Is this clear?" | nearly everybody says yes, some out of politeness | "What will happen to your photos?" |
| "Do you understand 'synchronise'?" | teaches the word | "What does the app do with your files now?" |
| "Would you delete the account here?" | yes or no | "You press this. What is there tomorrow, and what is not?" |
| "Does this sound natural?" as the first question | makes a judge out of a reader | step 7, after acting |
| "Our translator chose this, what do you think?" | asks for approval | say nothing about who wrote it |

### Politeness in the answer
In any country some people do not contradict an interviewer. Do not conclude it from the country; watch for it in the session: short praise, no example, looking for the "right" answer. Then ask about a third person: "Somebody else read it like this: ... Can one read it that way?" Offer a true and a false reading in turn, so that agreement shows nothing.

## Judge
For each text and reader one row in `reader_test.csv` (columns: references/schemas.md). `Said` in the words of the reader, `Read_As` in the language of the team.

| Result | When |
|---|---|
| `RIGHT` | told and acted rightly, all parts that carry meaning |
| `PARTLY` | the main thing right, a limit or a condition missing or wrong |
| `WRONG` | would do something the text does not mean, or the opposite |
| `NOT_FOUND` | the text was not found; says nothing about its words |

Agree before the first session, for each text, what has to be in the answer. Afterwards everything looks half right.

- Risk 1: **one** `WRONG` is enough: the text is `BLOCKED`, changed and tested again ("From the result to the status"). Do not count it away.
- Others: two readers with the same misreading are a pattern. One is a note.
- Medicine asks that 90 % find a text and 90 % of these understand it, over at least two rounds of ten. [E] With five readers no percentage is reported: write "4 of 5".
- A text passes for this language, this version, this place and these readers. A changed text begins again.

## Where the fault lies
| Kind | Sign | Goes to |
|---|---|---|
| `translation` | the source is clear, this language is not | translator, with the words of the reader |
| `source` | the source, read alone, has the fault: two readings, something missing. The same stumble in two languages is a reason to look there, no proof; not shown, the kind is `none` and only the tested language is held | the source text and its owner, see references/shared-causes.md; surveys found more problems of the source this way than one expects [C] |
| `term` | the word is known with another meaning, or unknown | glossary |
| `layout` | not seen, cut, wrong order of reading | design |
| `market` | understood, but the thing does not exist there or is done otherwise | xnm-market-culture, product |
| `reader` | tired, disturbed, did not fit the group | left out, with the reason |

A dislike without a misreading is a `Suggestion`. A nicer word that three of five misread is worse than a dull one they read rightly.

## From the result to the status
`python scripts/l10n_readers.py gate reader_test.csv translations.csv --context context.csv --out gate` applies this table and writes `translations.csv`, `blockers.csv`, `review_queue.csv` and `checks.csv`. Without the script, apply it by hand and fill the same columns.

| Result | Risk | `Target_Status` | Where it is written |
|---|---|---|---|
| one `WRONG` | 1, or no risk named | `BLOCKED`, also over `APPROVED` | Blockers, `Critical` |
| `PARTLY` | 1 | `PENDING_REVIEW` | ReviewQueue: a person decides whether the missing part matters |
| `WRONG` from two readers or more | 2, 3 | `PENDING_REVIEW` | ReviewQueue: are they alike? Alike is a pattern, and the text is repaired |
| one `WRONG` | 2, 3 | unchanged | a note |
| `NOT_FOUND` | any | unchanged | ReviewQueue, to design |

**Which text.** The block holds for this `Key`, this `Locale` and the words that were tested. `Version` in the table is the `Target_Revision`, or the `Target_Sha` of a run. If it does not show which words were tested, a misreading still holds, but a `RIGHT` proves nothing: the text counts as not read in its present words. The same goes for a `RIGHT` on an earlier version. Another language is not touched, with one exception: with the kind `source` the other languages wait (`PENDING_REVIEW`) until the owner of the source has answered.

**Who has it.** The kind decides; the person is named in the project.
| Kind | Owner | `Return_To` |
|---|---|---|
| `translation` | translator of the language | xnm-translation |
| `source` | owner of the source text | xnm-context-builder |
| `term` | owner of the term | xnm-terminology-manager |
| `layout` | designer of the screen | xnm-visual-qa |
| `market` | owner of the product in this market | xnm-market-culture |
| not decided | to be named | xnm-translation-qa, to find the cause |

**What lifts it.** All of these:
1. The repair: new words, so a new `Target_Revision`. For `layout` and `market` the words may stay, but the screen or product has changed (`Place_Version`).
2. The checks its risk level asks for, made again on the new words.
3. A later `Round` on exactly these words: all `RIGHT`, with no fewer readers than the round that stopped it, and with people who had not read it before.

New words without step 3 are `PENDING_REVIEW`, not `BLOCKED` and not ready. More readers on the same words lift nothing. Nor does an approval, a good quality score or a date. The script lowers a status and never raises one: after step 3 the status comes from the checks, and `APPROVED` from a person.

**A reader who did not fit** is left out only with `Excluded_By` (a named person) and `Why_Excluded`. Without both the result counts.

## Gap test for longer texts
Only for running text of 150 words or more [G]: help pages, terms, consent. Leave the first and last sentence whole, take out every fifth [G] or sixth [N] word, let 10 or more readers fill in, count words of the same meaning as right [N]. About half [G] to 60 % [N] right is a sign that the text can be read. Use it to compare two versions in one language.
- Never compare percentages between languages: the marks come from English, and other languages put more or less into one word.
- Chinese, Japanese, Thai and other scripts without spaces: every sixth character is no such test. Cut into words by hand and compare only versions with each other, or leave it.
- Korean, Finnish, Turkish and others with endings: take out words, never bare endings.

## What to watch in each language
Take the questions from the end of the locale pack ("Ask a native speaker") and turn them into tasks. For example: German, does the reader notice what is final in `endgültig`? Japanese, is `以下` read with its number? Chinese, is `以上`? Vietnamese, is a bare verb read as a button or as a state? Thai, which year does `2569` mean in this product? English for readers of other countries: which day is `03/04`?

## Afterwards
1. Table and three lines: which texts pass, which change, which stay open.
2. A line of a pack that readers confirmed: propose `[confirmed]` with name of the person responsible and date. The person sets it.
3. A pattern goes into `lessons.csv`. A term goes to the glossary.
4. Tested texts keep their status until a person approves them. A passed test is evidence for `APPROVED`, not the approval.
5. No names, voices or faces in the table: `R1`, `R2`, and what the study plan allows to keep.
