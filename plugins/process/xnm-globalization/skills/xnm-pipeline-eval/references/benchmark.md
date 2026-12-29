# Comparing with an agency, or two ways of working

The question is never "is it perfect", but "for these texts, is it worse than what we had, and how sure is that". Until a comparison with people and unseen texts has been made, the answer is: **equivalence with a professional agency is NOT YET VERIFIED**.

## Ways that can be compared
| Arm | What the translators had |
|---|---|
| agency | the existing translations of the project, named without the company |
| text only | the table of texts |
| with design | the table, and the record of the context from the design |
| all | the same, with separate review, meaning check, look at the screen and repair |

The four pairs worth reading: text only against design (what the screens add), design against all (what the checks add), agency against design, agency against all. Text only against with design shows what the screens add. If the difference is within the interval, say "no difference shown", not "no difference".

The other way round matters too: look at the texts where the design made it worse. A wrong neighbour, an old frame or a name of a layer can mislead.

## The agency's file
`python scripts/l10n_benchmark.py template Vendor-Benchmark.xlsx` gives a workbook with eight sheets: Instructions, Source Strings, Historical Vendor, Approved Reference, Context, Terminology, Locale Configuration, Evaluation Policy. An existing workbook with other headings can be read as it is. `import Vendor-Benchmark.xlsx --out items.csv --add ai_excel=run-b/translations.csv` joins by the code of the text, never by the line. The file stays in the folder of the project.

A fair comparison gives both sides the same: if the agency had no screens, compare it with text only first. What the agency was told is often not known; write that down.

## Before
1. Take texts nobody used to shape the instructions, terms or memory. They are `held-out`. All kinds: buttons, errors, long texts, plurals, warnings; at least 100 for each language when something is to be claimed, spread over many screens.
2. Decide with the user the margin (how much worse would still be fine) and the main measure. Then `python scripts/l10n_benchmark.py plan items.csv --arms agency,text,design,all --reference agency --margin <n> --out bench --memory tm.csv`. Near doubles at the same place and texts of the memory are left out and listed; equal words at another place stay, they may need another translation. After this neither margin nor measure changes.
3. Translators get neither the agency's text nor the memory that holds it, nor the folder `sealed`. `leaks bench <their folders>` before they start; it also opens workbooks and memory files. Frames of the design in the target language, approved content and earlier results are answers too.
4. Translations of an agency belong to the project. They stay in its folder, never in this library, and go to no outside service without a yes.

## Judging
- Reviewers get `review.csv`: labels without names, order drawn by lot. Faults with severity as in `references/quality.md`, and one choice for each text: a label, `equal`, `none`. The agency's version is not the right answer; it is judged like the others.
- `reviewers.json` says for each file whether it was a person or an assistant, and qualified for the language. An assistant that shares the model of the translator favours it perhaps; say so.
- Two or more reviewers for each language when something is to be claimed. Report how often they agree.

## After
`score` gives errors for 100 texts by language, risk and kind, the difference with an interval, choices, and for each arm either "shown for these texts" or `NOT YET VERIFIED` with what is missing. `--report Vendor-Comparison.xlsx` writes it as a workbook, with each pair of ways, kinds of faults, and what is missing for a claim. A finding without a known severity, a choice nobody knows, two choices, a doubled finding, the same reviewer twice or a language judged in part stop the count: nothing missing is taken for "no fault". No fault is written as `None`. A reviewer with a file for each language is one reviewer: give the name under `reviewer` in `reviewers.json`. One figure over all languages is not given on purpose. A critical error is reported by itself; an average does not cover it.

Say: number of texts, languages, kind of texts, who judged, date, version. Do not say "as good as a human", "certified", or a percentage of accuracy.

## In daily use
A later sign of trust is what people change after delivery: share of texts they touched, and why, by language and kind. Texts approved without a change were perhaps not read; ask.
