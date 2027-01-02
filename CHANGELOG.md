# Changelog

Versions have three numbers: the last for corrections, the middle when something is added, or renamed or removed with a replacement that is named here, the first when something goes without a replacement or your files can no longer be read.

## 1.11.0 (2027-01-02)

A small mark in the corner of HTML reports.

- **A small pale `XNM`** in the corner at the bottom right of HTML reports. `"watermark": false` leaves it out.

## 1.10.1 (2027-01-02)

- Each command marks with * what it cannot do without, also in the hint behind its name; the form asks for it before the skill is loaded.

## 1.10.0 (2027-01-01)

Two commands instead of seven, and one way to open a market.

- **New: opening a market, the whole way** (`market-entry.md` of `xnm-market-launch`): differences, rules, what of the design changes, a trial before translation, translation, real texts in the screens, documents, go or not.
- **New command `xnm-open-new-market`** takes the place of `xnm-prepare-screens`, `xnm-compare-markets` and `xnm-before-launch`.
- **`xnm-translate` also checks translations** and takes the place of `xnm-check-translations`.
- **Removed commands, use `xnm-glob`:** `xnm-set-up-terms` and the old name `xnm-loc`. Their skills are all there.
- **A command asks for what is missing:** each names what it needs; what was not typed comes as one form, one field each, also when nothing was typed. Each field has suggestions to click and "You choose"; apps without boxes get the same as 1A, 2C.
- **In ChatGPT and Codex the same jobs by number:** the entry alone shows the list, a number or a name begins one (`jobs.md`, generated from the commands).
- **`help` after any command** says what it gives, with an example, and opens a form for the links and facts it needs.
- **Documents in English:** files and documents are written in English, also when the talk is in another language, unless the project is set up in another language or the user names one. The reply stays in the user's language.
- **One look for every deck** a result is drawn as: cover, faces, colours, tables and foot, with the sizes for reading and for a room
- **Not measured:** checked for form only; no comparison with an AI model was made.

## 1.9.1 (2027-01-01)

A review of translations begins with questions to click. Same skills, same names.

- **The first reply to "check our translations" is a form:** what you want to know, where the files are, which languages, how closely, where the result goes. No plan is written before.
- **Depth is asked once** for a whole job.
- **"Just do it" takes away the questions, not the skills.**
- **Shorter descriptions** of six skills that say first what the skill does.
- **Not measured:** checked for form only; no comparison with an AI model was made for this version.

## 1.9.0 (2027-01-01)

Faults in the checks and in the facts about languages are corrected, six more languages have a pack, and a table or a brief can be passed on as it is. Same skills, same names.

- **A table somebody pastes in:** up to about 40 texts wanted as one table now come with every cell safe to go live, a column that says what still waits for whom, and every text read with its real values. On new tasks it was mostly preferred to no skill; no native reader saw the texts.
- **A word changes its meaning:** `xnm-change-detection` now gives each person a brief that can be sent as it is: may the swap run, what is ready, what waits for whom, keys of their own while an older release is in use, the term list first. Clearly preferred to the version before, and **only narrowly to no skill.**
- **Six packs:** Brazilian Portuguese (pt-BR), Russian (ru-RU), Polish (pl-PL), Turkish (tr-TR), Hindi (hi-IN) and Dutch (nl-NL, with what changes for Flanders). Address, good and weak wording for each kind of text, marks, numbers, plural forms, signs of a translated text. Each line says what it rests on; **no native speaker has confirmed them.** `l10n_language.py look` finds more in these languages, and Polish and Turkish for the first time.
- **A percentage is no variable:** `i18n_check.py texts` read "Save 50% off" as if `% o` were a variable and could stop a right translation. It now reads percent signs as `qa_check.py` does.
- **Plural forms in PO files:** which number is which form is read from the formula in `Plural-Forms`, no longer taken from a fixed order. Latvian forms stood in the wrong places without a word; Czech, Slovak and Lithuanian files were refused; headers that count in another order are right now. A header without its formula, or with a formula that does not fit `nplurals`, is refused with the reason.
- **Arabic:** from 100 on the last two digits decide the plural form: 103 is like 3, 111 like 11. The pack said "100 and more" for the last form.
- **French (France):** the pack and the short guidance said different things. Both now: vous or tu, one of them, vous without an answer; a narrow no-break space before `; ! ?`, a normal one before `:` and inside « ». `fix_typo` writes these two widths; given one space, it writes that one everywhere as before.
- **German:** `sensible Daten` is right for "sensitive data"; the pack had sent it to `vertraulich`, which is "confidential".
- **Dutch, Hindi, Russian, Portuguese:** lines of the short guidance corrected, among them the plural with an apostrophe, the gender in the Russian past tense, and `online winkel`, which was reported as a fault and is right.
- **A check against CLDR:** `evals/language/check_cldr.py` compares the plural tables, decimal signs, number samples and plural tables of the packs with CLDR 48, so that such faults are found before a release.
- **How far the comparisons of this version carry:** they were made with Claude only, on two to four invented tasks for a skill; AI wrote the tasks, ran them and judged them without knowing which answer was which. They say nothing about other assistants, and not that a skill beats working without one everywhere.

