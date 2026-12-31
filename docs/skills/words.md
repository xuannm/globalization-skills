# Words: does the meaning arrive?

A short lecture on fourteen skills. You need none of this to use them: say what you want, and `xnm-glob` chooses. Step by step it stands in the [workflow](../localization-workflow.md).

## The one idea

Translating is not exchanging words. A sentence is an instruction to build a picture in another head. The translator reads it, builds the picture, and writes an instruction for a head with other habits. Eugene Nida asked for this: not the same form, but the same effect. It can go wrong at three places, when the source is unclear, when the new sentence says something else, and when the reader pictures something else. Each place needs a check of its own, and one cannot stand in for another.

![A thought goes through words into another language and is read there. At each step something can be lost, and the reader shows whether it arrived.](figures/words/loss.svg)

And one more thing: whoever knows what was meant reads it there, even if it does not stand there. That is why nobody here judges their own work.

## Begin

### The entry · `xnm-glob`
**Which texts, into which languages, and how careful?**

![A sentence is read in four parts: which texts, which languages, how risky, what is there. Then the shortest way that is safe.](figures/words/glob.svg)

**The heart of it.** Care costs time, and not every text needs the same. "Save" wrongly translated annoys. "Do not open" wrongly translated burns somebody. The risk sets the way, not the number of words.

