#!/usr/bin/env python3
"""A check that had nothing to check must not end like a check that passed: every script is called with a table that has only its heads."""
import pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
TMP = pathlib.Path(tempfile.mkdtemp())
TABLES = {
    "functional.csv": "Case,Locale,Area,Place,Result,Severity,Seen,Evidence,Build,Tester\n",
    "odd.csv": "Case,Locale,Area,Place,Result,Severity,Seen,Evidence,Build,Tester\nFQ-1,de-DE,payment,Payment,broken,Major,refused,video,b1,Ana\n",
    "culture.csv": "ID,Market,Group,Topic,Statement,Kind,Basis\n",
    "evidence.csv": "Question,Subject,Claim,Kind,Status,Source,Date\n",
    "strings.csv": "Key,Source_Text\nk1,Save\n",
    "empty.csv": "Key,Locale,Target\n",
    "blank.csv": "Key,Locale,Target\nk1,de-DE,\n",
    "policy.csv": "Key,Locale,Source_Text,Policy,Reason,Conflict,State,Protected\nk1,de-DE,Save,TRANSLATE,,,READY,\n",
    "findings.csv": "Key,Locale,Severity,Finding\n",
    "risks.csv": "Place,Product_Risk,Decided_By\nPayment,HIGH,Ana\n",
    "list.json": "[]",
}
for name, text in TABLES.items():
    (TMP / name).write_text(text, encoding="utf-8")
CALLS = [
    ["functional_qa.py", "read", "functional.csv"],
    ["l10n_culture.py", "check", "culture.csv"],
    ["l10n_evidence.py", "resolve", "evidence.csv"],
    ["l10n_policy.py", "check", "empty.csv", "policy.csv"],
    ["l10n_flow.py", "review", "strings.csv", "empty.csv"],
    ["l10n_flow.py", "review", "strings.csv", "blank.csv"],
    ["l10n_language.py", "look", "empty.csv"],
    ["l10n_language.py", "look", "blank.csv"],
    ["l10n_guard.py", "check", "list.json"],
    ["l10n_signs.py", "At least 8", "", "--locale", "de-DE"],
    ["release_decision.py", "decide", "findings.csv", "--risks", "risks.csv", "--functional", "functional.csv", "--out", "d1.csv"],
    ["release_decision.py", "decide", "findings.csv", "--risks", "risks.csv", "--functional", "odd.csv", "--out", "d2.csv"],
    ["qa_check.py", "strings.csv", "not-there.csv"],
]


def run(call):
    p = subprocess.run([sys.executable, str(HERE / call[0])] + call[1:], cwd=TMP, capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


n = bad = 0
for call in CALLS:
    code, said = run(call)
    n += 1
    if code != 2 or "Traceback" in said:
        bad += 1
        print("FAILED %s: exit %d\n%s" % (" ".join(call), code, said[-300:]))
for words, call in (("not compared", ["l10n_signs.py", "At least 8", "Mindestens", "--locale", "de-DE"]), ("not compared", ["l10n_signs.py", "At least 8", "8", "--locale", "xx-XX"]), ("were checked", ["release_decision.py", "decide", "findings.csv", "--risks", "risks.csv", "--out", "d3.csv"])):
    n += 1
    said = run(call)[1]
    if words not in said or "every relation" in said:
        bad += 1
        print("FAILED %s: %s" % (" ".join(call), said[-300:]))
shutil.rmtree(TMP)
print("%s: %d of %d" % ("ALL PASSED" if not bad else "%d FAILED" % bad, n - bad, n))
sys.exit(1 if bad else 0)
