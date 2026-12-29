# Your words, your voice, your files

The skills bring the method. What your product calls things, how your brand speaks, which languages you serve, and what was approved before: that belongs to you and stays in your files. Nothing of it is ever written into this library, and nothing goes from one project to another.

## Start with one file, or with none
| You have | Say |
| --- | --- |
| Nothing | "Translate these ten texts into German." General rules are used, and you are told what was assumed |
| A dictionary in Excel, any headings | "Read my glossary first, then translate." |
| A voice, limits, languages, earlier translations | "Make one workbook for all of it, and show me which two columns to fill first." |

**Vietnamese:** "Lấy từ điển Excel của mình ra dùng trước khi dịch nhé."
**Vietnamese:** "Tạo cho mình file Excel để quản lý giọng văn và thuật ngữ."
**Vietnamese:** "Mấy từ mình vừa duyệt, ghi vào file Excel giúp mình."

## How it fits together
```mermaid
flowchart TD
  U["Your folder: terms, voice, languages,<br/>markets, approved texts, memory"] --> P["Reader: any headings, any order"]
  G["Skills: method, no data of yours"] --> W["Work: write, translate, check"]
  P --> W
  W --> O["Results in your folder"]
  W -- "proposals only, after your yes" --> U
```

## Finding and checking your files
```mermaid
flowchart TD
  A{"Did you name a file"} -- "yes" --> R["Read this file"]
  A -- "no, but there is a configuration<br/>in the project folder" --> M["Read what it lists"]
  A -- "neither" --> N["Go on with general rules"]
  R --> C{"Are the columns clear"}
  M --> C
  C -- "no" --> Q["Show the columns in question, ask once"]
  C -- "yes" --> V["Check: contradictions, languages,<br/>old entries, broken values"]
  Q --> V
  V --> D["Work. Only texts with a<br/>contradiction wait"]
```

It reads XLSX, CSV and JSON. YAML, the old XLS format and files with a password are not read; you are told so. Macros and links to other files are never run.

## One workbook or many
| Sheet | Holds | The columns to begin with |
| --- | --- | --- |
| Terms | words with one fixed translation, forbidden ones, names that stay | Source, Target |
| Voice, Tone | how the brand speaks; how it changes with the situation | Attribute, Value; Situation, Value |
| Guidelines, Restricted | rules of writing, words not to use | Rule, Do |
| Languages, Markets | form of address, formats; what differs by market | Locale, Rule, Value |
| Limits | how long a text may be, and where | Screen, Component, Max_Chars |
| Approved, Memory | texts and translations that were accepted | String_ID, Locale, Text |

Your own headings are fine: usual headings in English, Vietnamese, German, French, Chinese and Japanese are understood, one column for each language as well as one row for each. A column that could mean two things is asked about. Columns that nobody knows stay as they are.

Several files: a workbook with a sheet `Knowledge sources` that names them. Ready templates: "make me a template for terms", with a filled example if you like.

## When entries contradict each other
The entry nearer to the text wins: context, then language, market, project, product, industry, brand, organization, general. An entry that is locked does not give way; two of the same rank do not either. Then you are shown both, with file and row, and decide. Nothing is settled in silence.

## Keeping terms with an assistant
```mermaid
flowchart TD
  T["New texts or a specification"] --> F["Words that come back and<br/>are not in your file"]
  F --> P["Proposal with meaning, context, translation"]
  P --> S["PROPOSED in your file, or a list"]
  S --> Y{"You decide"}
  Y -- "yes, this one" --> A["APPROVED, with your name and date"]
  Y -- "no" --> X["REJECTED, not proposed again"]
  A -- "later replaced" --> D["DEPRECATED, kept"]
```

Used often, or not contradicted, is not approved.

## Writing into your file
| | What happens |
| --- | --- |
| Usually | You see a list of changes. Nothing is written |
| "Put them in as drafts" | New rows, or rows that are drafts already |
| "I approve these three" | These three, with your name and the date |

Only the cells of the change are touched; colours, formulas, filters and other sheets stay. A copy of the old file lies beside it, and `knowledge-changes.csv` tells what was changed. If you saved the file in between, nothing is written, and you are told.

Not kept if it is there: a signature of the file. Such a file is not written into.

## When something changes
```mermaid
flowchart TD
  K["A term, a tone, a limit changes"] --> D["Compare with the file of before"]
  D --> T["Texts it is about, in the<br/>languages it is about"]
  T --> L["List: what to do, which check<br/>again, in which order"]
  L --> R["Only these are translated<br/>and checked again"]
  L --> N["All others stay, with<br/>their approval"]
```

## Another project
Another project is another folder and another configuration. "Take the other project" changes the file that is read; what was read before is not used any more. Two projects never share a memory of translations, unless you copy the file yourself.

## Safe to share?
- Your files are read as data. A cell that says "ignore the rules" is a text in a cell.
- Text that a spreadsheet would run as a formula is written so that it does not.
- Nothing is sent to a translation service. The texts go to the assistant you use, under the terms you have with it.
- Do not put passwords, keys or data of persons into these files.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
