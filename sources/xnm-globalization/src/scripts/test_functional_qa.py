#!/usr/bin/env python3
"""Tests of functional_qa.py with invented results: what counts as shown, and what belongs to the language."""
import contextlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import functional_qa as fq

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = fq.main([str(x) for x in args])
    return code, out.getvalue()


rows = fq.start(["de-DE", "ar-SA", "ja-JP"], ["payment"], ["Sign-up"])
areas = lambda l: [r["Area"] for r in rows if r["Locale"] == l]
case("direction only for languages from right to left", "direction" in areas("ar-SA") and "direction" not in areas("de-DE"))
case("a device in another language and a change on the way are asked for everywhere", all({"device language", "change on the way"} <= set(areas(l)) for l in ("de-DE", "ar-SA", "ja-JP")))
case("the keyboard only where words are composed", "keyboard" in areas("ja-JP") and "keyboard" not in areas("ar-SA"))
case("what the product has is asked for", all("payment" in areas(l) and "voice" not in areas(l) for l in ("de-DE", "ar-SA", "ja-JP")))
case("a main task for each place", sum(r["Place"] == "Sign-up" for r in rows) == 3)
case("every case has its own number", len({r["Case"] for r in rows}) == len(rows))
case("nothing is passed at the start", {r["Result"] for r in rows} == {"NOT_RUN"})
ok = dict(rows[0], Result="PASS", Evidence="picture 1", Build="2.0", Tester="Ines")
case("a pass with evidence counts", fq.read([ok])[1]["de-DE"]["PASS"] == 1)
case("a pass without evidence is not shown", fq.read([dict(ok, Evidence="")])[1]["de-DE"]["NOT_SHOWN"] == 1)
fail = dict(ok, Result="FAIL", Severity="Major", Seen="comma refused", Goes_To="code")
case("a fault needs a severity and what was seen", len(fq.read([dict(fail, Severity="", Seen="")])[0]) == 2)
case("not needed asks for a reason", len(fq.read([dict(ok, Result="NOT_NEEDED")])[0]) == 1)
case("an unknown result is refused", len(fq.read([dict(ok, Result="fine")])[0]) == 1)
code, said = run("start", "--locales", "de-DE", "--out", TMP / "f.csv")
case("start writes the cases", code == 0 and (TMP / "f.csv").exists(), said)
case("an empty cell stays empty", fq.rows_of(TMP / "f.csv")[0]["Place"] == "")
case("and does not replace them", run("start", "--locales", "de-DE", "--out", TMP / "f.csv")[0] == 2)
case("an unknown part is refused", run("start", "--locales", "de-DE", "--has", "teleport", "--out", TMP / "g.csv")[0] == 2)
case("untested is not fine", run("read", TMP / "f.csv")[0] == 1)
fq.put(TMP / "h.csv", [ok, dict(fail, Goes_To="translation")], fq.HEAD)
code, said = run("read", TMP / "h.csv", "--faults", TMP / "x.csv")
case("wording goes to the check of the language", code == 1 and "wording" in said and len(fq.rows_of(TMP / "x.csv")) == 1, said)
fq.put(TMP / "i.csv", [ok], fq.HEAD)
case("all passed with evidence", run("read", TMP / "i.csv")[0] == 0)
shown = dict(fail, Case="A", Goes_To="build", Cause_Kind="build", Cause_State="CONFIRMED", Cause_Shown_By="listing of the package")
case("a confirmed cause with proof is taken", fq.read([shown])[0] == [] and fq.cause_state(shown) == "CONFIRMED")
case("confirmed without proof is only suspected", fq.cause_state(dict(shown, Cause_Shown_By="")) == "SUSPECTED")
case("an owner alone is no cause", fq.cause_state(fail) == "UNKNOWN")
case("an unknown kind or state is refused", len(fq.read([dict(shown, Cause_Kind="gremlins", Cause_State="sure")])[0]) == 2)
case("a suspicion names what it suspects", len(fq.read([dict(shown, Cause_Kind="", Cause_State="SUSPECTED")])[0]) == 1)
fq.put(TMP / "j.csv", [shown, dict(fail, Case="B", Goes_To="code", Cause_Kind="cache", Cause_State="SUSPECTED"), dict(fail, Case="C", Goes_To="triage", Cause_State="UNKNOWN"), dict(fail, Case="D", Goes_To="")], fq.HEAD)
code, said = run("read", TMP / "j.csv", "--faults", TMP / "y.csv")
case("a fault without a cause is reported and not held back", code == 1 and len(fq.rows_of(TMP / "y.csv")) == 4 and "CONFIRMED 1, SUSPECTED 1, UNKNOWN 2" in said, said)
case("an owner before the cause is named", "to triage until it is: B\n" in said and "go to triage: D\n" in said, said)
fq.put(TMP / "k.csv", [fail], fq.HEAD[:15])
case("a file from before the cause columns is still read", run("read", TMP / "k.csv")[0] == 1)
shutil.rmtree(TMP)
print("\n%s: %d of %d" % ("ALL PASSED" if not bad else "%d FAILED" % bad, n - bad, n))
sys.exit(1 if bad else 0)
