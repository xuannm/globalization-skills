# Architecture

For those who maintain or extend the library. The short way in is [the method in pictures](method.md).

## Each library alone
```mermaid
flowchart TD
  P["Product Design Skills<br/>design, writing source texts"] -. "may hand over texts" .-> L["Globalization Skills<br/>any language, any field"]
  F["Any other tool or team"] -. "may hand over texts and facts" .-> L
```

A dashed line is optional. Nothing points out of this library: it does not know who sent a request, and it works the same without the others. Formats are shared, never a program. When several libraries are installed, `references/together.md` of `xnm-glob` says how they divide a job and make one answer; it names none of them.

| Question | Owner |
| --- | --- |
| Is the source text good? | whoever writes it, with a skill for writing |
| Does the translation mean the same, is it complete, does it fit? | this library |
| Is the message right for a payment, a contract, a patient? | the people who know that field |
| May it be released? | people |

## Inside
```mermaid
flowchart TD
  C["contracts/"] --> B["build.py"]
  T["sources/: skills, references, scripts"] --> B
  B --> G["plugins/process/xnm-globalization/"]
  G --> U["bundles/ and SKILLS.md"]
  G --> K["archives for Claude and ChatGPT"]
```

Shared rules stand once in `sources/` and are copied into every skill that needs them, so that a skill works as a folder of its own.

## What is read, and when
Everything an assistant reads for a job takes room from the job itself. So it reads in layers, each only when the one before calls for it: the descriptions in every conversation, a `SKILL.md` when the skill runs, a document in `references/` when a line of the skill asks for it. Scripts are run, not read.

- A question gets an answer without a skill. A request that one skill clearly fits goes to that skill and past `xnm-glob`. A specialist does not route again.
- The user picks the depth, by a word or from three choices; the size and the risk of the texts say which one is advised. Room is never a reason for less depth.
- Moved into a reference is only what some jobs need. An expert rule, a limit with its source, an exception and a rule for safety, law, money or privacy are never cut to save room; the line that says when a document is needed stands in the skill.

## The life of project data
```mermaid
flowchart TD
  I["Texts of the project"] --> J["l10n-project.json, context.csv, terms.csv"]
  J --> W["work.csv: what each language needs"]
  W --> X["candidates, back-translation, review"]
  X --> Y["translations.csv, exceptions"]
  Y --> Z["Memory of this project"]
  Z --> W
  Y --> O["Export"]
```

Everything in this picture lies in the workspace of the user. The library holds no project data and remembers nothing.

## Which rule wins
1. A ban of the project
2. A ban of the field
3. An approved term
4. The approved memory
5. A preference of the language
6. A proposal of the AI

Rules for a language build on each other: general, language, script, region, project. A rule of one region holds in another only when somebody declares it. Two binding rules that exclude each other are shown as a conflict.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
