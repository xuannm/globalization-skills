# 112 hard texts, three languages, four ways

28 December 2026. The held-out part of [the 200 hard texts](../../challenge/README.md), into Vietnamese, German and Japanese. The criteria were frozen and committed before the first translation. All texts are invented. Translators, checkers and judges are assistants of one maker (two models); **no person has read any of it, and no agency took part**.

| Way | Who translated, with what | Checks |
| --- | --- | --- |
| stand-in | the other model, table of texts and word list | none |
| text only | table of texts and word list | none |
| with design | the same, and the record read from the invented design | none |
| full way | the same, a record of the meaning, requirements, a second translator for sharp texts | review by the other model, back translation, comparison of meaning, reading in the target language alone, drawing, repair, second check |

The stand-in holds the place of an agency so that the comparison could be tried from end to end. It says nothing about any agency.

## Judged without names
Two sessions for each language, one of each model. Weighted faults for 100 texts (critical 25, major 5, minor 1), and texts with a critical or major fault that at least one judge named.

| | stand-in | text only | with design | full way |
| --- | --- | --- | --- | --- |
| Vietnamese | 122.8, 21 of 112 | 98.7, 17 | 7.1, 0 | 2.7, 0 |
| German | 85.9, 17 | 70.8, 14 | 12.7, 1 | 3.6, 0 |
| Japanese | 117.6, 18 | 75.4, 13 | 9.4, 1 | 10.7, 1 |

| Pair | Vietnamese | German | Japanese |
| --- | --- | --- | --- |
| text only to with design | -91.5 (-150.4 to -47.3) | -58.0 (-90.0 to -27.5) | -66.1 (-107.6 to -31.2) |
| with design to full way | -4.5 (-9.4 to 0.0), not shown | -9.2 (-19.9 to -2.2) | +1.3 (-2.7 to 5.4), not shown |
| text only to full way | -96.0 | -67.2 | -64.7 |

The judges agreed in 256 of 336 choices. Of 43 texts with a serious fault in "text only", 29 are ambiguous words ("Hold", "Clear", "Set"): the set was made to be hard without a screen, so the gain from the design is larger here than in an ordinary project.

## Against the frozen criteria
| Criterion | Result |
| --- | --- |
| full way: no critical fault | met in all three languages |
| full way: at most 5 of 100 texts with a critical or major fault | met: 0, 0 and 0.9 |
| design helps: interval below 0 in each language | met |
| wrong translations found: at least 90 of 100, right ones rejected at most 15 of 100 | met: 36 of 37 and 0 of 11 held-out, the same for both models ([found.csv](files/found.csv)). The one that slipped through may be right |

## What the checks did not do
- In Japanese the full way is not better than the design alone. In all languages 11 texts came out worse than with the design alone, 24 better.
- Polishing lost the sign `&lt;` in one Japanese text; both judges call it major. Cause: the reader of the target language proposes without seeing the original, and no script held the sign.
- With the room in view translators clip: "Solange der Vorrat reicht" for "First come, first served", "Hoàn tác" became the rarer "Lấy lại". 14 texts are worse with the design than without.
- 3 of 336 texts were not closed: two went to a person as `BLOCKED`, one as `PENDING_REVIEW`.
- Drawn on this computer: texts without room 3, 5 and 6 (stand-in), 4, 5 and 7 (text only), 2, 1 and 1 (design), 2, 2 and 2 (full way; for five of these six the original does not fit either) ([no-room.csv](files/no-room.csv)). The font of the design was not on this computer.

## Changed on the way
The script's false alarms were repaired while the full way was running, before its second round: terms in Japanese were not found, an approved word in another context was forced ("driver" in a taxi as the driver of a printer), numbers in words. First round answers of the sessions were not changed by it. After the count, these came in and have **not** been measured: the sign `<` is held by the script, translators are told that room is no reason to clip, repairers keep the usual word for a command.

## Not shown
Equal to an agency: **not verified**. A real file of the design tool: **not verified**; the design is invented and was read from its export form. Natural for people who speak these languages: nobody asked them.

## Files
The five workbooks for people who decide ([results](files/01%20Translation-Results.xlsx), [faults](files/02%20Translation-QA-Report.xlsx), [comparison](files/03%20Vendor-Comparison.xlsx), [readiness](files/04%20Language-Readiness.xlsx), [terms](files/05%20Terminology-Proposals.xlsx)), [score.json](files/score.json), [nameless.csv](files/nameless.csv), the judgements, [key.json](files/key.json).

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
