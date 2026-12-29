# The whole path, once, with files

An invented project, "Meadow", a tool library: eleven texts for a phone, English to German (standard) and Vietnamese (quick). Every step was carried out; the files are in [files/](files/). 18 sessions of an assistant took part in the translation, each with its own folder and nothing else, one wrote the texts, one looked at the screens. No person has read any of it.

| # | Step | What came out |
| --- | --- | --- |
| 1 | Configuration | [Project-Config.xlsx](files/Project-Config.xlsx) |
| 2 | An existing word list, with a title above it and headings of its own | read as it is: source, meaning, two languages; one own column kept |
| 3 | Voice of the brand | [Voice.xlsx](files/Knowledge/Voice.xlsx) |
| 4 | Texts written with voice and words | [source-texts.csv](files/source-texts.csv), with seven questions to the product |
| 5, 6 | Two languages, translated | 16 candidates in German, 11 in Vietnamese |
| 7 | Checked by other sessions | the three planted faults found, see below |
| 8, 9 | Repaired by another session, checked again by others | three texts, nothing else changed |
| 10 | Memory | [Memory.xlsx](files/Knowledge/Memory.xlsx): 14 entries, all `PROPOSED`, none approved |
| 11 | Files for the product | [de-DE.json](files/de-DE.json), [vi-VN.json](files/vi-VN.json) |
| 12 | Report, 15 sheets | [Report.xlsx](files/Report.xlsx), [readiness](files/readiness.csv) |
| 13 | The team changes a word: `Fach` becomes `Schliessfach` in German | shown first, then written, one cell; copy of the old file kept |
| 14 | What does it touch | 2 of 22 translations: [impact.csv](files/impact.csv) |
| 15 | Only these two translated and checked again | both `AI_CHECKED`, and renewed in the memory; the other 20 untouched. Their screens: [German](files/screens-de-DE.html) and [Vietnamese](files/screens-vi-VN.html), drawn before this change |

German: 11 of 11 `AI_CHECKED`. Vietnamese: 3 `AI_CHECKED`, 8 `CHECKED`, because the quick mode makes no back translation.

## Planted faults
After the first translation three faults were written into the tables, without a word to the reviewers: a deadline "within 2 days" turned into "after 2 days at the earliest", "today" into "soon" (German), "today" into "tomorrow" (Vietnamese). All three were found, by the reviewer and in German by the meaning check as well. No sound text was failed. Three faults are few; [the seeded sets](../../README.md) measure more.

A weakness nobody had planted was found by the look at the screens: the Vietnamese warning about the shelf can be read as "locks for 30 seconds". The reviewer before had called it a preference only. It stands open in the report.

## What the run changed in the scripts
- The session for the meaning wrote `DIFFERENT` and `HIGH` where `FAIL` and `Major` were expected, and the script took that for a pass. **This would have let a fault through** if the reviewer had not found it too. Now every other word than a pass counts as a serious fault, an empty verdict stops the step, and both are tested. The step was run again with the same tables.
- Messages with plurals were reported as broken because their branches differ, as they have to. Corrected, with a test.

## What this does not show
- Quality for people: nobody who speaks German or Vietnamese as a first language has judged the texts. Whether they equal those of an agency is **NOT YET VERIFIED**; no comparison was made.
- Independence beyond separate sessions: all are the same model and can share a mistake. That they looked only into their folder was asked of them, and cannot be proven here.
- The real product: the screens are simple drawings with a common font. Figma was not used.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
