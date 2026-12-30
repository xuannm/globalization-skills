#!/usr/bin/env python3
"""Tests of l10n_guard.py, l10n_evidence.py and what l10n_rounds.py does with them: the best checked version stays. No model is run."""
import json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_evidence as ev
import l10n_guard as g
import l10n_rounds as lr
import project_book as pb

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:700])


I = lambda role="review", severity="Major", category="accuracy", text="wrong": {"role": role, "severity": severity, "category": category, "text": text}
V = lambda i, target, *issues, **k: dict({"id": i, "target": target, "issues": list(issues)}, **k)
C = lambda a, b, ra=None, rb=None, **p: g.choose(a, b, None if ra is None else {a["id"]: ra, b["id"]: rb}, p)

c = C(V("a", "gut"), V("b", "besser"), 2, 1)
case("found better without names, nothing lost: the new one", (c["keep"], c["outcome"]) == ("after", "SELECTED"), c)
c = C(V("a", "gut"), V("b", "anders"), 1, 1)
case("two equal ones: the earlier stays", c["keep"] == "before" and "equal" in c["reason"], c)
c = C(V("a", "gut"), V("b", "neu"))
case("nobody compared: the earlier stays", c["keep"] == "before" and "nobody compared" in c["reason"], c)
c = C(V("a", "steif", I(role="fluency", category="fluency", text="stiff")), V("b", "schön", I(role="semantics", category="condition", text="until is gone")), 2, 1)
case("a smooth text that lost a condition does not win, whatever was preferred", c["keep"] == "before" and "until is gone" in c["reason"], c)
c = C(V("a", "falsch", I(severity="Critical")), V("b", "steif", I(role="fluency", category="fluency")), 1, 2)
case("a hard fault is not made up for by style", c["keep"] == "after", c)
c = C(V("a", "lang", I(role="script", category="fit", text="2 lines")), V("b", "kurz", I(role="semantics", category="object")), 2, 1)
case("room never beats meaning", c["keep"] == "before", c)
c = C(V("a", "gut", I(severity="Minor", category="style")), V("b", "neu", I(severity="Minor", category="style"), I(severity="Minor", category="tone"), I(severity="Minor", category="word")), 2, 1)
case("preferred, but with more small faults: the earlier stays", c["keep"] == "before", c)
c = C(V("a", "gut"), V("b", "neu", I(severity="Preference")), 2, 1)
case("a matter of taste is no fault", c["keep"] == "after", c)
c = C(V("a", "alt", stale="the source has changed"), V("b", "neu", I(severity="Minor")), 1, 2)
case("an earlier version that no longer holds is not brought back", c["keep"] == "after" and "no longer holds" in c["reason"], c)
c = C(V("a", "alt", I(), stale="terms"), V("b", "neu", stale="terms"), 1, 2)
case("neither is one made for other terms taken", c["keep"] == "before", c)
case("a project may prefer the later one on a tie, only if it is cleaner", C(V("a", "x", I(severity="Minor")), V("b", "y"), 1, 1, on_tie="later")["keep"] == "after" and C(V("a", "x"), V("b", "y"), 1, 1, on_tie="later")["keep"] == "before")
n, steps = g.pick([V("a", "eins", I()), V("b", "zwei"), V("c", "drei", I(severity="Critical"))], {"a": 3, "b": 1, "c": 1})
case("among three the best in the middle is kept", n == 1 and [s["keep"] for s in steps] == ["after", "before"], (n, steps))
case("the same words with another full stop are no new version", g.choose(V("a", "Fertig."), V("b", "Fertig"))["outcome"] == "REPEATED")
case("a no-break space where the language wants one is a correction", g.loop(["Pr\u00eat !", "Pr\u00eat\u202f!"]) == "")
case("back to an earlier wording is seen", g.loop(["eins", "zwei", "eins"]).startswith("OSCILLATION") and g.loop(["eins", "eins"]).startswith("REPEATED") and g.loop(["eins", "zwei"]) == "")
case("the same kind of fault again ends the rounds", g.loop([], [[I(category="condition")], [I(category="condition", text="still")]]).startswith("NO_IMPROVEMENT") and g.loop([], [[I(category="condition")], [I(category="tone")]]) == "")
case("won and lost are told apart", g.differ([I(category="tone"), I(category="number")], [I(category="number"), I(category="negation")]) == {"resolved": ["review tone: wrong"], "new": ["review negation: wrong"], "unchanged": ["review number: wrong"]})

