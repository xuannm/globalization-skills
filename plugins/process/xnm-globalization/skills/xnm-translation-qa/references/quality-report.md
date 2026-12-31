# The report that explains the quality

A score says whether a delivery is good enough. This report says why, for people who decide what to do next. It is made from what `scripts/l10n_quality.py score` wrote; the rules of counting stand in `quality-model.md`. Lines without a source are practice [assumption].

`python scripts/l10n_quality_report.py make 1.6/quality.csv --before 1.4/quality.csv --before 1.5/quality.csv --causes causes.csv --out report.html`

Earlier versions stand oldest first; the last one is compared, all are searched for faults that came back. Beside `quality.csv` its two companions have to lie (`-findings.csv`, `-read.csv`). For a reader of another language: `labels --out labels.json`, translate the values, `--labels labels.json`. The file opens without a network and prints one page a sheet.

## The pages
| Page | Question | Counted |
|---|---|---|
| 1 | Where to repair first? | faults by place of repair; at most three places, by Critical and Major first, then by number |
| 2 | Which language has the most faults? | share of texts with a fault, on the same texts; without faults of the source |
| 3 | Which kind causes the most serious faults? | kind by severity, as it was counted (`Counted_Severity`) |
| 4 | What changed since the last version? | share of texts with a fault, only on texts read in both |
| 5 | How many faults come from the source? | known ones and possible ones apart |
| 6 | Which repaired faults came back? | see below |
| last | What does the report not say? | what is suspected only, proposed, not read, still open |

Pages 4 and 6 need an earlier version. Withdrawn findings and preferences are in no figure. A suspected fault is shown, and marked as such.

## Places of repair
`Repaired_In` of a finding or of `causes.csv` says it, filled in by a person. Where it is empty the script proposes, and says so:

| Fault | Place |
|---|---|
| category `source` | `source` |
| meaning or field, same text in two languages or more | `source`, or its context |
| terms, in two texts of a language or in two languages | `glossary` |
| overflow, component, differences between screens, repeated in the same way | `design-system` |
| other faults of the interface, same text in two languages | `source`, or its context |
| variables, markup, numbers, dates, plurals: same text in two languages | `code` |
| formats of the country, language or style: two texts or more of one language | `locale-pack` |
| anything that stands alone | `translation`: that text by itself |

A proposal proves no cause. Look at the examples the page names, decide with `shared-causes.md`, write the place in, and make the report again. A repair of the pack or the glossary does not correct the texts that exist: both have to be done.

## When something is compared
- **Languages:** only those that read the same texts (95 % of them or more) with the same `Checks`, and enough of them. The others are shown without a rank, with the reason. A language that was looked at harder shows more faults.
- **"Has the most" or "better"** is said only if the difference is larger than chance: an exact sign test at 5 % on the texts where just one of the two sides has a fault (McNemar's test for pairs). Otherwise the page says that they lie close together, or that there is no clear change. With few texts that is the usual answer, and no proof that nothing changed.
- **Versions:** same `Model_Sha`, or no comparison; count the old version again with the present model. Texts that only one version read are left out and their number is given, as is the number of changed source texts.
- **Scores** of two versions stand beside each other only as they were counted, each on all its own texts.

## Came back
A fault counts as repaired when an earlier version says `corrected` or `resolved`, or when its text was read again later without it. It came back if it is found now by the same `Finding_ID` and open, by the same words, by the same text and kind (look at these: it can be another fault), or by the same `Defect_ID`. A fault that was open all the time never went away and is not counted here. Ask of each: was only the text corrected, and the cause left where it was?

## In chat
Give the first page in words: the places, how many faults each would remove, whether decided or proposed, and what is to be decided. Then only what was asked. Never turn the pages into one figure over all languages, and never call a delivery ready because the trend is good.

**Vietnamese:** "Làm báo cáo chất lượng cho bản 1.6 so với 1.5: nên sửa chỗ nào trước, ngôn ngữ nào nhiều lỗi nhất, lỗi nào đã sửa mà quay lại?"
