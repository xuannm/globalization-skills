# A batch in separate sessions, led by a script

`scripts/l10n_rounds.py` makes a folder for each role with exactly what this role may see, counts what comes back, sends faults to repair, and has the repaired text checked again by others. It does the same as `handoff.md`, with less to pass by hand.

```
python scripts/l10n_rounds.py start context.csv --locale de-DE --project Project-Config.xlsx --mode high --analyse --out run-de
python scripts/l10n_rounds.py next run-de      after each group of sessions
python scripts/l10n_rounds.py leaks run-de     before the blind sessions
python scripts/l10n_rounds.py close run-de
python scripts/l10n_rounds.py recheck translations.csv run-de      after anybody changed the table
```

## Who sees what
| Folder | Sees | Never |
|---|---|---|
| context (with `--analyse`) | original, place, requirement | any target language |
| translate-a, translate-b | original, record of the context, terms and voice that hold | each other, an earlier answer |
| review | original, record, candidates in random order | who wrote which |
| back | target texts only | original, terms, pictures with the original |
| fluency | target texts and their part | original |
| semantics | original, candidate, back translation, condition | other opinions |
| place | target texts, screen, limit; the pictures of the project | |
| compare | original, record, the versions of one text without order | which is new, who wrote it |
| decide | texts on which those who see original and translation disagree, with their findings | |
| repair | the present text, the fault, the record | |

## How carefully, by what is at stake
Which one to take: the line "How carefully" of the skill `xnm-translation` (nothing said: it is asked once; nobody to ask: `standard`, for risky texts `high`). `--mode high`: every text gets two translators, review, blind back translation, the comparison of meaning and a reader without the source; it is what the script does without the option, so name the mode in every call. `--mode adaptive` puts each text into a class and says why, in `Class_Reason`:

| Class | When, for instance | Who reads it |
|---|---|---|
| LOW | a plain label or button | review |
| STANDARD | whole sentences, numbers, variables, a condition, a ban, terms not settled | review, meaning; back translation only where conditions, order or "not" could be twisted |
| HIGH | two readings possible, a wrong reading does harm, urgent orders | two translators, review, back translation, meaning, naturalness |
| CRITICAL | named so by the project | the same, and a requirement it can be held against; without one it waits for a person |

Naturalness is read for everything longer than two words. A named risk or the least of the project is never lowered: the script only raises. `standard` goes by risk alone, `quick` is for a first look. What the project wants stands on its sheet Project: `Least check` (LOW to CRITICAL), `Assurance` (full, by risk), `Always check` (back, semantics, fluency, second), `Correction rounds`, `On a tie` (earlier, later), `Another model must check`. A word that is not understood is refused.

Work is saved without checking less: equal words at a place that differs in nothing are translated once; with `--memory` approved words of this project are used again, if text, place and locked terms are the same. `close` counts what was read, and what it would have been in full. It knows no price.

## The newest version is not the best by itself
A correction has to earn its place. The earlier and the new version go, in an order drawn by lot, to a session that is not told which is which (`compare`). Then `scripts/l10n_guard.py` decides:
1. Hard faults first: critical, then meaning and technique (numbers, limits, signs, variables, locked terms), then language, then room. Style never makes up for one of them.
2. Without a hard fault the new one wins only if it was found better and lost nothing. Equal: the earlier one stays. Nobody compared: the earlier one stays.
3. The same wording again, a swing back, or the same kind of fault after two tries ends the rounds. A person decides.

`history.csv` says what each correction won, lost, and why it was kept or dropped; `candidates.json` holds every version with what it was made from. `l10n_guard.py restore candidates.json --key K --strings now.csv --project P` brings back the last checked version, unless source, context, terms or voice have changed since. These files belong to the project.

A remark is a DEFECT, a VARIANT or TASTE. Only a defect is corrected; what a reader could misunderstand or stumble over is a defect, also a small one.

Where small faults matter as well (pages for customers, a first release in a language), take `high`, and give the reading in the target language to a second session, best to a person who speaks it. In the one comparison made so far, by AI only, `adaptive` never made a text worse but left more small faults than checking everything.

The analyst says for each text what it means here, who acts and what is negated, before anybody translates, once for all languages: copy `r0/context/context.csv` and its `who.json` into the runs of the other languages. A text with two readings that could do harm gets `HOLD` and a question; the others go on.

## What counts as a check
- An empty, unknown or missing verdict, a missing row, a table without `Verdict`, a session that did not run: never a pass. A critical severity beside PASS is a fault.
- `CROSS_MODEL` counts only when both sessions name their model and the names differ. Models of one maker are related: say which they were.
- `place` without a picture (`SCREENSHOT`, `RENDERED...`) counts as not looked at.
- A status belongs to the exact words that were checked. `recheck` takes it back when a word was changed, and takes back an `APPROVED` without a name in `Approved_By`. With `--context` and `--project` it also takes it back where source, place, terms or voice have changed.
- A comparison without `Rank` is none.
- A reader of the target text alone cannot settle a dispute about the meaning, and nobody is outvoted: an open dispute goes to `decide`, then to a person.

## Starting the sessions
- Where sessions can be started here: one for each folder, with one sentence: "Read task.md in <folder> and do what it says. Read nothing outside." It writes its table and `who.json`.
- Otherwise the user opens a new chat for each folder and brings back the table. Say which, one at a time.
- Where neither is possible: do the steps in this chat, write `SAME_CONTEXT` into `who.json`, and the status stays at `CHECKED`. Never write that somebody else checked.
- Another model for review where the user has one and may use it for these texts.

`close` writes `translations.csv`, `open.csv`, `history.csv` (before, fault, after) and `provenance.csv`. The sessions could have looked elsewhere: `leaks` sees only the folders.

## The record of the context
From xnm-context-builder: screen, part, state, role, what triggered it, who acts, action, what happens then, condition, consequence, who reads it, space, evidence, question. With access to Figma: names and variants of parts, what stands beside and above, screens before and after, links of the prototype. A contradiction between file, design and requirement is a `Question` with `HOLD`: this text waits, the others go on.

From a design the record comes by script, one row for each place: `python scripts/figma_context.py read design.json --strings strings.csv --requirements rules.csv --out context.csv`. `design.json` is the file as the design tool exports it, or what `scripts/figma_context.js` returns there (it reads, and changes nothing). A tool that runs code in the file gives back about 64 000 bytes at a time: while `next` is not null, run it again with `START` at that number, then `python scripts/figma_context.py join design.json part-1.json part-2.json`; a part alone is refused. `Width` is the room of the text, not its own width; a text that is already wider than its room becomes a question. `groups context.csv` lists equal words with other parts or screens: they are not joined. A layer name is never a meaning. Frames that already hold translations are left out with `--locale-frames`.

## One workbook at the end
`python scripts/l10n_rounds.py report run-de run-vi --out Report.xlsx --add Readiness=matrix.csv`: fifteen sheets, with a summary first. A sheet that nobody filled says `NOT_RUN` and why. For engineering only `Key, Locale, Target, Target_Status`.

For people who decide: `python scripts/l10n_report.py make <folder> run-de run-vi --visual fit/visual.csv --bench bench judgements.csv` writes five workbooks (results, faults, comparison, readiness, terms) with sums and charts that can be changed. Cost and time stand there only if the user gives own figures.