## 1.8.0 (2027-01-01)

Faults that passed until now are found: messages with plural or choice are compared branch by branch, keys in the code are held against the file, and two forms of a file are compared. Terms bind only where they fit. Same skills, same names.

- **The question about depth is asked by every skill.** Since 1.6.0 only the entry skill asked; the other 22 still chose by themselves when they were called directly. Up to 20 harmless texts and single questions start at once, as before.
- **Slogans and campaign lines** are held against every place they will stand in, against the line beside them, and against what stays in the other language there.
- **Functional QA:** two more cases for each language, a device set to a language the product does not have and a change of language in the middle of a task. A plan for a team has minutes beside its cases and says what is asked for the day before.
- **Research in a market:** each outcome is open, days off on both sides are looked at, and the people behind the figures are asked about first.
- **Terms bind where they fit.** The rule said that only approved, binding terms at their place are enforced; the check of a `terms.csv` failed a text for every term in the file. `qa_check.py` now fails only for those and warns for the rest: proposed, in conflict, `preferred`, another place. `terms.csv` can carry `Binding`, `Context` and `Definition`. **Projects whose terms are marked `DRAFT` or `AI_CHECKED` see warnings where they saw failures;** without a status nothing changes.
- **The longest term wins:** `order history` is no longer asked for the word for `order` as well. A text with a `Concept_ID` is held to the term of that concept, and one word for two concepts is asked about.
- **Forms of a word:** plurals in English sources are found, so a banned word no longer passes beside "loans". Changed vowels, bent adjectives, compounds and Arabic or Hebrew words with something written onto them are a warning to confirm instead of a failure.
- **What a change of terms reaches:** also a term that becomes binding (texts without it) and a new definition (texts whose word stays).
- **Deciding about terms:** a page for `xnm-terminology-manager`, opened for the case in hand: one concept or two, other words, conflicts, inheritance, taking terms out of texts, changes.
- **Translating and checking:** what a text does and how firmly, a flow read in its order, what each kind of check cannot see, and how a disagreement of reviewers is settled.

- **Messages with plural or choice are compared branch by branch.** Until now these passed every check: a translated name of a branch (`male` to `männlich`, so that everybody gets `other`), a variable, number or tag lost in one branch only, a lost `offset`. `qa_check.py` now fails them, and with it every skill that checks translations; `i18n_check.py texts` shows them too. What may be right in a language is a warning: a choice it does not need, `one` without its number, no text of its own for 0. **Projects may see failures in texts that passed before.** Nesting the other way round is no longer called a fault.
- **The apostrophe that swallows a variable:** `d'{name}` prints `d{name}` in libraries that follow ICU. Shown as a warning, and as a fault where the file is surely ICU.
- **Keys of the code against the file** (web): `i18n_check.py keys src/ en.json` names keys that are asked for and missing, keys nobody seems to ask for, and how many are made while running and cannot be compared. `code` also finds a number beside a translated text, `texts` reads lists.
- **Do two files say the same, also in two forms:** `l10n_files.py same en.json values/strings.xml`, after a conversion or there and back, for JSON, ARB, Android, .strings, .resx, YAML and XLIFF.
- **Changing what is there:** a page for `xnm-i18n-engineering`, opened for the case in hand: what a changed text, variable or key breaks for translations and installed apps, what each file format loses, another library, which old fault first.
- **Language of the user and reserve text:** matchers that choose a neighbouring language, reserve texts read with the plural rules of the wrong language, and plural forms chosen by the number as it is shown.

