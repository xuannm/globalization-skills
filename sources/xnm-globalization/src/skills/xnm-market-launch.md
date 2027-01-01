---
name: xnm-market-launch
description: "Show what is left before each market opens, for a product, app or service: language, formats, screens, names, store listing, accounts, payment, privacy, accessibility, services, support, with proof for each and the person who has to decide. Checks store listing texts for length and missing languages. Use for what is missing before we launch in India, status for all our markets, is the app listing ready in every language, launch checklist for our own region. Not for choosing or comparing markets (xnm-market-profile), the state of the translations alone (xnm-release-readiness), or faults in the code (xnm-i18n-readiness)."
user-invocable: false
---

## What it can say
It shows what has proof and what has not. It never says that a market is ready, allowed or safe: the people who release decide that. A topic nobody mentioned is open, not fine.

## Work
Language has two proofs, not one: Localization QA (are the words right) and Functional QA (does the product work in it, xnm-functional-qa). One of them alone is `in work`.
1. The markets: from the project's table. If there is none, make it with the markets of the request, `python scripts/l10n_market.py start "IN, Quebec=CA" --out Markets.csv`, and say so. Do not add markets nobody named.
2. Collect proof from the files and the conversation: reports of checks, screens, decisions with a name. Put it into the table as lines Rule `Topic: payment`, Value `done`, `in work`, `open`, `blocked` or `not needed`, with Evidence, Reviewer and Note.
3. `python scripts/l10n_market.py ready Markets.csv --out ready.csv` gives a row for each market and topic. Done without evidence counts as not shown. Names, content, privacy, access and rules of the field need a person as Reviewer. "Not needed" needs a reason.
4. For what is open, say what would settle it and who can. The questions for each topic are in `references/market-launch.md`.

The list is a start and not a rule. A topic of your own is one more line (`Topic: partner training`), for all markets with `*`, or for a group. A topic that does not concern the product is `not needed` for `*`, once, with its reason.

## The listing in an app store
`python scripts/store_check.py listing.csv --source en-US --locales "de-DE, ar-SA"`: columns Store, Field, Locale, Text. It finds texts that are too long, missing, left in the source language or with a variable. `--show` names the limits with source and day of reading. Stores change them: compare with the page of the store before a release. For another store or another number, a file of the project goes in front: `--limits my-limits.json`.

By reading, not by script: same feature names as in the product, no claim the product does not keep there, pictures in the same language as the text, functions shown that do not exist in this market.

## Law, tax, payment
Ask, do not answer. Take the notes with source and day from `l10n_market.py show <market>`, and look up the official page if the network allows it; give link and date. Without an official source it is an open question for the people responsible. An accepted translation settles none of it.

## Answer
First what stops a market now, and which. Then for each market: shown, open, blocked, with the next step and who. Last what nobody has looked at. For several markets a table with markets as rows; name what they share only once.
