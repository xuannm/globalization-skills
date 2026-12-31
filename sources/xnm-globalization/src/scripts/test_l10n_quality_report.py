#!/usr/bin/env python3
"""Tests of l10n_quality_report.py with invented deliveries: places of repair, when languages and versions may be compared, faults that came back."""
import contextlib, io, json, pathlib, re, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_quality as lq
import l10n_quality_report as rp

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0
MODEL = {"model": "quality-model/1", "name": "Shop", "version": "1", "unit": "texts", "per": 100, "limit": 10, "pass_mark": 90, "least": 0, "points": {"Critical": 25, "Major": 5, "Minor": 1}}


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:600])


def texts(locales, count=100, first=0, **more):
    return [dict({"Key": "t%d" % i, "Locale": loc, "Source_Text": "Text %d" % i, "Checks": "review"}, **more) for loc in locales for i in range(first, first + count)]


def F(key, loc="de-DE", cat="fluency/grammar", sev="Minor", **more):
    return dict({"Key": key, "Locale": loc, "Severity": sev, "Category": cat, "Evidence_Target": "x " + key, "Answer": "accepted"}, **more)


def V(found, read, name="now", model=MODEL):
    """A version the way it comes from the files."""
    folder = pathlib.Path(tempfile.mkdtemp(dir=TMP))
    lines, listed = lq.score(model, read, found, read)
    lq.put(folder / "quality.csv", lines, lq.HEADS)
    lq.put(folder / "quality-findings.csv", listed, sorted({k for r in listed for k in r}) or ["Finding_ID"])
    lq.put(folder / "quality-read.csv", read, lq.READ)
    v = rp.read_version(folder / "quality.csv", name)
    v["path"] = folder / "quality.csv"
    rp.place_all(v["faults"])
    return v


places = lambda found, read, causes=(): (lambda v: (rp.place_all(v["faults"], causes), {(f["Key"], f["Locale"]): (f["Place"], f["Place_By"]) for f in v["faults"]})[1])(V(found, read))
ONE, TWO = texts(["de-DE"]), texts(["de-DE", "ja-JP"])

v = V([F("t1", cat="accuracy/negation")], ONE, model=dict(MODEL, rules=[{"name": "n", "category": "accuracy/negation", "at_least": "Critical"}]))
page, table, _ = rp.make(v, [])
case("the pages go by what was counted, the table shows the word of the reviewer beside it", v["faults"][0]["Severity"] == "Critical" and (table[0]["Severity"], table[0]["Counted_Severity"]) == ("Minor", "Critical"), table)

# ---- places
p = places([F("t1", cat="terminology/inconsistent"), F("t2", cat="terminology/inconsistent"), F("t3", cat="style/tone")], ONE)
case("what repeats belongs to a shared place, what stands alone to its text", p["t1", "de-DE"] == ("glossary", "proposed") and p["t3", "de-DE"] == ("translation", "proposed"), p)
p = places([F("t1", loc, "accuracy/mistranslation") for loc in ("de-DE", "ja-JP")] + [F("t2", cat="accuracy/omission"), F("t3", cat="accuracy/omission")], TWO)
case("a meaning lost in two languages points to the source, in two texts of one it does not", p["t1", "ja-JP"][0] == "source" and p["t2", "de-DE"][0] == "translation", p)
p = places([F("t1", loc, "accuracy/mistranslation") for loc in ("de-DE", "de-AT")], texts(["de-DE", "de-AT"]))
case("two regions of one language are one language", p["t1", "de-AT"][0] == "translation", p)
p = places([F("t1", loc, c) for loc in ("de-DE", "ja-JP") for c in ("interface/overflow",)] + [F("t2", loc, "locale/date") for loc in ("de-DE", "ja-JP")] + [F("t3", cat="fluency/unnatural"), F("t4", cat="fluency/unnatural")], TWO)
case("room, format and language go to design, code and pack", (p["t1", "de-DE"][0], p["t2", "de-DE"][0], p["t3", "de-DE"][0]) == ("design-system", "code", "locale-pack"), p)
case("a fault of the source is known, no proposal", places([F("t1", cat="source")], ONE)["t1", "de-DE"] == ("source", "decided"))
case("what a person wrote stands above the proposal", places([F("t1", cat="style/tone", Repaired_In="Design system")], ONE)["t1", "de-DE"] == ("design-system", "decided"))
case("the table of causes decides by code", places([F("t1", cat="style/tone", Defect_ID="D-1")], ONE, [{"Key": "x", "Defect_ID": "D-0 | D-1", "Repaired_In": "code", "Locales": ""}])["t1", "de-DE"] == ("code", "decided"))
p = places([F("t1", loc, "style/tone") for loc in ("de-DE", "ja-JP")], TWO, [{"Key": "t1", "Defect_ID": "", "Repaired_In": "glossary", "Locales": "ja-JP"}])
case("without a code by text, only for its languages", p["t1", "ja-JP"] == ("glossary", "decided") and p["t1", "de-DE"][1] == "proposed", p)
v = V([F("t1", Repaired_In="strings.csv")], ONE)
case("a word that names no place is told and not taken", rp.place_all(v["faults"]) == ["strings.csv"] and v["faults"][0]["Place_By"] == "proposed")
v = V([F("t%d" % i, cat="fluency/unnatural") for i in range(20)] + [F("t%d" % i, cat="terminology/inconsistent", sev="Major") for i in range(30, 33)], ONE)
case("three serious faults stand before twenty small ones", rp.ranked_places(v["faults"])[0] == ["glossary", "locale-pack"])
v = V([F("t1", Decision="withdrawn", Decided_By="A", Decision_Reason="right"), F("t2", sev="Preference"), F("t3", Answer="")], ONE)
case("withdrawn findings and preferences are no faults, suspected ones are", [f["Key"] for f in v["faults"]] == ["t3"], v["faults"])

