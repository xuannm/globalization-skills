# Globalization Skills

**19 skills in 1 plugin, XNM Globalization** · [What to say](docs/localization-workflow.md) · [Your own files](docs/project-knowledge.md) · [Languages and markets](docs/languages-and-markets.md) · [Skill catalogue](SKILLS.md) · [How it is built](docs/architecture.md) · [Changelog](CHANGELOG.md)

AI agent skills that take a product to any market: choose and compare markets, design screens that hold in every language, name features, translate and check in separate sessions, and show what is left before a launch. They say honestly what was checked. For designers, writers, localization leads and the managers who have to release. No translation agency and no paid translation service is needed.

## Start here

One name to remember: `$xnm-glob` (earlier `$xnm-loc`). Or none at all: say what you need.

| Where | Type |
| --- | --- |
| Any assistant with the plugin | your request in plain words, in any language |
| Claude app, Claude Code | `/xnm-glob` and pick it, or in full `/xnm-globalization:xnm-glob` |
| ChatGPT | `@`, then pick the plugin or the skill `xnm-glob` |
| Codex | `$`, then pick `xnm-glob` |

- `$xnm-glob Translate this Excel file into Japanese.`
- `$xnm-glob Check this translation with a second AI.`
- `$xnm-glob Add Thai to the project.`
- `$xnm-glob We sell in these four countries. What is different, and what is left before we open?`

The name alone shows a short menu. With a task behind it the work starts at once. Which names an app offers while you type is decided by the app; this repository cannot steer it and has not tested it.

### Discover skills with XNM Globalization

Search for **XNM Globalization** or **XNM** in your host's plugin picker, where available. Before release 1.0.0 the plugin was called XNM Localization and its start `xnm-loc`; [moving over](docs/migration.md#from-localization-to-globalization). In release 1.0.0 the marketplace was still called `localization-skills`; whoever added it then [adds it again once](docs/migration.md#from-100-to-101). The other names of skills are unchanged.

| Request | Result |
| --- | --- |
| `xnm-glob help` | Short menu and exact skill IDs |
| `xnm-glob list` | Catalogue grouped by purpose |
| `xnm-glob find <query>` | Up to five matching skills, with example prompts |
| `xnm-glob examples` | Practical examples |
| `xnm-glob setup` | Available setup and template resources |
| `xnm-glob status` | Verified availability and version, if visible |

**Vietnamese:** `xnm-glob find kỹ năng phù hợp với công việc của tôi`.

On Cursor or another Markdown-capable assistant, load the relevant SKILL.md and its references using the host's supported mechanism, then ask in plain language. These conversational commands do not require native slash commands. Native autocomplete and installation support vary by host; the catalogue is not proof of installation.

Design work belongs to a separate library, Product Design Skills. Use the library that owns the task.

## What you get
- **Your markets, not ours.** No market is preset. The usual formats of 257 countries and areas are known from a public standard; ready groups are only a start. You add, change or drop markets, groups and rules in a file of your own, and an update never touches it: [your markets](docs/languages-and-markets.md#a-market).
- **Any language, in both directions.** Source and target languages are settings of your project. Add one, switch one off, bring it back; nothing in this library has to change.
- **Translation in steps that check each other.** Two independent candidates where it matters, a back-translation that never sees the source, a review, a script, a correction that is checked again.
- **Only what is needed.** New and changed texts are translated, approved ones stay. Earlier translations are found again within the same project.
- **Your knowledge stays yours.** Terms, voice, languages and memory live in your own Excel files, with the headings you have. Several projects do not mix.
- **A clear end.** For each language: how many texts are done, by which checks, what is open and who decides.

## Getting started
This public repository serves as a community marketplace for Claude, separate from the Anthropic-curated directory.

### Claude Code
```
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```
### Codex
```
codex plugin marketplace add xuannm/globalization-skills
codex plugin add xnm-globalization@globalization-skills
```
### Claude app: web and desktop
In Customize → Plugins, select **Add** → **Add marketplace** → **Add from a repository**. Enter `https://github.com/xuannm/globalization-skills` and install `xnm-globalization`. Availability depends on the workspace's plugin settings. The archive option below is an alternative.

### Claude and ChatGPT, other assistants
| Where | How |
| --- | --- |
| Claude, ChatGPT | Upload the archive for the platform, `xnm-globalization-claude.zip` or `xnm-globalization-chatgpt.zip`, from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest) |
| Any chat | Upload one file from [`bundles/`](bundles): each is a complete skill |

No repository-specific invitation is needed for public access. Coming from an older version of the design library: [moving over](docs/migration.md).

## First steps
| You say | You get |
| --- | --- |
| "Translate this file into Vietnamese, German and Thai." | A project with three languages, the texts in batches, a file for each step |
| "We sell in Germany, India and our own Nordic region. What differs?" | A table of your markets, and only what is different |
| "Is this screen ready for Arabic and German?" | Findings in the order of repair, before anything is translated |
| "What is left before we open in India?" | Each topic with its proof, what is open and who decides |
| "Add Polish, leave the others alone." | Only the missing Polish texts |
| "Read my glossary first, then translate." | Your Excel file is read as it is, whatever its columns are called |
| "Make me an Excel file for our terms and our voice." | A workbook ready to fill |
| "This term changed. What does it touch?" | The texts concerned, and only those |
| "Is this translation right?" | Each problem with the words that prove it |
| "Only show me what I have to decide." | The open questions, each with who can answer |