# ---- a whole run
lr.put(TMP / "c.csv", [{"Key": "a", "Source_Text": "Keep below < 5 °C until opened", "Source_Locale": "en", "Role": "message", "Risk": "2"}, {"Key": "b", "Source_Text": "The tool is back again", "Source_Locale": "en", "Role": "message", "Risk": "3"}, {"Key": "b2", "Source_Text": "The tool is back again", "Source_Locale": "en", "Role": "message", "Risk": "3"}, {"Key": "b3", "Source_Text": "The tool is back again", "Source_Locale": "en", "Role": "title", "Risk": "3"}], ["Key", "Source_Text", "Source_Locale", "Role", "Risk"])


def fill(name, rows, session, run="run", method="SAME_MODEL_ISOLATED"):
    lr.put(TMP / run / name / lr.load(TMP / run)["folders"][name]["returns"], rows, list(dict.fromkeys(k for r in rows for k in r)))
    (TMP / run / name / "who.json").write_text(json.dumps({"method": method, "model": "one", "session": session}))


given = lambda name, run="run": lr.rows_of(TMP / run / name / "input.csv")
ok = lambda name, run="run", **k: [dict({"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Reason": "", "Back": "b", "Class": ""}, **k) for x in given(name, run)]
lr.main(["start", str(TMP / "c.csv"), "--locale", "de-DE", "--out", str(TMP / "run"), "--mode", "adaptive"])
case("the same words at the same kind of place are translated once, at another place again", [x["Key"] for x in given("r1/translate-a")] == ["a", "b", "b3"], given("r1/translate-a"))
fill("r1/translate-a", [{"Key": "a", "Target": "Bis zum Öffnen unter 5 °C lagern", "Note": ""}, {"Key": "b", "Target": "Das Werkzeug ist wieder da", "Note": ""}, {"Key": "b3", "Target": "Werkzeug zurück", "Note": ""}], "t")
lr.step(TMP / "run")
F = lr.load(TMP / "run")["folders"]
case("a plain text is spared the back translation, a text with a limit is compared in meaning", "r1/back" not in F and len(given("r1/semantics")) == 1 and "r1/fluency" in F, F)
fill("r1/review", ok("r1/review"), "r")
fill("r1/semantics", ok("r1/semantics"), "s")
fl = ok("r1/fluency")
for x, y in zip(fl, given("r1/fluency")):
    if "Bis zum" in y["Text"] or "wieder da" in y["Text"]:
        x.update(Verdict="FAIL", Severity="Minor", Class="DEFECT", Reason="a little stiff", Better="Bis zum Öffnen kühl lagern")
    if "zurück" in y["Text"]:
        x.update(Verdict="FAIL", Severity="Minor", Class="TASTE", Reason="I would write it otherwise")
fill("r1/fluency", fl, "f")
lr.step(TMP / "run")
case("taste sends nothing to repair, a defect does", [x["Key"] for x in given("r2/repair")] == ["a", "b"], given("r2/repair"))
fill("r2/repair", [{"Key": "a", "Target": "Bis zum Öffnen kühl lagern (5 °C)", "Note": ""}, {"Key": "b", "Target": "Das Werkzeug ist wieder da.", "Note": ""}], "p")
msg = lr.step(TMP / "run")
cmp_ = given("r2/compare")
case("a repeated wording is not checked again, a new one is compared without names", {x["Key"] for x in cmp_} == {"a"} and len(cmp_) == 2 and "repair" not in (TMP / "run/r2/compare/task.md").read_text(), (msg, cmp_))
case("no folder says which version is new", lr.leaks(TMP / "run") == [], lr.leaks(TMP / "run"))
for n in ("review", "fluency", "semantics", "back"):
    if "r2/" + n in lr.load(TMP / "run")["folders"]:
        fill("r2/" + n, ok("r2/" + n), n)
new = next(x["ID"] for x in cmp_ if "kühl" in x["Text"])
bare = [{k: v for k, v in x.items()} for x in ok("r2/compare")]
fill("r2/compare", bare, "c")
try:
    lr.step(TMP / "run")
    said = "went on"
except ValueError as err:
    said = str(err)
