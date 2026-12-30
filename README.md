# Globalization Skills

AI agent skills to take a product to any market and any language: choose markets, prepare screens, translate, check, and see what is left before a launch.

**22 skills in 1 plugin** · [Quick guide](docs/quick-guide.md) · [Skill catalogue](SKILLS.md) · [Translating step by step](docs/localization-workflow.md) · [Languages and markets](docs/languages-and-markets.md) · [Your own files](docs/project-knowledge.md) · [Latest release](https://github.com/xuannm/globalization-skills/releases/latest)

## Getting started

Install one plugin, `xnm-globalization`. It needs no other library.

### Claude app: web and desktop

1. Open **Customize** → **Plugins**.
2. Select **Add** → **Add marketplace** → **Add from a repository**.
3. Enter `https://github.com/xuannm/globalization-skills`.
4. Install `xnm-globalization` and start a new chat.

**Update:** in **Plugins**, open the menu of the marketplace and select **Check for updates**, or turn on **Sync automatically**. Then start a new chat.

**From an archive:** download `xnm-globalization-claude.zip` from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest), then **Plugins** → **Add** → **Upload plugin**. To update, upload the new archive.

### Claude Code

```
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```

**Update:** `/plugin marketplace update globalization-skills`, then `/reload-plugins`.

### ChatGPT

Download `xnm-globalization-chatgpt.zip` from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest) and upload it, without unpacking, under **Plugins** → **Add** → **Upload plugin**. In a workspace, an admin does this in the **Admin console**. To update, open the plugin and select **Upload new version**.

What you see depends on your plan and role.

### Codex

```
codex plugin marketplace add xuannm/globalization-skills
codex plugin add xnm-globalization@globalization-skills
```

**Update:** `codex plugin marketplace upgrade globalization-skills`.

### Other assistants

Attach a file from [`bundles/`](bundles) to the chat. Each file is one complete skill.

## Start here

Attach your file and say what you need, in any language. To be sure that the library is used, start with `$xnm-glob`:

- `$xnm-glob Translate this Excel file into Japanese.`
- `$xnm-glob Add Thai to the project.`
- `$xnm-glob What is left before we open in India?`
- **Vietnamese:** "Dịch file này sang tiếng Việt, tiếng Đức và tiếng Thái."
- **Vietnamese:** "Mình bán ở mấy nước này, khác nhau chỗ nào, còn thiếu gì trước khi ra mắt?"

| Where | How to call it |
| --- | --- |
| Claude app, Claude Code | `/xnm-globalization:xnm-glob` |
| ChatGPT | `@`, then choose the plugin or `xnm-glob` |
| Codex | `$`, then choose `xnm-glob` |

`xnm-glob` alone shows a menu. `xnm-glob list` shows all skills, `xnm-glob find <query>` finds the fitting ones.

## What you can ask

| You say | You get |
| --- | --- |
| "Translate this file into Vietnamese, German and Thai." | The translations, and a file for each step |
| "Is this translation right?" | Each problem with the words that prove it |
| "Read my glossary first, then translate." | A translation that uses your terms |
| "Make me an Excel file for our terms and our voice." | A workbook ready to fill |
| "Add Polish, leave the others alone." | Only the missing Polish texts |
| "Which of our source texts can be misunderstood?" | Both readings and one question for each, before translation |
| "Show me every screen in all languages, side by side." | One page to open in the browser, with doubtful places marked |
| "Give me two or three versions of this title." | Versions with what each really says, and a recommendation |
| "This term changed. What does it touch?" | The texts concerned |
| "Is this screen ready for Arabic and German?" | What to repair before translation |
| "We sell in Germany and India. What differs?" | A table of your markets |
| "What should change on this checkout for Germany and Japan?" | What stays, what changes, why, and a one-page brief for each market |
| "Do people in Thailand understand this warning?" | A script for native readers, and a reading of their answers |
| "This text is wrong in five languages." | The one cause, and where to repair it |
| "What is left before we open in India?" | Open topics, and who decides |

### Commands

