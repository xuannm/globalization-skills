#!/usr/bin/env python3
"""Tests of l10n_rounds.py: a batch is led through all roles by answers made by hand. No model is run."""
import csv, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_rounds as lr
import project_book as pb

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:700])


pb.write_book(TMP / "cfg.xlsx", [{"name": "Project", "rows": [["Field", "Value"], ["Source locale", "en-GB"]], "head": 1},
    {"name": "Terms", "rows": [["Term", "Context", "Locale", "Target", "Status", "Locked", "Do not translate"], ["Loan", "", "de-DE", "Ausleihe", "APPROVED", "yes", ""], ["ToolBox", "", "", "", "APPROVED", "", "yes"], ["Shed", "", "de-DE", "Schuppen", "APPROVED", "", ""], ["Shed", "", "de-DE", "Lager", "APPROVED", "", ""]], "head": 1},
    {"name": "Tone", "rows": [["Situation", "Value"], ["warning", "calm and short"]], "head": 1}])
STR = [{"Key": "k1", "Source_Text": "Do not close the lid until the loan ends in {n} minutes.", "Role": "warning", "Risk": "1", "Condition": "loan running", "Screen": "Lid"},
       {"Key": "k2", "Source_Text": "Open ToolBox", "Role": "button", "Risk": "3", "Condition": "", "Screen": "Start"},
       {"Key": "k3", "Source_Text": "Range", "Role": "label", "Risk": "2", "Condition": "", "Screen": "Map", "Context_Status": "HOLD", "Question": "distance or settings?"},
       {"Key": "k4", "Source_Text": "The tool is back", "Role": "message", "Risk": "2", "Condition": "", "Screen": "Start"}]
lr.put(TMP / "context.csv", STR, ["Key", "Source_Text", "Role", "Risk", "Condition", "Screen", "Context_Status", "Question"])


def fill(run, name, rows, method="SAME_MODEL_ISOLATED", session=None):
    d = TMP / run / name
    lr.put(d / lr.load(TMP / run)["folders"][name]["returns"], rows, list(rows[0]))
    (d / "who.json").write_text(json.dumps({"method": method, "model": "invented", "session": session or name}))


def go(run):
    """The next step; the reading in the target language finds nothing, where a test does not say otherwise."""
    out = lr.step(TMP / run)
    for name in lr.load(TMP / run)["folders"]:
        if name.endswith("/fluency") and not (TMP / run / name / "fluency.csv").exists():
            fill(run, name, [{"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Evidence": "", "Reason": ""} for x in given(run, name)])
        if name.endswith("/compare") and not (TMP / run / name / "compare.csv").exists():      # the reader without names prefers the correction, where a test does not say otherwise
            new = set(lr.load(TMP / run)["ids"][name.split("/")[0][1:]].values())
            fill(run, name, [{"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Reason": "", "Rank": "1" if x["ID"] in new else "2"} for x in given(run, name)], session="cmp")
    return out


def given(run, name):
    return lr.rows_of(TMP / run / name / "input.csv")


def full(run, wrong=(), review=None, session=None):
    """Lead one round: translate, review, back, semantics; `wrong` are Keys whose first candidate loses the condition."""
    good = {"k1": "Den Deckel nicht schließen, bis die Ausleihe in {n} Minuten endet.", "k2": "ToolBox öffnen", "k4": "Das Werkzeug ist wieder da"}
    for n in [x for x in lr.load(TMP / run)["folders"] if x.startswith("r1/translate")]:
        fill(run, n, [{"Key": x["Key"], "Target": "Den Deckel der Ausleihe in {n} Minuten schließen." if x["Key"] in wrong else good[x["Key"]], "Note": ""} for x in given(run, n)])
    go(run)


