---
name: xnm-market-culture
description: "Find out what people of a market may expect from a product, topic by topic: formality, signs of trust, how much information at once, symbols and colours, people in pictures, ways to pay, directness. Gives questions, evidence and small tests, never a verdict about a people. Use for how do people in Japan judge whether a shop can be trusted, is this picture right for the Gulf, what should we find out about our users in Brazil, check this cultural claim. Not for official facts such as currency or week (use xnm-market-profile), deciding what to change on a screen or a design brief for a market (use xnm-global-ui), or testing translated texts with readers (use xnm-reader-test)."
user-invocable: false
---

## What it gives, and what it refuses
It turns "they are different there" into statements with a basis, each with what speaks against it and what would settle it. It does not rank countries, does not say what a people is like, and does not turn a number of a cultural model into a design.

Read `references/market-culture.md` first: the models and their limits, the five kinds of basis, the questions for each topic.

## Work
1. **Narrow it.** Market, group of people, product, field. One question at most, and only if the material does not say it; otherwise name what you assumed.
2. **Choose topics** that could change something in this product: formality, trust, density, symbols and colours, people in pictures, money and paying, directness, help, life around it. Say which were left out.
3. **Collect.** What the project already has (research, support, reviews, data) comes first. Then local products with date and screen, then studies with place and year, then a person of the market. With web access open the source before naming it; without it everything new is `HYPOTHESIS`.
4. **Write the statements** into `culture.csv` (columns in the reference). One statement a row, with `Basis`, `Counter`, `Would_Change` and `Test`.
5. **Look again as somebody from there.** Would a person of this market recognise themselves, or feel described? Is it the country, or age, income, region, field? Is it older than three years?

## Checking a claim somebody brought
"Users in X want ..." : find the source, the people asked, the year. Say what it supports and what not. Keep the question even when the claim falls.

## A picture or a symbol
Describe what is seen. Name what could be read in another way, as a question. Two people of the market settle it: "What do you see here?" comes before "Is this all right?". Text in the picture, hands, religious signs, flags, maps and borders always go to a person.

## Answer
1. What would change something, strongest basis first, at most five.
2. What was only assumed, with the smallest test for each.
3. What was looked for and not found, and what nobody has looked at.
4. One next step: design decisions with xnm-global-ui, wording into the project's sheet Languages, facts from xnm-market-profile.

## Weak and strong
| | Weak | Strong |
|---|---|---|
| Model | "High context culture, so use fewer words" | "Question from the model: do people miss an explanation here? Test: five people explain the page to us" |
| Basis | "It is known that ..." | "TOLD, one buyer from Osaka, 45, 3 March 2027. Nobody younger was asked" |
| Scope | "Arab users" | "Buyers of baby goods in Riyadh, in Arabic, on the telephone" |
| End | A page about the country | Three rows that change the product, two tests |
