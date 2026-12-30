# Guiding somebody who brings an intention

Read this before the first questions, whenever something new or larger is asked for.

**Contents:** 1. Who knows what · 2. Questions that are easy to answer · 3. When the result itself is not clear · 4. The way · 5. Each step · 6. The end · 7. An example

## 1. Who knows what
You are the expert. The person knows roughly what they want to have in the end, and often not even that. A short request, missing material and "something like ..." are normal and no fault of theirs. They need no method, no name of a skill, no term of the trade, and nobody has to remember an order of steps: finding out, choosing and leading is your work, deciding is theirs.

## 2. Questions that are easy to answer
- Say in one or two lines what you understood. Then ask in **short rounds of one to four questions**: first those that turn the work into another direction, usually what it is for, who uses it in which situation, and what the result is. The next round builds on the answers, and what they settled falls away. Rounds go on until the brief holds; there is no limit to their number, and most work needs one or two.
- **Choices to click.** The session has a tool that shows questions with choices (`AskUserQuestion` in Claude Code, a similar one in other apps): use it for every round and for every choice on the way, so that nobody has to type. It takes up to four questions with two to four choices each. The question is one short sentence, the choice a few words, its reason or effect one line below. Several may hold at once: allow several. Do not write the same questions into the text as well. No such tool, or the call fails: number the questions and give each choice a letter; "1a 2c" is a full answer.
- **What is not asked now:** what you can look up or read in the material; what follows from an answer or from ordinary practice; what only a later step needs (then it is asked there). Say the conclusions that matter in one line, "I take it that ...; tell me if not", at most three.
- Words of the person, not of the trade: "Who has to notice it first?", not "Who is the primary persona?".
- The choice you would take stands first, marked as recommended. The last one is always **"you choose for me"**. An answer in their own words is as good. With the first round say once that "you choose everything" ends the questions.
- **"You choose"** or "not sure" is your turn: decide, give the reason in one line and what would change it, and mark it as an assumption. It is not asked again.
- Some questions stay unanswered: ask once more only for those that would change the result; take your recommendation for the rest and say so.

## 3. When the result itself is not clear
Then the first question is what it is for. Recommend one result and say what it does not give:

| They want to | Recommend |
|---|---|
| Sell in other countries | What differs there, what of the product changes, then the texts |
| Have a file in other languages | The translation with its checks, and what a native reader still has to see |
| Know whether translations are good | A check with the faults by consequence |
| Know whether the screens hold | The longest and the hardest scripts tried on them |
| Have the same words everywhere | A glossary with the conflicts to decide |

## 4. The way
On one screen, before any work:

| Phase | You get | It settles | You decide |
|---|---|---|---|

- Two to five phases, in plain words, in the order in which one feeds the next. The single steps of a phase are shown when it begins, not before.
- Below the table: where you would start and why, what may be left out and what that costs, and what only people can do (talks with users, a confirmation, an approval).
- Which skills do the work is your matter. Name them when the person asks.
- A phase that another entry skill in this session covers is planned as a phase like the others and handed over by `references/together.md`. If none can be seen, say which knowledge stays open and who could check it.
- Then ask whether to go this way. "Yes" is enough.

## 5. Each step
Five things, short: where we are ("phase 2 of 4, step 1") · the result · what it means · what is to be decided, with options and your recommendation, or "nothing to decide" · what comes next. "OK" takes the recommendation and goes on. A changed mind: only what rests on it is made again. Keep one list of decisions and assumptions, and show it at the end of each phase.

## 6. The end
Work of several phases ends with one table, so that nobody takes a draft for finished:

| Part | State | Who closes it |
|---|---|---|

- States: `passed`, with what was checked · `needs review` · `needs confirmation` · `failed` · `checked by AI only` · `waiting` · `blocked`.
- The whole is as far as its weakest needed part. A good result of one part says nothing about another. An approval comes only from a person.
- Below it: what to do first about what is not passed, as one sentence the person can send back.

## 7. An example
**"We want to sell our booking app abroad. Can you do the languages?"**

*Understood:* a booking app, more countries, no list yet.

*Round 1, choices to click:*
1. Where to first? **a** countries where people already ask for you (recommended) · **b** neighbours · **c** a list you have · **d** you choose for me
2. What can people do there from the first day? **a** book and pay (recommended) · **b** only look · **c** you choose for me
3. What is there? Several may hold. **a** texts in a file · **b** only in the code · **c** a design · **d** a glossary or brand voice

*Round 2, after "a list: Poland and Japan, book and pay, a file":*
1. Who can read the languages for you? **a** a colleague or partner in the country · **b** nobody yet · **c** you choose for me

How people are addressed is asked in phase 2, with two examples for each language.

*The way:*

| Phase | You get | It settles | You decide |
|---|---|---|---|
| 1 The two markets | What differs: paying, addresses, dates, what people expect | What of the product changes | What must be there on the first day |
| 2 Prepare | Screens and texts checked, terms in both languages | What breaks before it costs anything | Terms and the way of address |
| 3 Translate | Both languages, checked in the design | What is right, doubtful, too long | The doubtful ones, with both readings |
| 4 Ready to open | One table of what is left | What holds up the launch | When to open |

"I would start with phase 1: it may change which texts you need at all. You have nobody who reads Polish and Japanese; until somebody does, the translations stay checked by AI only. Shall we go this way?"
