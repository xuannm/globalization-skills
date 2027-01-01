# Evaluation material

Release numbers and commit IDs in stored reports are those of a private repository before this one. They cannot be looked up here.

| Folder | Holds | Run by |
| --- | --- | --- |
| `ask/` | Requests as people write them, with the skill that should answer | an assistant; `check_requests.py` looks at the form only |
| `challenge/` | 200 texts that are hard to translate, an invented design with them, 75 translations to judge, frozen criteria | an assistant; `check_challenge.py` looks at form and freeze |
| `check-spreadsheet/` | A spreadsheet with planted errors | an assistant |
| `knowledge/` | 165 small situations with the project's own files, memory, languages, markets and code, with the outcome | `run_knowledge.py`, on every push |
| `language/` | Texts to translate, judge, correct and adapt, with what has to be true | an assistant; `check_language.py` looks at the form |
| `guard/` | 200 cases: corrections that help or harm, texts, contradicting sources, class of effort, signs; frozen criteria | `check_guard.py` for the parts without a model; the rest an assistant |
| `scale/` | A made-up project of any size with a simulated translator: time, memory, stop and going on | `run_scale.py`, by hand; no model is asked |
| `results/` | What came out, stored as it came | nobody changes it |

The sets for translation errors ship with `xnm-pipeline-eval`: `sources/xnm-globalization/src/refs/tests/`.

Runs so far: [hard texts in four ways](results/2026-12-28-hard-texts/README.md), [after the move](results/2026-12-28-after-the-move/README.md), [choice of the skill](results/2026-12-28-routing-languages/README.md), [the same for own files and markets](results/2026-12-28-routing-knowledge/README.md), [language cases before and after](results/2026-12-28-language-cases/README.md), [the whole path, with files](results/2026-12-28-whole-path/README.md), [keeping the better version](results/2026-12-28-guard/README.md), [shorter texts](results/2026-12-30-less-to-read/README.md).

How to run and count the requests: [ask/run-prompt.md](ask/run-prompt.md), then `python evals/ask/score.py`. All material is invented. A stored result is never changed; a corrected count goes beside it.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5

## A cheap pass over everything

`python evals/smoke/smoke.py build <folder>` writes two question files that reach the commands and the skills with a few large questions instead of one session per request; `score` counts the answers. What it can and cannot show stands at the top of [smoke.py](smoke/smoke.py). `check` runs without a model, with the other checks.