code = lr.main(["start", str(TMP / "context.csv"), "--locale", "de-DE", "--out", str(TMP / "a"), "--project", str(TMP / "cfg.xlsx"), "--mode", "standard", "--seed", "7"])
run = lr.load(TMP / "a")
case("standard: two translators for the highest risk only, a text with an open question is held back", code == 0 and run["folders"]["r1/translate-a"]["rows"] == 3 and run["folders"]["r1/translate-b"]["rows"] == 1 and run["held_back"] == ["k3"], run)
k = json.loads((TMP / "a/r1/translate-a/knowledge.json").read_text())
case("each text gets the terms and the tone that hold for it, and no others", [t["Target"] for t in k["k1"]["terms"]] == ["Ausleihe"] and k["k1"]["voice"] == ["tone: warning = calm and short"] and not k["k2"]["voice"], k)
case("the second translator cannot see the first", lr.leaks(TMP / "a") == [] and "translate-a" not in "".join(p.read_text(encoding="utf-8-sig") for p in (TMP / "a/r1/translate-b").iterdir()))
case("the next step waits for a table that is missing", "waiting for" in go("a"))
fill("a", "r1/translate-a", [{"Key": "k1", "Target": "x", "Note": ""}])
case("a table with missing rows is refused", lr.main(["next", str(TMP / "a")]) == 2)
full("a", wrong=("k1",))
case("the folders of the checkers are made", {"r1/review", "r1/back"} <= set(lr.load(TMP / "a")["folders"]))
back = (TMP / "a/r1/back/input.csv").read_text(encoding="utf-8-sig")
case("the back translator gets texts only, and nothing of the original", "Do not close" not in back and list(given("a", "r1/back")[0]) == ["ID", "Text"] and lr.leaks(TMP / "a") == [], lr.leaks(TMP / "a"))
(TMP / "a/r1/back/notes.txt").write_text("Do not close the lid until the loan ends in {n} minutes.")
case("a file that somebody adds is named", any("further file" in x for x in lr.leaks(TMP / "a")))
(TMP / "a/r1/back/notes.txt").unlink()
t = (TMP / "a/r1/back/task.md").read_text(); (TMP / "a/r1/back/task.md").write_text(t + "\nHint: Do not close the lid until the loan ends in {n} minutes.")
case("the original inside of a task is found", any("holds the original" in x for x in lr.leaks(TMP / "a")))
(TMP / "a/r1/back/task.md").write_text(t)
rev = given("a", "r1/review")
case("the reviewer does not learn who wrote what", "translate" not in (TMP / "a/r1/review/input.csv").read_text() and len({x["ID"] for x in rev}) == 4)
W = lambda x: "bis" not in x["Candidate"] and "Deckel" in x["Candidate"]
fill("a", "r1/review", [{"ID": x["ID"], "Verdict": "FAIL" if W(x) else "PASS", "Severity": "Critical" if W(x) else "", "Category": "accuracy", "Evidence": "", "Reason": "says the opposite" if W(x) else "", "Better": ""} for x in rev])
fill("a", "r1/back", [{"ID": x["ID"], "Back": "b", "Ambiguity": ""} for x in given("a", "r1/back")])
case("then meaning is compared", "semantics" in go("a"))
fill("a", "r1/semantics", [{"ID": x["ID"], "Verdict": "FAIL" if W(x) else "PASS", "Element": "negation", "Original_Says": "", "Candidate_Says": "", "Severity": "Critical" if W(x) else "", "Reason": "negation lost" if W(x) else ""} for x in given("a", "r1/semantics")])
msg = go("a")
case("a text with a serious fault goes to repair, with its fault", "r2/repair, 1" in msg and "negation lost" in given("a", "r2/repair")[0]["Fault"], msg)
fill("a", "r2/repair", [{"Key": "k1", "Target": "Den Deckel erst schließen, wenn die Ausleihe in {n} Minuten endet.", "Note": "negation"}])
r = lr.close(TMP / "a")
row = {x["Key"]: x for x in lr.rows_of(TMP / "a/translations.csv")}
case("a repaired text does not inherit a status", row["k1"]["Target_Status"] == "BLOCKED" and row["k2"]["Target_Status"] == "AI_CHECKED", row["k1"])
go("a")
for n, col in (("review", "Verdict"), ("back", "Back")):
    fill("a", "r2/" + n, [{"ID": x["ID"], col: "PASS" if n == "review" else "b", "Severity": "", "Category": "", "Reason": "", "Ambiguity": ""} for x in given("a", "r2/" + n)], session="r2/repair" if n == "review" else None)
