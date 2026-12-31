# XNM Design Intelligence

Expert design skills for your AI assistant. [Product Design Skills](https://github.com/xuannm/product-design-skills) · **Globalization Skills**

## Globalization Skills

Your AI assistant helps you take a product to other languages and markets: it translates files, checks translations, keeps your terms, finds what breaks on the screens and shows what is left before a launch. You say what you need, it chooses how.

**23 skills in 1 plugin.** For designers, writers, product managers and translators. Any language. You do not have to learn the skills.

[How to call it](#how-to-call-it) · [How it works](#how-it-works) · [Example](#see-it-on-a-real-task) · [Why it works this way](#why-it-works-this-way) · [Install](#getting-started) · [Start here](#start-here) · [What you can ask](#what-you-can-ask) · [What is inside](#what-is-inside) · [Problems](#when-something-goes-wrong) · [All skills](SKILLS.md) · [Latest release](https://github.com/xuannm/globalization-skills/releases/latest)

## How to call it

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/pictures/call-it-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="docs/pictures/call-it-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/call-it-dark.svg">
  <img src="docs/pictures/call-it.svg" alt="The same request in three apps. Claude: /xnm-glob, then “Translate this file into German and Thai.” ChatGPT: @xnm-glob, then the same sentence. Codex: $xnm-glob, then the same sentence.">
</picture>

One name, **`xnm-glob`**, then your request in your own words and any language. In Claude, type **`/xnm-glob`** and choose `xnm-glob` from the list; its full name there is `/xnm-globalization:xnm-glob`. In ChatGPT it is **`@xnm-glob`**, in Codex **`$xnm-glob`**.

Attach the file. Not installed yet? [Getting started](#getting-started). More to try: [Start here](#start-here).

## How it works

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/pictures/how-it-works-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="docs/pictures/how-it-works-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/how-it-works-dark.svg">
  <img src="docs/pictures/how-it-works.svg" alt="The sentence “Our 60 shop texts in German and Thai, please. We open in May.” is read in four parts: the texts, the languages, the risk and the material. xnm-glob chooses xnm-localization-project and xnm-project-knowledge, leaves two other skills for later, and gives the file with a status for each text. A person approves.">
</picture>

It reads what you mean, not single words, and takes the fewest skills that give the result. For a larger job it proposes the steps first and waits for your yes.

### Skills that work together

A larger job goes through several skills. Here from texts to screens that hold:

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/pictures/together-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="docs/pictures/together-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/together-dark.svg">
  <img src="docs/pictures/together.svg" alt="Five skills in a row, from meaning to terms, translation, check and screens. Each takes what the last one made; faults go back to the translation and are checked again.">
</picture>

You can stop or turn at any point. A small, clear request goes straight to one skill.

## See it on a real task

**One question:** "Does this dialog hold in German?" The product is invented.

<a href="docs/examples/case-delete-dialog/README.md"><img src="docs/pictures/case-delete-dialog.svg" width="100%" alt="Before: the dialog works in English; in German both buttons are cut to “Ausleihverlauf…”. After: in German both buttons stand below each other with their whole text, deleting is red, dates are written with the month as a word. The same design mirrored in Arabic."></a>

| | |
| --- | --- |
| **First design** | Two buttons side by side, just wide enough for the English words |
| **What the AI found** | In German both buttons are cut to the same word (1): nobody can tell "keep" from "delete". The date is the 3rd of April or the 4th of March (2). That nothing comes back is easy to miss (3) |
| **What was decided** | Repair the design, not the words: buttons below each other, dates written by the system, one more sentence, and red for the button that deletes. Shorter words would break again in the next language |
| **After** | Both buttons show their whole text, measured in a browser, also with larger letters. The same design was then mirrored for Arabic, and it holds there too |
| **Still for people** | Native speakers read the German and the Arabic, legal looks at the rules for deleting, and the team tries it in the real product |

[Read the whole case](docs/examples/case-delete-dialog/README.md), with the measurements and the screens to try.

## Why it works this way

**One AI session translates, another reads the result without the source.** Whoever translated a text sees what they meant to write. A reader who knows only the translation says what really stands there.

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/pictures/two-readers-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="docs/pictures/two-readers-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/two-readers-dark.svg">
  <img src="docs/pictures/two-readers.svg" alt="One session translates a warning into German. Another, which never sees the source, reads it back: “Turn the device off during the update.” Compared with the source, a “not” is missing. A script, a second translation, a reviewer and a person look at the rest.">
</picture>

How much is checked follows the risk: a warning goes through every step, a harmless label through fewer. [The method in pictures](docs/method.md) says why, and what none of this can show.

## Getting started

Install one plugin, `xnm-globalization`. It needs no other library.

### Claude app: web and desktop

1. Open **Customize** → **Plugins**.
2. Select **Add** → **Add marketplace** → **Add from a repository**.
3. Paste `https://github.com/xuannm/globalization-skills`.
4. Install `xnm-globalization`.
5. **Start a new chat.** The skills are not in chats that were already open.

### Another app

Open the one you use:

<details>
<summary><b>Claude Code</b></summary>

```
/plugin marketplace add xuannm/globalization-skills
/plugin install xnm-globalization@globalization-skills
```

Then `/reload-plugins`, or start Claude Code again.

</details>

<details>
<summary><b>ChatGPT</b></summary>

1. Download `xnm-globalization-chatgpt.zip` from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest). Do not unpack it.
2. Open **Plugins** → **Add** → **Upload plugin** and choose the file.

**For a whole workspace,** an admin does the same in the **Admin console**.

What you see depends on your plan and role.

</details>

<details>
<summary><b>Codex</b></summary>

```
codex plugin marketplace add xuannm/globalization-skills
codex plugin add xnm-globalization@globalization-skills
```

</details>

<details>
<summary><b>GitHub Copilot, VS Code, Cursor, Gemini CLI</b></summary>

**GitHub Copilot CLI**

```
copilot plugin marketplace add xuannm/globalization-skills
copilot plugin install xnm-globalization@globalization-skills
```

**VS Code:** open the Command Palette, choose **Chat: Install Plugin from Source** and enter `https://github.com/xuannm/globalization-skills`.

**Cursor,** with [Node.js](https://nodejs.org) installed:

```
npx skills add xuannm/globalization-skills --skill '*' -a cursor -g
```

**Gemini CLI**

```
gemini skills install https://github.com/xuannm/globalization-skills --path plugins/process/xnm-globalization/skills
```

The three commands were tried on 31 December 2026 and found every skill. The way through VS Code comes from its documentation and was not tried.

</details>

<details>
<summary><b>Gemini app, and assistants that take one skill</b></summary>

1. Download `xnm-globalization-gemini.zip` from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest). Do not unpack it.
2. Open [gemini.google.com](https://gemini.google.com) on a computer. On the page **Skills** choose **Create** → **Upload**, pick the file, then **Create**.
3. Start a new chat and say what you need. The skill can also be picked with `/`.

The whole library is one skill here, because Gemini takes one skill in an upload. Most scripts are left out: what they would have checked is reported as not checked.

For the assistant of your organisation: if it takes a skill with a `SKILL.md`, give it the same file. If it takes only documents, unpack the file, add its contents as knowledge, and put the text of `SKILL.md` into the instructions.

</details>

<details>
<summary><b>Any other assistant, or no way to install</b></summary>

Attach a file from [`bundles/`](bundles) to your chat. Each file is one complete skill.

</details>

<details>
<summary><b>Claude app, from a downloaded file</b></summary>

Download `xnm-globalization-claude.zip` from the [latest release](https://github.com/xuannm/globalization-skills/releases/latest), then **Plugins** → **Add** → **Upload plugin**.

</details>

### Get the newest version

| App | Do this |
| --- | --- |
| Claude app | **Plugins** → menu of the marketplace → **Check for updates**, or turn on **Sync automatically**. Then start a new chat |
| Claude Code | `/plugin marketplace update globalization-skills`, then `/reload-plugins` |
| ChatGPT | Open the plugin → **Upload new version** |
| Codex | `codex plugin marketplace upgrade globalization-skills` |
| Installed from a file | Download the new file and upload it again |

**To get new releases by themselves,** turn this on once:

- **Claude app:** **Customize** → **Plugins** → menu of the marketplace → **Sync automatically**.
- **Claude Code:** type `/plugin`, open **Marketplaces**, choose `globalization-skills` and turn on auto-update. It is off until you do. A new release is then fetched after you start a session; `/reload-plugins` loads it at once.

**Which version do I have?** In Claude Code, run `claude plugin list` in your terminal and compare with the [latest release](https://github.com/xuannm/globalization-skills/releases/latest).

## Start here

You need to remember one name: **`xnm-glob`**. Call it, say what you need, and attach your material.

| App | Type this, then your request |
| --- | --- |
| Claude app, Claude Code | `/xnm-glob`, then choose `xnm-glob` (full name: `/xnm-globalization:xnm-glob`) |
| ChatGPT | `@`, then choose `xnm-glob` |
| Codex | `$xnm-glob` |

**Try it now.** Copy one line, and put the command of your app in front:

- "Translate this Excel file into Japanese."
- "Is this translation right?"
- "What is left before we open in India?"

The same in Vietnamese, or in any other language:

- **Vietnamese:** "Dịch file này sang tiếng Việt, tiếng Đức và tiếng Thái."
- **Vietnamese:** "Mình bán ở mấy nước này, khác nhau chỗ nào, còn thiếu gì trước khi ra mắt?"

**What happens then**

1. `xnm-glob` reads your request and your files, and chooses the right skill. You do not have to know which one.
2. For a larger job it reads your files and looks up what the markets expect, shows you what it found with sources, and proposes a brief with reasons. Then it asks the few things only you know, with choices to click where the app offers that: whether the proposal fits, what is fixed, who approves. It waits for your answer, then advises the steps and lets you confirm them, and stops again where a choice is yours. A small or clear job starts at once. In a hurry? Say "just translate it" and it names its assumptions instead.
3. You get the result, and one suggestion for the next step. Send that sentence back to go on.

Nothing to ask yet? Send `xnm-glob` alone and you get a short menu.

## What you can ask

Find the line that looks like your situation. Say it in your own words, or use the command.

| You have | You get | Say, for example | Command |
| --- | --- | --- | --- |
| Texts or a file | The same in other languages | "Translate this file into Japanese and Polish." | `xnm-translate` |
| A finished translation | A list of what is wrong | "Is this translation right, and does it fit the design?" | `xnm-check-translations` |
| A glossary, a style guide, or nothing yet | Terms and voice for every translation | "Put our terms into one Excel file." | `xnm-set-up-terms` |
| Screens or code before translation | What breaks in other languages | "Does this page hold in Arabic and German?" | `xnm-prepare-screens` |
| A list of countries | What differs, and what people expect | "What is different in Brazil and Korea?" | `xnm-compare-markets` |
| A language or country about to go live | What is still open, and who decides | "Can Thai go out?" | `xnm-before-launch` |

In Claude the full command is `/xnm-globalization:` and the name in the last column. In other apps say the sentence.

**To send to your team:** the [quick guide](docs/quick-guide.md) shows the same on one page.

## Get a better answer

- **Attach the file as it is.** Your own Excel headings are understood.
- **Name the languages,** and the country where it matters: French for Canada, Spanish for Spain.
- **Add your glossary** if you have one, and say "read it first".
- **Show where the texts stand:** a screenshot or the design helps with short words such as "Open".
- **Go on in the same project:** "add Polish", "only what is new", "shorter for the button".

## When something goes wrong

| You see | Do this |
| --- | --- |
| `xnm-glob` is not in the list | Start a new chat. In Claude Code type `/reload-plugins` |
| The answer looks like any other answer | Begin with the command of your app. Without it the assistant decides by itself whether it uses the skills |
| Fewer skills in the menu than you expected | That is right: Claude Code lists `xnm-glob` and the commands. The others are used when they are needed. To ask for one, write its name in your sentence |
| It did something else than you meant | Say what you wanted instead. To see why it chose so, ask "How did you choose?" |
| It cannot open your link | Attach a picture or an export |
| In a new chat it does not know the project | Attach the files of the project. They hold its state |

Still stuck? [Open an issue](https://github.com/xuannm/globalization-skills/issues) with your sentence and what you expected. Leave out confidential content.

## What is inside

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="docs/pictures/inside-narrow-dark.svg">
  <source media="(max-width: 640px)" srcset="docs/pictures/inside-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/pictures/inside-dark.svg">
  <img src="docs/pictures/inside.svg" alt="xnm-glob is the one entry. Behind it stand skills for texts, for screens and code, and for markets. Knowledge of languages and countries is read when needed; your own files come first. Product Design Skills can be added.">
</picture>

One plugin holds everything in the lower part. Dashed means only when your request needs it. The two libraries work alone; with both installed they share a job and give one answer.

## More you can ask

| You say | You get |
| --- | --- |
| "Read my glossary first, then translate." | A translation that uses your terms |
| "Add Polish, leave the others alone." | Only the missing Polish texts |
| "Which of our source texts can be misunderstood?" | Both readings and one question for each, before translation |
| "Show me every screen in all languages, side by side." | One page to open in the browser, with doubtful places marked |
| "Give me two or three versions of this title." | Versions with what each really says, and a recommendation |
| "This term changed. What does it touch?" | The texts concerned |
| "What should change on this checkout for Germany and Japan?" | What stays, what changes, why, and a one-page brief for each market |
| "Do people in Thailand understand this warning?" | A script for native readers, and a reading of their answers |
| "This text is wrong in five languages." | The one cause, and where to repair it |

| Topic | Guide |
| --- | --- |
| How it works and why, in pictures | [The method](docs/method.md) |
| What each skill is at heart, on which theory it stands, and why the library is built like this | [The lectures](docs/skills/README.md) |
| Translating step by step | [Workflow](docs/localization-workflow.md) |
| Languages and markets | [Overview](docs/languages-and-markets.md) |
| Your own Excel files, terms and voice | [Your own files](docs/project-knowledge.md) |

Looking for one skill? [SKILLS.md](SKILLS.md) lists all of them, and `xnm-glob find <what you need>` finds the fitting ones.

## What the statuses mean

Every translated text carries one of these words, so that you know how far it can be trusted:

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
- A check counts only for the words it was made on. When a text changes, its checks are open again. In your own tables, keep the version a test was made on.
- AI checks can miss mistakes. Have a native speaker look at tone, and an expert at safety and law.
- Files of the project hold its state between chats. Attach them when you go on.
- Large files are done batch by batch.

## Licence

[CC BY-ND 4.0](LICENSE): use and share it unchanged, with credit to xuannm. Pull requests are not accepted. [Privacy](PRIVACY.md) · [Terms](TERMS.md) · [Changelog](CHANGELOG.md)

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
