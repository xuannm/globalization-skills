# XNM Globalization

Takes a product to any market and any language: choose markets, prepare screens and code, translate, check, and see what is left before a launch. Say in your own words what you need and add what you have. Every text carries a status, and people approve.

For product teams, localization managers, translators, designers and developers. 23 skills, one name to remember: `xnm-glob`. No market and no language is preset.

![The sentence “Our 60 shop texts in German and Thai, please. We open in May.” is read in four parts: the texts, the languages, the risk and the material. xnm-glob chooses xnm-localization-project and xnm-project-knowledge, leaves two other skills for later, and gives the file with a status for each text. A person approves.](assets/how-it-works.svg)

## Start in a minute
1. Open a new chat after installing.
2. Call it, say what you need, and attach texts, a spreadsheet, screens or code.
3. Read the result. Then say "repair these", "explain this text" or "what do I do next?"

| In | Type this, then your request |
| --- | --- |
| Claude | `/xnm-glob`, then choose `xnm-glob` (full name: `/xnm-globalization:xnm-glob`) |
| ChatGPT | `@`, then choose `xnm-glob` |
| Codex | `$xnm-glob` |

Try one of these:

- "We sell in France, Canada and Vietnam. What is different there, and what is left before we open?"
- "Translate this file into Vietnamese, German and Thai, and check the result."
- "Check this translated spreadsheet against the source: what is missing, too long or wrong?"
- "Will these screens still work in Arabic and German?"
- "Fix the plurals and dates in this Flutter app, and stop new hard-coded text in pull requests."

Often it starts without being called. Called alone, it shows a menu and says where your project stands.

## Jobs it does

| You want | You get | Name it directly |
| --- | --- | --- |
| Choose countries | What differs for your product, side by side, with sources | `xnm-compare-markets` |
| Prepare design or code | What breaks in other languages, before anything is translated | `xnm-prepare-screens` |
| Speak with one voice | A glossary and a brand voice, also from your own Excel file | `xnm-set-up-terms` |
| Translate | Texts with the meaning settled first, each with its status and what was checked | `xnm-translate` |
| Check translations | What is missing, wrong or too long, the worst first | `xnm-check-translations` |
| Open a market | What is left to do, who has to do it, and the proof for what is done | `xnm-before-launch` |

These six are ready-made starts. All skills stand at the end of this page.

## How it works, and why
- **Meaning comes before translation.** "Open" can be a command or a state. The place of a text, its purpose, its risk and the approved terms are settled first, because a wrong guess returns in every language.
- **One AI session translates, another reads the result without the source.** Whoever translated a text sees what they meant. A reader who knows only the translation says what really stands there. Compared with the source, a lost "not" comes to light.
- **The risk decides how much is checked.** A warning, a payment or a consent goes through every step, a harmless label through fewer.
- **A text that does not fit is a fault of the design.** Shorter words repair one language. Another layout repairs all of them.
- **A check belongs to the words it was made on.** When a text changes, its earlier checks and reader tests no longer count as passed. A fault that was found stays until it is repaired.
- **Nothing is approved by the AI.** The highest status it can give is `AI_CHECKED`.

[The method in pictures](https://github.com/xuannm/globalization-skills/blob/main/docs/method.md) · [A whole case, before and after](https://github.com/xuannm/globalization-skills/blob/main/docs/examples/case-delete-dialog/README.md)

## Markets, languages, fields
- **Markets** are lines in a file of your project. Every country is known from a public standard; groups such as the European Union are only a start, and you can change them or make your own. An update of the plugin never touches your file.
- **Languages** are settings of your project, not of the plugin. Detailed guidance ships for German, English (US, UK), Spanish (Spain), French (France, Canada), Indonesian, Italian, Japanese, Korean, Thai, Vietnamese and Chinese (Simplified, Traditional); any other language can be added.
- **Industry knowledge** plugs in as a pack: name the field (`--fintech`, `Industry: health`).

## What it does not do
- It does not replace a native speaker, a lawyer or the people who know your field. It says which texts they have to see.
- Independent checks need separate sessions. Where the assistant cannot start them, it tells you which chat to open and which file to attach, and does not call the check independent.
- Results vary between runs and models.

## What it runs, reads and sends
- **No server, account, hook or connector of its own.** The plugin is instructions, Python scripts, two scripts for Figma, and data files. It sends nothing to its author and has no telemetry.
- **Scripts** run on your computer, or where your assistant runs code, when a skill needs them. They read the files you name and write results into your project. They do not open the network.
- **Connected tools**, such as Figma or web search, are the ones you have connected yourself. A skill writes to a design file only after you say yes.
- **Your data:** texts, terms and translation memories stay in your project until you delete them. They can contain personal data if your files do.
- **What it needs:** Python for the scripts; Figma only for work on designs.

[Privacy policy](https://github.com/xuannm/globalization-skills/blob/main/PRIVACY.md) · [Terms](https://github.com/xuannm/globalization-skills/blob/main/TERMS.md)

## All skills

| Skill | What it does |
| --- | --- |
| `xnm-glob` | The start: say what you need; alone it shows a menu and says where a project stands |
| `xnm-market-profile` | What holds in each market, your own markets and groups, side by side |
| `xnm-global-ui` | Screens that hold in many languages, before translation |
| `xnm-feature-naming` | One name for a feature on product, app, manual and store, for each market |
| `xnm-market-launch` | What is left before a market opens, with proof; the store listing |
| `xnm-i18n-readiness` | What in code and text files stands in the way of a language |
| `xnm-i18n-engineering` | Builds and repairs the code for many languages: web, Android, Apple, Flutter, Qt, server; checks with every change |
| `xnm-project-knowledge` | Reads and writes the glossary, voice and markets in your own Excel files |
| `xnm-localization-project` | Source and target languages, what is missing in each, earlier translations, files between teams |
| `xnm-context-builder` | Joins texts with their place, role and risk, audits the table, and finds source texts that can be misunderstood |
| `xnm-terminology-manager` | Glossary, bans, guidance for a new language |
| `xnm-competitor-benchmark` | Which words brands really use, with sources |
| `xnm-translation` | Translates, in a short way or in four steps; explains two or three versions of an important text |
| `xnm-translation-qa` | Blind back-translation, review, audit of what exists; the quality model of your project and a report that explains the result |
| `xnm-translation-check` | A spreadsheet against the design: missing, too long, variables, units |
| `xnm-visual-qa` | Whether real text fits its place, for each language; a page with all screens and languages side by side |
| `xnm-functional-qa` | Whether the running product works in each language: cases, results with evidence |
| `xnm-consistency-checker` | The same thing worded in several ways |
| `xnm-change-detection` | What changed, and what has to be done again |
| `xnm-pipeline-eval` | How many planted errors the process finds |
| `xnm-release-readiness` | Where each language stands; weighs how wrong a text is against what the product risks there, and says who has to decide |

## Help and updates
Installing in other assistants, and updates: [getting started](https://github.com/xuannm/globalization-skills#getting-started). For anything else, [open an issue](https://github.com/xuannm/globalization-skills/issues), without confidential material.

License: CC BY-ND 4.0, see `LICENSE`.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