## 1.7.3 (2026-12-31)

The skills themselves are unchanged. Lectures explain every one of them, the README starts with how to call the library, and licences of data from others are named.

- **How to call it** stands at the top of the README and on the page of the plugin: what to type in Claude, ChatGPT and Codex, with an example. In Claude the short name is enough to find it in the list.
- **The lectures:** [four short lectures](docs/skills/README.md) explain why the library is built as it is, and every one of its 23 skills: the thought behind it, the theory it stands on and how firm that is, why the steps have this order, with a figure for each. They are for people; the skills do not read them.
- **Licences named:** the country data of the Unicode CLDR carry the full text of their licence, and `LICENSE` names them.
- **Said in the README too:** a check holds for the words it was made on, in the README and on the page of the plugin.

## 1.7.2 (2026-12-31)

What nobody checked no longer counts as checked, and two corrections about shared misreadings and groups of people. Projects with tables that lack a version, a target text, a build or a tester will see fewer passed gates than before; that is on purpose. The number 1.7.1 was not released.

A check counts as passed only for the words it was made on. Signs of a fault are kept as before, also when nobody wrote down which words they are about. Projects with incomplete tables will see fewer passed gates.

- **Reader tests:** a result without `Version`, or with an earlier one, no longer counts as a test of the present words, in `l10n_readers.py`, in the readiness workbook and in the rules. Such texts are named. A `WRONG` without `Version` stops the text as before.
- **Record of checks:** `l10n_state.py checked` refuses a `PASS`, also a release approval, that does not carry the checked words in `Target`. `FAIL` is taken without it.
- **Pictures:** the readiness workbook counts a text as seen in its place only when the picture shows the present words.
- **Test of the running product:** the release decision counts a `PASS` only with evidence, build and tester, as `xnm-functional-qa` already did.
- **Nothing to check is no pass:** ten scripts ended without a fault when a table was empty or lacked its column of translations, or passed over a result they did not know. They now stop and say so (`functional_qa.py`, `release_decision.py`, `l10n_culture.py`, `l10n_evidence.py`, `l10n_policy.py`, `l10n_flow.py`, `l10n_language.py`, `l10n_signs.py`, `l10n_guard.py`, `qa_check.py`).
- **The same misreading in two languages is a sign, no proof:** `xnm-reader-test` called it a fault of the source until shown otherwise, against `shared-causes.md`. Now it is `source` only when the source itself shows the fault, so other languages are no longer held on a suspicion. The same wording corrected in `xnm-translation-qa`, `xnm-functional-qa` and `lessons.md`.
- **For whom a change is, against whom was asked:** the check of `market-design.csv` compares `Group` with the group of the evidence. It stops when they are surely other people (ages that do not touch, or a group with a statement of its own that is not cited); any other difference in words is shown for a person to decide. "Everyone" or the name of the market under `Group` no longer passes as a group.
- **For the Gemini app and other assistants that take one skill:** each release has a third file, `xnm-globalization-gemini.zip`, the library as one skill within the limits of that app. The README also says how to install in GitHub Copilot, VS Code, Cursor and Gemini CLI. Not tried in the Gemini app itself.

## 1.7.0 (2026-12-31)

Find out how a market thinks before a design is changed for it, and write slogans anew instead of translating them. The README has pictures of its own, and the plugin a full page inside. Same skills, same names; tables of earlier versions still work.

The method to look at.

- **Pictures of its own instead of generated diagrams** in the README, and a new page, [the method in pictures](docs/method.md): how a request is read, how skills hand on their results, and how one session translates while another reads the result without the source, each with the reason.
- **The example drawn anew:** the dialog now has a red button for deleting, the date as a word, and Arabic as a second test of the same design ([case](docs/examples/case-delete-dialog/README.md)).
- **A page of its own for the plugin:** the README inside the plugin, which a directory shows as its page, now has a start in a minute, a table of jobs with their names, how it works and why, and the limits. Descriptions for Claude and ChatGPT are rewritten.

Culture of a market: how to find out, for whom a finding holds, and whether a change was right.

