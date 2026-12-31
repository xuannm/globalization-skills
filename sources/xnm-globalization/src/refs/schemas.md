# Table columns

Look up only the table in hand: search this file for its name in bold, such as `**Terms**`. Its values stand on the same line or in the points below it.

Every table is a UTF-8 CSV with BOM and a header row with exactly the names below. Keep the column names so other skills can read the file. Columns may be added at the end; none may be removed or renamed. `Key` is the stable code of one position (project + String ID + occurrence + channel + variant); the same `Key` serves every locale, and the `Locale` column tells them apart. IDs stay as text.

**Contents:**

| Section | Tables |
| --- | --- |
| Source intake | Sources, Context, Sufficiency, ContextAudit, SourceCheck, Exceptions |
| Terminology and benchmark | Terms, Conflicts, MissingTerms, Benchmark, BenchmarkSummary, Golden |
| Translation | Strings, Candidates, Blind, Back, Review, Translations, ReviewQueue, Options, Decisions, Progress, Lessons, Work, TM, Reuse |
| Auditing an existing translation | SemanticDiff, FormatChecks, Findings, Sample, Quality, Read, Faults, Retest, Coverage |
| Design | Delta, FitMatrix |
| Markets, readers, shared causes | Culture, MarketDesign, ReaderTest, Causes |
| Consistency, change, release | Consistency, Diff, Impact, Blockers, Approvals, Functional, ProductRisk, ReleaseDecision, ChangeLog |
| Measuring the pipeline | Pairs, EvalReport, SeededResult |
| Between teams | files between teams |

## Source intake
- **Sources**: `Source, Type, Version, Scope_Read, Scope_Unread, Access, Note`
- **Context**: `Key, Project, Source_Revision, String_ID, Occurrence, Channel, Variant, Feature, Screen, Role, Source_Text, Source_Locale, Concept_ID, Trigger, Actor, Action, Object, Polarity, Modality, Condition, Consequence, Feedback, Duration, Variables, Max_Chars, Layout_Slot, Risk, Spec_Ref, Evidence, Mapping, Context_Status, Question`
  - `Role`: `button, state, title, label, message, warning, voice_prompt, voice_response`.
  - `Source_Text` was called `EN` before and meant English. Files with `EN` are still read; new files use `Source_Text` with `Source_Locale`. The same holds for `Term_EN` and `Term_Source`.
  - Fill `Max_Chars` only when the spec or design states it. Never estimate it.
- **Sufficiency** (`scripts/context_sufficiency.py`): `Key, Locale, Risk, Source_Text, Missing, Sign, Known, Reading_A, Target_A, Reading_B, Target_B, Ruled_Out_By, Outcome, Why, Question, Compared_By` (`Missing`: `place, behaviour, variable, answer, room`; `Reading_B`: `none` if there is no second one; `Ruled_Out_By`: `TERM, REFERENCE, MEMORY, DESIGN, SPEC, SOURCE, ANSWER` and what it says; `Outcome`: `SUFFICIENT, COMPARE, ASK`). Context gets `Sufficiency, Sufficiency_Why`
- **ContextAudit**: `Key, Severity, Code, Detail` (`Severity`: `FAIL, REVIEW`; written by `scripts/context_check.py`)
- **SourceCheck**: `Key, Source_Text, Sign, Found, Why, Outcome, Reading_A, Reading_B, Question, Proposed_Source, Answer, New_Source, Decided_By` (`Outcome`: `LOOK` as the script leaves it, then `ASK, REPAIR, NOTE, CLEAR`; written by `scripts/source_check.py`)
- **Exceptions**: `Key, Type, Detail, Evidence_A, Evidence_B, Owner, Question`

## Terminology and benchmark
- **Terms**: `Concept_ID, Locale, Market, Channel, Role, Term_Source, Term_Target, Short, Spoken, Pronunciation, Forbidden_Target, Do_Not_Translate, Case, Source, Confidence, Term_Status, Note, Binding, Context, Definition`
  - `Term_Target` holds the accepted translations separated by `|`, the main one first. `scripts/qa_check.py` reads `Term_Source`, `Term_Target`, `Forbidden_Target`, and applies a row only where its `Role`, `Channel`, `Market` and `Locale` are empty or match the string. It fails a text only for an `APPROVED` row (or one without status) whose `Context` is empty or shares a word with the screen, feature, object or meaning of the text, and whose `Binding` is not `preferred`; the rest is a WARN. `Binding`: `mandatory, preferred, contextual, exception`; empty is `mandatory`. Give one concept several rows when its translation depends on the role: "Open" as `button` and "Open" as `state` are two rows. Only the base form is needed: common endings in French and the plural in English are accepted, other forms are a WARN; an irregular form is added after a `|`.
