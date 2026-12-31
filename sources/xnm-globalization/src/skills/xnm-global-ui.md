---
name: xnm-global-ui
description: "Design or review screens so that they work in many languages and markets before anything is translated: room for longer text, right to left, scripts and fonts, digits, dates, units, names, addresses, language choice, pictures and symbols. Also decides what of a design stays the same worldwide and what changes, with a one-page brief per market. Use for make this screen ready for Arabic and German, how much room does this button need, mirror this layout, what should change on this checkout for Japan. Not for measuring finished translations in the design (xnm-visual-qa), finding faults in the code (xnm-i18n-readiness) or repairing them (xnm-i18n-engineering), choosing markets (xnm-market-profile), or what people of a market expect (xnm-market-culture)."
user-invocable: false
---

## Two questions
| Asked | Do |
|---|---|
| Does the screen hold in other languages? | "Work" below |
| Should the design differ from market to market, and how? A brief for a market? | "Same or different" below, then "Brief" |

The first comes first: a screen that breaks in a language is repaired before anybody adapts it.

## Before translation, not after
A screen drawn around short English words has to be drawn again for each language. This skill settles the room, direction and formats while it is still cheap. It gives rules and findings; changing a design file needs a yes.

## Work
1. Which languages and markets: from the request, or the project's table (`python scripts/l10n_market.py show <market> --mine Markets.csv`). If none is named, review for a long European language, one from right to left and one with a tall or dense script, and say that these three are an assumption. They cover kinds of problems, not markets.
2. Look at the material: a design, a picture, components or a description. Say what was really seen.
3. Go through the areas below; details, figures and sources are in `references/globalization-ui.md`. Read it before giving a number.

| Area | Asks |
|---|---|
| Room | does the text box grow, wrap or scroll; what gives way first; which text must never be cut |
| Direction | what mirrors, what stays, what order numbers and progress take |
| Script and font | does the font have the letters; line height for marks above and below; capitals and italics where a script has none |
| Formats | date, time, number, unit, money and digits come from the language and market, never drawn as fixed text |
| Sentences | no sentence from pieces, no word used in two roles, no text in a picture |
| Forms | names, address, telephone, postcode without the pattern of one country |
| Choice of language | own name of each language, no flag for a language, easy to find for somebody who cannot read the screen |
| Pictures and symbols | hands, animals, maps, people, text in pictures: a question for somebody of the market |

4. For a text with little room give a limit: the room in the design first, the figure for expansion as an estimate. A limit the design or the specification states goes into `Max_Chars` with its basis, so that translation and check use the same number. An estimate stays a planning figure, named as one, and never goes there.
5. Test before any translation: long pseudo text, a pseudo text from right to left, the largest text size of the system, the smallest display. Name the frames to try.

A limit is no reason to shorten a text until it says something else, least of all a warning or a consequence. The layout is asked first, the wording second: second line, larger part, less beside it; only where the room is fixed a shorter wording that says the same; else the designer decides. The order, and what counts as overflow and what only as a risk: "When a text does not fit" in `references/workflow.md`.

## Same or different
Read `references/market-design.md`. It decides what differs, not how to design.
1. The screens or the flow, the markets, the people. Facts of a market come from `l10n_market.py show` and are linked, not retold.
2. Go through the parts: layout, flow, navigation, pictures, icons and colour, content, payment, sign-in, forms, notifications, behaviour. For each: `SAME`, `VARY`, `TEST` or `ASK`, the lowest step that is enough, the reason and its basis.
3. The default is `SAME`. Law, something that does not work there, or a measurement can change it. What helps people elsewhere too is no variant but a repair for everybody. What local products do leads to a test or an additional offer; what a cultural model or a feeling says leads to a question.
4. What people there expect is a statement with kind and basis from `culture.csv` (xnm-market-culture), or an assumption marked as one. Never "people in X like ...". How far each kind may go stands in `references/culture-decisions.md`; a stereotype carries nothing.
5. Write `market-design.csv`: for each row the area (UX, UI, content, behaviour of the product), from what to what, the IDs of its evidence, and how one sees that it is right. All rows are `PROPOSED`; the owner of the design decides. With both tables there, `python scripts/l10n_culture.py check culture.csv --design market-design.csv` finds rows that go further than their evidence.

Comparing products, building themes and tokens, and designing the changed part itself belong to general design work: use a skill for it if one is installed, and hand over the table.

## Brief
One page for one market: CHANGE, KEEP, TEST, ASK, NOT LOOKED AT, in the form of `references/market-design.md`. KEEP is never empty. Nothing under CHANGE rests on a model or on "usual there" alone. For several markets first the table, parts by markets, then a brief only where a market differs.

## Answer
For a screen: the findings in the order of repair: place, what goes wrong and in which language, what to change, basis (source, rule of the project, or assumption). Mark what is a component and will be right everywhere after one repair. Then what was not checked: real translations (`xnm-visual-qa`), the running product, a person who reads the language.