- **Research in a market:** `xnm-market-culture` plans which way answers which open question, starts with what people there raise themselves, and says what a plan cannot show. New page `culture-research.md`, read only when this is asked.
- **For whom:** `market-design.csv` has a new last column `Group`. The check points out a finding about some people that is spread over a whole market. Older tables go on working.
- **For everybody:** `Market` `*` is a repair for all markets that one of them only showed first. It is asked for before any variant.
- **The need is not the solution:** a new part or flow that rests on a measured problem is tried with people of the market first; the check points it out. Another flow that rests on a habit alone is now a STOP, as the rules already said.
- **One source counts once,** also when several statements name it. Figures of GLOBE and other models are stopped like those of Hofstede and Hall.
- **Slogans made anew (transcreation):** `xnm-translation` writes them from a brief, and the review compares them with the brief. Never for warnings, prices, consent, conditions or buttons.
- Not tried with a model or with people yet.
- **Scripts say what is wrong:** the checks that ended in a Python error for a file that is missing or cannot be read now say so in one line and end with code 2; `--help` prints how to use them.

## 1.6.0 (2026-12-31)

You pick how carefully a job is done, with one click, and see what each level checks and leaves out.

- **Depth to click:** a job of a screen, a file or more that says nothing about depth gets one question with three choices, quick, standard and deep. Each says what you get and what is left out, and one is advised. Any wording counts as an answer ("just have a look", `--deep`), also a misspelt one. Up to 20 harmless texts start at once. You are asked once in a conversation; "you choose" leaves it to the assistant. Where the app has no choices to click, a letter is enough.
- **Texts of high risk get every step at each level:** safety, health, law, money, consent and personal data.
- **Localization QA and functional QA apart:** a fault gets an owner only when its cause is shown; severity and product risk are two judgements.
- **Missing context:** a text waits only when the context would change its translation.
- **Results as pages:** an HTML report for people, a workbook with a dashboard for the texts.
- **The workbook of a check is one to work with:** a third sheet `Findings` lists every finding with Severity, Status, Owner and Comment. Whoever changes a Severity or a Status sees the levels in `Strings` and the whole dashboard follow, because every figure is now a formula; until now the kinds of problem and the levels were typed in. One cell shows the dashboard for one language. New on it: what to repair first, and how much is closed. A line at the end says whether every finding is counted.
- **A preference is no problem:** the workbook counted `Preference` among the strings with a problem; now it stands in its own column only.
- **The dashboard in the language of the reader:** `findings_book.py labels`, then `--labels`. A workbook that comes back is read again from its sheet `Findings`.
- **`02 Translation-QA-Report.xlsx`** has the same three sheets. A finding about words that were replaced since is `Resolved`, one about words that still stand is `Open`.
- **No pass by a spelling or by silence:** `scripts/together.py` took a part for passed when `checked_by` said anything but exactly `AI`, or nothing at all. Now `ai`, `Claude`, `GPT4` or "a script" count as a check without a person, and an empty, missing or "unknown" checker gives "not passed". A part passes only with a person or role, whose name stands in the report. `checked_by` can be a list when both looked.
- **Required and optional checks:** an entry under `not_checked` can say `required`, `part` and `who`. A required one holds up its part or the whole and keeps the job from being done; an optional one is shown and holds nothing up. Files from before are still read: what is not marked counts as required, so a report that said "ready for a decision" can now say "open". A copy of the script from before this version refuses the new form instead of reading it wrongly.
- **Skill catalogue:** it no longer points to a page on industry packs that this library does not have.
- **One way for a text that does not fit:** `xnm-global-ui`, `xnm-translation-check`, `xnm-visual-qa`, `xnm-translation` and the shared `workflow.md` now ask in the same order: can the layout make room, then is there a shorter wording that says the same, then the designer decides. Before, the check of a spreadsheet, the drawing by `screen_fit.py` and the order of a project began with a shorter translation.
- **A length is a sign, no proof:** L10N-02 names `Confirmed` (measured in the design or seen in the product), `Risk` (number of characters, estimate) and `Limit` (a maximum that a system enforces). Only the first is called overflow. The code stays; its table has new columns.
- **Never cut:** warnings, legal texts, prices, consequences and units.
- **`Max_Chars`** holds only a limit that the design or the specification states, no estimate; `xnm-global-ui` said otherwise.
- **The severity of the reviewer stays:** in `<name>-findings.csv`, `Severity` is what the reviewer said. What the quality model makes of it stands beside it as `Counted_Severity` (before: `Severity` held the raised one, `Said_Severity` the original). Points, caps and the gate go by the counted one, as before. Older tables can still be read.
- **Rules name a kind of fault only.** A rule with `where` (risk, place, channel, language) is refused with the way out: take it out, or be stricter there with a scope. All models that ship start with the same four rules; until now a lost negation was raised in the model for warnings only. A wrong number in the legal model is no longer raised to Major but weighs ten times; a Minor one alone does not close the gate there any more.
- **No risk counted twice:** `release_decision.py` goes by the severity of the reviewer. A scored table could turn a Minor into a STOP. Where the model counts a fault as more, a person now settles it (DECIDE).
- **Nobody signs by accident:** a decision file given back with `--accepted` turned open DECIDEs into ACCEPTED, because empty cells were written as an apostrophe. Corrected, also for files that already hold them. Look again at every ACCEPTED of a second round made with 1.5.0 or before.
- **`Priority`** in the release decision, P1 to P4: the order of repair, from severity and product risk together.
- **Version in Claude:** the plugin now carries the number of its release, so Claude Code shows which one you have. There, an installed copy changes with the next release and no longer with every change in between. The README says how to get new releases by themselves.

