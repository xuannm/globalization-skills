# 200 hard texts

Test material for translation: invented texts with what has to be true of a translation in any language. An assistant wrote them. No speaker of a target language has checked them: they are **no gold standard**, and a result here says nothing about a professional agency.

| File | Content |
|---|---|
| `cases.json` | 200 texts: ambiguous words 30, negation and condition 25, who does what 20, vehicle states 20, terms 20, culture and tone 15, naturalness 15, variables and markup 15, numbers and units 15, tight places 15, several screens 10. 75 translations to judge, most of them wrong in a way that is easy to miss |
| `design.json` | the same texts in an invented design, in the shape the design tool exports. It is **no real file of the tool** and proves nothing about one |
| `FROZEN.json` | hashes and the criteria for the 112 held-out texts, written before the first translation |
| `check_challenge.py` | checks all of this |

`evidence` says what decides the meaning: `x` the text alone, `d` the design, `r` a requirement that no design shows. A screen family is either in the development set or in the held-out set. Whoever changes a text makes a new set beside this one: the check fails otherwise.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