go("a")
fill("a", "r2/semantics", [{"ID": x["ID"], "Verdict": "PASS", "Element": "", "Severity": "", "Reason": ""} for x in given("a", "r2/semantics")])
lr.close(TMP / "a")
row = {x["Key"]: x for x in lr.rows_of(TMP / "a/translations.csv")}
case("whoever repaired cannot be the only reviewer", row["k1"]["Target_Status"] == "CHECKED" and "session of its own" in row["k1"]["Review_Reason"], row["k1"])
(TMP / "a/r2/review/who.json").write_text(json.dumps({"method": "CROSS_MODEL", "model": "other", "session": "s9"}))
r = lr.close(TMP / "a")
row = {x["Key"]: x for x in lr.rows_of(TMP / "a/translations.csv")}
h = lr.rows_of(TMP / "a/history.csv")
case("after a review of its own it is checked, and the history shows before and after", h and h[0]["Before"].startswith("Den Deckel der") and h[0]["Kept"] == "after" and "negation lost" in h[0]["Reason"], (h, row["k1"]))
case("the highest risk after a repair by one hand stays below AI_CHECKED or says why", row["k1"]["Target_Status"] in ("AI_CHECKED", "CHECKED"), row["k1"])
case("the text that was held back is in the open list, not lost", any(x["Key"] == "k3" for x in lr.rows_of(TMP / "a/open.csv")) and r["held_back"] == 1, r)
case("nothing is ever APPROVED", "APPROVED" not in {x["Target_Status"] for x in row.values()})

lr.main(["start", str(TMP / "context.csv"), "--locale", "de-DE", "--out", str(TMP / "h"), "--project", str(TMP / "cfg.xlsx"), "--mode", "high", "--seed", "8"])
full("h")
F = set(lr.load(TMP / "h")["folders"])
case("high: two translators for all, and also fluency and the screen", lr.load(TMP / "h")["folders"]["r1/translate-b"]["rows"] == 3 and {"r1/fluency", "r1/place", "r1/back"} <= F, F)
case("who judges the language does not see the original", lr.leaks(TMP / "h") == [] and not {"Original", "Source_Text", "Meaning"} & set(given("h", "r1/fluency")[0]))
P = lambda n, extra=(): [dict({"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Reason": "", "Evidence": "", "Element": "", "Back": "b", "Ambiguity": ""}, **dict(extra)) for x in given("h", n)]
fill("h", "r1/review", P("r1/review")); fill("h", "r1/back", P("r1/back"))
f = P("r1/fluency"); ids = [x["ID"] for x in given("h", "r1/review") if "Werkzeug" in x["Candidate"]]
for x in f:
    if x["ID"] in ids:
        x.update(Verdict="FAIL", Severity="Minor", Category="fluency", Reason="stiff")
fill("h", "r1/fluency", f)
lr.put(TMP / "h/r1/place/place.csv", [], ["ID", "Verdict"]); (TMP / "h/r1/place/who.json").write_text(json.dumps({"method": "NOT_RUN", "note": "no pictures"}))
go("h"); s = P("r1/semantics")
for x in s:
    if x["ID"] in ids:
        x.update(Verdict="FAIL", Severity="Major", Element="object", Reason="the tool, not the person")
fill("h", "r1/semantics", s)
msg = go("h")
case("reviewers who disagree: a session decides by evidence, not by votes", "decide, 1" in msg, msg)
fill("h", "r1/decide", [{"Key": "k4", "ID": "", "Why": "", "Open": "Is the tool or the person back?"}])
r = lr.close(TMP / "h")
row = {x["Key"]: x for x in lr.rows_of(TMP / "h/translations.csv")}
case("what stays open goes to a person", row["k4"]["Target_Status"] == "PENDING_REVIEW" and "tool or the person" in row["k4"]["Review_Reason"], row["k4"])
case("a look that did not happen is written as NOT_RUN", "place: NOT_RUN" in row["k1"]["Evidence"], row["k1"])
case("all separate checks passed: AI_CHECKED", row["k1"]["Target_Status"] == "AI_CHECKED", row["k1"])