- **Conflicts**: `Concept_ID, Locale, Term_A, Source_A, Term_B, Source_B, Impact_Keys, Question`
- **MissingTerms**: `Concept_ID, Term_Source, Locale, Keys, Note`
- **Benchmark**: `Concept_ID, Term_Source, Locale, Brand, Term_Brand, Channel, Source_URL, Accessed`
- **BenchmarkSummary**: `Concept_ID, Term_Source, Locale, Most_Common, Count, Brands, Alternatives`
- **Golden**: `Key, Locale, Source_Text, Target_Ref, Role, Context, Brand, Source_URL`

## Translation
- **Strings** (one batch cut from Context): every Context column.
- **Candidates**: `Cand_ID, Source_Key, Locale, Origin, Role, Risk, Source_Text, Variables, Max_Chars, Condition, Consequence, Target, QA_Issues, Notes`
  - `Cand_ID`: random code, C + 6 digits. `Origin`: `A`, `B`, `C` (old unapproved version), `R1`, `R2` (rewrites).
- **Blind**: `Key, Target` and no other column. `Key` here is the `Cand_ID`, so that the isolated chat sees nothing that points to the source.
  - Join rule for the whole batch: `Candidates.Cand_ID` = `Blind.Key` = `Back.Key` = `Review.Cand_ID`; `Candidates.Source_Key` = `Context.Key` = `Translations.Key`.
- **Back**: `Key, Back_EN, Ambiguity`
- **Review**: `Cand_ID, Verdict, Score, Severity, Category, Evidence_Target, Reason, Isolation, Method, Model`
  - `Method`: a word of the table in handoff.md; `Model`: its name where it is known.
  - `Verdict`: `PASS`, `FAIL`. `Score`: 1 to 5 (5 = nothing to change; 4 = correct, with a `Suggestion`; 3 = correct, with a `Minor` error; 2 and 1 go with `FAIL`). `Severity`: `Critical, Major, Minor, Suggestion`; a `Suggestion` is not an error and is left out of every error count. `Category`: `meaning, role, urgency, terminology, grammar, style, format, culture, source` (`source`: the source text itself is wrong).
- **Translations**: `Key, Locale, Source_Revision, Target_Revision, Target, Target_Status, Origin, Rounds, QA_Issues, Review_Reason, Back_EN, Isolation, Change_Reason, Source_Locale`
- **ReviewQueue**: `Key, Locale, Risk, Source_Text, Target, Back_EN, Issue, Options, Owner, Return_To`
- **Options**: `Key, Locale, Option, Target, Literal, Literal_By, Differs, Effect, Basis, Recommended, Reason`
- **Decisions** (saved by the review page): `Key, Locale, Seen, Decision, Option, Target, Comment, Decided_By` (`Decision`: `ok, option, change, ask`; `Seen`: the words on the page when it was made)
- **Progress**: `Batch, Locale, Channel, Total, Ready, Hold, Translated, AI_Checked, Checked, Blocked, Not_Checked, Next_Step`
- **Lessons**: `Lesson_ID, Locale, Category, Pattern, Example_Keys, Count, Proposed_Rule, Apply_To, Status, Decided_By, Date` (`Status`: `OBSERVED, PROPOSED, ACCEPTED, REJECTED, APPLIED, CONFLICT`)
- **Work** (written by `scripts/l10n_project.py`): `Key, Locale, Work, Target_Status, Risk`
- **TM**: `Concept_ID, Role, Channel, Locale, Source_Revision, Source_Text, Target, Condition, Approval_Level, Approved_By, Date, Project, Source_Locale, Status` (`Status`: empty, `REJECTED, SUPERSEDED, DEPRECATED`). One memory for one project.
- **Reuse** (written by `scripts/l10n_memory.py`): `Key, Locale, Reuse, Target, Why, From_Locale, Approval_Level, Similarity`