## 1.5.0 (2026-12-30)

The library reads less for the same work, and chooses how carefully by the size and the risk of the texts.

- **Care that fits:** without a word about it, ordinary texts now get what their risk asks for (`--mode standard`: a label is translated and reviewed, a message with consequences is also translated back without the source). `--mode high`, with every check for every text, is still taken for warnings, safety, health, law, money, consent, personal data, a first release in a language, pages for customers, a store listing and a release. Until now everything unsaid was `high`. What a project or a user asks for is never lowered, nor is a text of the highest risk for a wish to be quick. Without the option the script still starts with `high`.
- **The shortest way first:** a question gets an answer without a skill, a request that one skill clearly fits goes straight to it, and a few harmless texts take the short route and stay a draft.
- **Less to read, the same rules:** `xnm-glob`, the ground rules and the descriptions are shorter. Each skill lists only the documents that its text does not name already; `references/files.md` says what each document and script holds.
- **Measured:** the instructions for one check or a few labels are down by a quarter to 60 %, for a whole file by 17 %. These are counts of the texts that are read; whether translations changed was not measured with a model for this release.
- **Names** of skills, commands, files and columns stay.

## 1.4.0 (2026-12-30)

A thin larger job now gets research and a proposal first, and only then the few questions that are left.

- **Research, propose, then ask:** for a larger job `xnm-glob` reads the files and looks up the markets first, gives the findings with sources and a proposal with reasons, and asks what only you know. At the start it asks at most what aims the research, such as the languages.
- **No choices to fill a list:** what research answers is proposed, not asked.

## 1.3.0 (2026-12-30)

Work at full depth by default, and questions to click in short rounds.

- **Questions to click, a few at a time:** what is open is asked in short rounds of one to four, the most decisive first, and the next round builds on the answers. Where the app can show choices (such as Claude Code), you click them; elsewhere a letter is enough. "You choose for me" is always there. What can be concluded is said in a line instead of asked, and what a later step needs is asked there.
- **Deep by default:** without a word about it, every skill now works at full depth inside what was asked for. "Just a draft" gives the short version, "the normal extent" the one from before. Every text gets two translators, a review, a blind back translation and a reader without the source; `l10n_rounds.py` starts with `--mode high`. The short route in one chat is for a quick request only. A project that names its own `--mode` keeps it. It takes longer; the answer still begins with the conclusion.

## 1.2.0 (2026-12-30)

`xnm-glob` leads like an expert: it asks until the brief of a larger job is clear, advises the way, and goes step by step. All skills keep their names.

