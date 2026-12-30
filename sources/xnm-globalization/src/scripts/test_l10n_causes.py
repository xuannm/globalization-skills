#!/usr/bin/env python3
"""Tests of l10n_causes.py with invented findings: what counts as one cause, and what must not."""
import contextlib, csv, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_causes as lc

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:400])


def F(key, loc, category, severity="Major", **more):
    return dict({"Key": key, "Locale": loc, "Category": category, "Severity": severity}, **more)


def run(findings, least=2, cands=()):
    return {r["Key"]: r for r in lc.causes(lc.collect(findings, cands)[0], least)}


r = run([F("order", "de-DE", "role"), F("order", "ja-JP", "role"), F("order", "vi-VN", "meaning"), F("save", "de-DE", "grammar")])
case("one text read wrongly in three languages points to its context", r["order"]["Look_At"] == "context" and r["order"]["Languages_With_Fault"] == 3, r)
case("a fault in one language is a matter of that language", "save" not in r, r)
case("two regions of one language are one language", not run([F("a", "fr-FR", "meaning"), F("a", "fr-CA", "meaning")]))
case("a suggestion is no fault", not run([F("a", "de-DE", "style", "Suggestion"), F("a", "ja-JP", "style", "Suggestion")]))
case("a row that passed is no fault", not run([F("a", "de-DE", "meaning", Verdict="PASS"), F("a", "ja-JP", "meaning", Verdict="PASS")]))
case("too long in several languages points to the room", run([dict(Key="b", Locale=l, Check="length", Result="FAIL") for l in ("de-DE", "fi-FI")])["b"]["Look_At"] == "space")
case("a warning of the script does not count", not run([dict(Key="b", Locale=l, Check="length", Result="WARN") for l in ("de-DE", "fi-FI")]))
case("a term wrong in several languages points to the term", run([F("c", "de-DE", "terminology"), F("c", "ko-KR", "terminology")])["c"]["Look_At"] == "term")
case("a wrong source is named", run([F("c", "de-DE", "source"), F("c", "ko-KR", "source")])["c"]["Look_At"] == "source")
case("grammar in several languages is not laid upon the source", run([F("c", "de-DE", "grammar"), F("c", "ko-KR", "grammar")])["c"]["Look_At"] == "translation")
case("different faults are called unclear", run([F("c", "de-DE", "meaning"), F("c", "ko-KR", "length")])["c"]["Look_At"] == "unclear")
case("two causes are both named, the more frequent first", run([F("c", "de-DE", "terminology"), F("c", "ko-KR", "terminology"), F("c", "ja-JP", "terminology"), F("c", "ko-KR", "meaning"), F("c", "ja-JP", "meaning")])["c"]["Look_At"] == "term + context")
case("groups of the quality page are read like the words of the review", run([F("c", "de-DE", "terminology/inconsistent"), F("c", "ko-KR", "terminology/forbidden")])["c"]["Look_At"] == "term" and run([F("c", "de-DE", "accuracy/negation"), F("c", "ko-KR", "accuracy")])["c"]["Look_At"] == "context")
case("a finding that was withdrawn, or a preference, is no fault", not run([F("a", "de-DE", "meaning"), F("a", "ja-JP", "meaning", Decision="withdrawn"), F("a", "fi-FI", "style", "Preference")]))
cands = [dict(Cand_ID="C1", Source_Key="k", Locale="de-DE", QA_Issues="FAIL:length 30 of 20 | WARN:number 1"), dict(Cand_ID="C2", Source_Key="k", Locale="fi-FI", QA_Issues=""), dict(Cand_ID="C3", Source_Key="k", Locale="ja-JP", QA_Issues="")]
r = run([dict(Cand_ID="C2", Verdict="FAIL", Severity="Major", Category="meaning"), dict(Cand_ID="C3", Verdict="FAIL", Severity="Major", Category="meaning")], cands=cands)
case("review and candidates are joined by their code", r["k"]["Languages_With_Fault"] == 3 and r["k"]["Faults"] == "meaning 2, length 1", r)
case("a row without a place is told, not lost", len(lc.collect([F("", "de-DE", "meaning"), F("x", "", "meaning")])[1]) == 2)
case("nobody writes the cause but a reader", all(x["Cause"] == "" for x in r.values()))


def put(name, data):
    with open(TMP / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)
    return str(TMP / name)


def cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = lc.main(list(args))
    return code, out.getvalue()


f = put("f.csv", [F("order", "de-DE", "role", Defect_ID="D7"), F("order", "ja-JP", "role", Defect_ID="D7")])
s = put("s.csv", [dict(Key="order", Source_Text="Order")])
code, said = cli(f, "--strings", s, "--out", str(TMP / "c.csv"))
r = lc.rows(TMP / "c.csv")
case("the table carries the source text and the question", code == 0 and r[0]["Source_Text"] == "Order" and "two ways" in r[0]["Ask"], (said, r))
case("the code of the defect comes along", r[0]["Defect_ID"] == "D7", r)
case("the output claims no proof", "no proof" in said, said)
case("one language as the least is refused", cli(f, "--min", "1")[0] == 2)
case("a file that is not there stops", cli(str(TMP / "none.csv"))[0] == 2)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
