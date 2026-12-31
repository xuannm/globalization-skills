# The source text before translation

One unclear source text gives one wrong translation in every language, and each looks right by itself. So the source is read once, before anybody translates, and a question is asked once for all languages.

This finds texts that can be read in two ways or say too little. It does not polish style. Who owns the text decides; nothing is reworded silently.

## How
1. `python scripts/source_check.py look strings.csv --out source_check.csv --terms terms.csv` lists signs. It knows words of English and Vietnamese, and signs that hold in any language. It is no reader: a text without a sign can still be unclear.
2. Read every row with a sign, and every text of risk 1 and 2, with the questions below. Other languages: read all of them. Set `Outcome`; add rows for what the script did not see (`Sign` = `READ`).
3. Show the user the questions, most harm first, at most ten at a time. Each question gives both readings and can be answered by somebody who knows the product. Do not ask what the design, the spec or the terms already say.
4. `python scripts/source_check.py apply context.csv source_check.csv --out context-2.csv`: open questions hold back only their own text, answers go into `Notes`, a new wording goes into the source text with the name of who decided.
5. A reworded source belongs into the source file too, with a new `Source_Revision`. Texts translated before are then `STALE` (xnm-change-detection).

For a handful of texts without files, do the same in the answer: one line for each unclear text, both readings, one question. Translate the others meanwhile.

## Questions while reading
| Ask | Unclear | Clear |
|---|---|---|
| Is it an order, a state or a thing? | `Open` | `Open the door` / `The door is open` |
| Who does it, to what? | `Must be confirmed` | `The renter must confirm the booking` |
| Can one word mean two things here? | `You may not leave the lamp on` | `Do not leave the lamp on` |
| What does "it" stand for? | `It could not be saved` | `The booking could not be saved` |
| What does "only", "not", "all" belong to? | `All tools are not insured` | `Some tools are not insured` / `No tool is insured` |
| Is the last value or day included? | `Valid until Friday` | `Valid through Friday, 18:00` |
| What stands in the variable? | `{0} is ready` | `{tool_name} is ready` |
| Does the number change the word? | `{count} day(s)` | a plural rule, or `Days: {count}` |
| Is it a piece of a sentence? | `Delete ` + name | `Delete {name}?` |
| Does it say what happens then? | `Continue?` before a payment | `Pay 12 € now?` |
| Does a reader elsewhere know it? | `Ballpark price`, `Summer offer` | `Estimated price`, `Offer until 31 August` |

## Outcome
| | When | What follows |
|---|---|---|
| `ASK` | two readings that lead to different translations, written out and compared, and neither terms, an approved text in another language, design nor specification decides | `Reading_A`, `Reading_B`, `Question`; the text waits as `HOLD` |
| `REPAIR` | the meaning is certain, the wording makes a mistake likely | `Proposed_Source`; the text goes on. The owner takes the wording or not |
| `NOTE` | low risk, one reading is far more likely | `Reading_A`; the translator is told, marked as assumed |
| `CLEAR` | the sign means nothing here | nothing |

- Risk 1 is never `NOTE`: an assumed reading of a warning is a guess. Write the translation under both readings: the same words, or one reading ruled out by a source that is named, is `CLEAR`; otherwise ask.
- `Proposed_Source` changes as little as possible, keeps terms and variables, and adds no fact. It never stands in `New_Source` unless a person decided it: `Decided_By` holds that name.
- A text that somebody already approved, or that a law or a standard prescribes, is not reworded: `ASK`, to its owner.
- An answer about one text can settle others: look for the same word, and put a repeated one into the terms.

## Say at the end
Texts read and by whom (script, this session, a person); questions open; assumptions made; what nobody read. Never "the source is clear". What shows only afterwards, as the same fault in several languages, is traced to its cause by xnm-translation-qa.

## Where the signs come from
- One idea in a sentence, no idioms, articles kept, no stacks of modifiers, one word for one thing, care with words in -ing and -ed: [Microsoft Writing Style Guide, global communications](https://learn.microsoft.com/en-us/style-guide/global-communications/writing-tips).
- Short sentences, a noun in place of an unclear pronoun, few negatives, at most two nouns before a noun, clear dates: [Google developer documentation style guide, writing for a global audience](https://developers.google.com/style/translation).
- One text used in several places ("On" has three forms in Spanish): [W3C, re-using strings](https://www.w3.org/International/articles/text-reuse/).
- Sentences put together from pieces, variables that change places: [W3C, composite messages](https://www.w3.org/International/articles/composite-messages/).
- Assumption of this library: the limit of 25 words for a long sentence, and the lists of words with two readings. A project may set others.
