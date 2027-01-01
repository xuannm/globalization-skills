#!/usr/bin/env python3
"""Build the plugin from a single source.  Run: python build.py
src/skills/<name>.md    : frontmatter + the skill's own part
src/ground-rules.md     : the short rules inserted into every SKILL.md
src/refs/contract.md    : the full shared data contract, bundled with every skill as a reference
src/refs/, src/scripts/ : documents and code, copied into each skill that needs them (NEEDS table below;
                          "scripts:a,b" copies only the named scripts)
src/standalone/<name>/  : self-contained skills, copied as they are
Result: ../../plugins/process/xnm-globalization/ (the installable plugin, for Claude and ChatGPT) and a zip in dist/.
Edit content in src/, never in the built plugin.
"""
import json, pathlib, re, shutil, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
HERE_GUIDE = pathlib.Path(__file__).resolve().parents[2] / "docs" / "quick-guide.md"
NAME = "xnm-globalization"
DIST = ROOT.parent.parent / "plugins" / "process" / NAME
VERSION = (ROOT.parent.parent / "VERSION").read_text(encoding="utf-8").strip()
CREDIT = "© 2026 xuannm. Globalization Skills. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5"
BASE = ["contract.md", "workflow.md", "menu.md", "evidence.md", "schemas.md"]
NEEDS = {
    "xnm-localization-project": ["globalization.md", "contracts", "parameters.md", "delivery.md", "languages.json", "scripts:l10n_project,l10n_memory,l10n_contract,qa_check,export_xlsx,test_l10n,context_check,project_book,l10n_signs,l10n_language,l10n_policy,l10n_batch,l10n_files,l10n_flow,l10n_state"],
    "xnm-project-knowledge": ["scripts:project_book,l10n_impact,qa_check,test_project_book,l10n_signs"],
    "xnm-i18n-readiness": ["report.md", "globalization.md", "globalization-readiness.md", "languages.json", "scripts:i18n_check,l10n_locale,project_book,qa_check,l10n_signs,l10n_language,report_site"],
    "xnm-i18n-engineering": ["i18n-web.md", "i18n-android.md", "i18n-apple.md", "i18n-flutter.md", "i18n-qt.md", "i18n-server.md", "i18n-architecture.md", "i18n-data.md", "i18n-change.md", "i18n-pipeline.md", "scripts:i18n_check,test_i18n_check,qa_check,l10n_signs"],
    "xnm-market-profile": ["report.md", "markets.json", "store-limits.json", "scripts:l10n_market,project_book,test_l10n_market,store_check,report_site"],
    "xnm-market-culture": ["report.md", "market-culture.md", "culture-decisions.md", "culture-research.md", "scripts:l10n_culture,report_site"],
    "xnm-reader-test": ["report.md", "reader-test.md", "shared-causes.md", "locales", "scripts:l10n_readers,report_site"],
    "xnm-global-ui": ["report.md", "globalization-ui.md", "market-design.md", "market-culture.md", "culture-decisions.md", "globalization.md", "markets.json", "scripts:l10n_market,project_book,l10n_culture,report_site"],
    "xnm-feature-naming": ["scripts:l10n_impact,qa_check,project_book,l10n_signs"],
    "xnm-market-launch": ["report.md", "market-entry.md", "market-launch.md", "globalization-readiness.md", "markets.json", "store-limits.json", "scripts:l10n_market,store_check,project_book,report_site"],
    "xnm-glob": ["cases.md", "review-intake.md", "depth.md", "discovery.md", "guiding.md", "guiding-example.md", "where-a-project-stands.md", "handoff.md", "parameters.md", "together.md", "scripts:together,test_together"],
    "xnm-context-builder": ["channels.md", "rounds.md", "source-check.md", "context-sufficiency.md", "scripts:context_sufficiency,test_context_sufficiency,context_check,source_check,l10n_evidence,figma_context,figma_context.js"],
    "xnm-competitor-benchmark": ["report.md", "sources.md", "scripts:report_site"],
    "xnm-terminology-manager": ["term-decisions.md", "channels.md", "globalization.md", "lessons.md", "locales", "scripts:l10n_memory,l10n_project,qa_check,project_book,l10n_impact,l10n_signs"],
    "xnm-pipeline-eval": ["report.md", "handoff.md", "demo.md", "benchmark.md", "quality.md", "quality-model.md", "quality-models.json", "tests", "languages.json", "scripts:l10n_readers,l10n_quality,qa_check,context_check,test_qa,l10n_benchmark,l10n_report,book_charts,l10n_rounds,l10n_language,l10n_memory,project_book,figma_context,screen_fit,test_l10n_design,test_l10n_benchmark,test_l10n_guard,test_l10n_signs,l10n_evidence,l10n_signs,l10n_guard,l10n_project,l10n_policy,report_site,findings_book"],
    "xnm-translation": ["channels.md", "globalization.md", "handoff.md", "rounds.md", "quality.md", "lessons.md", "locales", "languages.json", "parameters.md", "delivery.md", "source-check.md", "options.md", "quality-model.md", "quality-models.json", "scripts:l10n_readers,l10n_quality,source_check,l10n_options,qa_check,l10n_memory,l10n_project,export_xlsx,project_book,l10n_rounds,test_l10n_rounds,figma_context,l10n_report,book_charts,l10n_benchmark,l10n_signs,l10n_guard,l10n_language,l10n_policy,l10n_batch,l10n_files,l10n_flow,l10n_state,findings_book"],
    "xnm-translation-qa": ["two-tests.md", "channels.md", "globalization.md", "handoff.md", "quality.md", "quality-model.md", "quality-report.md", "quality-models.json", "lessons.md", "shared-causes.md", "locales", "parameters.md", "languages.json", "scripts:l10n_quality,l10n_quality_report,qa_check,l10n_signs,l10n_language,l10n_causes,project_book,findings_book,book_charts"],
    "xnm-visual-qa": ["globalization.md", "figma-fit.md", "quality.md", "quality-model.md", "visual-review.md", "options.md", "handoff.md", "scripts:screen_fit,figma_context,figma_context.js,figma_variant.js,review_page,l10n_options,qa_check,l10n_signs,findings_book,book_charts,project_book"],
    "xnm-functional-qa": ["report.md", "two-tests.md", "fault-cause.md", "scripts:functional_qa,test_functional_qa,report_site"],
    "xnm-consistency-checker": ["channels.md", "languages.json", "scripts:qa_check,l10n_impact,project_book,l10n_signs,l10n_flow,l10n_language,findings_book,book_charts"],
    "xnm-change-detection": ["scripts:l10n_project,l10n_memory,qa_check,l10n_impact,project_book,l10n_signs,l10n_state"],
    "xnm-release-readiness": ["report.md", "two-tests.md", "release-decision.md", "demo.md", "reader-test.md", "quality-model.md", "quality-report.md", "quality-models.json", "globalization-readiness.md", "contracts", "parameters.md", "delivery.md", "languages.json", "scripts:release_decision,test_release_decision,l10n_readers,l10n_quality,l10n_quality_report,export_xlsx,l10n_contract,l10n_project,qa_check,l10n_locale,project_book,l10n_report,book_charts,l10n_rounds,l10n_benchmark,l10n_memory,l10n_signs,l10n_guard,l10n_files,l10n_state,l10n_batch,l10n_policy,l10n_flow,l10n_language,findings_book,report_site"],
}
ABOUT = {
    "market-entry.md": "opening a market from the first look to go or not: the steps, their skills, the order of repair, what is handed on. Read when somebody wants to be led.",
    "contract.md": "the shared data contract: sources, records and IDs, batches, files, statuses, images, industry packs. Read before the first project file.",
    "workflow.md": "choosing a skill, the order of a translation project, the Figma and Excel handover, how to present a reply, pages of a drawn report. Read when several skills, roles or files work together, or to find the step.",
    "menu.md": "the list of functions with example prompts. Read when asked how to use this.",
    "evidence.md": "error severity, risk level of a string, the status table, rules when there is no human reviewer.",
    "schemas.md": "column names of every table. Search it for the table in hand; do not read it whole.",
    "channels.md": "rules by channel (device display, mobile, web, voice) and the checks against real conditions.",
    "globalization.md": "locale, variables, printf, ICU, numbers, RTL, translation memory.",
    "term-decisions.md": "one concept or two, relations, other words, how hard a term binds and what the script makes of it, a term that does not fit, inheritance, conflicts, extraction, what a change reaches. Search it for the case in hand.",
    "lessons.md": "the learning loop from errors: collect recurring error patterns in `lessons.csv`, propose rules, wait for the user to accept.",
    "handoff.md": "the four steps of a batch, separate sessions, how much is done, blind mode, the row-count gate.",
    "quality.md": "kinds of faults, severity, gates, the meaning element by element, quick, standard and high, what a picture shows.",
    "quality-model.md": "the quality model of a project: weights, points, limits, scopes by kind of text and language, sample, score, contested findings. Read before setting one up or scoring.",
    "quality-report.md": "the report that explains a score: its pages, the places of repair, when languages and versions may be compared. Read before making it or answering from it.",
    "quality-models.json": "seven models to start from, read by `l10n_quality.py`. A project copies one and changes the copy.",
    "rounds.md": "a batch in separate sessions led by a script: who sees what, how to start them, the record of the context.",
    "globalization-readiness.md": "languages and markets: the basis of a statement, adding a language, states of a profile, questions for a market, readiness.",
    "benchmark.md": "comparing with an agency or with an earlier way of working, without names, with a margin fixed before; what may be said afterwards.",
    "source-check.md": "the wording of the source before translation: two readings, missing facts, what is asked and what is only noted.",
    "options.md": "two or three right versions of an important text, each with its literal meaning, for a user who does not know the language; slogans made anew from a brief.",
    "visual-review.md": "the page on which a designer looks through all screens and languages and decides.",
    "figma-fit.md": "which languages to look at, and how to measure fit in Figma.",
    "together.md": "working with other installed libraries: seeing what is there, dividing, handing over, one answer. Read when a part belongs to another entry skill or comes from one.",
    "depth.md": "the depth picker: when it is shown, its three levels, which one is advised.",
    "guiding.md": "leading somebody who brings only an intention: easy questions, the way, each step, one table at the end. Read before the first questions of a larger job.",
    "review-intake.md": "what is asked, in forms, before the translations of a product or project are checked, and which skills look.",
    "guiding-example.md": "one whole round, from a wish to a way.",
    "cases.md": "several goals, a request with two readings, something missing, the usual next step.",
    "where-a-project-stands.md": "from the files that are there to exactly one next step.",
    "discovery.md": "how a list, a search, examples, setup and status are answered.",
    "parameters.md": "what a request can carry (languages in any form, project, check, output) and what is known about a language. Read at the start of a job.",
    "delivery.md": "what stays untranslated, texts that belong together, files for developers, what a change reaches, large jobs.",
    "markets.json": "what a public standard says about every country, groups to start from, questions with an official source; read by `l10n_market.py`. Never edited by a project.",
    "store-limits.json": "how long the texts of a store listing may be, with source and day; read by `store_check.py`.",
    "globalization-ui.md": "room for longer text, right to left, scripts, formats, forms, with the source of each line. Read before giving a number.",
    "market-launch.md": "questions for each topic before a market opens, what counts as proof, and the listing in an app store.",
    "i18n-web.md": "React, i18next and plain web: before and after, choice of language, direction, commands. Run.",
    "i18n-android.md": "Android views and Compose: before and after, language of the app, lint. From the documentation, not run.",
    "i18n-apple.md": "SwiftUI, UIKit and String Catalogs: before and after, formats, export. From the documentation, not run.",
    "i18n-flutter.md": "Flutter: setup, ARB, plural, formats, direction, tests. Run.",
    "i18n-qt.md": "Qt and QML: texts, formats, change of language, mirroring, build. QML run, C++ and CMake not.",
    "i18n-server.md": "Java, Python, errors of an interface, mail and push: language of the request, not of the machine.",
    "i18n-architecture.md": "keys, message formats, choice of language, fallback, loading, addresses and search engines, with sources. Read before deciding a structure.",
    "i18n-data.md": "time zones, sorting, search, length, names, addresses, money, both directions, with sources.",
    "i18n-change.md": "a key, text or variable that changes, one file format into another with what is lost, another library, which old fault first.",
    "i18n-pipeline.md": "checks in CI, a baseline for old code, the way of a text, the rule for switching a language on, numbers.",
    "languages.json": "general guidance for each language in layers, read by `l10n_language.py`.",
    "shared-causes.md": "one text wrong in several languages: deciding the cause and repairing it once.",
    "market-culture.md": "what people of a market may expect: questions for each topic, kind and basis of a statement, how far cultural models carry.",
    "culture-decisions.md": "how well a part fits a market, how far each kind of statement may go, and the way to a decision on UX, UI, content and behaviour. Read before judging fit or proposing a change for a market.",
    "culture-research.md": "finding out what people of a market expect: inside view before comparison, which way answers which question, groups, is it culture at all, sources that disagree, proof of a change. Read only when one of these is asked.",
    "market-design.md": "what of a design stays the same worldwide and what changes, part by part, and the one-page brief for a market.",
    "reader-test.md": "testing texts with native readers: choice, script, questions, judging, what a result does to the status and what lifts a block, gap test.",
    "report.md": "a result as an HTML report: overview, figures as charts, problems in short, detail; kinds, charts, the file, the check. Read before the first line of a report.",
    "sources.md": "public sources for comparison and the limits on using them.",
    "context-sufficiency.md": "when a missing screen, specification or answer holds a text back, and when not: compare the words under both readings, what counts as proof, a sample to keep it honest. Read before setting HOLD or asking.",
    "two-tests.md": "Localization QA and Functional QA: what each asks, who does it, which one a fault belongs to, order and report. Read when both are concerned or only \"localization testing\" was said.",
    "fault-cause.md": "from what was seen to who repairs it: sign, cause and repair apart, how sure a cause is, the links from file to screen with who can look at each. Read before a fault gets an owner.",
    "release-decision.md": "translation severity and product risk as two judgements, the table that joins them, who decides what. Read before saying what blocks a release.",
    "demo.md": "a rehearsal with known answers, used only when the user says run demo.",
    "locales": "one pack for each locale (ar-SA, de-DE, en-GB, en-US, es-ES, fa-IR, fr-CA, fr-FR, he-IL, id-ID, it-IT, ja-JP, ko-KR, th-TH, ur-PK, vi-VN, zh-CN, zh-TW): address, wording by kind of text with good and weak examples, marks, numbers, signs of a translated text with before and after, what the scripts check. Read the pack of the language in hand and no other. `_template.md` explains the marks of the lines and serves for a new locale.",
    "contracts": "the eight formats for files between teams, as JSON Schema.",
    "tests": "the set of 90 seeded fr-FR cases: `seeded_cases.csv` and the answers `seeded_expected.csv`; 80 vi-VN cases in the files ending in `_vi-VN`.",
}
SCRIPTS = {
    "context_sufficiency": "`scripts/context_sufficiency.py` tells whether what is missing about a text can change its translation, and lifts the holds that change nothing.",
    "test_context_sufficiency": "`scripts/test_context_sufficiency.py` tests it; it must print ALL PASSED.",
    "functional_qa": "`scripts/functional_qa.py` makes the test cases for a running product in each language and reads the results; a pass without evidence does not count, nor does a cause.",
    "test_functional_qa": "`scripts/test_functional_qa.py` tests it; it must print ALL PASSED.",
    "release_decision": "`scripts/release_decision.py` weighs each fault against the product risk of its place: STOP, DECIDE, FIX_LATER, NOTE for each language.",
    "test_release_decision": "`scripts/test_release_decision.py` tests it; it must print ALL PASSED.",
    "report_site": "`scripts/report_site.py` builds a report as one HTML file: overview, charts, problems in short, detail, list with filter; it checks the order and the figures.",
    "findings_book": "`scripts/findings_book.py` makes the workbook of a check of many texts: a dashboard whose figures are formulas, one row for each string, and the list of findings to work through.",
    "book_charts": "`scripts/book_charts.py` writes workbooks with sums and charts for the two scripts above and `l10n_report.py`.",
    "together": "`scripts/together.py` checks a handover between skills and joins several results into one; it counts that nothing was lost.",
    "test_together": "`scripts/test_together.py` tests it; it must print ALL PASSED.",
    "qa_check": "`scripts/qa_check.py` checks translations: variables, tags, numbers by the locale's format, units, length, terminology, decimal separator, untranslated text, ICU structure and plural branches, French spacing, Vietnamese punctuation and title case, and the rules a project declares. It assumes no language.",
    "l10n_project": "`scripts/l10n_project.py` keeps the languages of a project and lists what is left to do for each.",
    "l10n_memory": "`scripts/l10n_memory.py` finds earlier translations and says what each still needs.",
    "l10n_contract": "`scripts/l10n_contract.py` checks files between teams and turns them into tables and back.",
    "test_l10n": "`scripts/test_l10n.py` tests the project tools; it must print ALL PASSED.",
    "context_check": "`scripts/context_check.py` audits the Context table before translation.",
    "source_check": "`scripts/source_check.py` lists source texts that can be read in two ways, and puts the answers into the context.",
    "l10n_options": "`scripts/l10n_options.py` checks a table of versions to choose from, and puts decisions into the translations.",
    "review_page": "`scripts/review_page.py` writes one HTML file with every screen beside the original in each language, marks and versions in their place.",
    "export_xlsx": "`scripts/export_xlsx.py` merges the CSV tables into one Excel file.",
    "project_book": "`scripts/project_book.py` reads the project's own Excel, CSV and JSON files with any column names, makes templates, finds contradictions, and writes single cells back safely.",
    "l10n_impact": "`scripts/l10n_impact.py` says which translations a change of the project's knowledge touches, finds one text with several translations, and proposes words for the glossary.",
    "l10n_rounds": "`scripts/l10n_rounds.py` leads a batch through separate sessions: folders with only what each role may see, repair, second check, record.",
    "figma_context": "`scripts/figma_context.py` reads place, part, neighbours, way on and room of each text from exported design data.",
    "figma_context.js": "`scripts/figma_context.js` fetches that data in the design tool; it changes nothing.",
    "figma_variant.js": "`scripts/figma_variant.js` puts translations into copies of frames in the design tool; it writes, so only with a yes.",
    "l10n_guard": "`scripts/l10n_guard.py` keeps the best checked version of a text: compares before and after, brings back an earlier one that still holds, shows the history.",
    "l10n_signs": "`scripts/l10n_signs.py` reads what a text says about its numbers (below, at most, from ... to, minus) in eighteen languages; `qa_check.py` uses it.",
    "l10n_language": "`scripts/l10n_language.py` shows what holds for a language and lists places that break a rule or sound translated.",
    "l10n_culture": "`scripts/l10n_culture.py` checks statements about a market and the decisions made from them: kind against basis, evidence, what may harm and is still open.",
    "l10n_causes": "`scripts/l10n_causes.py` lists texts that go wrong in several languages, and what to look at first.",
    "l10n_quality_report": "`scripts/l10n_quality_report.py` writes a short HTML report: where to repair first, languages, kinds, change since the last version, source, faults that came back.",
    "l10n_quality": "`scripts/l10n_quality.py` keeps the quality model of a project, draws the sample, and scores a delivery by language and scope.",
    "l10n_readers": "`scripts/l10n_readers.py` turns the results of a reader test into statuses, blockers and what lifts them.",
    "l10n_policy": "`scripts/l10n_policy.py` says which texts and parts stay as they are, and finds contradictions between policy, glossary and earlier translations.",
    "l10n_flow": "`scripts/l10n_flow.py` compares texts that belong together: command and state, start and stop, short and long, display and voice.",
    "l10n_state": "`scripts/l10n_state.py` records what each translation was made from and says which checks a change reaches.",
    "l10n_files": "`scripts/l10n_files.py` takes texts out of resource files and tables and puts translations back: Excel, CSV, JSON, Android, Qt TS, XLIFF, ARB, .strings, .xcstrings, PO, YAML, .resx; `same` compares two files, also of two forms.",
    "l10n_batch": "`scripts/l10n_batch.py` leads a large job in batches that can stop and go on.",
    "l10n_evidence": "`scripts/l10n_evidence.py` says which source settles which question, lists contradictions, and keeps back only the texts they concern.",
    "test_l10n_guard": "`scripts/test_l10n_guard.py` tests that a correction that loses something is dropped.",
    "test_l10n_signs": "`scripts/test_l10n_signs.py` tests thresholds, signs, ranges and clock times.",
    "screen_fit": "`scripts/screen_fit.py` draws exported frames with translations on this computer and measures the room.",
    "l10n_report": "`scripts/l10n_report.py` writes five workbooks for people who decide, with sums and charts.",
    "test_l10n_benchmark": "`scripts/test_l10n_benchmark.py` tests that broken judgements stop the count.",
    "test_l10n_design": "`scripts/test_l10n_design.py` tests the design reader, the drawing, the comparison file and the workbooks.",
    "l10n_locale": "`scripts/l10n_locale.py` prepares a language profile from CLDR data (package babel, if installed), samples to try, and the readiness table.",
    "i18n_check": "`scripts/i18n_check.py` looks for what is hard to translate in source code, text files and built pages, compares the keys of the code with the file, shows only new signs beside a baseline, and makes a pseudo language.",
    "test_i18n_check": "`scripts/test_i18n_check.py` tests it; it must print ALL PASSED.",
    "l10n_market": "`scripts/l10n_market.py` keeps the markets of a project: shows and compares what holds, adds markets and groups, finds contradictions, lists what is left before a launch.",
    "store_check": "`scripts/store_check.py` checks the texts of a store listing for length, missing languages and texts left in the source language.",
    "test_l10n_market": "`scripts/test_l10n_market.py` tests the markets and the listing with invented tables; it must print ALL PASSED.",
    "l10n_benchmark": "`scripts/l10n_benchmark.py` compares translations of different origin without names and counts with intervals.",
    "test_project_book": "`scripts/test_project_book.py` tests the reader and writer of the project's files.",
    "test_l10n_rounds": "`scripts/test_l10n_rounds.py` tests the separate sessions with invented texts.",
    "test_qa": "`scripts/test_qa.py` tests the two check scripts with planted errors; it must print ALL PASSED.",
}