- **An intention is enough:** the entry skill acts as the expert. Its questions are in plain words and are answered with a letter, "not sure, you advise" is always one of the answers, and it recommends which result fits. Larger work gets a way in phases, and ends with one table: what passed, what needs a person, what holds it up.
- **One job through several libraries, traceable:** requirements keep their ID, words and version from hand to hand, texts take the situation in which they are read along, every test names its requirement, nobody overwrites the conclusion of another owner, and an assistant approves nothing. `scripts/together.py` finds what broke on the way, lists what a changed requirement reaches (`impact`), and prints one report with the state of every part (`--report`). A part nobody could do is said, and the rest goes on.
- **Questions first for a larger job:** `xnm-glob` and the skills behind it ask in one message for what is open (product and readers, languages and markets, which texts, what is fixed, what the result is), with choices to pick from, and wait for the answer. There is no limit to the number of questions. Being led is now the normal way for everything new or larger: they advise the way step by step, have it confirmed, and stop again where the next step rests on a choice. "Just translate it" skips the questions; a few texts, one file with its languages, and checks start at once, as before.
- **Weekends corrected:** Bangladesh, the Maldives, Djibouti and Palestine rest on Friday and Saturday, government offices in Brunei on Friday and Sunday. The data took Saturday and Sunday from the CLDR, which has no entry of its own for them. Each correction names its source and stays when the data is renewed. Iran, Malaysia, Somalia and Uganda now carry a question, because the days differ by state or sources disagree.
- **README:** how the assistant works, in one picture, and a case of a dialog that breaks in German, with the decisions and what people still have to confirm.
- **A common name:** the libraries now carry the name XNM Design Intelligence. Repositories, plugins and commands keep their names.

## 1.1.0 (2026-12-30)

Three new skills, packs for 18 languages, a quality model of your own, and answers written for the person who reads them. All skills of 1.0.1 keep their names.

- **Results for their reader:** every skill gives the conclusion first, then the evidence, what has to be decided and by whom, and what to do next. Who decides, who translates and who builds get another order and length, never another finding.
- **Less to read for the same work:** a skill looks up the table it needs in the list of columns instead of reading all of them, long reference files begin with their contents, and tests of the scripts no longer stand in the list of files. No rule, check or language was taken out.
- **Working with other skill libraries:** the entry skill recognises another entry skill that is installed, hands over a part once, takes the result back and gives one answer: the same problem stands in it once, a contradiction stays visible, approvals come only from people. The library still works alone.
- **A short menu in Claude Code:** only `xnm-glob` and the commands are listed. The other skills work as before: Claude loads them when a request needs them, or when you name one in your sentence. Typing a slash and the name of such a skill no longer starts it.
- **Commands by task:** `xnm-set-up-terms`, `xnm-prepare-screens`, `xnm-compare-markets` and `xnm-before-launch` join `xnm-translate` and `xnm-check-translations`.
- **[Quick guide](docs/quick-guide.md):** what you have, what you want, what to say, on one page.
- **One next step** closes a result, as a sentence you can send back.
- **Requests are read more closely:** the result you want goes before the method you name, wishes that pull against each other are said, a question comes at most once, and a missing tool, decision or earlier result no longer stops the rest.
- **A clearer README:** install, first request, a table from what you have to what you get, tips, and what to do when something goes wrong.
- **Unclear source texts** are found before translation: `xnm-context-builder` names both readings and asks once for all languages. Only the text concerned waits, and its owner decides on the wording.
- **A page to look through all languages:** `xnm-visual-qa` writes one HTML file with every screen beside the original, what does not fit or is doubtful marked in its place, literal meanings, and decisions that can be saved. One screen a page, and landscape pages for print or PDF.
- **Versions to choose from:** for an important text `xnm-translation` explains two or three right versions to somebody who does not know the language, and recommends one. A choice is no approval of the language.
- **Quality model of a project** in `xnm-translation-qa`: points, weights, own kinds of faults, caps, rules, and limits by kind of text, channel, risk and language; seven models to start from, a sample to read, a score for each language and kind of text, and a way to find the limit from earlier deliveries. A score never opens a gate.
- **Findings and defects are kept apart** in one table: a finding takes points only when it was accepted or confirmed by a named person, and an unconfirmed Critical or Major still stops the text. Codes for a finding over later checks and for one cause behind several findings; `translation-qa-report/1` has optional fields for the same. `l10n_causes.py` now also reads categories written as group and kind.
- **A report that explains the quality:** `l10n_quality_report.py` in `xnm-translation-qa` and `xnm-release-readiness` writes one HTML file, one question a page: the places to repair first, languages, kinds and severity, change since the last version, faults of the source, repaired faults that came back. It names no worst language and no trend where the texts, the checks or the model differ or the difference is no more than chance.
- **A misreading in a reader test now blocks the text:** one `WRONG` on a text of Risk 1 sets `BLOCKED` for this language and these words, over an earlier approval, with owner, way back by kind and what lifts it. `xnm-release-readiness` and the readiness workbook take it in. Until now the rule named no status.
- The drawing of a design on this computer now shows its colours.
- **Languages in detail:** packs for German, English (US, UK), Spanish (Spain), Indonesian, Italian, Japanese, Korean, Thai and Chinese (Simplified, Traditional); the Vietnamese one is reworked. Each has good and weak examples for buttons, states, progress, errors, warnings, forms, questions and notifications, and signs of a translated text. Every line says whether it rests on CLDR, a standard, a style guide, grammar or judgement.
- **Right to left in detail:** packs for Arabic (Saudi Arabia, with a table for the Emirates, Egypt and Morocco), Hebrew, Persian and Urdu. `l10n_language.py look` finds letters that only look right, a missing half space, two sets of digits, wrong marks and two genders with a slash.
- **Does it sound translated?** Each of the 18 packs shows the usual signs of a translation with the text before and after, and says where the same words are right.
- **No waiting for a native speaker:** texts of Risk 2 and 3 can reach `AI_CHECKED` with a shipped pack. Until now nothing went above `CHECKED` in Vietnamese. Texts of Risk 1 still stay at `CHECKED` until a person has read them or confirmed the pack.
- **New skill `xnm-market-culture`:** what people of a market may expect, as questions, evidence and small tests.
- **From culture to decision:** `xnm-market-culture` sorts each statement as fact, convention, assumption or stereotype, judges part by part how well a product fits a market, and turns what holds into decisions on UX, UI, content and behaviour with evidence, owner and a sign that it is right. A stereotype carries nothing, an assumption at most a test, and what may harm somebody holds the part back until a person has decided. `l10n_culture.py` checks both tables. `culture.csv` and `market-design.csv` have new columns; tables without them go on working, their rows count as assumptions.
- **New skill `xnm-reader-test`:** a script for native readers to read, retell and act, and a way to judge the answers.
- **New skill `xnm-i18n-engineering`:** how to build and repair code for many languages on the web, Android, Apple, Flutter, Qt and the server; structure, data, and checks with every change. The samples for Android, Apple and Qt C++ come from the documentation and were not compiled.
- **`i18n_check.py`** reads more platforms, finds more signs, checks built pages, and can stop only new faults. The pseudo language no longer breaks plural messages.
- **`xnm-global-ui`** says part by part what of a design stays the same and what changes for a market, and writes a one-page brief.
- **`xnm-translation-qa`** finds the one cause when a text goes wrong in several languages.
- `l10n_language.py look` finds more faults in English, German, Spanish, Indonesian, Italian, Japanese, Korean, Vietnamese and Chinese.
- Not confirmed by native speakers, and not measured with a model.

