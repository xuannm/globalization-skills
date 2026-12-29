# Checks and packages

| Layer | What | Where |
| --- | --- | --- |
| Repository | names, links, manifests, generated files, diagrams | `tools/check_repo.py` |
| Sources | the plugin is what the sources build | `tools/check_isolation.py` |
| Isolation | no other library, no network, no project data, no credentials | `tools/check_isolation.py` |
| Scripts | tests that ship with the skills | run by `tools/check_repo.py` |
| Routing | form of the requests | `evals/ask/check_requests.py` |
| Packages | archives for Claude and ChatGPT, twice the same bytes | `tools/build_packages.py` |
| Installation | Claude Code and Codex find exactly the skills | `tools/install_test.py`, on GitHub |

`python tools/run_checks.py` runs all but the last. No model is asked, no account and no secret is needed. A check whose script is not here reads "not applicable"; that is no pass.

A push publishes nothing. The archives of a run are kept as its artifact. A release is made by hand: `tools/set_version.py`, then the workflow "Packages" with the box `release`, and only when all checks of that commit passed.

## Shared
The same file, byte for byte, in the libraries of this family; changed in Product Design Skills first: `tools/build_packages.py`, `tools/build_universal.py`, `tools/check_docs.py`, `tools/check_repo.py`, `tools/check_workflows.py`, `tools/check_dependencies.py`, `tools/install_test.py`, `tools/run_checks.py`, `tools/release_ready.py`, `tools/set_version.py`, their tests, and the scripts in `evals/ask/`. They are copies: nothing is loaded from there.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
