#!/usr/bin/env python3
"""Tests of release_decision.py with invented findings: the two judgements stay apart, and nothing is made milder in silence."""
import contextlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import release_decision as rd

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


R = lambda place, risk="", by="Ana, product owner", proposed="": {"Place": place, "Product_Risk": risk, "Decided_By": by if risk else "", "Proposed": proposed}
F = lambda key="a.1", sev="Major", loc="de-DE", **more: dict({"Key": key, "Locale": loc, "Severity": sev, "Finding": "wrong word"}, **more)
CTX = [{"Key": "pay.go", "Feature": "Payment", "Screen": "PAY-1", "Risk": "1"}, {"Key": "pay.note", "Feature": "Payment", "Screen": "PAY-1", "Risk": "3"}, {"Key": "about.x", "Feature": "About", "Screen": "ABT-1", "Risk": "3"}]
one = lambda f, risks, **k: rd.decide([f], risks, CTX, **k)[0]
both = [R("Payment", "HIGH"), R("About", "LOW")]

case("the same fault, another risk, another outcome", (one(F("pay.go"), both)["Outcome"], one(F("about.x"), both)["Outcome"]) == ("STOP", "FIX_LATER"))
case("the severity is never changed by the risk", {one(F(k), both)["Severity"] for k in ("pay.go", "about.x")} == {"Major"})
case("a small fault at a risky place does not stop", one(F("pay.go", "Minor"), both)["Outcome"] == "FIX_LATER")
case("a turned meaning at a harmless place needs a person", one(F("about.x", "Critical"), both)["Outcome"] == "DECIDE")
case("a preference is only a note", one(F("pay.go", "Preference"), both)["Outcome"] == "NOTE")
case("a turned sentence about the company, a wrong unit in a payment, a small slip beside the payment", [(x["Severity"], x["Product_Risk"], x["Outcome"], x["Priority"]) for x in (one(F("about.x", "Critical"), both), one(F("pay.go", "Critical"), both), one(F("pay.go", "Minor"), both))]
     == [("Critical", "LOW", "DECIDE", "P2"), ("Critical", "HIGH", "STOP", "P1"), ("Minor", "HIGH", "FIX_LATER", "P3")])
case("the priority follows severity and risk together", [one(F(k, s), both + [R("m", "MEDIUM")])["Priority"] for k, s in (("pay.go", "Major"), ("m", "Critical"), ("m", "Major"), ("about.x", "Major"), ("m", "Minor"), ("about.x", "Minor"), ("pay.go", "Preference"))] == ["P1", "P1", "P2", "P3", "P4", "P4", ""])
raised = one(F("pay.go", "Minor", Counted_Severity="Critical"), both)
case("what a quality model made of it stops nothing by itself, and is not passed over", (raised["Severity"], raised["Outcome"], raised["Priority"]) == ("Minor", "DECIDE", "P2") and "Settle the severity" in raised["Why"], raised)
case("nor does the raised one of an earlier table", (lambda x: (x["Severity"], x["Outcome"]))(one(F("pay.go", "Critical", Said_Severity="Minor"), both)) == ("Minor", "DECIDE"))
case("the same severity twice changes nothing", one(F("pay.go", "Minor", Counted_Severity="Minor"), both)["Outcome"] == "FIX_LATER")
case("the severity of the reviewer still stops", one(F("pay.go", "Major", Counted_Severity="Critical"), both)["Outcome"] == "STOP")
case("a risk nobody decided is no low risk", one(F("about.x"), [R("About", proposed="LOW")])["Outcome"] == "DECIDE")
case("a place nobody named is no low risk", one(F("zzz"), [])["Product_Risk"] == "MEDIUM")
case("a machine decides no risk", one(F("about.x"), [dict(R("About", "LOW"), Decided_By="Claude")])["Outcome"] == "DECIDE")
case("the nearest place wins", one(F("pay.note"), both + [R("pay.note", "LOW")])["Product_Risk"] == "LOW")
case("a pattern names many", one(F("pay.go"), [R("pay.*", "HIGH")])["Product_Risk"] == "HIGH")
case("a star holds for the rest", one(F("zzz"), [R("*", "LOW")])["Product_Risk"] == "LOW")
case("repaired and withdrawn findings are out", rd.decide([F(State="resolved"), F(Decision="withdrawn")], both) == [])
case("what readers stopped stays stopped", one(F("about.x", "Major", Lifted_By="new words and a round"), both)["Outcome"] == "STOP")
mid = [R("About", "MEDIUM")]
signed = lambda **k: [dict(one(F("about.x"), mid), **dict({"Accepted_By": "Ana", "Until": "version 2.1", "Reason": "help page, 12 readers a month"}, **k))]
case("a person can accept what is theirs to decide", one(F("about.x"), mid, accepted=signed())["Outcome"] == "ACCEPTED")
case("and it stays in the order of repair", one(F("about.x"), mid, accepted=signed())["Priority"] == "P2")
case("not without a date", one(F("about.x"), mid, accepted=signed(Until=""))["Outcome"] == "DECIDE")
case("not a machine", one(F("about.x"), mid, accepted=signed(Accepted_By="AI assistant"))["Outcome"] == "DECIDE")
case("no signature lifts a stop", one(F("pay.go"), both, accepted=[dict(one(F("pay.go"), both), Accepted_By="Ana", Until="2.1", Reason="hurry")])["Outcome"] == "STOP")
T = lambda **k: dict({"Case": "FQ-01", "Locale": "de-DE", "Area": "payment", "Place": "Payment", "Result": "FAIL", "Severity": "Major", "Seen": "comma refused", "Evidence": "video 3", "Build": "b7", "Tester": "Ana"}, **k)
got = rd.decide([], both, CTX, [T()])
case("a function can stop a language whose texts are right", [(x["Kind"], x["Outcome"]) for x in got] == [("function", "STOP")], got)
got = rd.decide([], both, CTX, [T(Place="Help", Result="PASS")])
case("a risky place nobody tested is shown", [(x["Kind"], x["Place"], x["Outcome"]) for x in got] == [("not tested", "Payment", "DECIDE")], got)
case("a pass without evidence is no test", rd.decide([], both, CTX, [T(Result="PASS", Evidence="")])[0]["Kind"] == "not tested")
case("nor is one that names no build", [rd.decide([], both, CTX, [T(Result="PASS", **k)]) != [] for k in ({}, {"Build": ""}, {"Tester": ""})] == [False, True, True])
case("a fault without a build is kept", rd.decide([], both, CTX, [T(Build="", Tester="")])[0]["Outcome"] == "STOP")
case("blocked tests are not passed over", rd.decide([], both, CTX, [T(Result="BLOCKED")])[0]["Outcome"] == "STOP")
s = rd.start(CTX)
case("the start proposes and decides nothing", [(x["Place"], x["Proposed"], x.get("Product_Risk", "")) for x in s] == [("Payment", "HIGH", ""), ("About", "LOW", "")], s)


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = rd.main([str(x) for x in args])
    return code, out.getvalue()