**What to do:** update the plugin and start a new chat; the README says how. In Claude Code, typing a slash and the name of a skill starts only `xnm-glob` and the commands: name any other skill in your sentence instead.

## 1.0.1 (2026-12-29)

The marketplace is now called `globalization-skills`, like the repository, and the library calls itself Globalization Skills everywhere. Skills, commands and files are unchanged. Whoever added the marketplace under its earlier name `localization-skills` [adds it again once](docs/migration.md#from-100-to-101).

## 1.0.0 (2026-12-29)

First release under this address: one plugin, `xnm-globalization`, to make a product ready for other languages and markets, to translate it and to check the result.

- **One start:** `xnm-glob` takes a request in plain words, in any language, and chooses the skill. Alone it shows a short menu.
- **Any language and any market:** neither is preset. A file of the project holds every choice, and an update never touches it.
- **Before translation:** markets, screens that hold in many languages, names of features, texts fixed in the code.
- **Translation:** terms, memory and brand voice from your own files; checks in separate sessions; ten resource formats and large jobs that go on after a stop.
- **Before a market opens:** what is left, with proof and the person who decides.
- That an assistant translates as well as an agency is not verified: [evaluation](docs/evaluation.md).
- It takes the place of the plugin `xnm-localization`: [moving over](docs/migration.md#from-localization-to-globalization).

Numbering started again at 1.0.0 with this repository, on 29 December 2026. Higher numbers in stored reports, up to 2.0.0, belong to a private repository before it.

---

© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5
