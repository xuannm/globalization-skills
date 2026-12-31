# xnm-globalization · XNM Globalization

A plugin of 23 AI agent skills that take a product to any market and any language: choose markets, prepare screens and code, name features, translate, check, and see what is left before a launch. It works alone, and presets neither market nor language.

```
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```

Other assistants: [getting started](https://github.com/xuannm/globalization-skills#getting-started). If you do not know what to do next, attach the files you have and ask "Where am I and what do I do next?"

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

- **Markets** are lines in a file of your project. Every country is known from a public standard; groups such as the European Union are only a start, and you can change them or make your own. An update of the plugin never touches your file.
- **Languages** are settings of your project, not of the plugin. Detailed guidance ships for German, English (US, UK), Spanish (Spain), French (France, Canada), Indonesian, Italian, Japanese, Korean, Thai, Vietnamese and Chinese (Simplified, Traditional); any other language can be added.
- **Independent checks** need separate sessions. Where the assistant cannot start them, it tells you which chat to open and which file to attach.
- **Nothing is approved by the AI.** The highest status it can give is `AI_CHECKED`.
- **Industry knowledge** plugs in as a pack: name the field (`--fintech`, `Industry: health`).

## Try it
- "We sell in France, Canada and Vietnam. What is different there, and what is left before we open?"
- "Translate this file into Vietnamese, German and Thai, and check the result."
- "Check this translated spreadsheet against the source: what is missing, too long or wrong?"
- "Which of our source texts can be misunderstood? Check them before we translate."
- "Show me every screen in all languages side by side, and mark what looks wrong."
- "Will these screens still work in Arabic and German?"
- "Fix the plurals and dates in this Flutter app, and stop new hard-coded text in pull requests."

## What it runs, reads and sends
- **No server, account, hook or connector of its own.** The plugin is instructions, Python scripts, two scripts for Figma, and data files. It sends nothing to its author and has no telemetry.
- **Scripts** run on your computer, or where your assistant runs code, when a skill needs them. They read the files you name and write results into your project. They do not open the network.
- **Connected tools**, such as Figma or web search, are the ones you have connected yourself. A skill writes to a design file only after you say yes.
- **Your data:** texts, terms and translation memories stay in your project until you delete them. They can contain personal data if your files do.
- **What it needs:** Python for the scripts; Figma only for work on designs.

[Privacy policy](https://github.com/xuannm/globalization-skills/blob/main/PRIVACY.md) · [Terms](https://github.com/xuannm/globalization-skills/blob/main/TERMS.md)

## Help
If a skill does not start, name it: `/xnm-globalization:xnm-glob`. For anything else, [open an issue](https://github.com/xuannm/globalization-skills/issues), without confidential material.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