**Foundation.** [Reiss and Vermeer 1984](sources.md#reiss84): a translation is judged by its purpose in the new place, not by nearness to the old text. *Evidence: model.* **In the skill:** purpose and risk first, then the way.

**Why in this order.** First what is there and what you want. Then the shortest way that is safe enough for this risk. What the files already say is not asked. Your own terms come before everything the library knows.

- **Easy mistake:** the full process for ten drafts, or none for one warning.
- **Not for:** questions that no translation belongs to.
- **Example:** Sixty texts of a shop into German and Thai: fifty-six go quickly, four about paying and returns go through every step.

### The project · `xnm-localization-project`
**Which languages, and what is missing in each?**

![One source language and five targets with their state: ready, 12 missing, not started, resting. A new language touches none of the others.](figures/words/localization-project.svg)

**The heart of it.** With five languages nobody remembers any more what is finished. Memory must not lie in a chat, it lies in one small file.

**Foundation.** [Parnas 1976](sources.md#parnas76): in a family it is written down what is shared and what differs. *Evidence: model.* **In the skill:** one source, and each language with a state of its own.

**Why in this order.** Source and targets are written down once. A new language gets its own work and touches no other. "Leave it out" and "delete it" are two things, and only the second needs a clear yes, for it cannot be taken back.

- **Easy mistake:** taking English for the source because it mostly is.
- **Not for:** translating itself.
- **Example:** "Polish as well, please." 640 texts to do, and German stays as it was approved.

### Your own knowledge · `xnm-project-knowledge`
**What has your team already decided?**

![The method belongs to the library. Words, voice and markets belong to you and lie in your files. Another project is another folder.](figures/words/project-knowledge.svg)

**The heart of it.** A method can be learned from a book, your word for "guest" cannot. So the library holds the way of working and none of your words. They stay with you.

**Foundation.** [Parnas 1972](sources.md#parnas72): what changes for different reasons is kept apart. Method and your words change for different reasons. *Evidence: model.* **In the skill:** your files are read and never mixed into the library.

**Why in this order.** Your files are read as they are, with your headings. Only what is unclear is asked, once. What two files say differently is shown to you and not settled in secret. Then it is said what was assumed because no file spoke of it.

- **Easy mistake:** waiting with the work until the large glossary is ready. One list will do.
- **Not for:** finding new terms.
- **Example:** A table with the columns "Ours" and "Never" is enough. It is understood as terms and bans.

## Know before you write

### Place and meaning · `xnm-context-builder`
**What does this text do, and where?**

![The word Open with two readings: a command on a button, a state on a sign. Only the place decides.](figures/words/context-builder.svg)

**The heart of it.** A word alone has no meaning, only possibilities. Ludwig Wittgenstein put it in one sentence: the meaning of a word is its use. "Open" on a button is a command, beside a clock it is a state. German has two words for it.

**Foundation.** [Wittgenstein 1953](sources.md#wittgenstein53): the meaning of a word lies in its use. That texts without a place are misread is daily experience in the trade. *Evidence: strong.* **In the skill:** place, reader and result for each text, before translating.

**Why in this order.** Texts are joined with their screens, first by number. Matching by equal words only finds candidates, since "Off" stands in many places. For each: what is it, who reads it, what follows? If both readings fit, one question goes out, before translation and not after five languages.

- **Easy mistake:** sending a list of words without pictures to a translator.
- **Not for:** the translation.
- **Example:** One question about "Open" saves twelve corrections.

### Terms · `xnm-terminology-manager`
**What is this thing called, and what is it never called?**

![One thing had three names in one product. Now it has a name, with what it means, what it is not, and which word is banned.](figures/words/terminology-manager.svg)

**The heart of it.** In a poem one varies the word, in an interface a second word means a second thing. A term therefore needs not only a name but a border: what is it, and what no longer?

**Foundation.** [Furnas and others 1987](sources.md#furnas87): two people seldom choose the same word for one thing by themselves. *Evidence: strong.* **In the skill:** one thing, one definition, one word, and how firmly it binds.

**Why in this order.** First the thing with its definition, then the word in each language. How firmly it binds is said as well, for "must" and "better" are not the same. An exception has a reason and a place. Only what people have approved counts as decided, and only that can stop a text.

- **Easy mistake:** a glossary of four hundred words that nobody has decided on, or a word forced into a sentence where it means something else.
- **Not for:** whole sentences.
- **Example:** Basket, cart and bag were one thing. Now one is right and one is banned.

### What others say · `xnm-competitor-benchmark`
**Which word do people there already know?**

![Four brands in one market, each with the word they use and where it stands. Three say the same, which is a habit and no proof.](figures/words/competitor-benchmark.svg)

**The heart of it.** Users have learned their words elsewhere. Against a known word a better one mostly loses. But what brands write is a habit and no verdict: they may all have copied from one another.

**Foundation.** [Jansson and Smith 1991](sources.md#jansson91): who has seen an example takes over also its faults. A frequent word is therefore known, not right. *Evidence: mixed.* **In the skill:** page and day for each word, and an empty field where nothing was found.

**Why in this order.** Only official sources of the right market are read, each with its address and day. Where nothing is found the field stays empty. A word from memory would look exactly like one that was found.

- **Easy mistake:** Canadian pages for France.
- **Not for:** deciding which word is right in your sentence.
- **Example:** Two of three brands say "Warenkorb". That is a good reason, with a page to it.

## Write

### Translating · `xnm-translation`
**How would somebody there say this?**

![First the meaning is written down, then sentences are made from it. Word for word goes past the meaning.](figures/words/translation.svg)

**The heart of it.** Jean-Paul Vinay and Jean Darbelnet asked what is said in this situation, not what these words are. "You're all set" is, word for word, nonsense in German. The situation is: it is done. For that there is a word.

**Foundation.** [Nida 1964](sources.md#nida64): the same effect counts more than the same form. [Vinay and Darbelnet 1958](sources.md#vinay58) name the ways to it, up to a quite different sentence for the same situation. *Evidence: model.* **In the skill:** meaning, terms, sentence, length, in this order.

**Why in this order.** First the meaning is settled, then terms, then the sentence, then the length. Several versions of an important title come with what each of them really says. The own work is not judged here. For that a second session is called which has not seen the thoughts of the first.

- **Easy mistake:** politeness from English. "Please" in each line sounds like begging in some languages.
- **Not for:** approving. That is done by people.
- **Example:** "You're all set." becomes "Fertig."

## Check

### Reading back · `xnm-translation-qa`
**What does it really say there?**

![A reader who does not know the source reads the translation back. Compared, the missing not comes to light.](figures/words/translation-qa.svg)

**The heart of it.** The brain fills gaps with what it knows. So the reader must not know. One session sees only the translation and says what stands there, however odd. Only then is it laid beside the source, and a lost "not" stands out like a missing tooth.

**Foundation.** [Brislin 1970](sources.md#brislin70) proposed to translate back and compare. [Behr 2017](sources.md#behr17) shows what that misses, and that it raises false alarms. [Lommel and others 2014](sources.md#lommel14) offer a shared list of kinds of faults. *Evidence: mixed.* **In the skill:** blind reading first, then comparing, and never as the only check.

**Why in this order.** Blind first, compared later. The other way round would be worthless, for one cannot forget what one has read. Then each fault gets a kind and a weight. If the same one turns up in many languages, its cause may lie in the source; that is a sign to look, not a proof.

- **Easy mistake:** "Sounds good" as a result.
- **Not for:** whether the product works in the language.
- **Example:** "Do not switch off." comes back as "Switch it off."

### Counting · `xnm-translation-check`
**What is missing, too long or without its number?**

![A table is compared with the design by a script: one text missing, one too long, one without its number.](figures/words/translation-check.svg)

**The heart of it.** A person who checks four hundred rows does not see row 312. A script does, and it has no opinion. So it gets what can be counted, and people keep what has to be understood.

**Foundation.** [Haynes and others 2009](sources.md#haynes09) found fewer deaths with a simple list in eight hospitals; [Urbach and others 2014](sources.md#urbach14) found no clear gain when it was ordered for a whole province. A list helps when it is really used. *Evidence: strong.* **In the skill:** what can be counted goes to a script, the rest to people.

**Why in this order.** The table is joined with the design. Only pairs that are certain are counted, doubtful ones stand apart. Then come variables, units, length, gaps. The result is a table with one row for each text, the worst on top, because one works through it.

- **Easy mistake:** "no hits" read as "well translated".
- **Not for:** the meaning.
- **Example:** "{n} nights" has become "Nächte". The number is gone, the sentence looks beautiful.

### One thing, one word · `xnm-consistency-checker`
**Do we say the same everywhere?**

![A setting is called Quiet mode, the message says Silent mode, the help Do not disturb. Three names suggest three things.](figures/words/consistency-checker.svg)

**The heart of it.** Three names suggest three things. People then look for a difference that does not exist, and find it annoying that nobody told them.

**Foundation.** [Grice 1975](sources.md#grice75): whoever changes the word lets the other expect another meaning. *Evidence: model.* **In the skill:** compared by thing and state, not by sentence.

**Why in this order.** It is compared by thing and state, not by sentence. For different can be right: "Turn on" on the button, "On" as the state. Only what contradicts itself is reported, with a proposal for one wording.

- **Easy mistake:** making everything alike until the button and the state have the same word.
- **Not for:** whether a word is right.
- **Example:** Quiet mode, silent mode, do not disturb: which one did I turn on?

### Asking readers · `xnm-reader-test`
**What do people there understand?**

![Three questions a stranger answers after reading: what will happen, who does it, can it be undone. The right answer was written down before.](figures/words/reader-test.svg)

**The heart of it.** All checks so far were made by somebody who knows about it. The last question can be answered only by one who reads it for the first time. "Is that clear?" is of no use, everybody says yes. "What will happen when you press it?" shows it.

**Foundation.** [Glenberg and others 1982](sources.md#glenberg82): people believe they understood a text when they did not. [Schillinger and others 2003](sources.md#schillinger03) found better blood values in patients whose doctor let them repeat it in their own words; one study, and no proof of the cause. *Evidence: strong.* **In the skill:** questions about what will happen, with the answers fixed beforehand.

**Why in this order.** Six to twelve texts, the dangerous ones first. What a right answer has to contain is written down beforehand, or every answer seems nearly right. Then the reading. An answer made up by an assistant is no answer, not even as an example. If a text changes, its test no longer counts.

- **Easy mistake:** asking the colleague who wrote the glossary.
- **Not for:** finding the readers.
- **Example:** "The pictures stay, don't they?" Two of five thought so. The sentence was right, and it did not arrive.

## Keep going

### What has changed · `xnm-change-detection`
**What has to be done again, and what not?**

![One sentence changed. Three translations rest on it, one picture and one approval. These five are done again, the other six hundred stay.](figures/words/change-detection.svg)

**The heart of it.** Whoever does everything anew is wasting, whoever does nothing is lying. On each text things rest: translations, pictures, approvals. If it moves, exactly these move.

**Foundation.** [Gotel and Finkelstein 1994](sources.md#gotel94): what is linked can be followed; what is not, nobody finds. *Evidence: model.* **In the skill:** what rests on this text, and only that is done again.

**Why in this order.** Two fixed states are compared. Then the kind is asked: words, meaning, term, room? If only the letters became smaller, one looks at the picture again and not at the translation. If the meaning changed while the words stayed, everything is open again.

- **Easy mistake:** comparing words only.
- **Not for:** the new translation.
- **Example:** The deadline is now 14 instead of 7 days. Five things to do, 640 stay.

### Checking the checks · `xnm-pipeline-eval`
**How much would our process find?**

![Twenty faults are planted. The checks find seventeen. The three missed are all of one kind, and that is the news.](figures/words/pipeline-eval.svg)

**The heart of it.** A net that catches nothing hangs in empty water or has holes. One knows only after putting fish in. So faults are planted whose number and place are known.

**Foundation.** [DeMillo and others 1978](sources.md#demillo78): small faults are planted on purpose, and one counts how many the test finds. The method has been used on programs ever since. *Evidence: strong.* **In the skill:** known faults, hidden answers, and what kind was missed.

**Why in this order.** The answers are kept away from the one who checks. Then it is counted what was found, also what was reported wrongly. More interesting than the share is the kind of what was missed. The number holds for this kind of text and this process, not for all time.

- **Easy mistake:** planting faults that anybody would see.
- **Not for:** repairing texts.
- **Example:** 17 of 20. The three missed were all wrong units, so units get a check of their own.

### May it go out? · `xnm-release-readiness`
**What is open, how bad is it, and who decides?**

![Two axes: how wrong the text is and what the product risks at that place. A small error beside the payment can weigh more than a large one on a hidden page.](figures/words/release-readiness.svg)

**The heart of it.** "Badly wrong" and "bad here" are two judgements. The first is made by somebody who knows the language, the second by somebody who knows the product. Whoever makes one from the other is mistaken in half of all cases.

**Foundation.** From risk analysis: how bad and where are two scales, judged by different people. *Evidence: craft.* **In the skill:** both apart, then joined, and a named person decides.

**Why in this order.** Both are collected apart and only then laid together. The result is not a colour but an order: stop, decide, repair later, note. A tick without proof is no tick. Approval is given by a person with a name, never by the AI.

- **Easy mistake:** "98 per cent translated", and the two per cent are the payment.
- **Not for:** checking the texts.
- **Example:** A small slip beside "Pay" waits for a person. A gross one on a hidden page is repaired next week.

## What to take home

- Ask first what the text does, then what it says.
- Let nobody check their own work.
- "Is it clear?" is no question. "What happens then?" is one.

All examples are invented. Each skill names its sources at its end: [all skills](../../SKILLS.md).

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
