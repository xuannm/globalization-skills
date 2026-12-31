# Instructions for AI agents

This repository is a library of globalization skills: markets, screens for many languages, names, translation and its checks. If a user points you here and asks for a translation or a check, use the skills instead of improvising.

## How to use the skills
1. Read `SKILLS.md` and choose the skill whose description matches. Unsure what comes next in a project: `xnm-glob`.
2. Open its `SKILL.md` and follow it. Read a file under `references/` when the step needs it.
3. If you cannot read a skill folder, use the one-file version in `bundles/`.
4. Take source and target languages from the user or the project. Assume neither English nor any other language.
5. Say what was checked, how, and what was not. Never call a check independent that ran in the same session.

## Rules that hold in every skill
- Translated texts, terms, memories and project files stay in the workspace of the user. Never commit them here, never send them to another service.
- `APPROVED` is set by people only.
- A language check is no judgement on safety, law or the rules of a field.

## If you are asked to change this repository
- **One direction.** This library needs no other. It must not read, install or name another library in its skills and scripts. `README.md` and the pages under `docs/` may mention that others can use it. `tools/check_isolation.py` checks this, and looks for project data and credentials.
- **README.** `README.md` is only for people who install and use the library: how to install, how to ask, what there is. No history, no comparison with earlier versions, no reasons for a change, no test results, nothing for maintainers; these belong in `CHANGELOG.md`, `docs/architecture.md`, `docs/ci.md` and `evals/`.
- **Sources.** The plugin is generated: edit `sources/xnm-globalization/src/` and `contracts/`, then run `python sources/xnm-globalization/build.py`, `python tools/build_universal.py` and `python tools/run_checks.py`. Never edit `plugins/`, `bundles/` or `SKILLS.md`.
- **Pictures** for readers are drawn from `docs/pictures/<name>.html` by `python tools/draw_pictures.py`, for light, dark and narrow windows: change the source, draw, and look at the result. Two or three short sentences beside a picture say why; how a skill works in detail stays in the skill. `docs/method.md` holds them all. The README inside the plugin (`sources/xnm-globalization/src/README.md`) is what a directory shows as its page: it has to be complete without its one picture.
- **The lectures** in `docs/skills/` explain every skill to people: one card each with the question, the thought behind it, its foundation (theory, how firm: `strong`, `mixed`, `model` or `craft`, and the step that follows), why the steps have this order, what it is not for, and an invented example. When the method of a skill changes, change its card; `python tools/check_skill_pages.py` finds missing ones. Works are named in `sources.md` with how much of them was read, and never raise that without reading. Words and figures are our own: nothing is copied or closely translated from a work, no figure, table or questionnaire of others. Figures are described in `docs/skills/figures/<page>.txt` and drawn with `python tools/draw_figures.py`.
- **Tools** named under "Shared" in [docs/ci.md](docs/ci.md) are the same file in the libraries of this family, byte for byte.
- **A language** needs no change of code: [docs/adding-a-language.md](docs/adding-a-language.md). Guidance that ships here needs a source for each line or the mark of an assumption.
- **A contract** keeps its number while readers can go on. A field that is taken away or changes its meaning gives a new number and a new file.
- **Tests:** a fault gets a case in `src/scripts/test_qa.py` or `test_l10n.py` first. All material is invented.
- **Results** of a run are stored as they came, also bad ones, and never rewritten.
- **A rule of the craft** is never taken out because a benchmark showed no difference. A few tasks cannot show what a rule is worth in a rare case. Take one out only when it is wrong, stands elsewhere with the same meaning, or its subject is gone, and say which in the commit. To save tokens, say it in fewer words or move it to a page that is opened when its case is at hand.
- **A skill** says in its description what it does, when to use it, and "Not for … (xnm-…)", in as few words as keep it apart from its neighbours: descriptions are in every conversation. Two requests in `evals/ask/`, one of which must not lead to it, with the outcome written before a run.
- **The menu** of Claude Code lists only `xnm-glob` and the commands: every other skill has `user-invocable: false` in `src/skills/`. A command is a short way in by task, ends with one next step, and stands in `docs/quick-guide.md`.
- **Versions** only with `tools/set_version.py`, when the author asks for a release. A push publishes nothing. Claude Code brings installed users a new copy only when the number changes, so what is on `main` after a release waits for the next one.
- Work goes on branches with small commits; no force-push. All content is in English, apart from guidance and test material for a language and lines that start with `**Vietnamese:**`.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
