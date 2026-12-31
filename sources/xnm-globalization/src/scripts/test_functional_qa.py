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
case("and does not replace them", run("start", "--locales", "de-DE", "--out", TMP / "f.csv")[0] == 2)
case("an unknown part is refused", run("start", "--locales", "de-DE", "--has", "teleport", "--out", TMP / "g.csv")[0] == 2)
case("untested is not fine", run("read", TMP / "f.csv")[0] == 1)
fq.put(TMP / "h.csv", [ok, dict(fail, Goes_To="translation")], fq.HEAD)
code, said = run("read", TMP / "h.csv", "--faults", TMP / "x.csv")
case("wording goes to the check of the language", code == 1 and "wording" in said and len(fq.rows_of(TMP / "x.csv")) == 1, said)
fq.put(TMP / "i.csv", [ok], fq.HEAD)
case("all passed with evidence", run("read", TMP / "i.csv")[0] == 0)
shutil.rmtree(TMP)
print("\n%s: %d of %d" % ("ALL PASSED" if not bad else "%d FAILED" % bad, n - bad, n))
sys.exit(1 if bad else 0)
