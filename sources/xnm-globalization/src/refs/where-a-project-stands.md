# Where a project stands

Read this when files come without a request, or somebody asks "where am I" or "what next".

This part translates, checks and fixes nothing. It reads what exists and points to exactly one next step.

## How to locate the user
1. List the files attached or present in the Project. Identify them by name and by header row against references/schemas.md, not by name alone. Use Python to read headers and count rows; do not read all content when it is not needed.
2. If `progress.csv` exists, take it as the main evidence of which batches are done. Do not rely on chat history.
3. Match against the table below and take the first row that fits, top to bottom.

| Present | Missing | Next step |
|---|---|---|
| Nothing, or only a design link | | Ask for the texts, the source language and the target languages, then xnm-localization-project |
| Texts, no `l10n-project.json` | | xnm-localization-project, unless it is a handful of strings in one language: then xnm-translation |
| `request.json` from another team | `strings.csv` | xnm-localization-project, incoming request |
| `work.csv` with `missing` or `check again` rows | | xnm-translation for one language, these rows only |
| Excel, specs, design data | `context.csv` | xnm-context-builder |
| `context.csv` | `context_audit.csv` | xnm-context-builder, audit mode |
| `context_audit.csv` still has `FAIL` rows | | xnm-context-builder fixes those rows; state the count per `Code` |
| `context.csv` still has `HOLD` rows | | The user answers the questions in `exceptions.csv`; state the count and the first three questions |
| `context.csv` | `benchmark_summary.csv` | xnm-competitor-benchmark (needs web search). May be skipped, but state the consequence |
| `context.csv`, glossary | `terms.csv` or the locale pack | xnm-terminology-manager |
| `terms.csv` still has `CONFLICT` or `Confidence = low` | | The user reviews those rows |
| `terms.csv`, `golden.csv` | `eval_report.csv`, `seeded_result.csv` | xnm-pipeline-eval. May be skipped, but state the consequence |
| `blind.csv` or `blind_round2.csv` | the matching `back.csv` | An isolated chat outside the Project, xnm-translation-qa in blind mode, attach only the blind file |
| `candidates.csv`, `back.csv` | `review.csv` | New chat, xnm-translation-qa in review mode |
| `candidates.csv` with Risk 3 rows only (light batch) | `review.csv` | New chat, xnm-translation-qa in review mode; no blind step needed |
| `candidates.csv`, `back.csv`, `review.csv` | `translations.csv` of that batch | xnm-translation in finalize mode |
| `candidates.csv` with Risk 3 rows only, `review.csv` (a light batch: no `back.csv` exists, on purpose) | `translations.csv` of that batch | xnm-translation in finalize mode; do not ask for the blind step |
| `lessons.csv` has `PROPOSED` rows | | The user accepts or rejects each proposal |
| A `READY` batch is still untranslated per `progress.csv` | | xnm-translation in translate mode for the next batch; name the batch and the string count |
| Every batch has `translations.csv` | `fit_matrix.csv` | xnm-visual-qa, if Figma MCP is available; otherwise state that this part is unchecked |
| Every batch is translated | consistency report | xnm-consistency-checker, then xnm-release-readiness |
| There is a build with the languages | `functional.csv` | xnm-functional-qa |
| `review_queue.csv` still has rows | | The user works through the queue; state the count per Risk |

## How to answer
Answer briefly, in exactly this frame:
- **You are at**: which step of references/workflow.md, which batch, which language, with one number as evidence (for example the count of `READY` rows, batches done out of total).
- **Next**: one single action.
- **Where**: this chat, a new chat in the Project, or an isolated chat outside the Project (see references/handoff.md).
- **Call**: the skill name and mode, with one sample prompt to paste.
- **Attach**: the exact file names needed, and which file must not be attached (this matters at the blind step).
- **You will get**: the output file names.

If you notice something abnormal, say so before pointing to the next step: a file with wrong columns, row counts that do not match between two files, `back.csv` missing Keys compared with `blind.csv`, a batch with `translations.csv` but no `review.csv`, or a blind file that carries a source column.

If the user has stated the task clearly and has all the inputs, stop navigating: name the right skill and let it handle the work.