# The form of a result: a report for people who read and decide is a page; texts checked one by one are a workbook. Said here once.
PAGE = ("## The result as a page\n**A result that is more than a short answer is handed over as an HTML report, unasked,** kind `%s`; the reply holds its conclusion in three to five lines. "
        "**The order is fixed: overview (the answer, key figures, a picture if there is one), figures as charts, what matters in short, and only then the detail,** what next, and the full list in an appendix. "
        "\"Answer\" above says what belongs in, not in which order. Read `references/report.md` before the first line; build with `scripts/report_site.py` (`start`, `check` without a fault, `build`), and look at it once. "
        "In the reply only: a question, one text, a quick look, or the user wants it so. A form the user names is kept, in the same order. Tables the project works with (CSV, Excel) stay as they are beside it.")
BOOK = ("## The result as a workbook\n**Texts checked one by one are handed over as an Excel file, not as a page,** whether two hundred or twenty thousand; a handful stands in the reply. "
        "It has three sheets: `Dashboard` (the answer, key figures, two charts, what to repair first, languages, kinds of problem, for all languages or the one that is chosen), `Strings` (**one row for each string, the string is the key**: level, languages, everything that was found, what to do, then text and level in each language; the worst first) and `Findings` (the list to work through, one row for each finding, with Severity, Status, Owner and Comment to fill in). Never a sheet for each kind of problem. "
        "**Every figure is a formula:** a changed Severity or Status in `Findings` moves the levels and the dashboard. `Corrected` still counts until it was checked again; `Resolved` and `Withdrawn` do not; a `Preference` is shown and never counted as a problem. Never type a figure over a formula or build this file by hand. "
        "`python scripts/findings_book.py make findings.csv --strings <their file> --source <language> --says \"<the answer>\" --out <name>.xlsx`; their file is never changed. The answer is one or two short sentences: what holds, what stops, what has to be decided. For a reader of another language: `findings_book.py labels --out labels.json`, translate the values, `--labels labels.json`. A workbook that comes back with changes is read again from `Findings` in place of findings.csv. The reply holds the answer and the two or three problems that matter.")
