#!/usr/bin/env python3
"""Tests of figma_context.py, screen_fit.py, the workbook way of l10n_benchmark.py and l10n_report.py with an invented design. No model is run."""
import copy, json, pathlib, shutil, sys, tempfile, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figma_context as fc
import l10n_benchmark as lb
import l10n_report as rep
import l10n_rounds as lr
import project_book as pb
import screen_fit as sf

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = skipped = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:700])


def stops(what, *a, **k):
    try:
        what(*a, **k)
        return ""
    except ValueError as err:
        return str(err)


def text(i, words, x, y, w=200, h=24, name=None, **style):
    return {"id": i, "name": name or words, "type": "TEXT", "characters": words, "absoluteBoundingBox": {"x": x, "y": y, "width": w, "height": h}, "style": dict({"fontFamily": "Invented Sans", "fontSize": 16, "textAutoResize": "HEIGHT"}, **style)}


def part(i, comp, x, y, w, kids, to=None, props=None, h=44):
    r = {"id": i, "name": comp, "type": "INSTANCE", "componentId": comp, "layoutMode": "HORIZONTAL", "paddingLeft": 16, "paddingRight": 16, "absoluteBoundingBox": {"x": x, "y": y, "width": w, "height": h}, "children": kids, "componentProperties": props or {}}
    if to:
        r["interactions"] = [{"actions": [{"destinationId": to}]}]
    return r


def frame(i, name, x, kids, **more):
    return dict({"id": i, "name": name, "type": "FRAME", "absoluteBoundingBox": {"x": x, "y": 0, "width": 320, "height": 480}, "children": kids}, **more)


D = {"document": {"id": "0:0", "name": "D", "type": "DOCUMENT", "children": [{"id": "0:1", "name": "Tools", "type": "CANVAS", "children": [
    frame("1:1", "Drill", 0, [text("1:2", "Drill", 16, 20, fontSize=24), text("1:3", "Free until 18:00", 16, 70), part("1:4", "c:btn", 16, 120, 120, [text("1:5", "Hold", 32, 130, 88, name="label_cancel_link")], to="2:1", props={"State": {"value": "Default", "type": "VARIANT"}}), dict(text("1:6", "Old text", 16, 300), visible=False)]),
    frame("2:1", "Drill reserved", 400, [text("2:2", "Reserved", 416, 20, fontSize=24), part("2:3", "c:badge", 416, 70, 90, [text("2:4", "Hold", 432, 80, 58)], h=30)]),
    frame("3:1", "Drill [de]", 800, [text("3:2", "Reservieren", 816, 20)])]}]},
    "components": {"c:btn": {"name": "State=Default", "componentSetId": "s:btn"}, "c:badge": {"name": "Badge"}}, "componentSets": {"s:btn": {"name": "Button"}}}
