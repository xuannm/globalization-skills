# Evaluation

Five kinds of evidence. One does not stand for another.

| Kind | State |
| --- | --- |
| Script tests | run on every push: [test_qa.py](../sources/xnm-globalization/src/scripts/test_qa.py), [test_l10n.py](../sources/xnm-globalization/src/scripts/test_l10n.py) |
| Requests: is the right skill chosen? | one run: [result](../evals/results/2026-12-28-routing-languages/README.md) |
| Real runs with an assistant | [evals/results](../evals/README.md) |
| Rendered layouts | not made here |
| Judged by native speakers | none yet |

## Measured before the move
In the design library, on 27 December 2026, with planted errors. The reports stay there, unchanged ([where](migration.md#evidence)).

| Set | Planted errors found | Right texts wrongly marked | Remark |
| --- | --- | --- | --- |
| fr-FR, 90 texts, three runs | review 70, 67 and 67 of 70 | 0 of 20 in each run | invented errors, easier than real ones |
| vi-VN, 80 texts, one run | review 62 of 64 | 0 of 16 | the set is not confirmed by a native speaker |

The script alone finds 9 of the 70 and 8 of the 64: meaning is found by the reading sessions. Every miss was seen and rated too low, none went unseen. All sessions were models of one family.

The sets themselves moved and lie in `sources/xnm-globalization/src/refs/tests/`. The check script gives the same marks on all 170 texts as before the move. That says the script did not change its judgement; it says nothing about the assistant.

## Measured after the move
One run each on 28 December 2026: fr-FR 68 of 70 by the review, vi-VN 62 of 64, no right text marked; 25 requests, the fitting skill first in all 23 that have one; one small project from request to result. Numbers, misses and limits: [report](../evals/results/2026-12-28-after-the-move/README.md).

## Aims, not results
On controlled sets: every critical planted error found, at least 95 of 100 of all planted errors, at most 5 of 100 right texts marked, every variable kept, no approval that nobody gave. Each language is counted for itself, with the number of texts.

## A set for another language
`xnm-pipeline-eval` holds the recipe. A key that an AI wrote is provisional until somebody who knows the language has read it.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