# ---- chance and languages
case("the test of pairs", not rp.clear(0, 5) and rp.clear(0, 6) and not rp.clear(5, 5) and not rp.clear(0, 0) and rp.clear(20, 5))
many = lambda loc, a, b=0: [F("t%d" % i, loc) for i in range(b, b + a)]
rows, rest, said, common = rp.languages(V(many("ja-JP", 30) + many("de-DE", 5, 50), TWO))
case("a language that stands out is named", said[0] == "t2" and said[1][0]["Locale"] == "ja-JP" and common == 100, said)
case("two that lie close are not ranked against each other", rp.languages(V(many("ja-JP", 6) + many("de-DE", 5, 50), TWO))[2][0] == "t2_close")
rows, rest, said, _ = rp.languages(V(many("fr-FR", 20) + many("de-DE", 5, 50), TWO + texts(["fr-FR"], 40)))
case("a language with other texts is shown without a rank", {r["Locale"] for r in rows} == {"de-DE", "ja-JP"} and [r["Why"] for r in rest] == ["why_texts"] and said[1][0]["Locale"] == "de-DE", (rows, rest))
rows, rest, said, common = rp.languages(V(many("ja-JP", 30), texts(["de-DE", "fr-FR"]) + texts(["ja-JP"], 97)))
case("a few texts less do not shut a language out; all are compared on the same", len(rows) == 3 and common == 97, (rows, common))
rows, rest, said, _ = rp.languages(V(many("ja-JP", 30), texts(["de-DE", "fr-FR"]) + texts(["ja-JP"], Checks="back+review")))
case("a language with other checks is not compared", [r["Why"] for r in rest] == ["why_checks"] and said[0] == "t2_zero", rest)
rows, rest, said, _ = rp.languages(V(many("ja-JP", 3), texts(["de-DE", "ja-JP"], 5), model=dict(MODEL, least=1)))
small = V(many("ja-JP", 3), texts(["de-DE", "ja-JP"], 5))
for x in small["lines"]:
    x["Result"] = "TOO_SMALL"
case("too few texts: no language is named", rp.languages(small)[2][0] == "t2_not" and all(r["Why"] == "why_small" for r in rp.languages(small)[1]))
case("one language alone is not compared", rp.languages(V(many("de-DE", 9), ONE))[2][0] == "t2_not")
v = V([F("t%d" % i, "ja-JP", "source") for i in range(30)], TWO)
case("faults of the source are not laid on a language", rp.languages(v)[2][0] == "t2_zero")
v = V([F("t%d" % i, loc, "accuracy/omission") for i in range(10) for loc in ("ja-JP", "fr-FR")], TWO + texts(["fr-FR"]))
case("a mere proposal takes no fault off a language", all(f["Place"] == "source" for f in v["faults"]) and rp.languages(v)[0][0]["With"] == 10)