S = [{"Key": "drill.hold", "Source_Text": "Hold", "Node_ID": "1:5"}, {"Key": "drill.held", "Source_Text": "Hold", "Node_ID": "2:4"}, {"Key": "drill.free", "Source_Text": "Free till 18:00", "Node_ID": "1:3"}, {"Key": "voice.hold", "Source_Text": "Please hold the button"}]
rows = fc.read(D, S, [{"Key": "drill.hold", "Rule": "Only for members"}], ["de"])
at = {r["Node_ID"]: r for r in rows if r["Node_ID"]}
h = at["1:5"]
case("part, state, words beside, way on and requirement stand with the text", (h["Role"], h["State"], h["Component"], h["Condition"]) == ("button", "Default", "Button", "Only for members") and "Free until 18:00" in h["Beside"] + h["Before"] and h["Leads_To"] == "Drill reserved", h)
case("the screen after it knows where people come from", at["2:2"]["Comes_From"] == 'Drill by "Hold"', at["2:2"])
case("same words, other part: two rows with their own keys", (h["Key"], at["2:4"]["Key"], at["2:4"]["Role"]) == ("drill.hold", "drill.held", "badge"))
case("a layer name that says something else is a question, not a meaning", "label_cancel_link" in h["Question"] or h["Layer_Name"] == "label_cancel_link" and "cancel" not in h["Role"], h)
case("table and design say different words: held with a question", at["1:3"]["Context_Status"] == "HOLD" and "Free till" in at["1:3"]["Question"], at["1:3"])
case("hidden texts and frames of other languages are left out", "1:6" not in at and "3:2" not in at)
v = next(r for r in rows if r["Key"] == "voice.hold")
case("a text without a place stays and says so", v["Evidence"] == "TABLE_ONLY" and not v["Node_ID"])
case("what happens after pressing is not invented", all(r["Consequence"] == "" for r in rows))
g = fc.groups(rows)
case("equal words with other parts are kept apart", len(g) == 1 and g[0]["verdict"].startswith("KEEP APART"), g)
two = fc.read(D, [{"Key": "one", "Source_Text": "Hold"}, {"Key": "two", "Source_Text": "Hold"}], skip=["de"])
case("words that stand under two keys are not guessed", all(r["Context_Status"] == "HOLD" for r in two if r["Source_Text"] == "Hold"))
E2 = copy.deepcopy(D)
for f in E2["document"]["children"][0]["children"]:
    for n, _ in fc.walk(f):
        if n["type"] == "TEXT" and n["characters"] == "Hold":
            n["boundVariables"] = {"characters": {"id": "V:9"}}
one = fc.groups(fc.read(E2, [{"Key": "hold", "Source_Text": "Hold", "Resource": "V:9"}], skip=["de"]))
case("one resource in two roles is named", one and one[0]["verdict"].startswith("ONE KEY"), one)
case("an empty file stops", fc.main(["read", str(TMP / "none.json"), "--out", str(TMP / "x.csv")]) == 2)

# ---- several answers of the design tool, and the room of a text
half = lambda kids, start, end: {"document": {"id": "0:0", "name": "D", "type": "DOCUMENT", "children": [{"id": "0:1", "name": "P", "type": "CANVAS", "children": kids}]}, "components": {}, "componentSets": {}, "start": start, "next": end}
A = half([frame("5:1", "Rent", 0, [text("5:2", "One", 16, 20)])], 0, 4)
B = half([frame("5:1", "Rent", 0, [text("5:3", "Two", 16, 60)]), frame("6:1", "Paid", 400, [text("6:2", "Three", 416, 20)])], 4, None)
whole = fc.join([copy.deepcopy(B), copy.deepcopy(A)])
case("parts are joined in the order of the file, a layer in two parts stands once", [r["Node_ID"] for r in fc.read(whole)] == ["5:2", "5:3", "6:2"] and len(whole["document"]["children"][0]["children"]) == 2, whole)
case("a missing part is named", "START = 4" in stops(fc.join, [A]) and "START = 0" in stops(fc.join, [B]) and "starts at 4" in stops(fc.join, [A, half([], 9, None)]))
(TMP / "part.json").write_text(json.dumps(A))
case("a part alone is not read as the whole design", fc.main(["read", str(TMP / "part.json"), "--out", str(TMP / "x.csv")]) == 2 and not (TMP / "x.csv").exists())
row = part("7:3", "c:btn", 16, 20, 200, [{"id": "7:4", "name": "Picture", "type": "VECTOR", "absoluteBoundingBox": {"x": 32, "y": 30, "width": 24, "height": 24}}, text("7:5", "Hold", 64, 30, 60)])
row["itemSpacing"] = 8
card = {"id": "7:6", "name": "Card", "type": "FRAME", "absoluteBoundingBox": {"x": 16, "y": 100, "width": 200, "height": 60}, "children": [text("7:7", "A long line that leaves its card", 32, 110, 300, textAutoResize="WIDTH_AND_HEIGHT")]}
size = {r["Node_ID"]: r for r in fc.read(half([frame("7:1", "Rent", 0, [row, card])], 0, None))}
case("a picture in the same row takes room from the text", size["7:5"]["Width"] == 136, size["7:5"]["Width"])
case("a text that runs out of its card has the room of the card and a question", size["7:7"]["Width"] == 184 and "wider than its room" in size["7:7"]["Question"] and size["7:7"]["Context_Status"] == "READY", size["7:7"])
js = (pathlib.Path(__file__).resolve().parent / "figma_variant.js")
case("fit in the design tool is not measured with bounds that a frame has cut", not js.is_file() or "absoluteRenderBounds" not in "\n".join(x.split("//")[0] for x in js.read_text(encoding="utf-8").splitlines()))

