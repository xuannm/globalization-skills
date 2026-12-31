# Checks and packages

| Layer | What | Where |
| --- | --- | --- |
| Repository | names, links, manifests, generated files, diagrams | `tools/check_repo.py` |
| Sources | the plugin is what the sources build | `tools/check_isolation.py` |
| Isolation | no other library, no network, no project data, no credentials | `tools/check_isolation.py` |
| Scripts | tests that ship with the skills | run by `tools/check_repo.py` |
| Routing | form of the requests | `evals/ask/check_requests.py` |
| Pictures | they belong to their source and name only skills that exist | `tools/draw_pictures.py --check` |
| Lectures | `docs/skills/` has one card for every skill, with a question, its foundation and how firm it is, a limit and an example; every work named is listed in `sources.md`. Whether a card is true, a reader sees | `tools/check_skill_pages.py` |
| Figures of the lectures | They belong to their source, have a description, are shown on a page, and no text leaves its box or is crossed by a line | `tools/draw_figures.py --check` |
| Packages | archives for Claude, ChatGPT and the Gemini app (there the library as one skill, `tools/one_skill.py`), twice the same bytes | `tools/build_packages.py` |
| Kept out | Texts the author keeps out are in no file, version, commit message or pull request | `tools/check_kept_out.py`, on GitHub |
| Installation | Claude Code and Codex find exactly the skills | `tools/install_test.py`, on GitHub |

`python tools/run_checks.py` runs all but the last two. No model is asked and no account is needed; only "Kept out" needs a secret. A check whose script is not here reads "not applicable"; that is no pass.

A push publishes nothing. The archives of a run are kept as its artifact. A release is made by hand: `tools/set_version.py` on a branch, and once its checks passed, `main` (from there the new number reaches people who installed the plugin in Claude Code), then the workflow "Packages" with the box `release`, and only when all checks of that commit passed.

## Texts that stay out
The job `kept-out` looks for texts the author does not want here. The list is the repository secret `KEPT_OUT`, one text a line, and is written nowhere else: do not put an entry in a file, a commit message, an issue or a pull request. The log can be read by everybody, so it says only that something was found.

- **It is red:** set the same list as the environment variable `KEPT_OUT` on a computer and run `python tools/check_kept_out.py --where`. The history is looked through too, so a new commit alone does not make it green. Ask the author before anything in the history is changed.
- **It says "NOT CHECKED":** the secret is not set, or the run belongs to a pull request from a fork, which gets no secrets. That is no pass.
- **It runs after a push.** It stops a release, not the push itself. What pictures and PDF files show is not read.

## Shared
The same file, byte for byte, in the libraries of this family; changed in Product Design Skills first: `tools/draw_figures.py`, `tools/test_draw_figures.py`, `tools/check_skill_pages.py`, `tools/test_check_skill_pages.py`, `tools/build_packages.py`, `tools/one_skill.py`, `tools/build_universal.py`, `tools/check_docs.py`, `tools/check_repo.py`, `tools/check_workflows.py`, `tools/check_dependencies.py`, `tools/install_test.py`, `tools/run_checks.py`, `tools/release_ready.py`, `tools/set_version.py`, `tools/check_kept_out.py`, `tools/draw_pictures.py`, their tests, the scripts in `evals/ask/`, and of the entry skill `scripts/together.py` with its test and the page `references/together.md` (apart from its last line). They are copies: nothing is loaded from there.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