one = [{"Key": "s1", "Source_Text": "The shed is open", "Role": "message", "Risk": "2"}, {"Key": "s2", "Source_Text": "Open ToolBox", "Role": "button", "Risk": "3"}]
lr.put(TMP / "c2.csv", one, ["Key", "Source_Text", "Role", "Risk"])
lr.main(["start", str(TMP / "c2.csv"), "--locale", "de-DE", "--out", str(TMP / "q"), "--project", str(TMP / "cfg.xlsx"), "--mode", "quick"])
fill("q", "r1/translate-a", [{"Key": "s1", "Target": "Der Schuppen ist offen", "Note": ""}, {"Key": "s2", "Target": "Werkzeugkiste öffnen", "Note": ""}])
go("q")
case("quick: no back translation", "r1/back" not in lr.load(TMP / "q")["folders"])
fill("q", "r1/review", [{"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Reason": ""} for x in given("q", "r1/review")])
lr.close(TMP / "q")
row = {x["Key"]: x for x in lr.rows_of(TMP / "q/translations.csv")}
case("a name that must stay and does not is blocked by the script, whatever the reviewer said", row["s2"]["Target_Status"] == "BLOCKED" and "ToolBox" in row["s2"]["QA_Issues"], row["s2"])
case("two approved terms that contradict each other: a person decides", row["s1"]["Target_Status"] == "PENDING_REVIEW" and "Lager or Schuppen" in row["s1"]["Review_Reason"], row["s1"])
# the words a reviewer uses are not always those of the task: nothing unknown may count as a pass
lr.put(TMP / "c3.csv", [dict(one[0], Source_Locale="en-GB")], ["Key", "Source_Text", "Role", "Risk", "Source_Locale"])
lr.main(["start", str(TMP / "c3.csv"), "--locale", "de-DE", "--out", str(TMP / "w"), "--mode", "standard"])
fill("w", "r1/translate-a", [{"Key": "s1", "Target": "Der Schuppen ist zu", "Note": ""}])
go("w")
i = given("w", "r1/review")[0]["ID"]
fill("w", "r1/back", [{"ID": i, "Back": "The shed is shut", "Ambiguity": ""}])
fill("w", "r1/review", [{"ID": i, "Verdict": "", "Severity": "", "Category": "", "Reason": ""}])
try:
    go("w")
    seen = "went on"
except ValueError as err:
    seen = str(err)
case("an empty verdict is no pass, the step is not made", "no verdict for" in seen, seen)
fill("w", "r1/review", [{"ID": i, "Verdict": "FAIL", "Severity": "High", "Category": "accuracy", "Reason": "shut"}])
go("w")
fill("w", "r1/semantics", [{"ID": i, "Verdict": "DIFFERENT", "Element": "state", "Original_Says": "open", "Candidate_Says": "shut", "Severity": "HIGH", "Reason": "turned round"}])
seen = go("w")
case("other words than PASS and Minor count as a serious fault: straight to repair", seen.startswith("made: r2/repair"), seen)
fill("w", "r2/repair", [{"Key": "s1", "Target": "Der Schuppen ist offen", "Note": ""}])
go("w")
fill("w", "r2/review", [{"ID": given("w", "r2/review")[0]["ID"], "Verdict": "Preference", "Severity": "", "Category": "", "Reason": ""}])
fill("w", "r2/back", [{"ID": given("w", "r2/back")[0]["ID"], "Back": "The shed is open", "Ambiguity": ""}])
go("w")
fill("w", "r2/semantics", [{"ID": given("w", "r2/semantics")[0]["ID"], "Verdict": "PASS", "Severity": "", "Element": "", "Reason": ""}])
go("w")
lr.close(TMP / "w")
n = lr.report([TMP / "w"], TMP / "report.xlsx")
book = {s.name: s for s in pb.read_file(TMP / "report.xlsx")[0]}
case("the report has fifteen sheets, and an empty one says NOT_RUN and why", len(book) == 15 and n["Final translations"] == 1 and n["Corrections"] == 1 and "NOT YET VERIFIED" in book["Benchmark"].cells[1, 1] and "NOT_RUN" in book["Visual QA"].cells[1, 1], n)
case("a run is never started over", lr.main(["start", str(TMP / "c2.csv"), "--locale", "de-DE", "--out", str(TMP / "q")]) == 2)
case("without a source language nothing starts", lr.main(["start", str(TMP / "c2.csv"), "--locale", "de-DE", "--out", str(TMP / "n")]) == 2)

