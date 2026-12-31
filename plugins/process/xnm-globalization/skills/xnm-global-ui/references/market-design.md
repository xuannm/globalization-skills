# One design or one for each market

What stays the same worldwide, what changes, and why. This page decides **what differs**; how a layout, flow or component is designed well is the matter of general design guidance. Facts about a market (language, currency, units, week, clock) come from `l10n_market.py show <market>` and are not repeated here. Expectations of people come from references/market-culture.md with their basis.
Sources: [N] Nielsen Norman Group, https://www.nngroup.com/articles/crosscultural-design/; [N2] https://www.nngroup.com/articles/international-usability-details-differ/. Read December 2026. Everything without a mark is practice [assumption].

## The rule
**Same, unless there is a reason that can be named.** The main guidelines of usability hold everywhere [N2], localizing a design costs much more than translating it [N], and each variant has to be designed, tested and kept up to date for years. Translation and adapted design are two ends of a scale, not a yes or no [N].

Reasons, strongest first:

| | Reason | Settled by | Then |
|---|---|---|---|
| 1 | Law or a rule of the field | people responsible, official source | vary, no test needed for whether |
| 2 | It does not work there: script, direction, address, telephone, payment service, map, sign-in service missing | a try, the technical owner | vary |
| 3 | Measured with people of this market | test or data of this product | vary as far as measured |
| 4 | Usual in most products people use there | comparison of local products | offer it, test it |
| 5 | A model, a feeling, "they like it so" | nobody yet | keep the same, write a question |

The more a product is part of daily life, the more an adapted design can pay; begin with the most valuable market. [N]

## How far to vary
Take the lowest step that meets the reason.

| Step | Is | Example |
|---|---|---|
| 0 Same | one design | hierarchy, states, feedback, access |
| 1 Format | comes from the system | date, money, order of a name |
| 2 Content | other text, picture, example, order of a list | photo of a kitchen; the usual way to pay first |
| 3 Setting | a part is shown, hidden or open by market | company details in the foot open |
| 4 Part | another component in the same place | address form of the country, QR code to pay |
| 5 Flow | another order or number of steps | pay at the door: no payment step, one confirmation by telephone |

Step 5 needs reason 1, 2 or 3. With reason 3, steps 4 and 5 are tried with people of the market before they are built for all of it: the measurement shows the need, not that this part answers it. A separate design file or app for one market is not a step: it is a second product.

## Part by part
| Part | Usually stays | May change | Because (typical reason) | Ask first |
|---|---|---|---|---|
| Layout | grid, hierarchy, place of the main action, size of targets | direction, row height, length of lines, number of items at once | 2 for script and direction; 4 for number of items | Does it hold with the longest and the tallest language? |
| Flow | order of the task, way back, summary before an action that cannot be undone | steps for identity, address, confirmation | 1, 2 | Which step has no equivalent there? |
| Navigation | structure, names of places in the product | first category, seasonal entries | 3, 4 | Do people look for another word? |
| Pictures | style, what the picture is for | people, places, food, plugs, seasons, screens inside of pictures | 2, 4 | Does it show something that does not exist there? |
| Icons and colour | system icons, meaning of state colours, contrast | single signs with another meaning in a field (gain and loss, traffic, medicine) | 1, 4 | Is it a standard or a table from the web? |
| Content | what the product does, consequences, limits | examples, proof, amount of explanation, tone, help channel | 3, 4 | Which question do people ask support there? |
| Payment | price before the action, total, receipt | ways to pay and their order, tax in the price, instalments, bill, delivery terms | 1, 2, then 4 | Which share of buyers uses it, in which year, for which amount? |
| Sign-in | recovery, no password in plain sight, leaving at any time | telephone code, mail, account of another service, identity card; more people on one device | 1, 2, 4 | Does the code arrive? Who shares the device? |
| Forms | labels stay visible, errors at the field | fields, order, required or not, script for reading a name | 2 | Is each field needed there at all? |
| Notifications | what deserves one, a way to stop them | channel, hour, holidays | 1, 4 | Which channel is opened there? |
| Behaviour | consent, way out, what is stated before an action that cannot be undone | defaults, what is remembered or shown to others on the device, calendar, when a person takes over | 1, 3, then 4 | What does the product do by itself that nobody asked for there? |

