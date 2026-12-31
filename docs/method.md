# The method in pictures

How the library works and why it was built like this. For everyday use you need none of it: `xnm-glob` and a sentence are enough.

## It reads the texts, the languages and the risk
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="pictures/how-it-works-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="pictures/how-it-works-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="pictures/how-it-works-dark.svg">
  <img src="pictures/how-it-works.svg" alt="The sentence “Our 60 shop texts in German and Thai, please. We open in May.” is read in four parts: the texts, the languages, the risk and the material. xnm-glob chooses xnm-localization-project and xnm-project-knowledge, leaves two other skills for later, and gives the file with a status for each text. A person approves.">
</picture>

**Why:** a language is never guessed, and a payment text needs more care than a label. Both are settled before the first word is translated.

## Meaning and terms come before translation
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="pictures/together-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="pictures/together-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="pictures/together-dark.svg">
  <img src="pictures/together.svg" alt="Five skills in a row, from meaning to terms, translation, check and screens. Each takes what the last one made; faults go back to the translation and are checked again.">
</picture>

**Why:** "Open" can be a command or a state. Without the screen a translator has to guess, and a wrong guess returns in every language. So the place and purpose of a text and the approved terms come first. More: [the workflow](localization-workflow.md).

## One session translates, another reads it back
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="pictures/two-readers-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="pictures/two-readers-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="pictures/two-readers-dark.svg">
  <img src="pictures/two-readers.svg" alt="One session translates a warning into German. Another, which never sees the source, reads it back: “Turn the device off during the update.” Compared with the source, a “not” is missing. A script, a second translation, a reviewer and a person look at the rest.">
</picture>

**Why:** one session that checks itself reads what it meant. The reader of the back-translation gets only the translated sentence; the reviewer does not learn who wrote which version. Each check sees another kind of fault, and none sees all of them: [what each check can see](translation-quality.md#what-each-check-can-see).

**The risk decides how much is done.**

| Text | Goes through |
| --- | --- |
| A warning, a payment, a consent, deleting | everything, with two translations, a reader without the source, a reviewer, and a list of what a person has to decide |
| Ordinary labels and hints | translation, script, review by another session |
| A quick look at harmless texts | a short way; the result stays a draft |

**Where it ends:** two sessions of the same model can make the same mistake. If your assistant offers no separate sessions, the answer says so and does not call the check independent. `APPROVED` is set by people only.

## A text that does not fit is a fault of the design
[A dialog goes to Germany](examples/case-delete-dialog/README.md) shows it: shorter words repair one language, another layout repairs all of them.

**Why:** a team has one design and many languages. What is repaired once in the component does not come back with the next language.

**Go deeper:** [the lectures](skills/README.md) take every skill by itself, with the theory it stands on.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
