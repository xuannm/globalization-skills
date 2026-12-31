# Case study: a dialog goes to Germany

A question before something is deleted for good. It works in English and becomes dangerous in German, although every word is translated correctly. "Meadow", a tool library, is invented; the first design was drawn for this example, with habits that are common in designs made for one language.

![Before: the dialog works in English; in German both buttons are cut to “Ausleihverlauf…”. After: in German both buttons stand below each other with their whole text, deleting is red, dates are written with the month as a word. The same design mirrored in Arabic.](../../pictures/case-delete-dialog.svg)

## 1. The first design
Two buttons side by side, just wide enough for the English words, and dates typed in as text: [before.html](before.html). Open it with `?lang=de` for German.

## 2. What the AI found

| # | Problem | Evidence |
| --- | --- | --- |
| 1 | **Both buttons begin with the same long word and are cut before the one that matters.** "Ausleihverlauf behalten" keeps the history, "Ausleihverlauf löschen" deletes it. In German the verb stands at the end | room 128 px; needed 161 and 156 px |
| 2 | The date 03/04/2027 is part of the design. It is the 3rd of April in Britain, the 4th of March in the United States, and no German form | fixed text in the page |
| 3 | Only the word "permanently" says that nothing comes back | open question in the [list of source texts](../../../evals/results/2026-12-28-whole-path/files/source-texts.csv) |

The translation is not the fault. The repair belongs in the design.

## 3. The decisions

| # | Decided | Turned down, and why |
| --- | --- | --- |
| 1 | Buttons below each other over the full width, two lines allowed | **Shorter German words:** repairs one language, the next one breaks again. **Smaller letters:** harder to read, still no room to spare. **Only "Yes" and "No":** easy to mix up when something is deleted |
| 2 | The system writes the date for language and country, with the month as a word | German dates typed in by hand: wrong again in the next market |
| 3 | One more sentence: "You cannot undo this." | Leaving it to the title: easy to miss in both languages |
| 4 | The button that deletes is red, and a bin stands above the title | The green of ordinary actions for both: the colour said "go on", not "this is final" |

The change is made once, in the component, and helps every language.

## 4. The design after the changes
[after.html](after.html), again with `?lang=de`, and with `?lang=ar` for Arabic.

| German text | Room before | Needed before | Room after | Needed after |
| --- | --- | --- | --- | --- |
| Ausleihverlauf behalten | 128 px | 161 px, cut | 252 px | 184 px |
| Ausleihverlauf löschen | 128 px | 156 px, cut | 252 px | 178 px |

After the change the letters of the buttons are larger, 16 instead of 14 px, so the words need more room and still fit.

**Checked again:** all four German texts of the dialog fit, also with letters 30 % larger. A look at letters twice as large found a fault of the new design: the title moved off the top of the screen. The dialog now scrolls.

**The next language as a test of the design:** in Arabic the page is mirrored and needs no other change. The buttons need 177 and 151 px of 252. The measurement asks for one look by a person: a number stands inside the Arabic title.

## 5. What a person still has to confirm

| Question | Who |
| --- | --- |
| Do the German texts sound right? Title and buttons are `AI_CHECKED`, the new sentence, the tools and the dates are `DRAFT`. None is `APPROVED` | A native speaker |
| Do the Arabic texts sound right? All of them are `DRAFT`: written to test the design, checked by nobody. Which country, and which digits? | A native speaker, the team |
| Does a history have to be kept for some time, or be deleted on request? | Legal, for each country |
| Is it clear at a glance which button deletes? Red helps those who see it; the words have to be enough without it | A test with users |
| Does it hold in the real product, with its font, on real phones? | Developers, testers |

## How it was made
| | |
| --- | --- |
| Title and buttons in German | from [an earlier run](../../../evals/results/2026-12-28-whole-path/README.md), translated and checked in separate sessions |
| Arabic texts | drafts of 31 December 2026: [arabic.csv](arabic.csv) |
| Review, new design, second check | 30 and 31 December 2026, by one assistant that judged its own work |
| Skills | `xnm-global-ui`, `xnm-visual-qa` |
| Measured | in a browser on a computer, from drawings, with the font Inter, for Arabic with IBM Plex Sans Arabic |

The measurement can be repeated from the top folder of the repository; it needs the Python package `playwright` with a browser:
```
python plugins/process/xnm-globalization/skills/xnm-visual-qa/scripts/screen_fit.py measure docs/examples/case-delete-dialog/before.json docs/examples/case-delete-dialog/german.csv --locale de-DE --out fit
```
With `after.json` in place of `before.json` it measures the new design, with `--scale 1.3` larger letters, and with `arabic.csv` and `--locale ar-AE` the Arabic texts.

Results vary between runs and models.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
