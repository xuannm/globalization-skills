# Deciding about terms

Search for the heading of the case in hand. Examples are invented.

## One concept or two
Same word, and you are not sure: write one definition for both uses. Two concepts if **one** of these holds:
- the definition is wrong for one of them;
- they have different opposites, parts, owners or consequences (`Close` a window: open. `Close` an account: gone);
- a language of the project needs two words, and not only because of grammar.

Button and state of one thing (`Open`) are one concept with two rows by `Role`. Two concepts get two `Concept_ID`s, each with a definition, a `Context` that can be found in the texts (screen, object, feature) and a line "not to be confused with". The ID belongs in the context of each text too: without it the script can only ask which one is meant.

**A definition** says what kind of thing it is and what sets it apart from its neighbours, in one sentence that could stand in place of the word. Not with the word itself, not by examples alone, not what the thing "can" do.

## Relations
Note a relation only if it decides something.
| Relation | What follows |
|---|---|
| kind of (`gift card`, `card`) | the narrower word shows the broader one where the language allows it; what differs has to be heard |
| part of (`order`, `order line`) | never one word for both, also where people talk that way |
| opposites, steps of one process (`pause`, `resume`, `stop`) | chosen together, in one sitting; a change of one opens all |
| cause, tool, result (`payment`, `receipt`) | often mixed up by translators: say so under "not to be confused with" |

A longer term covers the shorter one inside it: `order history` has its own word and need not contain the one for `order`.

## Several words for one thing
| The other word is | Then |
|---|---|
| as good, no difference | one is preferred; the other goes after `\|` only if texts may really use both |
| short, spoken, for one channel | allowed there: own row with `Channel` or `Role` |
| old or of another team | `Forbidden_Target`, with the reason in `Note` |
| the name of another concept here | `Forbidden_Target`: this one misleads |
| what people type or say | kept for search and voice, never shown |

Not every other word is a fault. Ban what misleads or is retired, not what is merely less nice.

## How hard it binds
Ask what happens if a translator uses another word. Users cannot find the thing, or a contract, a price or a safety step changes: `mandatory`. It only reads less well: `preferred`. The word has other meanings in the same product: `contextual`, with `Context`. No row at all for ordinary words: a glossary that lists everything forces wrong words.

What the script makes of it (`qa_check.py`, `l10n_rounds.py`):
| Entry | Word missing | Banned word used |
|---|---|---|
| approved, `mandatory` or nothing said, at its place | FAIL | FAIL |
| approved, `preferred` | WARN | FAIL |
| `contextual`, or any row with `Context`, and the place does not show it | WARN | WARN |
| approved `exception`, at its place | replaces the rule: FAIL | FAIL |
| draft, checked by AI only, in conflict | WARN | WARN |
| deprecated, rejected | not looked at | not looked at |

`l10n_rounds.py` leaves out what is WARN here because of place or state and shows it to the reviewer instead; unless an entry is locked, a missing word with `Context` or without `Binding` is a WARN there.

## The term does not fit the sentence
Find out which it is before anybody changes a word:
1. **Only another form** (case, plural, gender, verb for noun, part of a compound). The term is kept. Right grammar goes first; an irregular form is added after `|` in `terms.csv` without a new approval, and proposed for the team's own file.
2. **Another meaning.** The term does not belong here. Missing row, `Context` or `Concept_ID`: repair the glossary, not the sentence.
3. **The right concept, and the word is wrong here.** A question to its owner, with the sentence, the wording that would fit and how many texts hold the term. Until then the text waits; neither is forced.

Script and reviewer both see only single words: a term inside a verb that splits, or hidden by a pronoun, is found by reading.

## Who inherits from whom
Language, then region (`fr` to `fr-CA`); general, then product, then feature. A narrower row replaces only what it fills in; bans and names that stay are inherited until somebody lifts them. The word of another region is a proposal, its approval is not inherited. A row that only repeats the wider one is taken out: it would miss the next change.

## Two entries disagree
1. Are they two concepts? Most conflicts end here: split.
2. Same concept, other place? Give both a `Context`, `Role`, `Channel` or `Locale`.
3. Same place: approved before proposed, then the order under "Choosing a term". Published use shows what a change costs, not which word is right.
4. Still open: `CONFLICT` to one owner, with both words, what each would be taken for, texts touched, your proposal. Only texts with this word wait.

## Taking terms out of texts
Counting finds words, not concepts. Keep a candidate if it names a thing, state or action of **this** product or field **and** one of these holds: it can be translated in two ways, it means something special here, it returns on several screens, a mistake costs something. Leave out ordinary words, whole sentences, chance neighbours (`new order` is `order`). A single use counts where law, money or safety hangs on it. Take the base form as people see it, and the sentence where it was found.

## A term changes
| Change | Look again at |
|---|---|
| other word, same meaning | texts with the old word, their length, pictures, voice, the memory |
| other definition | the meaning of **all** texts with the word, also where the word stays |
| now binding, or a new ban | texts without the word, or with the banned one |
| split into two concepts | every text with the word: which one is it? No replacing in bulk |
| two joined | texts where the difference counted |
| retired | nothing by itself; say what stands in its place, keep the row |

First the list (`l10n_impact.py change`), then the decision, then the texts. Note version, day, who and why. A new word goes out with a release, not in the middle of one: half the screens with the old name are worse than all of them. Never overwrite the old row; it explains old texts.

## Where this comes from
Concept before word, definition by what sets apart, kinds of relations: the field of [ISO 704:2022](https://www.iso.org/standard/79077.html) and [ISO 1087:2019](https://www.iso.org/standard/62330.html); only their public pages were read, the words are our own. State of a term apart from its concept: [Crowdin, glossary](https://support.crowdin.com/enterprise/glossary). That a check by exact words flags right translations: [a case there](https://community.crowdin.com/t/japanese-terminology-qa-suggests-context-inappropriate-translations/16493). What binds how hard, and the tables of what follows: practice of this library.
