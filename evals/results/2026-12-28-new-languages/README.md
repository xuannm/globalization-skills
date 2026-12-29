# Nine more languages: does the general guidance help?

24 short texts of invented everyday apps in Dutch, Russian, Hindi, Finnish, Italian, Slovenian, Uzbek, Croatian and Canadian French: 216 translations by one session without and 216 by one with the guidance of `languages.json`. Two readers (Opus 5.6, Sonnet 5.6, one maker) judged both without names. **No person who speaks these languages has read anything.**

| Language | Weighted errors for 100 texts, without | with |
|---|---|---|
| nl | 2.1 | 0.0 |
| ru | 2.1 | 0.0 |
| it | 2.1 | 0.0 |
| fr-CA | 0.0 | 0.0 |
| fi | 2.1 | 2.1 |
| hi | 0.0 | 2.1 |
| sl | 0.0 | 3.1 |
| uz | 0.0 | 4.2 |
| hr | 0.0 | 7.3 |

No critical and no major fault in either. 141 of 216 translations are the same word for word. The readers agree on 197 of 216 choices.

**No gain is shown.** The texts are easy, and the assistant writes these languages without help. In Croatian and Slovenian the hint about the gender of a person led to clumsy forms with a slash, `Spremio/la: {name}`. A line against them was added afterwards and has not been measured. In Uzbek the guidance did one thing a script can see: 12 of 24 texts without it wrote the letters oʻ and gʻ with another sign, none with it.

What the guidance is good for, then: consistent spelling, address and signs that a script can check, and a place where a project puts its own rules. It is no proof of quality.

## What the trial corrected
The scripts called right texts wrong: Italian "almeno 8" was read as minus 8, and 18:00 written as 18.00 or 18 h counted as another number. Both are corrected and have tests.

## Choice of the skill
Sixteen requests of [requests-3.json](../../ask/requests-3.json), decided by one session: the expected skill first in 14, an accepted one in the other 2, no forbidden one. Decisions: `files/routing-decisions-3.json`.

---

© 2026 xuannm. Localization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