# ---- drawing
html = sf.page(D, {"1:5": 'Anhalten <script>alert(1)</script> & "mehr"'}, "de-DE")
case("a translation cannot become code of the page", "<script" not in html and "&lt;script&gt;" in html)
case("right to left for the languages that need it", 'dir="rtl"' in sf.page(D, {}, "ar") and 'dir="rtl"' not in html)
M = {"lost": "", "word": 40, "room": 88, "need": 60, "lines": 1, "own": False, "out": False, "off": False, "over": False, "tall": False, "spaced": False, "font": True}
J = lambda loc="de-DE", target="Halten", **k: sf.judge(dict(M, **k), {"Max_Lines": "1"}, target, loc)
case("room enough", J()[0] == "PASS")
case("another font than that of the design is never a pass", J(font=False)[0] == "LOOK")
case("each kind of trouble fails", all(J(**k)[0] == "FAIL" for k in ({"lines": 2}, {"word": 99}, {"own": True}, {"out": True}, {"off": True}, {"over": True}, {"tall": True}, {"lost": "ậ"})))
x = J(lines=2, need=176, target="Zwanzig Zeichen lang")
order = [x[2].find(w) for w in ("let the part grow", "change the layout", "if the room is fixed", "says the same in about 10 characters", "a short form", "give it to design")]
case("room in the layout comes before another wording, a smaller font never", -1 not in order and order == sorted(order) and "Never a smaller font" in x[2], x)
case("no length is named where the width is not the trouble", "characters" not in J(own=True)[2] and "{" not in J(own=True)[2])
case("mixed direction is looked at", J("ar", "وصل 15:30")[0] == "LOOK" and J("ar", "وصل")[0] == "PASS")
case("a long line without spaces is no single word", J("ja-JP", "予約が完了しました", word=99, lines=1)[0] == "PASS")
case("of a text with branches the longest one is drawn", sf.longest("{n, plural, one {# day} other {# long days}} left") == "12 long days left" and sf.longest("{name} left") == "{name} left")
case("spaced Arabic letters fail", J("ar", "وصل", spaced=True)[0] == "FAIL")
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        p.chromium.launch().close()
    ready = True
except Exception:
    ready = False
if ready:
    q = [r for r in rows if r["Node_ID"]]
    f = {r["Node_ID"]: r for r in sf.measure(D, q, {"1:5": "Jetzt unverbindlich vormerken", "1:3": "Frei bis 18:00"}, "de-DE", TMP / "fit", pictures=True)}
    case("drawn here: what is too long fails, what fits does not", f["1:5"]["Verdict"] == "FAIL" and f["1:3"]["Verdict"] in ("PASS", "LOOK"), f)
    case("the evidence never names the design tool", all(r["Evidence"] == "RENDERED_FROM_EXPORT" for r in f.values()))
    case("a picture is there for the screen with a fault", (TMP / "fit" / f["1:5"]["Picture"]).is_file())
else:
    skipped += 3
    print("SKIPPED drawing in a browser: playwright or its browser is missing here (3 cases)")

