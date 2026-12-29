#!/usr/bin/env python3
"""Tests of the counting in l10n_benchmark.py: whatever is missing, doubled or not understood stops the count. No model is run."""
import json, math, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_benchmark as lb

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:500])


THINGS = "drill saw ladder hammer tent lamp rope wheel stove kettle".split()
items = [{"Key": "k%d" % n, "Locale": loc, "Source_Text": "The %s is ready" % w, "Screen": "S%d" % n, "Set": "held-out", "old": "alt %s %s" % (w, loc), "new": "neu %s %s" % (w, loc)} for loc in ("de-DE", "vi-VN") for n, w in enumerate(THINGS)]
lb.put(TMP / "i.csv", items, list(items[0]))


def refused(call, words):
    try:
        call()
        return False
    except ValueError as err:
        return words in str(err) or str(err)


def plan(name, margin=5, arms=("old", "new"), table="i.csv"):
    shutil.rmtree(TMP / name, ignore_errors=True)
    return lb.plan(TMP / table, list(arms), "old", margin, TMP / name, None, 1)


for m in (math.nan, math.inf, -math.inf, -3):
    case("a margin of %s is refused" % m, refused(lambda: plan("x", m), "margin") is True)
case("a way named twice is refused", refused(lambda: plan("x", arms=("old", "new", "new")), "twice") is True)
lb.put(TMP / "hole.csv", items + [dict(items[0], Key="")], list(items[0]))
case("a row without Key is refused", refused(lambda: plan("x", table="hole.csv"), "without Key") is True)
plan("b")
key = json.loads((TMP / "b/sealed/key.json").read_text())
new = {i: next(l for l, a in k["labels"].items() if "new" in a) for i, k in key.items()}
HEADS = ["Item", "Label", "Severity", "Category", "Reason", "Choice"]


def judged(severity="Major", choice="equal", loc="", reason="wrong word", extra=()):
    rows = []
    for i, k in key.items():
        if not loc or k["Locale"] == loc:
            rows += [{"Item": i, "Label": new[i], "Severity": severity, "Category": "accuracy", "Reason": reason, "Choice": ""}, {"Item": i, "Label": "best", "Choice": choice}]
    return rows + list(extra)


def score(*tables, names=(), who=None):
    files = []
    for n, rows in enumerate(tables):
        f = TMP / ("judge%d" % n) / (names[n] if names else "j%d.csv" % n)
        f.parent.mkdir(exist_ok=True)
        lb.put(f, rows, HEADS)
        files.append(f)
    (TMP / "b/reviewers.json").unlink(missing_ok=True)
    if who:
        (TMP / "b/reviewers.json").write_text(json.dumps(who))
    return lb.score(TMP / "b", files)


one = next(iter(key))
of = lambda r, loc="de-DE": next(g for g in r["groups"] if g["group"] == loc)
case("a finding without severity stops the count", refused(lambda: score(judged("")), "not counted as harmless") is True)
case("so does a severity nobody knows", refused(lambda: score(judged("Severe")), "not counted as harmless") is True)
case("no fault can be said, and costs nothing", of(score(judged("None")))["arms"]["new"]["weighted_per_100"] == 0)
r = score(judged("Major"), judged("Critical"), names=("judgements.csv", "judgements.csv"))
case("two reviewers whose files have one name both count", len(r["reviewers"]) == 2 and of(r)["arms"]["new"]["weighted_per_100"] == 1500, r["reviewers"])
case("the same judgements given twice are one reviewer", refused(lambda: score(judged(), judged()), "does not count twice") is True)
case("one person who judged the same texts twice does not count twice", refused(lambda: score(judged(), judged("Minor"), who={"j0.csv": {"kind": "PERSON", "reviewer": "R1"}, "j1.csv": {"kind": "PERSON", "reviewer": "R1"}}), "same texts before") is True)
r = score(judged(loc="de-DE"), judged("Minor", loc="vi-VN"), who={"j0.csv": {"kind": "PERSON", "reviewer": "R1"}, "j1.csv": {"kind": "PERSON", "reviewer": "R1"}})
case("one person with a file for each language is one reviewer", list(r["reviewers"]) == ["R1"] and of(r)["arms"]["new"]["weighted_per_100"] == 500 and of(r, "vi-VN")["arms"]["new"]["weighted_per_100"] == 100)
case("a language nobody judged makes the count incomplete", refused(lambda: score(judged(loc="de-DE")), "nobody judged") is True)
case("a language half judged too", refused(lambda: score(judged()[2:]), "no choice for 1 texts") is True)
for c in ("", "maybe B", "D"):
    case("the choice \"%s\" is refused" % c, refused(lambda: score(judged(choice=c)), "none of") is True)
case("two choices for one text are refused", refused(lambda: score(judged(extra=[{"Item": one, "Label": "best", "Choice": "none"}])), "two choices") is True)
case("one finding written twice is refused", refused(lambda: score(judged(extra=judged()[:1])), "twice") is True)
case("two findings about one text are fine", of(score(judged(extra=[dict(x, Reason="another fault") for x in judged() if x.get("Severity")])))["arms"]["new"]["major"] == 20)
case("a text that is not in the review is refused", refused(lambda: score(judged(extra=[{"Item": "T9999", "Label": "A", "Severity": "Minor"}])), "not in the review") is True)
case("a serious fault needs its reason", refused(lambda: score(judged(reason="")), "without a reason") is True)
case("no judgements, no count", refused(lambda: lb.score(TMP / "b", []), "nothing was counted") is True and refused(lambda: score([]), "empty") is True)
r = score(judged("Preference"), who={"j0.csv": {"kind": "PERSON", "qualified": "no"}})
case("qualified: \"no\" is no qualified person", "a qualified person among the reviewers" in of(r)["arms"]["new"]["missing_for_it"])
seal = TMP / "b/sealed/key.json"
was = seal.read_text()
seal.write_text(was.replace('"old"', '"xxx"').replace('"new"', '"old"').replace('"xxx"', '"new"'))
case("a key changed after the plan is noticed", refused(lambda: score(judged()), "changed after the plan") is True)
seal.write_text(was)
case("a folder that is not there is not called free of leaks", refused(lambda: lb.leaks(TMP / "b", [TMP / "nowhere"]), "nothing was looked at") is True)

shutil.rmtree(TMP)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