| Command | Does |
| --- | --- |
| `/xnm-globalization:xnm-translate` | Translates texts or a file |
| `/xnm-globalization:xnm-check-translations` | Checks a translation against source and design |
| `/xnm-globalization:xnm-set-up-terms` | Sets up glossary and voice |
| `/xnm-globalization:xnm-prepare-screens` | Finds what breaks in other languages |
| `/xnm-globalization:xnm-compare-markets` | Compares countries |
| `/xnm-globalization:xnm-before-launch` | Shows what is left before going live |

In Claude Code the menu shows `xnm-glob` and these commands. Claude uses the other skills by itself; to ask for one, name it in your sentence.

## Skills

| Skill | What it does |
| --- | --- |
| `xnm-glob` | Chooses the skill and says where a project stands |
| `xnm-market-profile` | Shows what holds in each market |
| `xnm-market-culture` | Judges how well a product fits a market, sorts facts from clichés, and says what to change |
| `xnm-market-launch` | Lists what is left before a market opens |
| `xnm-global-ui` | Prepares screens for many languages, and says what changes by market |
| `xnm-feature-naming` | Finds one name for a feature in each market |
| `xnm-localization-project` | Sets up source and target languages |
| `xnm-project-knowledge` | Reads and writes your own Excel files |
| `xnm-i18n-readiness` | Finds what in code and text files blocks a language |
| `xnm-i18n-engineering` | Repairs the code and keeps it ready for many languages |
| `xnm-context-builder` | Adds place, role and risk to each text, finds unclear source texts |
| `xnm-terminology-manager` | Builds and checks the glossary |
| `xnm-competitor-benchmark` | Finds the words other brands use |
| `xnm-translation` | Translates, explains versions to choose from |
| `xnm-translation-qa` | Checks meaning and language, finds causes across languages, scores a delivery by your own quality model, reports what to repair first and what changed |
| `xnm-reader-test` | Tests texts with native readers, and stops the ones they misread |
| `xnm-translation-check` | Compares a spreadsheet with the design |
| `xnm-visual-qa` | Checks whether texts fit, shows all languages side by side |
| `xnm-consistency-checker` | Finds one thing worded in several ways |
| `xnm-change-detection` | Finds what changed and has to be done again |
| `xnm-pipeline-eval` | Measures how many errors the process finds |
| `xnm-release-readiness` | Shows where each language stands |

## What the statuses mean

| Status | Means |
| --- | --- |
| `DRAFT` | Translated, not checked |
| `CHECKED` | Checked, but in the same session, without guidance for the language, or a warning no native speaker has read |
| `AI_CHECKED` | Passed every step for its risk in separate sessions. Not approved |
| `BLOCKED` | An error or a question is left |
| `APPROVED` | Approved by a person. Never set by the AI |

## Files

Reads and writes CSV, XLSX, JSON, XLIFF, Android, Apple, PO, ARB, YAML and other resource files. Your own Excel headings are understood.

## Languages

Every language works. Detailed guidance, with good and weak examples for each kind of text, ships for:

| | |
| --- | --- |
| English | US, UK |
| Chinese | Simplified (mainland), Traditional (Taiwan) |
| French | France, Canada |
| Asia | Indonesian, Japanese, Korean, Thai, Vietnamese |
| Europe | German, Italian, Spanish (Spain) |
| Right to left | Arabic (Saudi Arabia, with the differences for the Emirates, Egypt and Morocco), Hebrew, Persian, Urdu |

Shorter guidance ships for Croatian, Dutch, Finnish, Hindi, Portuguese, Russian, Slovenian and Uzbek. No native speaker has confirmed the guidance yet; it shows which lines have a source and which are judgement.

## Requirements

| You need | For |
| --- | --- |
| Python | Scripts and Excel files |
| Figma connection (Figma MCP server) | Checks in a design, optional |

## Good to know

- Your own file is changed only after your yes.
- AI checks can miss mistakes. Have a native speaker look at tone, and an expert at safety and law.
- Files of the project hold its state between chats. Attach them when you go on.
- Large files are done batch by batch.

## Help and licence

Questions and faults: [open an issue](https://github.com/xuannm/globalization-skills/issues). Pull requests are not accepted.

[CC BY-ND 4.0](LICENSE): use and share it unchanged, with credit to xuannm. [Privacy](PRIVACY.md) · [Terms](TERMS.md) · [Changelog](CHANGELOG.md)

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