# ---- the agency's workbook
lb.template(TMP / "v.xlsx", True)
case("a template is not written over a file", "exists" in stops(lb.template, TMP / "v.xlsx"))
lr.put(TMP / "ai.csv", [{"Key": k, "Locale": l, "Target": "T-" + k + l} for k in ("loan.start", "loan.late") for l in ("de-DE", "vi-VN")], ["Key", "Locale", "Target"])
items, arms, notes, rules = lb.take_in(TMP / "v.xlsx", [("ai", TMP / "ai.csv")])
case("texts of the agency are joined by their code", arms == ["vendor", "ai"] and len(items) == 4 and {(r["Key"], r["Locale"]): r["vendor"] for r in items}["loan.late", "de-DE"] == "Bitte heute zurückbringen" and all(r["ai"] for r in items), items)
case("screen, risk and set come along", items[0]["Screen"] and items[0]["Risk"] and items[0]["Set"] == "held-out", items[0])
pb.write_book(TMP / "w.xlsx", [{"name": "Strings", "rows": [["ID", "English"], ["a", "Open"]], "head": 1}, {"name": "Agency", "rows": [["Text ID", "Language", "Translation"], ["a", "German", "Öffnen"], ["zz", "German", "Weg"]], "head": 1}])
items2, _, notes2, _ = lb.take_in(TMP / "w.xlsx", [])
case("own headings, one row for each language, and unknown codes are named", [r["vendor"] for r in items2] == ["Öffnen"] and items2[0]["Locale"] == "de" + items2[0]["Locale"][2:] and "zz" in " ".join(notes2), (items2, notes2))
case("a workbook without the agency stops", "needs the sheets" in stops(lb.take_in, TMP / "ctx.xlsx", []) if pb.write_book(TMP / "ctx.xlsx", [{"name": "Strings", "rows": [["ID", "English"], ["a", "Open"]], "head": 1}]) is None else False)
(TMP / "in").mkdir()
pb.write_book(TMP / "in/memory.xlsx", [{"name": "Old", "rows": [["x", "Bitte heute zurückbringen und unterschreiben"]], "head": 0}])
rich = [dict(r, vendor="Bitte heute zurückbringen und unterschreiben") if r["Key"] == "loan.late" else r for r in items]
WORDS = "drill saw ladder hammer tent lamp rope wheel stove kettle clock chair".split()
many = [dict(r, Key="%s%d" % (r["Key"], n), Source_Text="%s: %s" % (WORDS[n], r["Source_Text"]), Screen="S%d" % (n % 6), vendor=r["vendor"] + str(n)) for n in range(12) for r in items]
lr.put(TMP / "items.csv", many, list(many[0]))
lb.plan(TMP / "items.csv", arms, "vendor", 5, TMP / "bench", None, 3)
key = json.loads((TMP / "bench/sealed/key.json").read_text())
j = []
for i, k in key.items():
    for l, ways in k["labels"].items():
        if "ai" in ways:
            j.append({"Item": i, "Label": l, "Severity": "Major" if k["Key"].startswith("loan.late") else "None", "Category": "accuracy", "Reason": "says something else", "Choice": ""})
    j.append({"Item": i, "Label": "best", "Severity": "", "Category": "", "Reason": "", "Choice": next(l for l, w in k["labels"].items() if "vendor" in w)})
lr.put(TMP / "j.csv", j, list(j[0]))
r = lb.score(TMP / "bench", [TMP / "j.csv"])
q = r["groups"][0]["pairs"][0]
case("each pair of ways has its difference and interval", (q["from"], q["to"], q["mean"]) == ("vendor", "ai", 250.0) and q["low"] is not None and "more errors with ai" in q["reads"], q)
case("not worse stays unproven, and what is missing is said", r["groups"][0]["arms"]["ai"]["not_worse_than_reference"] == "NOT YET VERIFIED" and "a qualified person among the reviewers" in r["groups"][0]["arms"]["ai"]["missing_for_it"])
lr.put(TMP / "j2.csv", [dict(x, Severity="terrible") if x["Severity"] == "Major" else x for x in j], list(j[0]))
case("a severity nobody knows is not counted as harmless", "Terrible" in stops(lb.score, TMP / "bench", [TMP / "j2.csv"]))

