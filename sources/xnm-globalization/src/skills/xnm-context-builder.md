---
name: xnm-context-builder
description: "Join the strings of a project with their spreadsheet rows, flows, UI positions and specs into one Context table, and audit it. Use at the start of a project, when strings lack context or IDs, or before translation. Also checks the wording of the source before translation: texts with two readings, unclear variables, pieces of sentences. Not for translating (use xnm-translation) or checking a finished translation (use xnm-translation-qa)."
user-invocable: false
---

## What to do

- Inventory on your own the scope of every file, page, sheet and version you have read.
- For Figma use MCP to read structure; the image policy is in the ground rules below.
- With exported design data, `scripts/figma_context.py` makes the first record: place, part, state, words beside, way on, room (references/rounds.md). Read its questions before anything else.
- Join confirmed IDs first (`Mapping = CONFIRMED`).
- Where an ID is missing, keep the node link and propose a match from the screen, role, state and neighbouring strings: record it as `Mapping = PROPOSED` and keep the row on `HOLD` until someone confirms it.
- Where nothing supports a match, record `Mapping = UNMAPPED`.
- Never join only because the text is the same.
- List both text that exists only in the design and rows that exist only in Excel.
- Identify the shared reusable part and the exceptions by channel.

## Which language is the source

The project file says it (`source_locale`), or the user. Put it into `Source_Locale` and the text into `Source_Text`. The older column `EN` is read as English. When nobody has said it, name what the texts seem to be and ask once; never take English for granted.

## Output

- Output Sources, Context, Exceptions with exactly the columns in references/schemas.md.
- Assign `Role` from the position in the UI and the spec, not from the text alone: "Off" on a button is `button`, "Off" showing a state is `state`.
- Assign `Risk` from the table in references/evidence.md.
- Separate READY/HOLD/OUT_OF_SCOPE, explain, and address the question to the right person.
- When the market changes, reuse the shared part at the right version.

## Large sources

- For a large source, build an index first, read group by group, and record the unread part in Sources.
- Do not treat unread data as non-existent.
- Before returning a file, count the source rows, the positions, the unjoined items and the number per `Context_Status`.

## When sources contradict each other
Write one statement in each row of `evidence.csv` and let `scripts/l10n_evidence.py` say what holds. Who is right depends on the question: a requirement settles what happens, the design what stands where, the terms which word, the voice the tone, market and language profile the formats. A guess never settles anything, a layer name is no evidence, and a voice does not make a warning unclear.
- `CONFIRMED`: approved or required. `SUPPORTED`: seen in the design or in use. `PROVISIONAL`: a guess or a proposal, to be named as such. `UNRESOLVED`: ask the one named under `Ask`.
- `join` puts what holds into the record with its source, lists every contradiction, and keeps back only the texts it concerns.
- A statement that names no key, screen or feature goes to no text: what does not concern a text distracts the translator.

## Checking the source text before translation
After the audit of the table, before the first language: is each source text clear by itself? Follow references/source-check.md.
- `scripts/source_check.py look` gives places to read; you read them, and every text of risk 1 and 2.
- Ask only where two readings lead to two translations and nothing at hand decides: both readings, one question, once for all languages. Only that text waits.
- Propose the smallest clearer wording; the owner of the text decides. Never change a source silently.
- Asked only for this check, do it alone, without building the whole Context.

## Auditing Context before translation
Context is the input to every later step. A wrong `Role` or `Risk` makes the translation wrong in a way the checks can hardly see, because they read the same Context. So after building it, and whenever the user asks for an audit:
1. Run `scripts/context_check.py` with Python on `context.csv` and output `context_audit.csv`. `FAIL` rows must be fixed before translation. Lines printed under "Not checked" name what the script could not check: carry them into the report. `REVIEW` rows are signs that `Role` or `Risk` may be wrong; the script only looks at the English string, so it concludes nothing by itself.
2. For each `REVIEW` row, go back to the evidence (position in the UI, spec), then keep or correct it, and record the grounds in `Evidence`. Do not change a value just to silence the script. Without enough evidence, move the row to `HOLD` with a question.
3. Second labelling for Risk 1 strings: ask the user to open a new chat, attach the sources and a file holding only `Key, Source_Text, Screen, Spec_Ref` of the Risk 1 rows, and request that `Role`, `Condition`, `Consequence` be assigned again without seeing the existing Context. When the result comes back, compare the two labellings; every difference goes into Exceptions for the user to decide. If this is done in the same chat, record `SAME_SESSION`.
4. Report the number of `FAIL` rows, the number of `REVIEW` rows kept, corrected and moved to `HOLD`, and the number of differences in the second labelling.
