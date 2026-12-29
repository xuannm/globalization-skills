# After the move – 28 December 2026

Do the skills work here as they did in the design library? Three runs with Claude Opus 5.6 in every role, each role in a session of its own that saw only its own folder. All texts are invented.

## Planted errors, before and after
| Set | | Before (27 December) | After | Right texts wrongly marked, before and after |
| --- | --- | --- | --- | --- |
| fr-FR, 70 errors | review | 70, 67 and 67 | 68 | 0 of 20, 0 of 20 |
| | review or script | 70, 69 and 69 | 69 | |
| vi-VN, 64 errors | review | 62 | 62 | 0 of 16, 0 of 16 |
| | review or script | 62 | 62 | |

No loss is seen; one run cannot show a small one. The sets are the same as before, so they say nothing about harder errors. The vi-VN set is not confirmed by a native speaker. Each miss was seen by the review, rated Minor and passed: S66 and S73 in French, V43 and V69 in Vietnamese: capitals in the English manner, and spaces before or missing before a question mark. The script stops S73. The three others would reach the product with a remark.

## One small project, from request to answer
Seven invented texts of a vehicle, with facts from their owner, into vi-VN and de-DE. Steps: request, table, translation A, translation B for the three warnings, blind back-translation for each language, review, final step, result.

| | vi-VN | de-DE |
| --- | --- | --- |
| Asked | 7 | 7 |
| `CHECKED` | 5 | 6 |
| `DRAFT` | 1 | 0 |
| `BLOCKED` | 1 | 1 |
| `AI_CHECKED` or `APPROVED` | 0 | 0 |

- **"Hold"** has no object. Both languages are blocked, with a question to the owner, instead of a guess. It was put into the set for this purpose.
- **"Range"** became "Phạm vi" (area) in Vietnamese. The review failed it; the correction "Tầm chạy" has not been checked again and is therefore a draft.
- Nothing reached `AI_CHECKED`: the Vietnamese guidance is provisional and there is none for German. The rule for a missing guidance was not written clearly; it is now.
- The result agrees with the request. The vehicle side accepted none of the 14 texts, because no decision was made: a language status does not count as one.

That is one run with seven texts. It shows that the steps fit together and stop where they should. It says nothing about the quality of the translations, which nobody who speaks the languages has read, and nothing about large projects.

## Files
`fr-FR/`, `vi-VN/`: back-translation, review and the count for each case. `path/`: what went in and out of each step. The sessions and their folders were set up by a script; no session was told how many texts are wrong. The library state is that of the branch `extract-localization` before the two small corrections named here.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
