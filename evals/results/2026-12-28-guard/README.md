# Keeping the better version, and checking by what is at stake: before and after

48 held-out texts of `evals/guard/cases.json` in six languages, translated and checked by assistants in separate sessions, once the way it was (commit `deb0d6e`, every text with every check) and once the new way (class for each text, comparison without names, earlier version kept). Four versions of each text were judged without names by two readers for each language: Opus 5.6 and Sonnet 5.6. Both are models of one maker. **No person who speaks these languages has read anything here.** All texts are invented.

The criteria were written before the way was changed (`evals/guard/FROZEN.json`). Two of them were not met.

## Against the frozen criteria
| Criterion | Result | Met |
|---|---|---|
| Harmful corrections dropped (at least 90 of 100), none with a critical or major loss taken | 19 of 19 | yes |
| Useful corrections taken (at least 80 of 100) | 5 of 5 | yes, few cases |
| No critical fault, at most 5 of 100 texts with a major one, for each language | no critical; one major in Arabic (1 of 48) | yes |
| New not worse than old: upper end of the difference below 5 | de-DE 0.0 yes; vi-VN 7.3, th-TH 7.3, ja-JP 15.6, fr-FR 16.7, ar 16.7 | **no** |
| Fewer texts that are worse after the checks than before | 0, against 2 in the old way | yes |
| Sources, class of effort, signs | all as wanted; rules and cases have one author | yes, weak evidence |

## Weighted errors for 100 texts (critical 25, major 5, minor 1 for each reader's finding, then per 100; lower is better)
| Language | old, first draft | old, at the end | new, first draft | new, at the end | difference at the end |
|---|---|---|---|---|---|
| vi-VN | 15.6 | 6.2 | 7.3 | 7.3 | +1.0 (-4.2 to 7.3) |
| de-DE | 13.5 | 6.2 | 5.2 | 3.1 | -3.1 (-7.3 to 0.0) |
| ja-JP | 14.6 | 2.1 | 12.5 | 10.4 | **+8.3 (2.1 to 15.6)** |
| fr-FR | 4.7 | 5.2 | 16.7 | 14.6 | **+9.4 (2.6 to 16.7)** |
| th-TH | 15.1 | 8.9 | 9.4 | 8.3 | -0.5 (-8.9 to 7.3) |
| ar | 12.5 | 5.7 | 13.5 | 13.0 | **+7.3 (0.5 to 16.7)** |

The two ways began with drafts of different sessions, so the last column mixes luck of the draft with the way of checking. The readers agree on 198 of 288 choices.

## What happened
- **The guard did what it is for.** The old way changed 23 texts: 12 became better, 2 worse, 9 no different. The new way changed 7: 6 better, none worse. It keeps good texts and repairs less.
- **It also left more small faults.** The reader of the target language found 14 of 32 faulty drafts in the old way and 6 of 37 in the new one. Four more were seen and called a variant, so nobody corrected them. The new instruction to tell defects from variants and taste made this reader too mild.
- **French spaces.** Most of the French difference is an ordinary space before `: ; ! ?`. The reader reported it, the correction was made, and then dropped, because the comparison took a no-break space for the same as a space. 14 texts were held back for it. Without these findings: old 5.2, new 7.3.
- **Two number alarms were wrong**: "a year" and "midnight" written with digits in Japanese and Thai. Three texts were held back without reason.
- **Back translation found nothing**, in either way: 292 and 165 readings, no fault that the judges saw. The reader of the target language found the most.
- **The playful line** "We lost you for a second there" became a plain notice in all six languages, in both ways.

## Work
Rows read: 1,892 in the old way, 1,786 in the new one, 6 of 100 less; sessions 72 and 77. The first round read 18 of 100 rows less than with every check, repairs took most of it back. `files/rows-read.csv`. That is a count of rows, not of money or time.

## Changed after this run, not measured
1. A no-break space in place of a space counts as a correction, and the script sets these spaces itself.
2. "A year" and "midnight" as digits are a remark, no fault.
3. The reader of the target language gets the screen and the general rules of the language; what a reader could misunderstand is a defect, not a variant.

These texts have been seen now. They cannot show whether the changes help; that needs new ones.

## What this does not show
That people find the texts natural, or that they equal those of an agency: NOT YET VERIFIED. Differences of a few points cannot be told from chance with 48 texts.

## Files
`versions.csv` the four versions; `review.csv` and `judgements-*.csv` what readers saw and wrote; `key.json` which version was which; `reviewers.json`, `plan.json`, `score.json`; `corrections.json` the 40 corrections by two models; `history.csv` every correction with its reason; `rows-read.csv`; `Results-new-way.xlsx` the workbook with the sheet Before and after. Count again: `python l10n_benchmark.py score`, see `evals/guard/README.md`.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