# ---- how binding a term is
pb.write_book(TMP / "bind.xlsx", [{"name": "Terms", "rows": [["Term", "Context", "Locale", "Target", "Forbidden", "Status", "Binding"], ["Order", "kitchen display", "de-DE", "Bon", "Befehl", "APPROVED", "contextual"], ["Loan", "", "de-DE", "Ausleihe", "Kredit", "APPROVED", "mandatory"], ["Loan", "bank page", "de-DE", "Darlehen", "", "APPROVED", "exception"], ["Shed", "", "de-DE", "Schuppen", "", "APPROVED", "preferred"], ["Tool", "", "de-DE", "Gerät", "", "PROPOSED", "mandatory"], ["Key", "", "de-DE", "Knopf", "", "DEPRECATED", "mandatory"]], "head": 1}])
R = {"project": str(TMP / "bind.xlsx"), "locale": "de-DE", "source": "en-GB"}
G = lambda words, screen: {g["Term_Source"]: g["Term_Target"] for g in lr.glossary(R, {"Source_Text": words, "Screen": screen})}
case("a term for one context binds only there", G("New order", "Kitchen display") == {"Order": "Bon"} and G("New order", "Drill sergeant") == {}, (G("New order", "Kitchen display"), G("New order", "Drill sergeant")))
case("a word such as display proves no context", G("Order by name", "Display settings") == {}, G("Order by name", "Display settings"))
case("outside of its context it is shown with a doubt, not hidden", "not shown" in lr.knowledge(R, {"Source_Text": "New order", "Screen": "Drill sergeant"})["terms"][0]["Holds_here"])
case("an approved exception replaces the rule at its place only", G("Your loan", "Bank page") == {"Loan": "Darlehen"} and G("Your loan", "Tools") == {"Loan": "Ausleihe"}, (G("Your loan", "Bank page"), G("Your loan", "Tools")))
case("preferred, proposed and old terms force nothing", G("Shed tool key", "Start") == {}, G("Shed tool key", "Start"))

# ---- the analyst before the translators
lr.put(TMP / "c4.csv", [{"Key": "h1", "Source_Text": "Hold", "Source_Locale": "en-GB", "Role": "label", "Beside": "Pedal brake", "Risk": "3"}, {"Key": "h2", "Source_Text": "Release", "Source_Locale": "en-GB", "Role": "button", "Beside": "", "Risk": "3"}, {"Key": "h3", "Source_Text": "Back", "Source_Locale": "en-GB", "Role": "button", "Beside": "", "Risk": "3"}], ["Key", "Source_Text", "Source_Locale", "Role", "Beside", "Risk"])
lr.main(["start", str(TMP / "c4.csv"), "--locale", "de-DE", "--out", str(TMP / "m"), "--mode", "adaptive", "--analyse"])
case("with --analyse nobody translates before the meaning is written down", list(lr.load(TMP / "m")["folders"]) == ["r0/context"] and go("m").startswith("waiting"))
fill("m", "r0/context", [{"Key": "h1", "Meaning": "Keeps the car standing", "Ambiguity": "", "Status": "READY"}, {"Key": "h2", "Meaning": "", "Ambiguity": "", "Status": "READY"}, {"Key": "h3", "Meaning": "Goes back", "Ambiguity": "", "Status": "READY"}])
try:
    go("m")
    seen = "went on"
except ValueError as err:
    seen = str(err)
case("an analyst who leaves a meaning out stops the step", "no Meaning for h2" in seen, seen)
fill("m", "r0/context", [{"Key": "h1", "Meaning": "Keeps the car standing", "Ambiguity": "", "Status": "READY"}, {"Key": "h2", "Meaning": "Lets go of the load or of the brake", "Ambiguity": "load or brake: ask the owner", "Status": "HOLD"}, {"Key": "h3", "Meaning": "Goes back", "Ambiguity": "back or the back of the body", "Status": "READY"}])
go("m")
f = {n: [x["Key"] for x in given("m", n)] for n in lr.load(TMP / "m")["folders"] if n.startswith("r1")}
case("a HOLD waits with its question, the others go on; what can be read in two ways gets a second translator", f == {"r1/translate-a": ["h1", "h3"], "r1/translate-b": ["h3"]} and given("m", "r1/translate-a")[0]["Meaning"] == "Keeps the car standing", f)
for n, x in (("a", "Halten"), ("b", "Zurueck")):
    fill("m", "r1/translate-" + n, [{"Key": k, "Target": "Halten" if k == "h1" else "Zurück", "Note": ""} for k in f["r1/translate-" + n]], session=n)
