#!/usr/bin/env python3
"""Tests of l10n_benchmark.py, l10n_impact.py, i18n_check.py and l10n_locale.py. All texts, agencies and results are invented."""
import contextlib, csv, io, json, pathlib, shutil, sys, tempfile, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i18n_check as ic
import l10n_benchmark as lb
import l10n_impact as li
import l10n_locale as ll
import project_book as pb

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:600])


def run(module, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main([str(a) for a in args])
    return code, out.getvalue()


def table(name, rows):
    with open(TMP / name, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)
    return TMP / name


# --- comparison
NOUN = "ladder drill tent saw pump lamp rope cart vise bench mixer sander heater fan hose jack clamp torch crate level".split()
items = [{"Key": "k%d" % i, "Locale": "de-DE", "Source_Text": "Bring the %s back before %d on day %d" % (n, 7 + i, 30 + i), "Risk": "1" if i < 5 else "2", "Type": "message", "Screen": "s%d" % (i // 2), "Set": "held-out", "vendor": "Agentur Satz Nummer %d" % i, "ai": "Maschine Satz Nummer %d" % i, "ai2": "Agentur Satz Nummer %d" % i if i == 3 else "Zweite Maschine %d" % i} for i, n in enumerate(NOUN)]
extra = [dict(items[0], Key="twin", Source_Text="Bring the ladder back before 7 on day 30!"), dict(items[0], Key="gap", Source_Text="Something else entirely here", ai=""), dict(items[0], Key="known", Source_Text="This one stands in the memory already")]
f = table("items.csv", items + extra)
tm = table("tm.csv", [{"Source_Text": "This one stands in the memory already", "Target": "x"}])
code, out = run(lb, "plan", f, "--arms", "vendor,ai,ai2", "--reference", "vendor", "--margin", "50", "--out", TMP / "b", "--memory", tm, "--seed", "3")
left = {r["Key"]: r["Why"] for r in lb.rows_of(TMP / "b/left_out.csv")}
case("twins, gaps and texts of the memory are left out and named", code == 0 and set(left) == {"twin", "gap", "known"} and "memory" in left["known"], left)
rev = lb.rows_of(TMP / "b/review.csv")
case("the reviewers see no names of the makers", not {"vendor", "ai", "ai2"} & set(" ".join(" ".join(r.values()) for r in rev).split()) and "vendor" not in rev[0])
key = json.loads((TMP / "b/sealed/key.json").read_text())
case("the sides are drawn by lot", len({tuple(k["labels"]["A"]) for k in key.values()}) > 1)
case("equal texts are judged once", any(len(v) == 2 for k in key.values() for v in k["labels"].values()) and len(rev) == 59, len(rev))
(TMP / "seen").mkdir(); (TMP / "seen/input.csv").write_text("Key,Source\nk1,Bring the drill back")
case("clean material for the translators", run(lb, "leaks", TMP / "b", TMP / "seen")[0] == 0)
(TMP / "seen/old.json").write_text('{"x": "Agentur Satz Nummer 4"}')
case("an answer in their material is found", run(lb, "leaks", TMP / "b", TMP / "seen")[0] == 1)


def judged(name, fault):
    rows = []
    for i, k in key.items():
        for l, arms in k["labels"].items():
            for s in fault(k["Key"], arms):
                rows.append({"Item": i, "Label": l, "Severity": s, "Category": "accuracy", "Reason": "r", "Choice": ""})
        rows.append({"Item": i, "Label": "best", "Choice": next(l for l, a in k["labels"].items() if "ai" in a), "Severity": "", "Category": "", "Reason": ""})
    return table(name, rows)


j1 = judged("j1.csv", lambda k, a: ["Major"] if a == ["vendor"] and k in ("k1", "k2", "k7") else ["Minor"] if a == ["ai"] and k == "k5" else ["Critical"] if a == ["ai2"] and k == "k9" else [])
code, out = run(lb, "score", TMP / "b", j1)
r = json.loads((TMP / "b/result.json").read_text())
g = r["groups"][0]
case("errors are weighted and counted by language and risk", g["arms"]["vendor"]["weighted_per_100"] == 75.0 and g["arms"]["ai"]["minor"] == 1 and {x["group"] for x in r["groups"]} >= {"de-DE", "de-DE, risk 1", "de-DE, risk 2"}, g)
case("judged by AI only: equivalence is NOT YET VERIFIED, however good the numbers are", g["arms"]["ai"]["not_worse_than_reference"] == "NOT YET VERIFIED" and "a qualified person among the reviewers" in g["arms"]["ai"]["missing_for_it"] and r["evidence"] == "AI only", g["arms"]["ai"])
(TMP / "b/reviewers.json").write_text(json.dumps({"j1.csv": {"kind": "PERSON", "qualified": True}}))
r = lb.score(TMP / "b", [j1])
case("also with a person: twenty texts are too few, and the reason is given", r["groups"][0]["arms"]["ai"]["not_worse_than_reference"] == "NOT YET VERIFIED" and any("100 texts" in x for x in r["groups"][0]["arms"]["ai"]["missing_for_it"]))
case("a critical error is named, not averaged away", any("critical" in x for x in r["groups"][0]["arms"]["ai2"]["missing_for_it"]))
d = r["groups"][0]["arms"]["ai"]["difference_to_reference"]
case("the difference has an interval, screens drawn together", d["from"] < d["mean"] < d["to"] and r["groups"][0]["screens"] == 10, d)
j2 = judged("j2.csv", lambda k, a: [])
case("agreement of reviewers", lb.score(TMP / "b", [j1, j2])["reviewers_agree"] == "20 of 20 choices")
p = json.loads((TMP / "b/plan.json").read_text()); p["margin"] = 500; (TMP / "b/plan.json").write_text(json.dumps(p))
case("a margin that is changed after judging stops the count", run(lb, "score", TMP / "b", j1)[0] == 2)
big = [dict(items[i % 20], Key="b%d" % i, Source_Text="Text %s %s %d about %s" % (NOUN[i % 20], NOUN[(i // 20 + 3) % 20], i, NOUN[(i * 7) % 20]), Screen="s%d" % i, vendor="V %d a b" % i, ai="M %d a b" % i) for i in range(120)]
lb.plan(table("big.csv", big), ["vendor", "ai"], "vendor", 20.0, TMP / "c", seed=1)
key = json.loads((TMP / "c/sealed/key.json").read_text())
(TMP / "c/reviewers.json").write_text(json.dumps({"j3.csv": {"kind": "PERSON", "qualified": True}}))
j3 = judged("j3.csv", lambda k, a: ["Major"] if a == ["vendor"] and k.endswith("3") else ["Minor"] if a == ["ai"] and k.endswith("4") else [])
e = lb.score(TMP / "c", [j3])["groups"][0]["arms"]["ai"]
case("with enough unseen texts, a person and an interval below the margin it is shown, for these texts", e["not_worse_than_reference"] == "shown for these texts", e)

# --- impact
def cfg(folder, terms, tone="calm"):
    (TMP / folder).mkdir()
    pb.write_book(TMP / folder / "p.xlsx", [{"name": "Project", "rows": [["Field", "Value"], ["Source locale", "en-GB"]], "head": 1}, {"name": "Terms", "rows": [["Source", "Locale", "Target", "Forbidden", "Status"]] + terms, "head": 1}, {"name": "Tone", "rows": [["Situation", "Value"], ["error", tone]], "head": 1}])
    return TMP / folder / "p.xlsx"


old = cfg("old", [["Loan", "de-DE", "Leihe", "", "APPROVED"], ["Shed", "de-DE", "Schuppen", "", "APPROVED"]])
new = cfg("new", [["Loan", "de-DE", "Ausleihe", "Leihe", "APPROVED"], ["Shed", "de-DE", "Schuppen", "", "APPROVED"]], "short")
S = table("s.csv", [{"Key": "a", "Source_Text": "Your loan ends today", "Role": "message", "Risk": "1", "Screen": "Home"}, {"Key": "b", "Source_Text": "Open the shed", "Role": "button", "Risk": "2", "Screen": "Shed"}, {"Key": "c", "Source_Text": "No loan found", "Role": "error", "Risk": "2", "Screen": "Search"}, {"Key": "d", "Source_Text": "Shed closed", "Role": "state", "Risk": "3", "Screen": "Shed"}])
D = table("d.csv", [{"Key": "a", "Locale": "de-DE", "Target": "Ihre Leihe endet heute", "Target_Status": "APPROVED"}, {"Key": "a", "Locale": "fr-FR", "Target": "Votre prêt finit", "Target_Status": "APPROVED"}, {"Key": "b", "Locale": "de-DE", "Target": "Schuppen öffnen", "Target_Status": "AI_CHECKED"}, {"Key": "c", "Locale": "de-DE", "Target": "Keine Ausleihe gefunden", "Target_Status": "AI_CHECKED"}, {"Key": "d", "Locale": "de-DE", "Target": "Schuppen zu", "Target_Status": "APPROVED"}])
rows, _ = li.change(old, new, li.rows_of(S), li.rows_of(D))
hit = {(r["Key"], r["Locale"], r["Kind"]) for r in rows}
case("a changed term touches the texts that hold it, in its language only; a tone the texts of its situation", hit == {("a", "de-DE", "terms"), ("c", "de-DE", "terms"), ("c", "de-DE", "tone")}, hit)
row = {(r["Key"], r["Kind"]): r for r in rows}
case("a word that is not allowed any more goes first, and an approval has to be asked for again", row["a", "terms"]["Priority"] == "1" and "not allowed" in row["a", "terms"]["Action"] and "ask again" in row["a", "terms"]["Approval"] and "Leihe" in row["a", "terms"]["Before"], row["a", "terms"])
case("what holds the new term already is only checked", "already" in row["c", "terms"]["Action"], row["c", "terms"])
soft = cfg("soft", [["Loan", "de-DE", "Leihe", "", "PROPOSED"], ["Shed", "de-DE", "Schuppen", "", "APPROVED"]], "short")
firm = cfg("firm", [["Loan", "de-DE", "Leihe", "", "APPROVED"], ["Shed", "de-DE", "Schuppen", "", "APPROVED"]], "short")
r = li.change(soft, firm, li.rows_of(S), li.rows_of(D))[0]
case("a term that binds from now on touches the texts without it, and no others", [x["Key"] for x in r] == ["c"] and "binds from now on" in r[0]["Action"] and li.change(firm, soft, li.rows_of(S), li.rows_of(D))[0] == [], r)
case("nothing changed, nothing touched", li.change(new, new, li.rows_of(S), li.rows_of(D))[0] == [])
A1 = table("a1.csv", [{"Key": "x1", "Source_Text": "Open", "Role": "button"}, {"Key": "x2", "Source_Text": "Open", "Role": "state"}, {"Key": "x3", "Source_Text": "Back", "Role": "button"}, {"Key": "x4", "Source_Text": "Back", "Role": "button"}, {"Key": "x5", "Source_Text": "Return", "Role": "button"}])
A2 = table("a2.csv", [{"Key": k, "Locale": "de-DE", "Target": t} for k, t in (("x1", "Öffnen"), ("x2", "Offen"), ("x3", "Zurück"), ("x4", "Retour"), ("x5", "Zurück"))])
found = {(x["text"], x["type"].split(",")[0]): x["perhaps_right"] for x in li.agree(li.rows_of(A2), li.rows_of(A1))}
case("two translations for two roles may be right, for one role they are a conflict", found[("open", "one text")] and not found[("back", "one text")] and ("zurück", "one translation") in found, found)
(TMP / "req.txt").write_text("The Deposit Box opens when the loan ends.\nThe Deposit Box is locked.\nA late fee is added. The late fee is shown. The loan is late.\n")
c = {x["term"]: x["count"] for x in li.candidates((TMP / "req.txt").read_text(), new)}
case("words that come back and are not in the glossary are proposed, known ones are not", "Deposit Box" in c and "late fee" in c and "loan" not in {x.lower() for x in c} and "Deposit" not in c, c)
run(li, "candidates", TMP / "req.txt", "--project", new, "--out", TMP / "new/prop.json", "--file", "p.xlsx")
code, out = run(pb, "apply", TMP / "new/prop.json", "--mode", "WRITE_DRAFTS")
case("the proposals go into the user's workbook as PROPOSED", code == 0 and [r["Status"] for r in pb.Project(new).load("terms")[0] if r["Source"] == "late fee"] == ["PROPOSED"], out)

# --- memory in a workbook
import l10n_memory as lm
M = [["String_ID", "Source", "Target", "Locale", "Source_Locale", "Component", "Status", "Reviewer"], ["a", "Open the shed", "Schuppen öffnen", "de-DE", "en-GB", "button", "APPROVED", "Invented Person"]]
pb.write_book(TMP / "mem.xlsx", [{"name": "Project", "rows": [["Field", "Value"], ["Project ID", "meadow"], ["Source locale", "en-GB"]], "head": 1}, {"name": "Translation memory", "rows": M, "head": 1}])
want = [{"Key": "b", "Source_Text": "Open the shed", "Source_Locale": "en-GB", "Role": "button"}]
case("a memory kept in a workbook is read, for its project only", [lm.find(lm.book(TMP / "mem.xlsx"), want, x, "de-DE")[0][0]["Reuse"] for x in ("meadow", "harbour")] == ["use", "none"], lm.book(TMP / "mem.xlsx"))

# --- code and text files
(TMP / "code").mkdir()
(TMP / "code/a.jsx").write_text("""// "Text " + in a comment
<h1>Welcome back</h1>
<h2>{t('title')}</h2>
<input placeholder="Search tools" />
const a = "You have " + n + " tools";
const b = n === 1 ? "tool" : "tools";
const c = price.toFixed(2);
const d = name.toUpperCase();
const ok = t('hello', {n});
""")
(TMP / "code/s.html").write_text("<style>.a{margin-left:4px}</style><p style=\"text-align:left\">{{ x }}</p>")
found, n = ic.code([TMP / "code"])
codes = [(f["code"], f["where"].rsplit(":", 1)[1]) for f in found if "a.jsx" in f["where"]]
case("signs in code, with their lines, and nothing in comments and right calls", codes == [("I18-01", "2"), ("I18-01", "4"), ("I18-02", "5"), ("I18-03", "6"), ("I18-04", "7"), ("I18-05", "8")], codes)
case("left and right in a style attribute", [f["code"] for f in found if "s.html" in f["where"]] == ["I18-06"], found)
en = {"a": {"hi": "Hello {name}"}, "b": "Move %s to %s", "c": "Only here", "d": "Cafe", "e": "Bye", "f": "Back"}
de = {"a": {"hi": "Hallo {nmae}"}, "b": "%s nach %d", "d": unicodedata.normalize("NFD", "Café"), "e": "TschÃ¼ss", "f": "\u202eabc", "z": "alt"}
(TMP / "en.json").write_text(json.dumps(en)); (TMP / "de.json").write_text(json.dumps(de, ensure_ascii=False), encoding="utf-8")
f = {(x["code"], x["where"]) for x in ic.texts(TMP / "en.json", TMP / "de.json")}
case("text files: variables, missing and old keys, broken and split letters, open direction marks", f == {("I18-10", "a.hi"), ("I18-10", "b"), ("I18-08", "c"), ("I18-08", "z"), ("I18-07", "d"), ("I18-07", "e"), ("I18-09", "f")}, f)
one = {"m": "{n, plural, one {# day for {name}} other {# days for {name}}}", "o": "{n, plural, one {# day} other {# days}}", "p": "{n, plural, one {# day} other {# days}}", "q": "{n, plural, one {# day} other {# days}}"}
two = {"m": "{n, plural, other {# ngày cho {name}}}", "o": "{k, plural, one {# Tag} other {# Tage}}", "p": "{n, plural, one {# Tag}}", "q": "{n, plural, one {# Tag} other {# Tage}"}
(TMP / "o.json").write_text(json.dumps(one)); (TMP / "t.json").write_text(json.dumps(two, ensure_ascii=False), encoding="utf-8")
case("messages with plurals: other branches are right, another variable, a lost branch and open braces are not", [x["where"] for x in ic.texts(TMP / "o.json", TMP / "t.json")] and {x["where"] for x in ic.texts(TMP / "o.json", TMP / "t.json")} == {"o", "p", "q"}, ic.texts(TMP / "o.json", TMP / "t.json"))
case("the report says what a file cannot show", "NOT CHECKED" in run(ic, "texts", TMP / "en.json", TMP / "en.json")[1] and run(ic, "texts", TMP / "en.json", TMP / "en.json")[0] == 0)
(TMP / "twice.json").write_text('{"a": "x", "a": "y"}')
case("a key that stands twice", run(ic, "texts", TMP / "twice.json", TMP / "en.json")[0] == 2)
x = ic.pseudo("Hello {name}, <b>go</b>")
case("a pseudo language: longer, in brackets, variables and tags untouched", x.startswith("[") and x.endswith("]") and "{name}" in x and "<b>" in x and "Hello" not in x and len(x) > 28, x)
case("a pseudo language from right to left is isolated", ic.pseudo("Go", True)[0] == "\u2067" and ic.pseudo("Go", True)[-1] == "\u2069")

# --- languages and markets
rows = ll.profile("th-TH")
case("a profile keeps what a standard says apart from what is open", {r["Note"].split(",")[0].split(":")[0].split(" ")[0] for r in rows} <= {"STANDARD", "OPEN"} and all(r["Evidence"] for r in rows if r["Note"].startswith("STANDARD")) and all(r["Status"] == "DRAFT" for r in rows))
keep, ll.babel = ll.babel, None
case("without CLDR data nothing is made up", all(r["Note"].startswith("OPEN") and not r["Value"] for r in ll.profile("th-TH")))
ll.babel = keep
case("a language nobody has heard of gets open rows, not an error", all(r["Note"].startswith("OPEN") for r in ll.profile("xzq")) and run(ll, "profile", "no language", "--out", TMP / "x.csv")[0] == 2)
if ll.babel:
    s = {r["What"]: r["Expected"] for r in ll.samples("ar-SA")}
    case("samples come from CLDR: Arabic has six plural forms", sum(k.startswith("plural") for k in s) == 6, s)
    v, s = {r["Rule"]: r for r in ll.profile("vi-VN")}["Plural forms"], {r["What"] for r in ll.samples("vi-VN")}
    case("Vietnamese has one plural form with every version of CLDR", v["Value"] == "other" and v["Note"].startswith("STANDARD") and {x for x in s if x.startswith("plural")} == {"plural other"}, v)
else:
    print("SKIPPED samples from CLDR: babel is not installed here")
m = ll.matrix({"rows": [{"market": "DE", "locale": "de-DE", "linguistic": {"state": "done", "evidence": "run 4"}, "terminology": {"state": "done"}, "cultural": {"state": "done", "evidence": "session 7", "by": "AI"}, "domain": {"state": "blocked"}, "visual": {"state": "not needed"}}]})[0]
case("readiness: done only with evidence, culture and field only with a person", m["Linguistic"] == "done" and m["Terminology"] == "not shown" and m["Cultural"] == "in work" and m["Next"] == "clear: domain", m)
shutil.rmtree(TMP)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
