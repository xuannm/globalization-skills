# One text, several languages, one cause

When a text is wrong in one language, the language is the first place to look. When the same text is wrong in several, look at what all of them share first: the source, its context, the term, the space. Repaired there, it is repaired for every language, also for those that come later. Handbooks for surveys in several languages sort problems the same way: choice of translation, question in the source, matter of the culture; and testing in several languages may bring up more problems of the source than of the translations (Cross-Cultural Survey Guidelines, cognitive interviewing, https://ccsg.isr.umich.edu/chapters/pretesting/cognitive-interviewing/, read December 2026).

## Find them
`python scripts/l10n_causes.py findings.csv --strings strings.csv --out causes.csv`, or `review.csv --candidates candidates.csv`. It lists texts with a fault in two languages or more, two regions of one language counted once. Without Python: sort all findings by `Key`, then count languages. A question that translators of two languages asked, or a remark of readers in two countries, counts like a finding.

A check of the source text before translation (xnm-context-builder) finds part of these earlier. This page is for what shows only afterwards.

It is a place to look, no proof. Drafts written by one model share its mistakes, and close languages stumble over the same sentence for reasons of their own.

## Decide the cause
Read the source without the translations, as somebody who does not know the product. Take the first that fits.

| Cause | Seen by | Repair once in | Example, invented |
|---|---|---|---|
| Source is wrong or unclear | two honest readings; the answer is not on the screen | source text, by its owner | "Clear" for `delete all` or `easy to see` |
| Source is built from pieces | order or ending wrong in languages with other grammar | one full sentence with named variables | `"Delete " + n + " file(s)"` |
| Context is missing | right word, wrong role: a noun for a verb, a state for a button | `Role`, `Screen`, `Meaning` in the context | "Order" as a button, translated as a noun in German and Korean |
| One ID for two uses | right in one place and wrong in the other, in each language | two IDs | "Off" on a switch and in a list of states |
| Term is not settled | several words for one thing within each language | definition in the glossary, then the term for each language | "case" as a box and as a matter |
| Space is too small | cut or shortened in all longer languages | room in the design, or a second line | a button of eight letters |
| Format is fixed in the text | dates, decimals, plurals wrong in many | variable with a format from the system | "12/03" typed into the text |
| The picture or example is of one country | reviewers of several markets stumble over it | another example in the source | a joke about a national sport |
| None of these | the faults differ, or are all grammar | each language; if one instruction led all astray, the instruction | |

## Repair
1. Write the cause and the place of the repair into `Cause` and `Repaired_In`. `Cause` is one sentence, with the words that show it. `Repaired_In` is one word: `glossary, locale-pack, design-system, source` (also its context and pieces), `code, translation` (each text by itself); a finding in one language only can carry it too. Give the cause a `Defect_ID` and write the same code into its findings: many findings, one defect.
2. The owner of the source, term or design decides. An unclear source is a question, not something to be guessed in ten languages. Until then the text is `HOLD` in all of them, also where the translation happens to be right.
3. After the repair every language is checked again, also those without a finding: they may have guessed right by luck, or wrong without anybody seeing it. The change goes through xnm-change-detection.
4. A cause that comes back (three buttons without a role) is a lesson with `Locale = *` in `lessons.csv`: it concerns the context or the source, not a language.

## Do not
- Do not change a right translation to be like the others. Languages may differ in words, length and order.
- Do not call it a cause of the source because many languages are concerned, if each has another fault.
- Do not count "wrong in 8 of 10 languages" as eight faults of eight translators. It is one, with eight places.