case("a comparison without a rank is none", "no Rank" in said, said)
fill("r2/compare", ok("r2/compare", Rank="1"), "c")
for x in (rows := ok("r2/compare")):
    x["Rank"] = "1" if x["ID"] == new else "2"
fill("r2/compare", rows, "c")
lr.step(TMP / "run")
if "r2/semantics" in lr.load(TMP / "run")["folders"] and not (TMP / "run/r2/semantics/semantics.csv").exists():
    fill("r2/semantics", ok("r2/semantics"), "s2")
r = lr.close(TMP / "run")
end = {x["Key"]: x for x in lr.rows_of(TMP / "run/translations.csv")}
case("everybody liked the correction, the script sees the lost limit: the earlier words stay", end["a"]["Target"] == "Bis zum Öffnen unter 5 °C lagern" and end["a"]["Target_Status"] == "AI_CHECKED", end["a"])
case("a twin gets the words of its leader", end["b2"]["Target"] == end["b"]["Target"] and end["b2"]["Target_Status"] == end["b"]["Target_Status"])
h = lr.rows_of(TMP / "run/history.csv")
case("the history says what was lost and what was kept", any(x["Key"] == "a" and x["Kept"] == "before" and "relation" in x["New_Fault"] for x in h) and any("REPEATED" in x["Checked_Again"] for x in h), h)
book = json.loads((TMP / "run/candidates.json").read_text())
case("every version is on record and holds together", g.check(book) == [] and {c["Disposition"] for c in book["candidates"]} == {"SELECTED", "ROLLED_BACK", "REPEATED"}, (g.check(book), [(c["Target"], c["Disposition"]) for c in book["candidates"]]))
case("the work is counted against checking all in full", r["work"]["first_round"] < r["work"]["first_round_if_all_were_high"] and r["kept_earlier"] == 2, r)
for what, change in (("format", lambda b: b.update(format="x")), ("parent", lambda b: b["candidates"][-1].update(Parent_ID="C9")), ("two selected", lambda b: [c.update(Disposition="SELECTED") for c in b["candidates"]]), ("field", lambda b: b["candidates"][0].pop("Why")), ("selected with a fault", lambda b: next(c for c in b["candidates"] if c["Disposition"] == "SELECTED").update(Meaning="FAIL"))):
    b = json.loads(json.dumps(book))
    change(b)
    case("a history with a broken %s is refused" % what, g.check(b) != [])
row = next(x for x in lr.rows_of(TMP / "c.csv") if x["Key"] == "a")
S = {"project": "", "locale": "de-DE", "source": "en"}
v, why = g.restore(book, "a", lr.stamps(S, row))
case("the last checked version can be brought back", v and v["Target"] == "Bis zum Öffnen unter 5 °C lagern", (v, why))
v, why = g.restore(book, "a", lr.stamps(S, dict(row, Source_Text="Keep below < 8 °C until opened")))
case("not when the source has changed", v is None and "another source" in why, why)
v, why = g.restore(book, "a", lr.stamps(S, dict(row, Condition="only in summer")))
case("nor when the context has", v is None and "context" in why, why)
rows, changed = lr.recheck(TMP / "run/translations.csv", [TMP / "run"], TMP / "c.csv")
case("nothing changed: every status stays", changed == [], changed)
lr.put(TMP / "c2.csv", [dict(row, Source_Text="Keep below < 8 °C until opened")] + [x for x in lr.rows_of(TMP / "c.csv") if x["Key"] != "a"], list(row))
rows, changed = lr.recheck(TMP / "run/translations.csv", [TMP / "run"], TMP / "c2.csv")
case("a changed source takes the status back", [(c[0], c[3]) for c in changed] == [("a", "made for another source")], changed)

# ---- what a project asks for
def book_of(name, more, terms=()):
    pb.write_book(TMP / name, [{"name": "Project", "rows": [["Field", "Value"], ["Project ID", "tools"], ["Source locale", "en"]] + more, "head": 1}, {"name": "Terms", "rows": [["Term", "Locale", "Target", "Status", "Locked"]] + list(terms), "head": 1}])
    return str(TMP / name)


p = book_of("full.xlsx", [["Assurance", "full"], ["Correction rounds", "3"], ["Another model must check", "yes"]])
case("the project's wishes are read", lr.settings(p) == {"assurance": "full", "rounds": 3, "other_model": True}, lr.settings(p))
run = lr.start(TMP / "c.csv", "de-DE", TMP / "full", p, "adaptive")
case("full means full, for the plainest text too", all("second" in lr.wants(run, x) and "back" in lr.wants(run, x) for x in lr.rows_of(TMP / "c.csv")))
try:
    lr.settings(book_of("odd.xlsx", [["Least check", "a lot"]]))
    said = "taken"
