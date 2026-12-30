# The four steps, and who does them

One chat cannot split itself into several independent sessions. A translator who back-translates and grades their own work sees exactly what they meant to write, so they do not catch their own errors. Each batch therefore goes through four steps in four chats, and files are the only thing that passes between them. The user is the one who passes the files.

## When separate sessions can be started here
Some assistants can start sessions of their own that see only what they are given. Then the user does not pass files:
1. Try it once instead of guessing. If it is not possible, use the chats below and say so.
2. Step 2 gets the text of `blind.csv` and the passage under "When the skill cannot be called", nothing else: no path to the project, no name that hints at the source, no earlier message. Step 3 gets the files of its row in the table, and neither the reasoning of the translator nor `Origin`.
3. Two candidates for a string come from two sessions, and the second does not see the first.
4. Join the results by `Cand_ID`, count as below, and write down for each step what really happened.

| `Method` | Means |
|---|---|
| `CROSS_MODEL` | another model, in a session of its own |
| `SAME_MODEL_ISOLATED` | the same model, in a session of its own. It did not see the first answer, and it can still make the same mistake |
| `SAME_CONTEXT` | the same session. No independent check |
| `SCRIPT` | a script |
| `PERSON` | somebody whose name is written down |
| `NOT_RUN` | nobody |

`Isolation = SEPARATE_SESSION` is only true for the first two and for a person. Never write a method that was not used. Agreement of two sessions is a sign and no proof: when both could be wrong for the same reason (an unknown term, an ambiguous source), say so.

## How much is done
| Depth | For | Steps |
|---|---|---|
| Fast | When the user wants it quick: up to 20 strings without consequences | Short route of the translation skill; stays `DRAFT` |
| Standard | Ordinary texts, when nothing is said | What the risk level of each string asks for (references/evidence.md) |
| **High assurance** | Always for Risk 1; safety, health, law, money, consent, personal data, a first release in a language, pages for customers, a store listing, a release or launch; or asked for | As Standard; two candidates also for Risk 2, back-translation of the version that was chosen, the review by another model where there is one, and a list of what a person has to decide |

A quicker depth never lowers what Risk 1 asks for.

## What "isolated chat" means
An isolated chat has no access to the source sentences: no Project files, no memory, no earlier history.
- ChatGPT: a Temporary Chat, outside the Project.
- Claude: a new chat outside any Project, started as an incognito chat or with memory and past-chat search turned off.
- Any other assistant: a fresh chat with no shared files or memory.

## Four steps of a batch
A batch is one feature or one flow, 80–150 strings, one locale.

| Step | Chat | Skill and mode | Takes | Returns |
|---|---|---|---|---|
| 1 | New, in the Project | xnm-translation, **translate** mode | `strings.csv`, `terms.csv`, the locale pack, `lessons.csv` if any | `candidates.csv`, `blind.csv` |
| 2 | **Isolated chat**, outside the Project | xnm-translation-qa, **blind** mode | only `blind.csv` | `back.csv` |
| 3 | New, not the chat of step 1 | xnm-translation-qa, **review** mode | `candidates.csv`, `back.csv`, `terms.csv` | `review.csv` |
| 4 | The chat of step 1, or a new one | xnm-translation, **finalize** mode | `candidates.csv`, `back.csv`, `review.csv`, `lessons.csv` if any | `translations.csv`, `review_queue.csv`, `progress.csv`, `lessons.csv`, possibly `blind_round2.csv` |

If step 4 returns `blind_round2.csv` (rewrites of Risk 1 and 2 strings), run steps 2 and 3 again on that file, then call step 4 again with the result. Once only: a rewrite that still fails becomes `BLOCKED` and goes into `review_queue.csv`.

### Light batch: Risk 3 strings only
Risk 3 strings do not require blind back-translation (references/evidence.md). A batch of Risk 3 strings only skips step 2 and goes through two chats:

| Step | Chat | Skill and mode | Takes | Returns |
|---|---|---|---|---|
| 1 | New, in the Project | xnm-translation, **translate** mode | as above | `candidates.csv`, no `blind.csv` |
| 3 | New | xnm-translation-qa, **review** mode | `candidates.csv`, `terms.csv` | `review.csv` |
| 4 | The chat of step 1 | xnm-translation, **finalize** mode | `candidates.csv`, `review.csv` | as above, no second round |

When splitting batches, xnm-translation collects the Risk 3 strings of all features into separate light batches of at most 200 strings, so that Risk 1 and 2 strings do not have to wait and the user passes files half as often. Never lower a string's risk level to put it in a light batch.

If your company allows a web AI from another vendor, run step 3 there: two different models rarely make the same mistake.

## What a skill must do at each handoff
- End its own step with a downloadable file and a short note saying: which chat to open, which skill to call in which mode, and exactly which files to attach. Then stop. Do not do another role's step.
- Before returning a file, count with Python: rows in, rows out, missing Keys, duplicate Keys. If they differ, finish the missing part first. Never return an incomplete file with a promise to finish later.
- Do not accept a file whose columns do not match schemas.md. Name the missing column and stop.

## Blind mode
- Read only `blind.csv` with the two columns `Key, Target`. If the chat holds any source file, Context, Candidates, Project memory or history containing the source sentences, record `Isolation = SAME_SESSION` and say that the result is no longer blind.
- Do not use search, do not guess the function, do not make a sentence more sensible.

## When the skill cannot be called in an isolated chat
Paste the passage below into the isolated chat together with `blind.csv`:

> You are given the file `blind.csv` with two columns `Key, Target`. Each row is one UI sentence in the target language, without context. Translate each sentence closely into <source language>: exactly what the sentence says, even when it sounds odd. Do not make it more sensible, do not guess the function, do not add a condition the sentence does not express. Keep variables and tags as they are. If a sentence has several readings (for example it is unclear whether it is a command or a state) or has a grammar or spelling error, record that in `Ambiguity`. Use Python to read the file and write `back.csv` (UTF-8 with BOM) with the columns `Key, Back_EN, Ambiguity`, exactly one row out for each row in. Report the rows in and out, then give the download link.

## When it must be done in one chat
Only when the user explicitly asks. Still create candidates, run the script and compare directly with the source. Record `Isolation = SAME_SESSION` on every row, record the blind check as `NOT_CHECKED`, and cap `Target_Status` at `CHECKED`. Do not use this route for Risk 1 strings without stating the limitation in the report.

## State lives in files, not in memory
`progress.csv` and the `translations.csv` files are the source of truth about progress. If unsure which step you are at, call the xnm-glob skill and attach the files you have. When asked about progress or asked to continue, read these files. Never rely on chat history to say which batch is done.