- **Vietnamese:** "Dịch file này sang tiếng Việt, tiếng Đức và tiếng Thái."
- **Vietnamese:** "Thêm tiếng Ba Lan, giữ nguyên các ngôn ngữ cũ."
- **Vietnamese:** "Cho hai bên AI dịch riêng rồi đối chiếu giúp mình."
- **Vietnamese:** "Thuật ngữ này đổi thì màn hình nào bị ảnh hưởng?"
- **Vietnamese:** "Ngôn ngữ nào đủ điều kiện bàn giao?"
- **Vietnamese:** "Mình bán ở mấy nước này, khác nhau chỗ nào, còn thiếu gì trước khi ra mắt?"
- **Vietnamese:** "Tính năng này nên gọi tên gì ở từng nước cho app và sản phẩm giống nhau?"

In Claude Code there are the commands `/xnm-globalization:xnm-translate` and `/xnm-globalization:xnm-check-translations`; `/xnm-loc` still leads to `xnm-glob`.

## The skills
| Skill | What it does |
| --- | --- |
| `xnm-glob` | The start: chooses the skill, shows a menu, says where a project stands |
| `xnm-market-profile` | What holds in each market, your own markets and groups, side by side |
| `xnm-global-ui` | Screens that hold in many languages, before translation |
| `xnm-feature-naming` | One name for a feature on product, app, manual and store, for each market |
| `xnm-market-launch` | What is left before a market opens, with proof; the store listing |
| `xnm-localization-project` | Source and target languages, what is missing in each, earlier translations, files between teams |
| `xnm-project-knowledge` | Your own files: read, check, make, change safely |
| `xnm-i18n-readiness` | What in code and text files stands in the way of a language |
| `xnm-context-builder` | Joins texts with their place, role and risk, and audits the table |
| `xnm-terminology-manager` | Glossary, bans, guidance for a new language |
| `xnm-competitor-benchmark` | Which words brands really use, with sources |
| `xnm-translation` | Translates, in a short way or in four steps |
| `xnm-translation-qa` | Blind back-translation, review, audit of what exists |
| `xnm-translation-check` | A spreadsheet against the design: missing, too long, variables, units |
| `xnm-visual-qa` | Whether real text fits its place, for each language |
| `xnm-consistency-checker` | The same thing worded in several ways |
| `xnm-change-detection` | What changed, and what has to be done again |
| `xnm-pipeline-eval` | How many planted errors the process finds |
| `xnm-release-readiness` | Where each language stands, and who has to decide |

## How a text is translated
```mermaid
flowchart TD
  S["Source text with place, role and risk"] --> M["Terms and earlier translations"]
  M --> A["Translation A"]
  M --> B["Translation B, does not see A"]
  A --> Q["Script: variables, numbers, terms, length"]
  B --> Q
  Q --> K["Back-translation, does not see the source"]
  K --> R["Review by a separate session"]
  R -- "in order" --> D["AI_CHECKED"]
  R -- "a real error" --> C["Correction, checked again, once"]
  C --> K
  R -- "open question" --> P["A person decides"]
```

Translation B and the back-translation depend on the risk of a text: [the steps](docs/localization-workflow.md#how-much-is-done).

## What the statuses mean
| Status | Means |
| --- | --- |
| `DRAFT` | Translated, not checked |
| `CHECKED` | Checked, but in the same session or without guidance for the language |
| `AI_CHECKED` | Every step for its risk was passed in separate sessions. Not approved |
| `BLOCKED` | An error or a question is left |
| `APPROVED` | A person approved it. Never set by the AI |

## Files it reads and writes
| Format | Read | Written |
| --- | --- | --- |
| CSV | yes | yes |
| XLSX | yes, any headings | yes; into your own file cell by cell, after a yes |
| JSON, flat and nested | yes | yes, in the same nesting |
| JSON of the [contracts](docs/integration.md) | yes | yes |
| XLIFF, Android, Apple, PO, ARB, YAML and other resource files | yes | yes; what was not translated stays as it was |

ICU messages and printf variables inside the texts are compared by the script.

## Other libraries
It needs none. A design library can hand it texts and take them back, and a library for one field can add its rules and judge the result: [integration](docs/integration.md).

## What it cannot do
- Say that a market is ready, allowed or safe. It shows what has proof; people release. Questions about law come with an official source or stay open.
- Say that a translation is right. AI sessions can agree on the same mistake; for some languages nothing was ever measured.
- Replace a native speaker for tone, or an expert for safety and law.
- Remember anything between chats. The files of your project do that.
- Work on 10,000 texts in one go: it goes batch by batch, and on after a stop. The scripts were tried with up to 500,000 simulated translations; no model was asked there.

What one whole run leaves behind, with all its files: [an invented project](evals/results/2026-12-28-whole-path/README.md). Measured so far: [evaluation](docs/evaluation.md), [runs](evals/README.md). Security and privacy: [what stays with you](docs/security.md).

## Licence
[CC BY-ND 4.0](LICENSE). Use and share it unchanged, with credit. Ideas and faults: open an issue.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
