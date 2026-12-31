# Quality of a translation: faults, severity, gates

Used by the sessions that check, and by `scripts/l10n_rounds.py`. The groups follow common practice in the trade (error categories with severity, as in the public MQM framework). Using them is no certificate.

## Faults
| Group | Kinds |
|---|---|
| accuracy | wrong meaning, left out, added, not translated, too much, too little, negation, condition, action, consequence |
| fluency | grammar, spelling, punctuation, word order, unnatural, word for word, wrong level of politeness |
| terminology | wrong word of the field, not the same everywhere, forbidden, abbreviation, a name that had to stay |
| style | voice of the brand, tone of the situation, too long, not one style, unclear instruction |
| locale | numbers, dates, money, measures, habits of the region, plural, culture |
| interface | meaning of the part, name of the action, state, misleading, too long for its place, not the same across screens |
| technical | variables, markup, escapes, plural forms, structure of the file |
| domain | technical meaning, state, urgency, who is responsible, direction, what the system can do |
| source | the original itself is wrong: goes to its owner, not into the translation |

A project may add kinds, weights and severity rules in its quality model (references/quality-model.md), never lower a Critical. Such a rule holds for a kind of fault in every text, and the severity the reviewer gave stays beside it.

## Severity
How far the text is from what it should say, the same on a help page and in a warning. What a fault means for the product at its place is judged apart, by the owner of the product, and only for the release.

| | Is | For example |
|---|---|---|
| **Critical** | says something else than the source; who follows it does another thing than was meant | meaning turned round, a condition of safety lost, wrong number or unit |
| **Major** | the text misleads or is not understood | wrong term, wrong state, left out, serious grammar |
| **Minor** | seen, but nobody is misled | a comma, a small unevenness |
| **Preference** | another good wording | counts as nothing |

## Gates
A text is not `AI_CHECKED` with: an open Critical or Major, a broken variable, something required that is missing, a locked term that was not kept without a decision, reviewers who disagree on the meaning. An average never outweighs one of these. How many Minor are too many is set by the project (`minor_per_100` in `limits.json`; points, weights and limits by kind of text and language: references/quality-model.md). A score never opens a gate.

A locked term that contradicts what the text means here: neither is forced. Both go to the owner of the term.

## Element by element
Who acts · action · object · condition · trigger · time and duration · negation · must, may, must not · amount · unit · direction · state · urgency · consequence · way out.

"Do not switch it off until the light goes out": a ban, on switching off, that ends with the light. A smooth sentence that says "switch it off when the light goes out" has lost the ban. Another order or grammar in the target language is fine when all of them are still there.

## Modes
| | quick | standard | high |
|---|---|---|---|
| Two translators who do not know of each other | no | for risk 1 | for all |
| Script: variables, numbers, terms, length | yes | yes | yes |
| Review by another session | yes | yes | yes |
| Blind back translation, then comparison of meaning | no | risk 1 and 2 | all |
| Reader who does not see the original | no | no | yes |
| Look at the screen | no | if there are pictures | yes, or `NOT_RUN` |
| Correction, checked again by others | yes | yes | yes |

Risk 1 asks for its steps in every mode. In quick mode a risk 1 text ends as `CHECKED` at most, with the reason.

## What the picture shows
`TEXT_ONLY`, nobody saw it in place. `ESTIMATED`, length against a limit. `SCREENSHOT`, seen in a picture of the original screen. `RENDERED`, seen in the target language on the screen. Each is called by its name. A picture shows where a text stands, not what happens after pressing.