except ValueError as err:
    said = str(err)
case("a wish nobody understands is refused, not granted in silence", "not understood" in said, said)
lr.put(TMP / "tm.csv", [{"Source_Text": "The tool is back again", "Target": "Werkzeug ist zurück", "Locale": "de-DE", "Source_Locale": "en", "Role": "message", "Project": "tools", "Approval_Level": "APPROVED", "Approved_By": "Invented Person", "Status": "APPROVED"}, {"Source_Text": "Keep below < 5 °C until opened", "Target": "Unter 5 °C", "Locale": "de-DE", "Source_Locale": "en", "Role": "message", "Project": "other", "Approval_Level": "APPROVED", "Approved_By": "X", "Status": "APPROVED"}], ["Source_Text", "Target", "Locale", "Source_Locale", "Role", "Project", "Approval_Level", "Approved_By", "Status"])
p = book_of("mem.xlsx", [])
run = lr.start(TMP / "c.csv", "de-DE", TMP / "mem", p, "adaptive", memory=str(TMP / "tm.csv"))
case("approved words of this project are used again, those of another never", set(run["reused"]) == {"b", "b2"} and [x["Key"] for x in given("r1/translate-a", "mem")] == ["a", "b3"], run["reused"])
p = book_of("mem2.xlsx", [], [["tool", "de-DE", "Gerät", "APPROVED", "yes"]])
run = lr.start(TMP / "c.csv", "de-DE", TMP / "mem2", p, "adaptive", memory=str(TMP / "tm.csv"))
case("not when a locked term says something else now", not run["reused"], run["reused"])

lr.main(["start", str(TMP / "c.csv"), "--locale", "fr-FR", "--out", str(TMP / "fr"), "--mode", "adaptive"])
fill("r1/translate-a", [{"Key": k, "Target": "C'est pr\u00eat !", "Note": ""} for k in ("a", "b", "b3")], "t", "fr")
case("spaces a language sets are set by the script, no reviewer has to find them", lr.candidates(TMP / "fr", lr.load(TMP / "fr"), 1)[0][0]["Target"] == "C'est pr\u00eat\u202f!")

# ---- evidence joined to the texts
E = [{"Evidence_ID": "R1", "Kind": "REQUIREMENT", "Question": "BEHAVIOUR", "Subject": "what Hold does", "Claim": "keeps the car standing", "Status": "APPROVED", "Feature": "climb"}, {"Evidence_ID": "D1", "Kind": "SCREEN_TEXT", "Question": "BEHAVIOUR", "Subject": "what Hold does", "Claim": "holds the call", "Feature": "climb"}, {"Evidence_ID": "T1", "Kind": "TERM", "Question": "WORDING", "Subject": "Loan", "Claim": "Ausleihe", "Status": "APPROVED", "Screen": "Loans"}, {"Evidence_ID": "T2", "Kind": "TERM", "Question": "WORDING", "Subject": "Loan", "Claim": "Leihe", "Status": "APPROVED", "Screen": "Loans"}, {"Evidence_ID": "X1", "Kind": "REQUIREMENT", "Question": "BEHAVIOUR", "Subject": "colour of the van", "Claim": "blue", "Status": "APPROVED"}]
ctx, notes = ev.join(E, [{"Key": "h", "Source_Text": "Hold", "Feature": "climb"}, {"Key": "l", "Source_Text": "Loan", "Screen": "Loans"}, {"Key": "o", "Source_Text": "OK", "Screen": "Start"}], "2027-01-01")
by = {x["Key"]: x for x in ctx}
case("what holds goes into the record with its source, and the contradiction is listed", "keeps the car standing [R1, confirmed]" in by["h"]["Condition"] and any(n["Key"] == "h" and "D1" in n["Against"] for n in notes), (by["h"], notes))
case("an open question holds back its text only", by["l"]["Context_Status"] == "HOLD" and "T1 says Ausleihe" in by["l"]["Question"] and not by["o"].get("Context_Status"), by["l"])
case("what names no place distracts nobody", "van" not in str(ctx))

shutil.rmtree(TMP)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