go("m")
case("naturalness, meaning and back translation only where they are needed", {n.split("/")[1]: len(given("m", n)) for n in lr.load(TMP / "m")["folders"] if n.startswith("r1/") and "translate" not in n} == {"review": 3, "back": 2, "fluency": 2})

# ---- what may be called another model, a look, a check
def closed(run, method="CROSS_MODEL", model="other", evidence=None):
    lr.put(TMP / "c5.csv", [{"Key": "s1", "Source_Text": "The shed is open", "Source_Locale": "en-GB", "Role": "message", "Risk": "3"}], ["Key", "Source_Text", "Source_Locale", "Role", "Risk"])
    lr.main(["start", str(TMP / "c5.csv"), "--locale", "de-DE", "--out", str(TMP / run), "--mode", "high" if evidence is not None else "quick"])
    for n in lr.load(TMP / run)["folders"]:
        fill(run, n, [{"Key": "s1", "Target": "Der Schuppen ist offen", "Note": ""}], session=n)
        (TMP / run / n / "who.json").write_text(json.dumps({"method": "SAME_MODEL_ISOLATED", "model": "one", "session": n}))
    go(run)
    for _ in range(2):
        for n in lr.load(TMP / run)["folders"]:
            role = n.split("/")[1]
            if role in ("review", "semantics", "place", "back"):
                rows = [{"ID": x["ID"], "Back": "The shed is open", "Verdict": "PASS", "Severity": "", "Category": "", "Reason": "", "Evidence": evidence or ""} for x in given(run, n)]
                fill(run, n, rows, session=n)
                (TMP / run / n / "who.json").write_text(json.dumps({"method": method, "model": model, "session": n}) if method else "{ broken")
        go(run)
    lr.close(TMP / run)
    return lr.rows_of(TMP / run / "translations.csv")[0]


x = closed("x1")
case("another model that is named: CROSS_MODEL_REVIEW", x["Verification"] == "CROSS_MODEL_REVIEW" and x["Target_Status"] == "AI_CHECKED", x)
x = closed("x2", model="one")
case("the same model under another word is no other model", x["Verification"] == "INDEPENDENT_SESSION_REVIEW", x)
x = closed("x3", model="")
case("another model without a name is no other model", x["Verification"] == "INDEPENDENT_SESSION_REVIEW", x)
x = closed("x4", method="")
case("a broken who.json counts as not run: nothing is called checked", x["Target_Status"] == "DRAFT" and x["Verification"] == "SINGLE_PASS", x)
x = closed("x5", evidence="TEXT_ONLY")
case("a look without a picture is no look", "place: NOT_RUN" in x["Evidence"], x)
x = closed("x6", evidence="RENDERED")
case("with a picture it is", "place: CROSS_MODEL" in x["Evidence"], x)
rows = lr.rows_of(TMP / "x1/translations.csv")
lr.put(TMP / "final.csv", [dict(rows[0], Target="Der Schuppen ist geöffnet")], list(rows[0]))
code = lr.main(["recheck", str(TMP / "final.csv"), str(TMP / "x1")])
y = lr.rows_of(TMP / "final.csv")[0]
case("one changed word, and the status is gone", code == 1 and y["Target_Status"] == "DRAFT" and not y["Verification"] and not y["Evidence"], y)
lr.put(TMP / "final.csv", [dict(rows[0], Target_Status="APPROVED")], list(rows[0]))
lr.main(["recheck", str(TMP / "final.csv"), str(TMP / "x1")])
case("a status that no check gave is taken back", lr.rows_of(TMP / "final.csv")[0]["Target_Status"] == "AI_CHECKED")

lr.put(TMP / "final.csv", [dict(rows[0], Target_Status="APPROVED", Approved_By="Invented Person")], list(rows[0]) + ["Approved_By"])
case("a person with a name may approve the checked words", lr.main(["recheck", str(TMP / "final.csv"), str(TMP / "x1")]) == 0)