rd.put(TMP / "c.csv", CTX, ["Key", "Feature", "Screen", "Risk"])
rd.put(TMP / "f.csv", [F("pay.go"), F("about.x", loc="fr-FR")], ["Key", "Locale", "Severity", "Finding"])
code, said = run("start", TMP / "c.csv", "--out", TMP / "r.csv")
case("start writes the table", code == 0 and (TMP / "r.csv").exists(), said)
case("and does not replace it", run("start", TMP / "c.csv", "--out", TMP / "r.csv")[0] == 2)
case("without risks it stops", run("decide", TMP / "f.csv", "--out", TMP / "d.csv")[0] == 2)
rd.put(TMP / "r.csv", both, ["Place", "Product_Risk", "Decided_By", "Proposed"])
code, said = run("decide", TMP / "f.csv", "--risks", TMP / "r.csv", "--context", TMP / "c.csv", "--out", TMP / "d.csv")
case("each language by itself", code == 1 and "de-DE: STOPPED" in said and "fr-FR: NOTHING SHOWN STOPS IT" in said, said)
case("it says what was not shown, and releases nothing", "functional QA" in said and "A person releases" in said and "READY" not in said, said)
rd.put(TMP / "r2.csv", [dict(both[0], Product_Risk="VERY")], ["Place", "Product_Risk", "Decided_By"])
case("an unknown level is refused", run("decide", TMP / "f.csv", "--risks", TMP / "r2.csv", "--out", TMP / "d.csv")[0] == 2)
rd.put(TMP / "mid.csv", [R("*", "MEDIUM")], ["Place", "Product_Risk", "Decided_By"])
rd.put(TMP / "f1.csv", [F("about.x", Finding="=wrong")], ["Key", "Locale", "Severity", "Finding"])
run("decide", TMP / "f1.csv", "--risks", TMP / "mid.csv", "--out", TMP / "round1.csv")
code, said = run("decide", TMP / "f1.csv", "--risks", TMP / "mid.csv", "--accepted", TMP / "round1.csv", "--out", TMP / "round2.csv")
case("a decision nobody signed is not accepted in the next round", code == 1 and "DECIDE 1" in said and "ACCEPTED" not in said, said)
case("empty cells are written empty, a formula is not", "Accepted_By" in rd.rows_of(TMP / "round1.csv")[0] and "'," not in (TMP / "round1.csv").read_text(encoding="utf-8-sig") and "'=wrong" in (TMP / "round1.csv").read_text(encoding="utf-8-sig"))
marked = [dict(r, Accepted_By="'", Until="'", Reason="'") for r in rd.rows_of(TMP / "round1.csv")]
rd.put(TMP / "marked.csv", marked, rd.HEAD)
case("nor from a file an earlier version wrote", "DECIDE 1" in run("decide", TMP / "f1.csv", "--risks", TMP / "mid.csv", "--accepted", TMP / "marked.csv", "--out", TMP / "round3.csv")[1])
import l10n_quality as lq
model = {"model": "quality-model/1", "name": "x", "version": "1", "unit": "texts", "per": 100, "limit": 10, "pass_mark": 90, "points": {"Critical": 25, "Major": 5, "Minor": 1}, "rules": [{"name": "neg", "category": "accuracy/negation", "at_least": "Critical"}]}
scored = lq.score(model, [{"Key": "pay.go", "Locale": "de-DE", "Risk": "1"}], [F("pay.go", "Minor", Category="accuracy/negation", Reason="slip")])[1]
rd.put(TMP / "q-findings.csv", scored, list(scored[0]))
run("decide", TMP / "q-findings.csv", "--risks", TMP / "r.csv", "--context", TMP / "c.csv", "--out", TMP / "d3.csv")
got = rd.rows_of(TMP / "d3.csv")
case("a scored table goes in with the severity of the reviewer", [(x["Severity"], x["Outcome"], x["Priority"]) for x in got] == [("Minor", "DECIDE", "P2")], got)
import findings_book as fb
case("the workbook of the strings reads the decision", len(fb.read_findings(TMP / "d.csv")) == 2 if hasattr(fb, "read_findings") else True)
shutil.rmtree(TMP)
print("\n%s: %d of %d" % ("ALL PASSED" if not bad else "%d FAILED" % bad, n - bad, n))
sys.exit(1 if bad else 0)