FORMS = {"xnm-market-profile": "analysis", "xnm-market-culture": "analysis", "xnm-market-launch": "status", "xnm-i18n-readiness": "audit", "xnm-functional-qa": "audit", "xnm-release-readiness": "status", "xnm-reader-test": "study",
         "xnm-competitor-benchmark": "benchmark", "xnm-global-ui": "review", "xnm-pipeline-eval": "analysis", "xnm-translation-qa": "", "xnm-consistency-checker": "", "xnm-visual-qa": "", "xnm-translation-check": ""}


def jobs_page(commands, guide, entry, credit):
    """The commands as one page of the entry skill. ChatGPT and Codex get no commands, so the entry does the same jobs there by number or by name.
    Order: as the commands stand in docs/quick-guide.md, then by name."""
    said = guide.read_text(encoding="utf-8") if guide.exists() else ""
    place = lambda f: (said.find(":%s`" % f.stem) if ":%s`" % f.stem in said else len(said), f.name)
    rows, parts = [], []
    for n, f in enumerate(sorted(commands.glob("*.md"), key=place), 1):
        head, body = f.read_text(encoding="utf-8").split("---\n", 2)[1:]
        what = re.search(r'(?m)^description: "(.*)"$', head).group(1)
        name = f.stem[4:].replace("-", " ")
        needs = re.search(r"(?m)^Needs: (.*?)\. A part missing", body)
        rows.append("| %d | %s | %s | %s |" % (n, name, what, needs.group(1) if needs else ""))
        keep = [x for x in body.strip().split("\n\n") if not x.startswith(("Material: $ARGUMENTS", "Needs: ", "Reply in the user's language"))]
        parts.append("## %d %s\n%s" % (n, name.capitalize(), "\n\n".join(keep)))
    return ("# The jobs by number\n\nGenerated from the commands of the plugin. Read this in an app without commands (ChatGPT, Codex), or when somebody asks for the jobs, sends a "
            "number after the list, or begins with the name of a job.\n\n**Contents:** the list · a number or a name · table of the jobs · one part for each job.\n\n**The list:** number, job and what it gives, in the user's language, in the order below, a line each; leave out the "
            "column Needs. Close with: \"Send a number. Add your link or file if you have it.\" No list when the message already says what is wanted.\n\n**A number or a name:** read its part "
            "below and do it. What it needs and is not there is asked once, as \"Help with a form\" in `references/discovery.md` says: numbered, with suggestions as A, B, C, so that `1A 2C` is a "
            "full answer. Then begin. The next step at the end of a result is offered as 1, 2 or 3 too.\n\n| Number | Job | Gives | Needs |\n|---|---|---|---|\n" + "\n".join(rows)
            + "\n\n" + "\n\n".join(parts) + "\n\n---\n\n" + credit + "\n")