## Auditing an existing translation
- **SemanticDiff**: `Key, Locale, Element, Source_Value, Target_Value, Match, Evidence_Target, Reason` (`Element`: actor, action, object, condition, polarity, urgency, deadline, result)
- **FormatChecks**: `Key, Locale, Check, Result, Detail` (the `qa_report.csv` written by `scripts/qa_check.py` on the command line: one row per issue, or one `PASS` row; `Key` is the `Cand_ID` for a Candidates file)
- **Findings**: `Key, Locale, Channel, Revision, Severity, Category, Evidence_Target, Consequence, Fix, Owner, Retest, State, Answer, Answer_Reason, Decision, Decided_By, Decision_Reason, Repaired_In, Finding_ID, Defect_ID`
  - `State`: `open, corrected, resolved`; empty is open, `corrected` is not checked again and still open. `Answer`: `accepted, contested`. `Decision`: `confirmed, withdrawn`, by a named person. `Finding_ID`: stays over later checks. `Defect_ID`: the same for all findings with one cause, also over languages, as in Causes. `Repaired_In`, here and in Causes, by a person: `glossary, locale-pack, design-system, source, code, translation`. A finding is a defect once it is accepted or confirmed (references/quality-model.md of xnm-translation-qa). In `translation-qa-report/1`: `finding_id`, `defect_id`, `confirmation` (`suspected, confirmed, rejected`), `decided_by`, `decision_reason`.
- **Counted findings** (`<name>-findings.csv`, written by `scripts/l10n_quality.py`): Findings with `Severity` as the reviewer gave it, `Counted_Severity` (after the rules of the quality model), `Points`, `Points_If_Confirmed`, `Confirmation`, `Scope`, `Note`. Up to 1.5.0 `Severity` held the raised one and `Said_Severity` the one of the reviewer; both scripts still read that
- **Sample** (written by `scripts/l10n_quality.py`): `Key, Locale, Scope, Risk, Drawn, Read, Reviewer` (`Read`: `yes` by whoever read it)
- **Quality** (the same script): one row for each language and scope with `Result` (`PASS, FAIL, UNDECIDED, TOO_SMALL, INCOMPLETE`), `Score`, `Points_Per`, `Limit`, `Gate` (`OPEN, CLEAR`), counts, `Defects`, `Suspected`, `Contested`, `Score_If_All_Confirmed`, `Result_If_All_Confirmed`, `Model`, `Model_Sha`, `Decided_By`
- **Read** (`<name>-read.csv`, the same script): `Key, Locale, Scope, Source_Text, Checks`
- **Faults** (`<report>-faults.csv`, written by `scripts/l10n_quality_report.py`): the findings that stand, with `Place`, `Place_By` (`decided, proposed`), `Came_Back_From`, `Recognised_By`
- **Retest**: `Key, Locale, What, Why, Status`
- **Coverage**: `Scope, Locale, Channel, Total, Checked, Not_Checked, Out_Of_Scope`

## Design
- **Delta**: `Project, ProductVersion, FileKey, NodeID, StringID, Channel, State, Concept, Source_before, Source_after, SpecRef, SourceRevision, Risk, LocalesAffected, ChangeClass, NextStep`
- **FitMatrix**: `Key, Channel, Frame_Or_Turn, Locale, Revision, Case, Input_Type, Screen, Font, Scale, Available_px, Measured_px, Line_Count, Clipping, Overlap, Sibling_Shift, Missing_Glyph, Method, Result, Fit_Evidence, Evidence, Fallback`

