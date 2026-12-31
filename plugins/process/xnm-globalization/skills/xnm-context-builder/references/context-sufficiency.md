# Is there enough context? Ask only for what changes the words

Holding a text back costs a person's time and stops every language. It is right when the answer decides the translation, and waste when it does not. So the test is not "is the context complete" but:

> **If I had the missing fact, could the translation be another one?**

## How
1. **Name the missing fact,** one at a time: where it stands and what it is (place), who acts and what follows (behaviour), what stands in a variable, the answer to an open question, the room.
2. **Think of the two values it could take** that differ most, and write the translation under each, in this language. It is the language that decides: `Off` is one word in English and two in Vietnamese; `Save` is the same in both places.
3. **Compare.**

| Under both readings | Then |
|---|---|
| the same words | **enough.** The text goes on; the open fact is noted |
| other words, and something at hand rules one out | **enough,** with the proof named |
| other words, nothing decides | **ask:** one question with both readings, answerable by somebody who knows the product |
| there is no second reading | **enough;** say that you looked |

## What counts as proof
| Source | Settles | Not when |
|---|---|---|
| Approved term for the whole text, with the same role or without one | the word | two approved terms, or a term for another role |
| Approved text in another language of the same key | which reading was meant: a Vietnamese text that says the lamp *is* off shows a state | nobody approved it, it contradicts the source, or that language uses one word for both |
| The source sentence itself | actor, action, condition that stand in it | a single word |
| Approved translation of the same text in the same role | the words | another condition or screen type |
| Design, specification | place and behaviour | a layer name, an old version |

Source, one approved translation and the glossary together are often enough without any design. An own draft, a guess or "usually" is no proof. If two sources disagree, that is a contradiction to be reported; it holds the text only if the words differ.

## What each gap usually does
| Missing | Changes the words when | Else |
|---|---|---|
| Design | one word may be a command or a state; a piece of a sentence; the noun it agrees with is unknown | go on. The **fit** stays `NOT_CHECKED` |
| Specification | the sentence leaves open who acts, on what condition, what follows | go on |
| Confirmed place | the places that come into question need other words | go on, `Mapping` stays `PROPOSED` |
| What a variable holds | words around it agree with number, gender or case | go on |
| Number of characters | never the meaning | go on, look at the fit later |

## High risk
Risk 1 says how carefully a text is checked. It does not say that something is missing. For Risk 1 a second reading is looked for even when no sign points at one, the comparison is written down, and all steps of its level follow. Then it goes on like any other text. What a law or a standard prescribes word for word is another matter: its wording comes from its owner.

## Keep it honest
- The comparison is done and written by the assistant or a translator (`Compared_By`), not by the user. The user gets only the questions that are left.
- From the texts that were let through, draw a sample at each delivery: all of Risk 1, and one in ten of the rest, at least twenty, for the ordinary review. One reading that was missed there: go back to all texts with the same gap and the same sign.
- Report four numbers: texts that waited before, that wait now, questions asked, and readings missed in the sample. Fewer holds with more missed readings is no improvement.
- The script finds signs in English and Vietnamese sources. For other sources each gap is compared by reading.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Missing design | "No Figma context: HOLD" | "'Save your changes' on a button or in a menu: in German 'Änderungen speichern' both times. Goes on; fit not checked" |
| High risk | "Payment text, no specification: REVIEW" | "'You will be charged {amount} today': who, what and when stand in the sentence, 'charge' is an approved term. No second reading. Goes on with the checks of Risk 1" |
| A real hold | "Please provide more context" | "'Off': in German button 'Ausschalten', state 'Aus'. Which is it at PWR-2? One answer settles nine languages" |
| Proof | "Probably a state" | "State: the approved de-DE text of the same key is 'Aus'" |