## Looking at local products
Three to five products people of this market use for the same task, at least two made there. For the comparison itself use a skill for design benchmarks if one is installed; here only what is special to a market:
- What do all of them do that ours does not, and the other way round? What do only the local ones do?
- At which step do they ask for telephone, address, payment, identity? What do they show right before paying?
- What is open at once, what is folded? Same screen size, same task, date noted.
- Is it a habit people bring along, a rule of the state or of a service, or only one product copying another?

"All five do it" says it is usual. It does not say that it is good, or that people would miss it.

## In a design system
One system, one file. A market changes values and slots, not copies of components:
- **By language or script:** font family, line height, smallest size, direction, line breaking.
- **By market:** order of ways to pay, address form, formats, pictures, parts shown or hidden.
- Language and market are two settings, and both are apart from brand and from light or dark.
- A variant names its reason and its owner. No reason, no variant; the reason gone, the variant goes.

How modes, themes and tokens are built is general work on design systems: use a skill for that if one is installed.

## The table
`market-design.csv`: `ID, Area, Part, Market, Fit, Decision, Step, Reason, Change, Evidence, Basis, Source, Owner, Test, Accept, Status, Decided_By, Review_By, Group`. `Market` `*`: a repair for everybody that this market only showed first. `Group`: for whom, when it is not the whole market. `Area`: `UX`, `UI`, `CONTENT`, `BEHAVIOUR`. `Evidence`: IDs from `culture.csv`. How far a statement may go, what the areas hold, and how `Change` and `Accept` are written: references/culture-decisions.md. `Decision`: `SAME`, `VARY`, `TEST`, `ASK`. `Status`: `PROPOSED` until the owner has decided. `Reason` 4 gives at most `TEST`, or `VARY` as something offered in addition; reason 5 gives `SAME` with a question.

## The brief: one page for one market
```
# <Product, screen or flow> for <market>            <date>, for <group of people>
Languages, currency, formats: from l10n_market.py show <market>, link or one line

CHANGE   up to 5   part · what · step · reason and basis
KEEP     up to 5   part · why it stays, above all where somebody will want to change it
TEST     up to 3   question · with whom · what we do for each outcome
ASK      open points for law, payment, support: who
NOT LOOKED AT
```
- One page. What does not change the design is left out; a fact about the country is no line of a brief.
- Each line under CHANGE has reason 1 to 3. What rests on 4 stands under TEST, or is offered in addition and marked so. What rests on 5 stands only under TEST.
- Drawn in a design tool, a brief is a page and no wall: one frame for each page, landscape like a slide (1920 × 1080) or portrait like a sheet (A4), one brief a page, pages side by side with a name and a number. No frame that has to be scrolled. Body text at least 24 on a landscape page of that size, 11 on A4. What does not fit goes to a second page or out, never into smaller type. Pictures of the part concerned stand beside the line.
- KEEP is never empty. It protects the common design from good ideas.
- For several markets: one table first, parts as rows and markets as columns, then a brief for each market that differs.

### Weak and strong, invented: checkout of a shop
| | Weak | Strong |
|---|---|---|
| CHANGE | "Germany: more trust badges, Germans are careful." | "Payment: put bill after delivery first. Step 2. Reason 3: 41 of 100 buyers in our pilot there chose it, May 2027." |
| CHANGE | "Vietnam: colourful, more banners." | "Payment: QR code for a bank transfer as an own part, amount and order number filled in. Step 4. Reason 2: our card service declined 3 of 10 local cards in the trial." |
| KEEP | nothing | "Total and delivery day before the last button: same everywhere." |
| TEST | "Test with users." | "Is the company behind the shop looked for before paying? 5 people buy something real. If 3 or more look: open the company line in the foot (step 3). If not: same." |
| ASK | "Check the law." | "Wording on the button that orders and pays, period to return: legal owner for Germany." |