# ---- workbooks for managers
lr.put(TMP / "c.csv", [{"Key": "k1", "Source_Text": "Hold the drill", "Source_Locale": "en-GB", "Role": "button", "Risk": "3"}, {"Key": "k2", "Source_Text": "=1+1", "Source_Locale": "en-GB", "Role": "label", "Risk": "3"}], ["Key", "Source_Text", "Source_Locale", "Role", "Risk"])
lr.main(["start", str(TMP / "c.csv"), "--locale", "de-DE", "--out", str(TMP / "run"), "--mode", "quick"])


def fill(name, rows, session):
    lr.put(TMP / "run" / name / lr.load(TMP / "run")["folders"][name]["returns"], rows, list(rows[0]))
    (TMP / "run" / name / "who.json").write_text(json.dumps({"method": "SAME_MODEL_ISOLATED", "model": "one", "session": session}))


fill("r1/translate-a", [{"Key": "k1", "Target": "Bohrer vormerken", "Note": ""}, {"Key": "k2", "Target": "=1+1", "Note": ""}], "a")
lr.step(TMP / "run")
fill("r1/review", [{"ID": x["ID"], "Verdict": "FAIL" if x["Key" if "Key" in x else "ID"] == "k1" or "Bohrer" in x["Candidate"] else "PASS", "Severity": "Minor" if "Bohrer" in x["Candidate"] else "", "Category": "style", "Evidence": "", "Reason": "", "Better": ""} for x in lr.rows_of(TMP / "run/r1/review/input.csv")], "b")
lr.step(TMP / "run")
lr.close(TMP / "run")
case("five workbooks", rep.main(["make", str(TMP / "books"), str(TMP / "run"), "--bench", str(TMP / "bench"), str(TMP / "j.csv")]) == 0 and all((TMP / "books" / b).is_file() for b in rep.BOOKS))
lr.put(TMP / "readers.csv", [{"Session": "1", "Locale": "de-DE", "Reader": "R1", "Key": "k1", "Version": "", "Result": "WRONG", "Kind": "translation", "Read_As": "sell it"}], ["Session", "Locale", "Reader", "Key", "Version", "Result", "Kind", "Read_As"])
own = lr.rows_of(TMP / "run/strings.csv")
lr.put(TMP / "run/strings.csv", [dict(x, Risk="1") if x["Key"] == "k1" else x for x in own], list(own[0]))
rep.main(["make", str(TMP / "books3"), str(TMP / "run"), "--need", "checked", "--readers", str(TMP / "readers.csv")])
gates = " ".join(str(v) for s in pb.read_file(TMP / "books3" / rep.BOOKS[3])[0] for v in s.cells.values())
case("a text of risk 1 that a reader misread makes the language not ready, also at the lower level", "NOT READY" in gates and "1 stopped: k1" in gates and "0 of 1 texts of Risk 1" in gates, gates)
import hashlib
stands = {x["Key"]: x["Target"] for x in rep.lr.collect([str(TMP / "run")])[0]["Final translations"] if x["Locale"] == "de-DE"}


def looked(name, version, target):
    lr.put(TMP / (name + "-r.csv"), [{"Locale": "de-DE", "Reader": "R1", "Key": "k1", "Version": version, "Result": "RIGHT"}], ["Locale", "Reader", "Key", "Version", "Result"])
    lr.put(TMP / (name + "-v.csv"), [{"Locale": "de-DE", "Key": k, "Target": target or v, "Verdict": "PASS", "Evidence": "drawn"} for k, v in stands.items()], ["Locale", "Key", "Target", "Verdict", "Evidence"])
    rep.main(["make", str(TMP / name), str(TMP / "run"), "--need", "checked", "--readers", str(TMP / (name + "-r.csv")), "--visual", str(TMP / (name + "-v.csv"))])
    return " ".join(str(v) for s in pb.read_file(TMP / name / rep.BOOKS[3])[0] for v in s.cells.values())


