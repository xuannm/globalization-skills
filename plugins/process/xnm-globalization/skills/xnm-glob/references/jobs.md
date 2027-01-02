# The jobs by number

Generated from the commands of the plugin. Read this in an app without commands (ChatGPT, Codex), or when somebody asks for the jobs, sends a number after the list, or begins with the name of a job.

**Contents:** the list · a number or a name · table of the jobs · one part for each job.

**The list:** number, job and what it gives, in the user's language, in the order below, a line each; leave out the column Needs. Close with: "Send a number. Add your link or file if you have it." No list when the message already says what is wanted.

**A number or a name:** read its part below and do it. What it needs and is not there is asked once, as "Help with a form" in `references/discovery.md` says: numbered, with suggestions as A, B, C, so that `1A 2C` is a full answer. Then begin. The next step at the end of a result is offered as 1, 2 or 3 too.

| Number | Job | Gives | Needs |
|---|---|---|---|
| 1 | translate | Translate texts, or check a translation against its source and the design. | texts or file* · languages* · design link |
| 2 | open new market | Open a new market: what differs, what of the design has to change, and what is left. | market* · product or design link · texts |

## 1 Translate
Translate: a few texts `xnm-translation`; a file, several languages or texts with consequences first `xnm-localization-project`, then `xnm-translation` and `xnm-translation-qa`. Check what is there: `xnm-translation-check` against the design, `xnm-translation-qa` for the meaning. Glossary and voice: `xnm-project-knowledge`.

1. Keep IDs, variables, order and approved translations.
2. Return the texts, or one row for each fault: text, problem, evidence, proposal. What does not fit its place gets a shorter wording first.
3. Say which checks ran, which did not, and what a native speaker has to confirm.

Close with one next step, as a sentence the user can send back, for example "Check these translations against the design."

## 2 Open new market
Use the skill `xnm-market-launch`, page `references/market-entry.md`.

1. Say where this market stands and begin with the first step that is missing: differences, rules, design, trial before translation, translation, real texts in the screens, documents, go or not.
2. Return what of the design has to change, with place and reason, apart from what only a person of that market can confirm.
3. Only a comparison, a check of screens or the open points are wanted: give that and no more.

Close with one next step, as a sentence the user can send back, for example "Try our screens with long texts and right to left."

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
