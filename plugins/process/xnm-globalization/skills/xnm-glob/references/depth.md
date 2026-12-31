# The depth picker

Read this when a job is large enough to ask for its depth and nobody has said it. The user picks one of three levels with one click; you say what differs and which one you advise.

**Contents:** When it is shown · How it is shown · What differs · Which one is advised · After the choice

## When it is shown
| The request | Do |
|---|---|
| A word for the depth, in any form: `--quick`, "just a draft", "as carefully as you can", "for the release" | That is the choice. No picker, no lesson about the right form |
| A question, one word, up to 20 harmless texts | No picker. The row of the entry skill that fits decides |
| Anything larger, and nothing about depth | The picker, once, **before the work starts** |
| A thin request for something new | The same, together with what aims the research, in one round. It is a question about the work, not about the feature |
| Already chosen in this conversation, or handed over by the skill or workflow that called you | That level holds until the user changes it. Never ask twice for one job |
| "You choose", no answer to the picker, a scheduled run, a subagent, a call nobody can answer | Take the level you would advise and say so in half a sentence |

A form that is only half right ("--thorough", "level 2") is read by its sense. Two senses fit: the picker.

## How it is shown
**With a tool for choices** (`AskUserQuestion` in Claude Code, a similar one elsewhere): one question, **one answer only**, so that it shows as a list of round buttons. Three choices, always in the order Quick, Standard, Deep, so that people find them again; "(advised)" stands behind the name of one. Under each name one line: what they get, what is left out. No table beside it, no other text that says the same.

| Name | The line below it (a file for two languages) |
|---|---|
| Quick | One translation, one look for the worst faults. It stays a draft. Not checked: sense against the source |
| Standard (advised) | Each text is translated and reviewed; the risky ones are also translated back. Not done: every check for harmless labels |
| Deep | Two translations of every text, review, translated back, read without the source. Takes longest; good before a release |


**Without such a tool:** the table below, cut to the rows that matter for this job, with A, B, C as heads and the advised one marked, then "Reply A, B or C". Then stop.

- Names and texts in the user's language, with the thing they gave: "How carefully shall I translate the settings page?", not "Select a depth level".
- The reason for the advice in half a sentence, from their request: "advised: customers read it".
- Say what truly differs for **this** job. No times or prices: only "shortest", "longer", "longest".
- Wait for the choice. Nothing is read, written or searched on a guess meanwhile, except what is needed to word the question.

## What differs
| | Quick | Standard | Deep |
|---|---|---|---|
| **Translation** | `quick` or the short route: one version, placeholders and limits checked; `DRAFT` | `standard`: review for each text, the sense compared where its risk asks for it | `high`: two translators, review, blind back translation, comparison, a reader without the source, for every text |
| **A check of translations** | Wrong sense, missing texts, broken placeholders | Every check the skill holds, the serious findings looked at again | Every row in every language, terms and voice, every finding tested |
| **Markets, names, screens** | The few points that matter, two or three markets or examples | The skill as it is written, with sources | Every market and check that is touched; important facts from two sources |
| **You receive** | The texts or a short answer | The result, with a report where one belongs | The same, with coverage and a list of what a person has to decide |
| **Good for** | A first look, a draft for the team | Ordinary texts of a product | A first release in a language, pages for customers, a store listing, a launch |
| **Effort** | Shortest | Longer | Longest |


**The same at every level:** texts of Risk 1 (safety, health, law, money, consent, personal data) go through every step, placeholders are checked, and what was not checked is said. The picker says so in one short clause whenever such a part is in the material.

## Which one is advised
**Deep** for a first release in a language, pages for customers, a store listing, a release or a launch, or where most texts carry safety, health, law, money, consent or personal data. **Quick** for a first look that goes nowhere yet. Otherwise **Standard**. A few risky texts among many: advise Standard and say that these are checked with every step anyway.

## After the choice
- Begin at once; do not repeat the choice, beyond half a sentence.
- The level says how much is looked at and how hard it is checked. How long the answer is follows its reader.
- A risk found on the way: its part is looked at closely, also at Quick. Say it in half a sentence.
- Research for a new market or name follows the level too: Quick shortens it and says so, it does not skip it.
- At the end of a Quick job name what was not looked at. The next step may be the next level: "Look at the rest too."
- "Deeper", "that is enough" changes the level from there on; what is done is not done again.