## Markets, readers, shared causes
- **Culture**: `ID, Market, Group, Topic, Statement, Kind, Basis, Source, Date, Counter, If_Ignored, Would_Change, Test, Becomes, Decided_By` (`Kind`: `FACT, CONVENTION, ASSUMPTION, STEREOTYPE`; `Basis`: `MEASURED, OBSERVED, SOURCE, TOLD, HYPOTHESIS`; `If_Ignored`: `HARM, LOSS, FRICTION, NONE`; `Becomes`: ID of the row that takes the place of a stereotype). Without `Kind` a row counts as an assumption
- **MarketDesign**: `ID, Area, Part, Market, Fit, Decision, Step, Reason, Change, Evidence, Basis, Source, Owner, Test, Accept, Status, Decided_By, Review_By, Group` (`Market`: `*` for a repair that goes to everybody; `Group`: for whom, empty = the whole market; `Area`: `UX, UI, CONTENT, BEHAVIOUR`; `Fit`: `FITS, RUBS, BREAKS, HARMS, UNKNOWN`; `Decision`: `SAME, VARY, TEST, ASK`; `Evidence`: IDs of Culture, with commas; `Status`: `PROPOSED, DECIDED`). Both tables: `scripts/l10n_culture.py` of xnm-market-culture
- **ReaderTest**: `Session, Locale, Reader, Key, Version, Task, Said, Did, Probe_Answer, Read_As, Result, Kind, Round, Place_Version, Excluded_By, Why_Excluded` (`Result`: `RIGHT, PARTLY, WRONG, NOT_FOUND, NOT_ASKED`; `Kind`: `translation, source, term, layout, market, reader, none`; `Version`: the `Target_Revision` or `Target_Sha` that was read, empty proves no `RIGHT`; `Round`: 1, 2, ..., empty is 1; the last two only for a reader who is left out). What it does to a status: `scripts/l10n_readers.py` of xnm-reader-test
- **Causes** (written by `scripts/l10n_causes.py`): `Key, Source_Text, Languages_With_Fault, Languages_Looked_At, Locales, Faults, Look_At, Ask, Cause, Repaired_In, Defect_ID`

## Consistency, change, release
- **Consistency**: `Group, Concept_ID, Locale, Keys, Variants, Type, Evidence, Allowed_Exception, Proposed_Standard`
- **Diff**: `Key, Change, Before, After, Evidence` (`Change`: added, removed, moved, text, behavior, locale_rule, term, layout, voice_slot, unchanged)
- **Impact**: `Key, Locale, Channel, ChangeClass, Action, Reason`
- **Blockers**: `Key, Locale, Channel, Severity, Reason, Owner, Return_To, Target_Revision, Kind, Lifted_By` (the last three are filled for a text stopped by readers)
- **Approvals**: `Key, Locale, Target_Revision, Approval_Level, Approved_By, Role, Date, Evidence`
- **Functional** (`scripts/functional_qa.py` of xnm-functional-qa): `Case, Locale, Area, Place, Do, Expected, Build, Device, Tester, Date, Result, Severity, Seen, Evidence, Goes_To, Cause_Kind, Cause_State, Cause_Shown_By` (`Result`: `PASS, FAIL, BLOCKED, NOT_RUN, NOT_NEEDED`; `Goes_To`: `code, configuration, build, content, translation, design, service, triage`; `Cause_Kind`: `translation, key, hard-coded, build, configuration, service, content, cache, loading, logic, design`; `Cause_State`: `CONFIRMED, SUSPECTED, UNKNOWN`. The three `Cause_` columns may be missing in older files)
- **ProductRisk**: `Place, Texts, Proposed, Product_Risk, Consequence, Reach, Can_Be_Undone, Decided_By` (`Place`: a key, a screen, a feature, a pattern such as `pay.*`, or `*`; `Product_Risk`: `HIGH, MEDIUM, LOW`, by a person)
- **ReleaseDecision** (written by `scripts/release_decision.py`): `Key, Locale, Place, Kind, Severity, Product_Risk, Risk_Decided_By, Outcome, Priority, Why, Finding, Evidence, Fix, Owner, Accepted_By, Until, Reason` (`Kind`: `language, function, not tested`; `Outcome`: `STOP, DECIDE, ACCEPTED, FIX_LATER, NOTE`; `Priority`: `P1` to `P4`, the order of repair, empty for a note)
- **ChangeLog**: `Date, Key, Locale, From, To, Reason, By`

## Measuring the pipeline
- **Pairs**: `Key, Locale, Source_Text, Target_Ref, Target_Ours`
- **EvalReport**: `Key, Locale, Verdict, Reason` (`SAME, ACCEPTABLE, WORSE, WRONG`)
- **SeededResult**: `Case_ID, Expected_Verdict, Expected_Category, Got_Verdict, Got_Category, Caught_By, Hit` (`Caught_By`: `script, review, none`)

## Between teams
JSON files with a field `contract`, described in `references/contracts/` of xnm-localization-project and checked by `scripts/l10n_contract.py`.
