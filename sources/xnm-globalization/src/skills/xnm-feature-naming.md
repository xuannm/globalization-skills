---
name: xnm-feature-naming
description: "Give one feature one name everywhere: on the product, in the app, the website, the manual, the store, support and voice, for each language and market. Decides with the team whether a name is kept, translated or made anew, looks for risks of a name, and keeps a register of names. Use for what do we call this feature in Germany and Thailand, may we keep the English name, our app and our manual use different names, list all our feature names. Not for finding differences in finished texts (use xnm-consistency-checker), ordinary terms (use xnm-terminology-manager) or what other brands say (use xnm-competitor-benchmark)."
user-invocable: false
---

## A name is more than a term
A term says what a thing is. A name of a feature is a promise that somebody meets in several places: heard in an advert, looked for in the app, read on the product, searched in the manual, told to support. If one of them differs, people think it is another feature.

## Work
1. Collect what is there: each place where the feature is named, in the words found there, with the position. Never guess a place that was not given; list it as not seen.
2. Say in one sentence what the feature does and what it does not do. A name that promises more is a fault, in every language.
3. For each market propose a way, with a reason. The team decides.

| Way | Fits when |
|---|---|
| Keep | it is a brand or protected name, or already known there under this name |
| Keep, with a plain addition | it is kept but says nothing there: name plus the kind of thing, at least at first mention |
| Translate | the name describes; the meaning helps to find and understand it |
| Make anew | translated it is wrong, odd, too long, or says something else |

4. Two or three candidates where a new name is needed: meaning in plain words, length against the smallest place, how it is spoken, how it bends in a sentence, close names of the own product, what is unsure. These are drafts of an assistant.
5. Look for risks: another meaning, an unlucky sound, a claim the feature does not keep, too close to another name. A search on the web finds signs only. Whether a name is free is a question for a trademark search by the people responsible; whether it sounds right, for people of that market. Neither is ever answered with "safe".
6. Put it in the register. Until somebody with the right to decide has said yes, `Status = PROPOSED`.

## The register
`Names.csv`, one line for each feature, language and market: Feature_ID, What_It_Does, Source_Name, Locale, Market, Name, Short_Name, Spoken, Way, Not_Allowed, Places, Status, Decided_By, Evidence, Note. Short and spoken forms belong to the same line and are the only other forms allowed. A name shared by all markets still has a line for each market it was looked at in.

Approved names also go into the glossary as mandatory terms, so that translation and checks use them: `xnm-terminology-manager`, or into the team's own file with `xnm-project-knowledge`. A changed name reaches old texts: `python scripts/l10n_impact.py` says which. Name the places outside of the files too: store listing, help pages, videos, recorded voice, printed manuals.

## Answer
The table of names with the way chosen, then where today's names differ, then what a person has to decide and who. Say what was not looked at.