now, old, unsaid = looked("now", hashlib.sha256(stands["k1"].encode("utf-8")).hexdigest()[:16], ""), looked("old", "0" * 16, "Other words"), looked("unsaid", "", "")
case("readers and pictures count for the words they saw", "0 stopped; 1 of 1 texts of Risk 1" in now and "2 of 2 texts, 0 without room" in now, now)
case("for other words they prove nothing", "0 stopped; 0 of 1 texts of Risk 1" in old and "0 of 2 texts, 0 without room" in old, old)
case("nor does a reader test that names no version", "0 stopped; 0 of 1 texts of Risk 1" in unsaid, unsaid)
lr.put(TMP / "run/strings.csv", own, list(own[0]))
import l10n_quality as lq
read, found, every = lq.from_run([TMP / "run"])
case("a closed run gives the quality model its texts and the findings on the final words", len(every) == 2 and len(read) == 2 and [(f["Key"], f["Severity"], f["Category"]) for f in found] == [("k1", "Minor", "style")], (read, found))
locales = sorted({r["Locale"] for r in rep.lr.collect([str(TMP / "run")])[0]["Final translations"]})


def weighed(name, outcome):
    rep.lr.put(TMP / (name + ".csv"), [{"Key": "k1", "Locale": l, "Outcome": outcome} for l in locales], ["Key", "Locale", "Outcome"])
    rep.main(["make", str(TMP / name), str(TMP / "run"), "--need", "checked", "--decision", str(TMP / (name + ".csv"))])
    return " ".join(str(v) for s in pb.read_file(TMP / name / rep.BOOKS[3])[0] for v in s.cells.values())


seen = weighed("stopped", "STOP")
case("a stop from the product risk holds a language at the lower level", "1 STOP" in seen and "NOT READY" in seen, seen)
seen = weighed("later", "FIX_LATER")
case("a fault that may wait is counted and holds nothing by itself", "0 STOP, 0 wait for a decision, 0 accepted by a person, 1 for the next version" in seen, seen)
case("faults stand by string, not on a sheet for each kind", [s.name for s in pb.read_file(TMP / "books" / rep.BOOKS[1])[0]] == ["Dashboard", "Strings", "Findings", "Evidence", "Corrections", "Terms"])
case("they are not replaced", rep.main(["make", str(TMP / "books"), str(TMP / "run")]) == 2)
with zipfile.ZipFile(TMP / "books" / rep.BOOKS[0]) as z:
    names, first, second = z.namelist(), z.read("xl/worksheets/sheet1.xml").decode(), z.read("xl/worksheets/sheet2.xml").decode()
case("the overview counts with formulas and has a chart that can be edited", "<f>COUNTIFS(" in first and "xl/charts/chart1.xml" in names and "<drawing " in first)
case("text that looks like a formula stays text", "<f>" not in second and "=1+1" in second)
sheets = {s.name: s for b in rep.BOOKS for s in pb.read_file(TMP / "books" / b)[0]}
flat = " ".join(str(v) for b in rep.BOOKS for s in pb.read_file(TMP / "books" / b)[0] for v in s.cells.values())
case("what was not done says so", "nothing was drawn or measured" in flat and "nobody entered figures" in flat and "NOT YET VERIFIED" in flat)
case("a language is not ready because its numbers look good", "NOT READY" in flat)

shutil.rmtree(TMP)
print("%d tests: %s%s" % (done, "ALL PASSED" if not bad else "%d FAILED" % bad, "" if not skipped else ", %d SKIPPED" % skipped))
sys.exit(1 if bad else 0)
