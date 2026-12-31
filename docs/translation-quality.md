# How quality is judged

## Kinds of errors
| Kind | For example |
| --- | --- |
| Meaning | something left out, added or turned round; condition, amount, who does what |
| Role | a button that reads like a state |
| Urgency | a duty that became a suggestion |
| Terminology | another word than the approved one |
| Grammar, style | wrong form; text that reads like a machine |
| Format | variable, number, unit, spacing, plural |
| Culture | wrong form of address, wrong market |
| Fit | cut off or overlapping |
| Source | the source text itself is wrong |

The kinds follow common practice in translation quality. No conformity with a published scheme is claimed.

## Levels
| Level | Means |
| --- | --- |
| Critical | The text says something else than the source: the opposite, another action, number or condition |
| Major | The text misleads or is not understood |
| Minor | Seen, but nobody is misled |
| Suggestion | A preference. Not counted as an error |

The risk of a text and the level of an error are two things: a harmless label can be wrong, and a warning can be right. The level stays the same wherever the text stands. For a release the owner of the product says what a place risks, and `xnm-release-readiness` puts the two together into a decision and an order of repair.

## The quality model of a project
A project decides how faults are counted: points for each severity, weights for groups and for kinds of its own, caps, rules that count a kind of fault as more severe in every text, and a limit for each kind of text, channel, risk or language. `xnm-translation-qa` sets it up from your words, starting from one of seven models, and counts a delivery with it.

| Kept apart | Says |
| --- | --- |
| Gate | An open Critical or Major stops the text. No model and no score changes that |
| Result | The delivery against the limit of the project, for each language and kind of text |

The numbers of the models that ship are a start, not a measurement. A person decides the model before anybody judges, and every result names the version it was counted with. A finding is a suspicion until the translator accepts it or a named person confirms it; then it is a defect and takes points. False alarms cost nobody points, and a serious suspicion still stops the text. Findings with one cause share the code of one defect, which is repaired once.

**Vietnamese:** "Lập mô hình chất lượng cho dự án: cảnh báo khắt khe nhất, tiếp thị nặng về giọng văn, tiếng Nhật chặt hơn. Rồi chấm bản giao tuần này."

## From translation to a result
<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="pictures/two-readers-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="pictures/two-readers-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="pictures/two-readers-dark.svg">
  <img src="pictures/two-readers.svg" alt="One session translates a warning into German. Another, which never sees the source, reads it back: “Turn the device off during the update.” Compared with the source, a “not” is missing. A script, a second translation, a reviewer and a person look at the rest.">
</picture>

```mermaid
flowchart TD
  X["Record: screen, role, state,<br/>what happens, who reads"] --> A["Translator A"]
  X --> B["Translator B, does not know A"]
  A --> R["Reviewer: order by lot, no names"]
  B --> R
  A --> K["Back translation, sees only the target"]
  B --> K
  K --> M["Meaning, element by element"]
  R --> D["Decision, only where they disagree"]
  M --> D
  D --> F["Repair by somebody else"]
  F --> C["Checked again by the others"]
  C --> G{"Gates"}
  G -- "all passed" --> O["AI_CHECKED"]
  G -- "one open" --> P["Person"]
```

`scripts/l10n_rounds.py` of `xnm-translation` leads this: it makes a folder for each session with only what it may see.

## What each check can see
| Check | Sees | Does not see |
| --- | --- | --- |
| Script | variables, numbers, units, terms, length, plural forms | whether the meaning is right |
| Back-translation | meaning that drifted | tone; an error that translates back smoothly, such as word for word |
| Review | meaning, role, grammar, terms | what the reviewer does not know about the product |
| Second translation | places where two readings are possible | an error that both make |
| Measured fit | cut text in one font and size | the real device |
| Native speaker | how it sounds | rules of the field |

Agreement is a sign, not a proof. A percentage of confidence is never given, because nobody measured one.

## Is it as good as an agency?
**Not yet verified.** Whoever wants to know compares on own texts that nobody had seen: without names, against a margin that was fixed before, judged by qualified people, counted for each language. The tool for it is `scripts/l10n_benchmark.py` of `xnm-pipeline-eval`; it gives no yes as long as one of these is missing, and names what is missing.

**Vietnamese:** "So bản dịch của AI với bản agency cũ mà không cho biết bản nào của ai."

## When sessions disagree
1. Look at the source and its context first: is it ambiguous? Then the question goes to its owner.
2. An approved term, where it means this concept, or a fact of the project decides, not the majority.
3. If nothing decides, the text stays blocked, with both readings and what each would mean.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