# ---- versions
old, now = V(many("de-DE", 30), ONE, "1"), V(many("de-DE", 5, 50), ONE, "2")
r = rp.change(old, now)[0]
case("a clear change has a direction", (r["Says"], r["Gone"], r["Still"], r["New"]) == ("better", 30, 0, 5) and rp.change(now, old)[0]["Says"] == "worse", r)
case("a small one has none", rp.change(V(many("de-DE", 6), ONE), V(many("de-DE", 3), ONE))[0]["Says"] == "same")
r = rp.change(V(many("de-DE", 30), ONE), V([], texts(["de-DE"], 100, 20)))[0]
case("only texts of both versions are compared, the others are counted", (r["Both"], r["Only_Old"], r["Only_New"], r["Was"]) == (80, 20, 20, 10), r)
case("other checks: no direction", rp.change(old, V([], texts(["de-DE"], Checks="back+review")))[0]["Says"] == "incomparable")
case("a changed source is counted", rp.change(old, V([], texts(["de-DE"], Source_Text="New")))[0]["Source_Changed"] == 100)
page, _, says = rp.make(V(many("de-DE", 3), ONE, "2", dict(MODEL, limit=11)), [V(many("de-DE", 30), ONE, "1")])
case("another model: no comparison, and what to do", "1 and 2 cannot be compared" in page and "Count 1 again" in page and any("another model" in s for s in says))
page, _, _ = rp.make(V([], texts(["de-DE"], 9, 200), "2"), [V([], ONE, "1")])
case("no text in both: said, not counted", "No text was read in both versions" in page)

# ---- came back
fixed = lambda key, **more: F(key, State="resolved", Reason="old", **more)
seen = lambda history, now: [(f["Key"], name, how) for f, name, how in rp.came_back(history, now)[0]]
h = [V([fixed("t1"), fixed("t2"), fixed("t3"), F("t4", State="open"), fixed("t5", Defect_ID="D-1")], ONE, "1")]
now = V([F("t1", Reason="old"), F("t2", Reason="new"), F("t3", Reason="new", Evidence_Target="other"), F("t4", State="open"), F("t9", cat="style/tone", Defect_ID="D-1")], ONE, "2")
case("the ways to recognise a fault that came back", seen(h, now) == [("t1", "1", "m_id"), ("t2", "1", "m_words"), ("t3", "1", "m_kind"), ("t9", "1", "m_cause")], seen(h, now))
case("a line carried on as repaired did not come back", seen(h, V([fixed("t1")], ONE)) == [])
case("nor did one that was never away", seen([V([F("t4"), fixed("t4", Evidence_Target="b")], ONE, "1")], V([F("t4")], ONE)) == [])
case("away in between, without a state, and here again", seen([V([F("t1")], ONE, "1"), V([], ONE, "2")], V([F("t1")], ONE)) == [("t1", "1", "m_id")])
case("not read in between is not repaired", seen([V([F("t1")], ONE, "1"), V([], texts(["de-DE"], 9, 50), "2")], V([F("t1")], ONE)) == [])
_, count, again = rp.came_back(h, V([], texts(["de-DE"], 2)))
case("how many were repaired and how many of their texts were read again", (count, again) == (4, 1), (count, again))
case("one repaired in two versions counts once", rp.came_back([V([fixed("t1")], ONE, "1"), V([fixed("t1")], ONE, "2")], V([], ONE))[1] == 1)

