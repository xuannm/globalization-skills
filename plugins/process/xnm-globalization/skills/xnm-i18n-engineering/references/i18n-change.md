# Changing what is there: keys, forms of files, libraries, old faults

Basis of a line as in `i18n-architecture.md`: a source in brackets; [R] run for this page on 2027-01-01 with FormatJS, i18next, ICU4J 78 or the scripts named; [P] practice, to be weighed against the project.

**Contents:** What kind of change is it · Keys: who decides, when one goes · One form into another · Another library · Old faults: which first

## What kind of change is it
A key that has been given out is a promise to three readers: the code, every translation, and the versions of the app that are already installed.

| Change in the source | Key | Translations | Installed versions, texts delivered apart from the app |
|---|---|---|---|
| Spelling, comma; same meaning | stays | stay; look only where the same slip was copied | nothing |
| Another meaning, action, condition, promise | **new** | made new; the old one is no candidate | old key stays with its old text |
| A variable more, renamed, or of another kind | **new**, unless text and code always travel together | all broken until done: release together or not at all | the old app does not send it: raw braces, an error, on some platforms a crash |
| A variable less | stays | checked again | harmless |
| Text gets plural or choice | stays if the call stays the same; **new** if the call changes (Android `string` to `plurals`) | made new, all forms of each language | as for a variable |
| Another name or area, same text | moved, with a list old → new | carried over; status kept, place looked at once | old name stays as an alias until the oldest supported version is gone |
| One key into two | two new | the old text is a candidate for both, approved for neither | old key stays |
| Two keys into one | only if **every** language has the same text in both today | otherwise leave two | old keys stay |

[P] Two versions of the source file are compared by `python scripts/i18n_check.py texts old/en.json en.json --locale en`: I18-08 is a key taken away or added, I18-10 a variable changed under a key that stayed. As a gate it pays where texts travel apart from the app: **the new texts have to satisfy the oldest version still supported**, so there only additions pass. What is to be translated again after a change: `xnm-change-detection`.

## Keys: who decides, when one goes
- The team of a screen owns its keys. A shared area (`common`) has one named owner; a text enters it only with the same meaning, role **and** grammar in all languages. Three times "Save" costs little, one wrong merge costs every language. [P]
- Code against file: `python scripts/i18n_check.py keys src/ en.json` (web). A key asked for and not there is a fault. A key nobody seems to ask for is a **question**: it may be asked for by the server, another repository, an installed app, or a name made while running; the script counts the last kind and cannot resolve it. Read that number before believing "nothing missing".
- A key goes when nobody asks for it in any supported version, one release after its last use. All languages at once, in a change of its own. [P]
- **A translation system often takes a renamed key for one removed and one added:** translations go, approvals fall. One team reported about 40 % lost after taking a prefix off its keys. [Crowdin-forum] So: export all languages, try it on a copy, load the translations under the new names, count texts **and approvals** for each language before and after.

## One form into another
Choose one master: the form that holds everything in use (plural, choice, named variables, notes). The others are made from it and never edited. Two masters drift. [P]

What is lost on the way from ICU:

| To | Does not fit | Do |
|---|---|---|
| Android `plurals` | text of its own for 0 (`=0`; `zero` is a form of grammar, never asked for in English), choice, offset, two numbers that both decide, names of variables | 0 as a key of its own, branched in the code; numbered variables `%1$d` |
| i18next keys | more than one deciding number in a text; choice only as `context`; `#` formats, `{{count}}` does not | `{{count, number}}`; `_zero` is `=0` |
| PO, Qt TS | fractions (the rule takes whole numbers), `=0`, choice; forms stand by number, in the order of the header or of Qt | fractions as a text of their own; map forms by the rule of the language, never by position |
| Apple `.xcstrings` | two numbers need substitutions | look at them in Xcode |
| XLIFF 1.2 to 2.1 | carries ICU only as plain text: the tool on the other side may translate names of branches | ask for a test file back. 2.2 has a module for plural and choice, a Committee Specification since March 2025 [XLIFF22]: ask whether the tool reads it |
| Excel, CSV | notes, forms, state, unless each has a column | `xnm-localization-project` |

In every direction: number and date styles inside the message (`{d, date, long}`) move into the code; `a.b` and `a_b` may become one key; empty is not the same as missing; escapes (`\'`, `''`, `\n`, entities) are undone and made anew; a form that another language needs (`few`) is **translated**, never copied from `other`.

**Order of work**
1. Count what is in use: `=0`, choice, offset, ordinals, two numbers, styles, tags. What nobody uses cannot be lost.
2. Put one message of each kind, in a language with four forms, through the converter first. A warning about loss is a decision for a person, not a flag to switch off.
3. A message that does not fit: **rewrite it** for all platforms if there are few; keep a library for ICU on that platform if choice or nesting is common. Never drop a branch in silence.
4. Compare: `l10n_files.py same en.json values/strings.xml` (of `xnm-localization-project`; also JSON, ARB, .strings, .resx, YAML, XLIFF). It opens every message into its sentences and compares words, branches and the place of each variable. For **every language**, not the source alone.
5. **There and back proves little:** it shows that nothing was lost that both ways can carry. A wrong escape undone by the same tool looks right. The proof is the file read by its own platform: build it, show the plural for 0, 1, 2, 5, 21.

## Another library
Change only for something the present one cannot do, named with the number of messages that need it. "More modern" is no reason. [P]
1. All calls through one function of the project; the old library stays behind it.
2. **Show both and compare:** every message, every language, with 0, 1, 2, 5, 21, 1.5, 1 000 000 and each choice. Each difference is wanted (a group sign that was missing) or a fault; the list goes to the review.
3. By area, one syntax for each file: the same line reads differently. From i18next to ICU: `{{x}}` becomes `{x}`, real braces and the apostrophe before `{` or `<` need care (`d'{name}` prints `d{name}`, without an error [R]), numbers get group signs.
4. New screens use the new one from the first day. Name the day on which the old one goes; half a change costs more than either end. Way back: the switch in that one function, until the last area has been out for one release. [P]

## Old faults: which first
Count causes, not signs: two hundred signs are often one missing function. Then in this order:
1. **Says something wrong now**, in a language that is on: lost variable, wrong amount or date, a branch never reached.
2. **Stops the next language:** sentences from pieces, plural by hand, fixed direction. Before the language is promised, not after.
3. **Grows with each screen:** no common function for formats, no list of languages, notes missing. Cheap now, dear in a year.
4. What only looks untidy: when the file is open anyway.

Left alone on purpose, with reason and date: code that will be removed, tools for one team in one language. Two ends are wrong: repairing all of it in one project, and a baseline that nobody reads. How the baseline works: `i18n-pipeline.md`. [P]

## Sources
[Crowdin-forum] https://community.crowdin.com/t/managing-translations-after-changing-key-structure/15999 (one report, read 2027-01-01) · [XLIFF22] https://docs.oasis-open.org/xliff/xliff-core/v2.2/xliff-extended-v2.2-part2.html · i18next plurals: https://www.i18next.com/translation-function/plurals
