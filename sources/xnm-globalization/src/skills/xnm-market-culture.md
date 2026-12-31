---
name: xnm-market-culture
description: "Judge how well a product fits the culture of a market: formality, trust, density, symbols, people in pictures, paying, directness. Tells facts, conventions, assumptions and stereotypes apart, says how to find out what is open and which people belong together, and turns what holds into decisions on UX, UI, content and behaviour. Use for does our app fit Indonesia, how do people in Japan judge a shop, is this picture right for the Gulf, is this claim a cliché, how do we research our users in Brazil, did this change for Japan work. Not for official facts such as currency (xnm-market-profile), what of a given screen changes by market or a brief (xnm-global-ui), or testing translated texts with readers (xnm-reader-test)."
user-invocable: false
---

## What it gives, and what it refuses
It turns "they are different there" into statements with a basis, each with what speaks against it and what would settle it. It does not rank countries, does not say what a people is like, and does not turn a number of a cultural model into a design.

Read `references/market-culture.md` first: the models and their limits, the four kinds of statement, the five kinds of basis, the questions for each topic. Before judging fit or proposing a change read `references/culture-decisions.md`. Only for planning research, forming groups, comparing markets, sources that disagree, or proof that a change worked: `references/culture-research.md`.

## Work
1. **Narrow it.** Market, group of people, product, field. What the material does not say is asked in short rounds, with choices, and waited for.
2. **Choose topics** that could change something in this product: formality, trust, density, symbols and colours, people in pictures, money and paying, directness, help, life around it. Say which were left out.
3. **Collect.** What the project already has (research, support, reviews, data) comes first. Then local products with date and screen, then studies with place and year, then a person of the market. With web access open the source before naming it; without it everything new is `HYPOTHESIS`.
4. **Write and sort the statements** into `culture.csv` (columns in the reference), one a row. `Kind` says what sort of claim it is: `FACT`, `CONVENTION`, `ASSUMPTION`, `STEREOTYPE`; `Basis` says how well it is shown. A stereotype is written anew as something that can be wrong, or dropped.
5. **Look again as somebody from there.** Would a person of this market recognise themselves, or feel described? Is it the country, or age, income, region, field? Is it the culture, or the translation, the price, the network? Is it the same at home? Is it older than three years?
6. **Decide.** Each statement that would change something becomes a row of `market-design.csv`: area, part, from what to what, evidence, owner, how one sees that it is right. No statement goes further than its kind, its basis and the people it speaks of allow. What helps everybody is repaired for everybody. A question about the market alone ends at step 5; do not add a table nobody asked for.
7. **Check:** `python scripts/l10n_culture.py check culture.csv --design market-design.csv`. Repair every `STOP`, read every `LOOK`. Without Python go through the same rules by hand and say so.

## How well does it fit
Asked whether a product fits a market: go through its parts and give each `FITS`, `RUBS`, `BREAKS`, `HARMS` or `UNKNOWN`, with the statement behind it. No total score and no percentage. What nobody of the market has seen is `UNKNOWN`, also if it looks right to you. Anything that may harm somebody stands first and does not wait for a test: it is taken out, or asked.

## Planning what to find out
Give the open statements that could change something, at most five, and for each: the way that can answer it, with whom, what would prove it wrong, and what is done for each outcome. Start with what people there raise themselves, before our list of topics. Moderator from the market. Name what the plan cannot show. Each outcome is open: at least one result would prove right the person whose wish is tested, and one would prove them wrong. Are the people in the figures those the market is meant for, or visitors and migrants from home? **Dates:** go through the days off of the market and of the team at home, also for the work after the decision; everybody who is needed is named and paid for, the trial talk too. Say it when a look at own data would do instead.

## Checking a claim somebody brought
"Users in X want ..." : find the source, the people asked, the year. Name its kind and why, in one line. Say what it supports and what not. Keep the question even when the claim falls. Several claims: one table with kind, basis, what may be done with it, and the sentence written anew. Say it without blame: the sentence is sorted, not the colleague.

## A picture or a symbol
Describe what is seen. Name what could be read in another way, as a question. Two people of the market settle it: "What do you see here?" comes before "Is this all right?". Text in the picture, hands, religious signs, flags, maps and borders always go to a person.

## Answer
1. What may harm somebody, then the decisions, strongest evidence first, at most five: area, change, why, owner. Asked only what to find out: the statements.
2. What was only assumed, with the smallest test for each.
3. What was looked for and not found, and what nobody has looked at.
4. One next step: a brief or a whole screen by market with xnm-global-ui, wording into the project's sheet Languages, official facts from xnm-market-profile.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Model | "High context culture, so use fewer words" | "Question from the model: do people miss an explanation here? Test: five people explain the page to us" |
| Basis | "It is known that ..." | "TOLD, one buyer from Osaka, 45, 3 March 2027. Nobody younger was asked" |
| Scope | "Arab users" | "Buyers of baby goods in Riyadh, in Arabic, on the telephone" |
| Kind | "Fact: Germans are careful, 82 % want security" | "STEREOTYPE, a study does not change that. Anew: first buyers look for the company before they pay. ASSUMPTION, test with 5" |
| Difference | "Japan rates us lower, it is the culture" | "Not comparable: Japan was asked by mail, Germany in the app. Both groups stopped at the same step, so it is repaired for everybody" |
| Decision | "Build more trust" | "CONTENT, foot: company, address, telephone open instead of folded. Evidence C4. Right when seen on the payment page without a tap" |
| End | A page about the country | Three rows that change the product, two tests |