def form(name):
    """Which form the result of a skill has; a state of a release has both."""
    if name not in FORMS:
        return ""
    return (PAGE % FORMS[name] if FORMS[name] else BOOK) + ("\n\nTexts one by one beside it: `scripts/findings_book.py`, a workbook with a dashboard, one row for each string and the list of findings." if name == "xnm-release-readiness" else "")


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    contract = (SRC / "ground-rules.md").read_text(encoding="utf-8").strip()
    problems = []
    for name, extra in NEEDS.items():
        src = (SRC / "skills" / (name + ".md")).read_text(encoding="utf-8")
        fm = re.match(r"---\n.*?\n---\n", src, re.S).group(0)
        body = src[len(fm):].strip()
        out = DIST / "skills" / name
        (out / "references").mkdir(parents=True)
        listing, scripts = [], []
        for it in BASE + extra:
            if it.startswith("scripts:"):
                (out / "scripts").mkdir()
                for name_ in it.split(":", 1)[1].split(","):
                    file_ = name_ if name_.endswith(".js") else name_ + ".py"
                    shutil.copy(SRC / "scripts" / file_, out / "scripts" / file_)
                    if not name_.startswith("test_"):              # tests are for whoever changes a script, not for a job
                        scripts.append("- " + SCRIPTS[name_])
                continue
            p = ROOT.parent.parent / "contracts" if it == "contracts" else SRC / "refs" / it
            if p.is_dir():
                shutil.copytree(p, out / "references" / it)
                listing.append("- `references/%s/`: %s" % (it, ABOUT[it]))
            else:
                shutil.copy(p, out / "references" / it)
                listing.append("- `references/%s`: %s" % (it, ABOUT[it]))
        title = "" if re.search(r"(?m)^# Globalization", body) else "# Globalization · %s\n\n" % name
        text = "%s\n%s%s\n\n%s\n\n## Documents bundled with this skill\n" % (fm, title, body + ("\n\n" + form(name) if form(name) else ""), contract)
        # Read with every job: only the documents that the text above does not name. What all of them and the scripts hold stands in files.md.
        rest = [x for x in listing if not re.search(r"references/%s" % re.escape(re.match(r"- `references/([^`]+)`", x).group(1).rstrip("/")), text)]
        text += "Read a file when the step in hand needs it. If a file is missing, state the limit and do not confirm a pass. What each document%s holds: `references/files.md`.%s\n%s\n---\n\n%s\n" % (
            " and script" if scripts else "", " The team's own Excel, CSV or JSON is read with `scripts/project_book.py`, not by hand." if
            (out / "scripts" / "project_book.py").exists() and "project_book.py" not in text else "", "".join(x + "\n" for x in rest), CREDIT)
        (out / "references" / "files.md").write_text("# What the files of this skill hold\n\nLook up the line you need.\n\n## Documents\n%s\n%s\n---\n\n%s\n" % (
            "\n".join(listing), "\n## Scripts\n%s\n" % "\n".join(scripts) if scripts else "", CREDIT), encoding="utf-8")
        (out / "SKILL.md").write_text(text, encoding="utf-8")
        if (SRC / "openai" / name).is_dir():                       # look of the skill in OpenAI's apps
            shutil.copytree(SRC / "openai" / name, out, dirs_exist_ok=True)
        for ref in set(re.findall(r"(?:references|scripts)/[\w./<>-]+", text)):
            ref = ref.rstrip(".")
            if "<" in ref:
                continue
            if not (out / ref).exists() and ref != "references/jobs.md":
                problems.append("%s: mentions %s but it is not bundled" % (name, ref))
    # a command: a short way in, naming skills of this plugin only
    if (SRC / "commands").exists():
        shutil.copytree(SRC / "commands", DIST / "commands")
        (DIST / "skills" / "xnm-glob" / "references" / "jobs.md").write_text(jobs_page(DIST / "commands", HERE_GUIDE, "xnm-glob", CREDIT), encoding="utf-8")
    # standalone skills: copied as they are, without the shared contract
    extra_skills = sorted(p.name for p in (SRC / "standalone").iterdir() if p.is_dir()) if (SRC / "standalone").exists() else []
    for name in extra_skills:
        out = DIST / "skills" / name
        shutil.copytree(SRC / "standalone" / name, out)
        if form(name):
            (out / "scripts").mkdir(exist_ok=True)
            for x in ("findings_book", "book_charts", "project_book"):
                shutil.copy(SRC / "scripts" / (x + ".py"), out / "scripts" / (x + ".py"))
            text = (out / "SKILL.md").read_text(encoding="utf-8")
            (out / "SKILL.md").write_text(text.replace("\n## Output template\n", "\n" + form(name) + "\n\n## Output template\n", 1), encoding="utf-8")
    # manifest for ChatGPT and other agent-plugins hosts
    manifest = json.loads((SRC / "plugin.json").read_text(encoding="utf-8"))
    manifest["version"] = VERSION
    (DIST / "plugin.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # manifest for Claude: with the version, which Claude Code shows and by which it finds an update
    claude = json.loads((SRC / "claude-plugin.json").read_text(encoding="utf-8"))
    claude = {"name": claude.pop("name"), "version": VERSION, **claude}
    (DIST / ".claude-plugin").mkdir()
    (DIST / ".claude-plugin" / "plugin.json").write_text(json.dumps(claude, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    shutil.copy(SRC / "icon.png", DIST / ".claude-plugin" / "icon.png")     # the picture of the listing in Claude's directory
    shutil.copytree(SRC / "assets", DIST / "assets")                        # the picture of the README
    for extra in ("README.md", "CHANGELOG.md", "LICENSE"):
        if (SRC / extra).exists():
            shutil.copy(SRC / extra, DIST / extra)
    (ROOT / "dist").mkdir(exist_ok=True)
    z = ROOT / "dist" / ("xnm-globalization-v%s.zip" % ".".join(VERSION.split(".")[:2]))
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(DIST.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(DIST))
    print("Built %s and %s (%d skills)" % (DIST.name, z.name, len(NEEDS) + len(extra_skills)))
    for p in problems:
        print("ERROR:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(build())