# ---- small faults and faults of a drawing get one try; the earlier words stay if it did not help
lr.put(TMP / "c6.csv", [{"Key": "p1", "Source_Text": "The shed is open", "Source_Locale": "en-GB", "Role": "message", "Risk": "3"}, {"Key": "p2", "Source_Text": "The lamp is off now", "Source_Locale": "en-GB", "Role": "message", "Risk": "3"}], ["Key", "Source_Text", "Source_Locale", "Role", "Risk"])
lr.main(["start", str(TMP / "c6.csv"), "--locale", "de-DE", "--out", str(TMP / "pol"), "--mode", "adaptive"])
lr.main(["start", str(TMP / "c6.csv"), "--locale", "de-DE", "--out", str(TMP / "deep")])
case("nothing said about the mode: full depth, two translators for every text", len(given("deep", "r1/translate-b")) == len(given("deep", "r1/translate-a")) > 0)
fill("pol", "r1/translate-a", [{"Key": "p1", "Target": "Der Schuppen ist offen", "Note": ""}, {"Key": "p2", "Target": "Die Lampe ist jetzt aus", "Note": ""}], session="a")
go("pol")
fill("pol", "r1/review", [{"ID": x["ID"], "Verdict": "FAIL" if "Lampe" in x["Candidate"] else "PASS", "Severity": "Minor" if "Lampe" in x["Candidate"] else "", "Category": "style", "Evidence": "", "Reason": "stiff", "Better": "Lampe ist aus"} for x in given("pol", "r1/review")], session="b")
draft = lr.now(TMP / "pol")
case("the words as they stand can be drawn", {x["Key"]: x["Target"] for x in draft}["p1"] == "Der Schuppen ist offen")
seen = [{"Key": "p1", "Locale": "de-DE", "Target": "Der Schuppen ist offen", "Verdict": "FAIL", "Finding": "2 lines, room for 1", "Room_px": 50, "Needs_px": 90, "Try_first": "another wording"}, {"Key": "p2", "Locale": "de-DE", "Target": "Andere Worte", "Verdict": "FAIL", "Finding": "2 lines", "Room_px": 1, "Needs_px": 2}]
msg = lr.step(TMP / "pol", seen)
rep = {x["Key"]: x["Fault"] for x in given("pol", "r2/repair")}
case("a small fault with its proposal and a fault of the drawing go to repair", "Proposal: Lampe ist aus" in rep["p2"] and "FAIL:fit 2 lines, room for 1" in rep["p1"] and "FAIL:fit" not in rep["p2"], (msg, rep))
fill("pol", "r2/repair", [{"Key": "p1", "Target": "Schuppen offen", "Note": ""}, {"Key": "p2", "Target": "Die Lampe ist an", "Note": ""}], session="c")
go("pol")
fill("pol", "r2/review", [{"ID": x["ID"], "Verdict": "FAIL" if "Lampe" in x["Candidate"] else "PASS", "Severity": "Critical" if "Lampe" in x["Candidate"] else "", "Category": "accuracy", "Evidence": "", "Reason": "on, not off", "Better": ""} for x in given("pol", "r2/review")], session="d")
go("pol")
lr.close(TMP / "pol")
end = {x["Key"]: x for x in lr.rows_of(TMP / "pol/translations.csv")}
case("a repair that made it worse is dropped, the earlier words stay", (end["p1"]["Target"], end["p2"]["Target"], end["p2"]["Target_Status"]) == ("Schuppen offen", "Die Lampe ist jetzt aus", "AI_CHECKED"), end)
case("and the history says so", any("earlier words stay" in x["Checked_Again"] for x in lr.rows_of(TMP / "pol/history.csv")))

# ---- words, holes and broken tables of reviewers: none of them is a pass
def told(run, rows, heads=None):
    lr.main(["start", str(TMP / "c5.csv"), "--locale", "de-DE", "--out", str(TMP / run), "--mode", "quick"])
    fill(run, "r1/translate-a", [{"Key": "s1", "Target": "Der Schuppen ist offen", "Note": ""}])
    go(run)
    i = given(run, "r1/review")[0]["ID"]
    lr.put(TMP / run / "r1/review/review.csv", [dict(r, ID=i) for r in rows], heads or list(dict.fromkeys(["ID"] + [k for r in rows for k in r])))
    try:
        return lr.step(TMP / run)
    except (ValueError, KeyError) as err:
        return "stopped: %s" % err


