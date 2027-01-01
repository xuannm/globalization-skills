# Screens and code: room for others

A short lecture on five skills. You need none of this to use them: say what you want, and `xnm-glob` chooses.

## The one idea

Each product speaks the language of its first maker, also where no word stands. That a word is short. That one reads from the left. That there is one and many and nothing between. That a name has two parts and only plain letters. Nobody decided this; it seemed natural. Making a product international means finding what seemed natural. It costs little before the first translation and a lot after the fifth, because each language brings the same fault to light again.

## Before translating

### Screens that hold · `xnm-global-ui`
**Does this design hold in other languages?**

![A button with the English word fits exactly. The German word is twice as long, Thai higher, Arabic runs the other way. Room is planned before.](figures/screens/global-ui.svg)

**The heart of it.** A short word needs the most room in translation: "Save" doubles its length, while a long sentence grows by perhaps a third. Letters differ in height, since Thai stacks its marks. And in Arabic the page begins on the right.

**Foundation.** [Tversky and others 1991](sources.md#tversky91): people lay out order in the direction in which they read. How much longer a translation gets is known only roughly and depends on length and language. *Evidence: mixed.* **In the skill:** one long, one tall and one right-to-left language are tried first.

**Why in this order.** Three languages show nearly all kinds of trouble: a long one, one from the right, one with tall letters. Room is made by the layout and not by smaller letters. Only when the page holds comes the second question: should it be different there? That needs evidence, not a picture of "the Japanese".

- **Easy mistake:** testing with English, repeated twice.
- **Not for:** whether the translation is right.
- **Example:** Labels above the fields instead of beside them. One change, and eleven languages fit.

### Looking into the code · `xnm-i18n-readiness`
**What in the program stands in the way?**

![A sentence made from three pieces works in English. In German the order changes, in Polish the word needs one of three forms.](figures/screens/i18n-readiness.svg)

**The heart of it.** Programmers glue sentences: "You have" + number + "files". In English that works. Polish has one form for one, another for three, a third for five. German wants the verb at the end. The glued sentence cannot be translated by anybody.

**Foundation.** [Parnas 1972](sources.md#parnas72): text, format and order are decisions that change. Hidden in the program they stand in the way. *Evidence: model.* **In the skill:** signs by script, then somebody reads the line.

**Why in this order.** A script finds signs: fixed texts, glued sentences, formats, sorting. A sign is no fault yet; somebody reads the line. Then a play text with long strange letters is put in, and everything that still speaks English is not in the files. That needs no translator.

- **Easy mistake:** four hundred hits as a list. Mostly there are three causes.
- **Not for:** repairing.
- **Example:** Six places build a sentence from pieces. One function is to blame.

## Build

### So that it stays · `xnm-i18n-engineering`
**How does a new language come without touching the program?**

![The program holds no words, only keys. Beside it lies one file for each language. A new language is a new file.](figures/screens/i18n-engineering.svg)

**The heart of it.** What varies is taken out of what stays. That is an old principle of software; David Parnas wrote it down in 1972. The program knows only the key. Words, plural and order lie outside, in one file for each language.

**Foundation.** [Parnas 1972](sources.md#parnas72) carried out: the program knows a key and nothing of the language behind it. *Evidence: model.* **In the skill:** whole sentences and plural rules in files, and a check at each change.

**Why in this order.** What the project already uses is kept, for a second tool for the same is one too many. Whole sentences go into the files, with numbers inside and rules for the plural. Dates and sums are left to what the system knows about each country. A check at each change prevents fixed words from creeping in again. And when a key, a file format or the library itself changes, it is settled first who still relies on the old one: the code, every translation, the apps already installed.

- **Easy mistake:** an "s" that is added when it is more than one.
- **Not for:** writing the texts.
- **Example:** Polish comes. One file with four forms, and no line of the program.

## Look at it

### In its place · `xnm-visual-qa`
**Does the real text fit where it stands?**

![Three screens with real text. One is cut, one breaks badly, one touches the picture. Seen side by side.](figures/screens/visual-qa.svg)

**The heart of it.** A right word can be cut in the middle and become a wrong one. The list does not show it, only the place does.

**Foundation.** Room is geometry. It can be measured in the design, and nothing has to be believed. *Evidence: craft.* **In the skill:** longest text, narrowest window, largest letters first.

**Why in this order.** The worst first: longest text, narrowest window, largest letters. It is measured in the design, since a picture shows what one sees, not how much room there was. Then all languages of a screen lie side by side; so one sees at once whether it is the word or the layout. A picture of old words proves nothing for the new ones.

- **Easy mistake:** shortening the text until it says nothing.
- **Not for:** the quality of the translation.
- **Example:** "Jetzt buch…" In five languages the same button is too narrow. That is a matter for the design.

### In the running product · `xnm-functional-qa`
**Does the product work in this language?**

![Right words, wrong behaviour: a name with an accent is refused, a list is sorted wrongly, 3/4 is read as April instead of March.](figures/screens/functional-qa.svg)

**The heart of it.** All words can be right and a woman called Müller cannot sign up. Whether it is well said and whether it works are two tests with two results. One does not replace the other.

**Foundation.** [Saltzer and others 1984](sources.md#saltzer84) in practice: only the whole, in the hands of a user, shows that it works. *Evidence: craft.* **In the skill:** real names, addresses and dates of the country.

**Why in this order.** It begins with what the product has: paying, mail, search. Then cases with real data from there: a name with accents, an address without a postcode, a date that could be two. Tested is only what somebody did in a real version, with proof. Reading the code is no test.

- **Easy mistake:** switching the language once and looking at the start page.
- **Not for:** the wording.
- **Example:** "3/4" was April for the one and March for the other. The appointment was missed.

## What to take home

- Ask at each fixed size: for which word?
- Never glue a sentence.
- Repair the layout before you shorten the text.

All examples are invented. Each skill names its sources at its end: [all skills](../../SKILLS.md).

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
