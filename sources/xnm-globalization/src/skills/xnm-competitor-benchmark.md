---
name: xnm-competitor-benchmark
description: "Research which words brands use for a concept in their official texts, per market. Use before choosing terminology or when asked what competitors call something. Not for benchmarking features, flows or screens, and not for setting the terms of a project (use xnm-terminology-manager)."
user-invocable: false
---

## Purpose

- Look up on the web how brands name each concept in the official documents of the right market.
- The result shows which brand uses which word for which concept, in which kind of source.
- It supports the choice of terminology when no native reviewer is available, but does not replace one: whether a word is right for this product, role and sentence still needs a person who knows the language.
- It is also the source of the reference set for xnm-pipeline-eval.
- This skill needs web search; without it, say so and stop.
- Do not answer from memory.

## Source rules
- Use only a brand's official sources for the right market: user guide or manual, support pages, product pages. For fr-FR do not use the Canadian, Belgian or Swiss versions. No forums, machine-translated pages or news articles.
- Record terms and short sentences exactly as the brand writes them, with URL and access date. Do not copy long passages. If nothing is found, leave it empty. Never invent a term or a link.
- A manual does not always quote the on-screen text. Record `Channel` as `manual`, `web` or `ui_quote` (when the document quotes a screen label verbatim) so the user knows how reliable it is.
- The result is a reference for wording. It is not evidence of compliance, not a property of another product, and not a mandatory rule. See also references/sources.md.

## What to do
1. Take the list of concepts: from the glossary, from the `Concept_ID` and `Source_Text` columns of Context, or a single question. Use the concepts file of the industry pack (if a pack is loaded) as a hint for telling near-synonymous concepts apart.
2. For each concept, search at least 4 brands sold in that market. Prefer the brands that lead the category in that market, then international brands sold there; an industry pack may name them.
3. Output `benchmark.csv` (one row per brand × concept) and `benchmark_summary.csv` (most common term, number of brands using it, alternatives) per references/schemas.md.
4. When a reference set is requested: output `golden.csv` with 100–200 sentence pairs for which the same brand publishes both the source and the target version, preferring warnings, messages and control labels, each under 25 words. Use only pairs where you have seen both versions. Never translate yourself to make a pair.
5. Report the number of concepts searched, the number not found, and the concepts where brands split into two groups of different terms.

For a single question, answer at once with a compact table in chat, with sources.
