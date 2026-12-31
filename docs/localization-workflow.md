# From a text to a checked translation

## What to say
| Who | Says |
| --- | --- |
| Designer | "Translate these ten labels into Japanese." |
| Writer | "Translate the new strings only. What was approved stays." |
| Localization lead | "Two independent translations for the warnings, then a review." |
| Developer | "Give me the German file in the nesting of en.json." |
| Manager | "Which languages can go out, and what do I have to decide?" |

**Vietnamese:** "Chỉ dịch các dòng mới, bản đã duyệt giữ nguyên."
**Vietnamese:** "Nguồn là tiếng Việt, dịch sang tiếng Anh và tiếng Hàn."
**Vietnamese:** "Tự sửa lỗi rõ ràng, chỉ hỏi mình câu nào khó."

## The way
| Step | Skill | Leaves |
| --- | --- | --- |
| Languages, incoming files | `xnm-localization-project` | `l10n-project.json`, `strings.csv` |
| Place, role and risk of each text | `xnm-context-builder` | `context.csv` |
| Is the source clear enough? | `xnm-context-builder` | `source_check.csv`, questions |
| Terms, guidance for a language | `xnm-terminology-manager` | `terms.csv` |
| Can the process be trusted? | `xnm-pipeline-eval` | catch rate |
| Translate, back-translate, review, finish | `xnm-translation`, `xnm-translation-qa` | `translations.csv`, `review_queue.csv` |
| Is the delivery good enough for this project? | `xnm-translation-qa` | `quality-model.json`, `quality.csv` |
| Where do the faults come from, what changed since the last version? | `xnm-translation-qa` | `report.html`, `report-faults.csv` |
| Do readers understand it? | `xnm-reader-test` | `reader_test.csv`, `blockers.csv` |
| Does it fit? | `xnm-visual-qa` | `fit_matrix.csv` |
| Look through all screens and languages, choose versions | `xnm-visual-qa` | `review.html`, `decisions.csv` |
| Same words, open points | `xnm-consistency-checker`, `xnm-release-readiness` | report |

Small jobs skip most of it. Any step can be the first.

## How much is done
Every text has a risk: 1 for warnings, money, law and what cannot be undone, 2 for ordinary messages, 3 for labels.

Say how thorough it has to be, in any words, or say nothing: for more than a few texts you then get three choices to click, with what each checks and leaves out, and one is advised. Texts of risk 1 get every step whatever you pick.

| Depth | Takes |
| --- | --- |
| Quick, for a few harmless texts or a first look | One translation and the script, up to 20 harmless texts. The result is a draft |
| Standard, for ordinary texts of a product | Risk 3: translation, script, review. Risk 2: also a blind back-translation. Risk 1: also a second translation |
| Deep (high assurance), advised for safety, health, law, money and consent, the first release in a language, pages for customers and the store listing | As standard; two translations for risk 2 as well, a review by another model where there is one, and a list of decisions |

## Separate sessions
```mermaid
flowchart TD
  Q{"Can the assistant start<br/>sessions of its own"} -- "yes" --> A["It starts them and gives each<br/>only its own file"]
  Q -- "no" --> B["It tells you which chat to open<br/>and what to attach"]
  Q -- "you want one chat" --> C["Everything here, marked as<br/>not independent"]
```

For every step the method is written down: another model, the same model in a separate session, the same session, a script, a person, or not run. Two sessions of one model are separate, and they can still share a mistake.

## When something is wrong
```mermaid
flowchart TD
  E["Finding with the words that prove it"] --> F{"Clear, and allowed to change"}
  F -- "yes" --> G["Correct this point only"]
  G --> H["Script, back-translation, review again"]
  H -- "passes" --> I["Accepted, with its history"]
  H -- "fails again" --> J["Blocked"]
  F -- "source unclear, or a rule of the field" --> J
  J --> K["Question with options for a person"]
```

One correction round, then a person. An approved translation is never changed in silence.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