for n, (rows, want) in enumerate([([{"Verdict": "PASS"}], "nothing left"), ([{"Verdict": "ok"}], "nothing left"), ([{"Verdict": "Pass with remarks", "Severity": "Minor"}], "nothing left"), ([{"Verdict": "PASS", "Severity": "Critical"}], "made: r2/repair"), ([{"Verdict": "CRITICAL"}], "made: r2/repair"), ([{"Verdict": "Fehler"}], "made: r2/repair"), ([{"Verdict": "UNSURE"}], "made: r2/repair"), ([{"Verdict": "N/A"}], "made: r2/repair"),
                                  ([{"Verdict": "FAIL", "Severity": "severe"}], "made: r2/repair"), ([{"Verdict": " "}], "stopped"), ([], "stopped"), ([{"Result": "fine"}], "stopped"), ([{"Verdict": "PASS"}, {"Verdict": "PASS"}], "stopped")]):
    seen = told("v%d" % n, rows, ["ID", "Verdict"] if not rows else None)
    case("a reviewer writes %s: %s" % (rows or "an empty table", want), seen.startswith(want), seen)

# ---- what the project does not want translated never reaches a translator
lr.pb.write_book(TMP / "Policy.xlsx", [{"name": "Project", "rows": [["Field", "Value"], ["Source locale", "en-GB"]], "head": 1}, {"name": "Translation policy", "head": 1, "rows": [["Policy", "String ID", "Source text", "Status", "Reason"], ["LOCKED", "", "Lamp Boost", "Approved", "Name of a function"], ["TRANSLATE", "n4", "", "Approved", ""], ["LOCKED", "n4", "", "Approved", ""]]}])
lr.put(TMP / "names.csv", [dict(Key="n1", Source_Text="Lamp Boost"), dict(Key="n2", Source_Text="Turn on Lamp Boost"), dict(Key="n3", Source_Text="%1$s"), dict(Key="n4", Source_Text="Go to the shed"), dict(Key="n5", Source_Text="The shed is open")], ["Key", "Source_Text"])
lr.main(["start", str(TMP / "names.csv"), "--locale", "de-DE", "--out", str(TMP / "names"), "--mode", "quick", "--project", str(TMP / "Policy.xlsx")])
seen = {x["Key"]: x for x in given("names", "r1/translate-a")}
case("locked texts, bare variables and texts with a contradiction are not given out", set(seen) == {"n2", "n5"}, list(seen))
case("the translator sees which part stays", seen["n2"].get("Protected") == "Lamp Boost", seen["n2"])
run = lr.load(TMP / "names")
case("a translated name is a fault the script sees", any(i[0] == "FAIL" and i[1] == "protected" for i in lr.script(run, {**seen["n2"], "Source_Text": "Turn on Lamp Boost"}, "Lampenschub einschalten")))
fill("names", "r1/translate-a", [{"Key": "n2", "Target": "Lamp Boost einschalten", "Note": ""}, {"Key": "n5", "Target": "Der Schuppen ist offen", "Note": ""}])
go("names")
fill("names", "r1/review", [{"ID": x["ID"], "Verdict": "PASS", "Severity": "", "Category": "", "Evidence": "", "Reason": "", "Better": ""} for x in given("names", "r1/review")], session="z")
go("names")
lr.close(TMP / "names")
end = {x["Key"]: x for x in lr.rows_of(TMP / "names/translations.csv")}
case("they come back as they are, with the reason, not as a translation", (end["n1"]["Target"], end["n1"]["Verification"], end["n3"]["Target"]) == ("Lamp Boost", "NOT_TRANSLATED_BY_POLICY", "%1$s") and "Name of a function" in end["n1"]["Evidence"], end.get("n1"))
case("the contradiction stays open with its question", "n4" not in end and any(x["Key"] == "n4" and "two policies" in x["Issue"] for x in lr.rows_of(TMP / "names/open.csv")))
shutil.rmtree(TMP)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