# ---- the page
found = [F("t%d" % i, loc, "terminology/inconsistent", "Major", Answer="") for i in range(4) for loc in ("de-DE", "ja-JP")] + [F("t7", cat="source", sev="Major")]
page, listed, says = rp.make(V(found, TWO, "2"), [V([fixed("t7", cat="source")], TWO, "1")])
heads = re.findall(r"<h1>(.*?)</h1>", page)
case("places to repair stand on the first page", heads[0] == "Fix these places first: Glossary, Source text", heads)
case("seven pages, the last says what is not known", len(heads) == 7 and "8 of 9 faults are suspected only" in page and "proposal of the script for 8 of 9" in page, heads)
case("source faults: known ones in the title", "1 of 9 faults come from the source text" in heads[4], heads)
case("the page loads nothing and runs nothing", "default-src 'none'" in page and "<script" not in page and not re.search(r"(src|href)=", page))
page, _, _ = rp.make(V([F("t1", Evidence_Target="<b>x</b>"), F("t2", Evidence_Target="<b>y</b>")], [dict(r, Source_Text="<img src=x>") for r in ONE]))
case("text of the project stays text", "<img" not in page and "<b>x" not in page and "&lt;b&gt;x" in page)
case("without an earlier version two pages less, and it says so", page.count('class="page"') == 5 and "No earlier version was given" in page)
page, _, _ = rp.make(V([], ONE))
case("no fault: a page without places, and no praise", "No fault was found in 100 texts" in page and "That is no release" in page)
locs = ["l%s-XX" % c for c in "abcdefghij"]
case("ten languages take two pages", rp.make(V(many("la-XX", 30), texts(locs)))[0].count("Which language has the most faults?") == 2)
page, _, _ = rp.make(V(found, TWO), labels={"p_glossary": "XX-Terms", "nonsense": "x", "lang": "xx"})
case("the words of the page can be translated", "XX-Terms" in page and '<html lang="xx"' in page)
try:
    rp.make(V(found, TWO), labels={"t1": "{place}"})
    case("a wrong {} in a label is refused", False)
except ValueError as err:
    case("a wrong {} in a label is refused", "{places}" in str(err), str(err))
case("each label is used", all(k in ("lang", "dir") or re.search(r'"%s"' % re.escape(k), pathlib.Path(rp.__file__).read_text(encoding="utf-8").split("def read_version")[1]) or k[:2] in ("p_", "g_") or k.startswith("do_") for k in rp.LABELS), [k for k in rp.LABELS if '"%s"' % k not in pathlib.Path(rp.__file__).read_text(encoding="utf-8").split("def read_version")[1]])


# ---- from the command line, from the score to the report
def cli(module, *argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main([str(a) for a in argv])
    return code, out.getvalue()


(TMP / "m.json").write_text(json.dumps(MODEL), encoding="utf-8")
ctx = [{"Key": "t%d" % i, "Source_Text": "Text %d" % i, "Risk": "3"} for i in range(100)]
lq.put(TMP / "c.csv", ctx, list(ctx[0]))
for name, found in (("a", [fixed("t1")]), ("b", [F("t1", Repaired_In="glossary", Reason="new")])):
    lq.put(TMP / (name + "-in.csv"), found, list(found[0]))
    lq.put(TMP / "r.csv", [{"Key": r["Key"], "Locale": "de-DE", "Read": "yes", "Checks": "review"} for r in ctx], ["Key", "Locale", "Read", "Checks"])
    cli(lq, "score", TMP / "m.json", TMP / (name + "-in.csv"), "--read", TMP / "r.csv", "--context", TMP / "c.csv", "--out", TMP / (name + ".csv"))
got = lq.rows_of(TMP / "b-read.csv")
case("score keeps the texts that were read", len(got) == 100 and got[0] == {"Key": "t0", "Locale": "de-DE", "Scope": "everything else", "Source_Text": "Text 0", "Checks": "review"}, got[:1])
args = ("make", TMP / "b.csv", "--before", TMP / "a.csv", "--out", TMP / "rep.html")
code, said = cli(rp, *args, "--names", "1.5,1.6")
got = lq.rows_of(TMP / "rep-faults.csv")
case("the report and its table are written", code == 0 and got[0]["Place"] == "glossary" and got[0]["Place_By"] == "decided" and got[0]["Came_Back_From"] == "1.5" and "from 1.5 to 1.6" in (TMP / "rep.html").read_text(encoding="utf-8"), (code, said, got))
case("it replaces nothing", cli(rp, *args)[0] == 2)
case("names have to be as many as versions", "2 versions" in cli(rp, "make", TMP / "b.csv", "--before", TMP / "a.csv", "--names", "x", "--out", TMP / "z.html")[1])
(TMP / "b-read.csv").rename(TMP / "gone.csv")
case("without the texts that were read it stops and says what to do", "Count this version again" in cli(rp, "make", TMP / "b.csv", "--out", TMP / "z.html")[1])
case("the words can be written out", cli(rp, "labels", "--out", TMP / "l.json")[0] == 0 and json.loads((TMP / "l.json").read_text(encoding="utf-8")) == rp.LABELS)
case("an unknown option is refused", cli(rp, *args, "--fast")[0] == 2)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
