#!/usr/bin/env python3
"""Tests of source_check.py, l10n_options.py and review_page.py with an invented rental of tools. No model is run."""
import contextlib, csv, io, json, pathlib, re, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_options as lo
import review_page as rp
import source_check as sc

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


def quiet(what, argv):
    with contextlib.redirect_stdout(io.StringIO()) as said:
        code = what(argv)
    return code, said.getvalue()


# ---- the source
def signs(text, lang="en", terms=(), **more):
    return {r["Sign"] for r in sc.look([dict({"Key": "k", "Source_Text": text, "Source_Locale": lang}, **more)], terms)}


for text, sign in (("Open", "SRC-01"), ("You may not leave it on.", "SRC-02"), ("Valid until 18:00", "SRC-02"), ("Do not stop unless it is not wet.", "SRC-03"), ("It could not be saved.", "SRC-04"), ("Delete ", "SRC-05"), ("Bring back the", "SRC-05"), ("{0} is ready", "SRC-06"), ("{count} days left", "SRC-07"), ("Day(s)", "SRC-07"),
                   ("Until 03/04/2027", "SRC-08"), ("Connect the OBD plug", "SRC-09"), ("word " * 26 + "end.", "SRC-10"), ("TODO title", "SRC-12")):
    case("found: %s in '%s'" % (sign, text[:30]), sign in signs(text), signs(text))
for text in ("The drill is ready.", "Open the box", "May 5, 2027", "Due 25/04/2027", "{tool_name} is ready", "{count, plural, one {# day} other {# days}} left", "SAVE CHANGES", "Pay 12 €"):
    case("quiet: '%s'" % text, not signs(text), signs(text))
case("a known role settles order or state", "SRC-01" not in signs("Open", Role="button"))
case("a term explains an abbreviation", "SRC-09" not in signs("Connect the OBD plug", terms=[{"Term_Source": "OBD"}]))
case("a described variable is no riddle", "SRC-06" not in signs("{0} is ready", Variables="{0} = name of the tool"))
case("Vietnamese has its own words", "SRC-01" in signs("Tắt", "vi") and "SRC-02" in signs("Bạn có thể đổi máy.", "vi"))
case("English words are not looked for in German", not signs("Open may not", "de"))
two = [{"Key": "a", "Source_Text": "Free", "Source_Locale": "en"}, {"Key": "b", "Source_Text": "Free", "Source_Locale": "en", "Role": "state"}]
case("one text in two places asks for the roles", [r["Key"] for r in sc.look(two) if r["Sign"] == "SRC-11"] == ["a", "b"])
C = [{"Key": "a", "Source_Text": "Hold", "Question": "", "Notes": "", "Context_Status": "READY"}, {"Key": "b", "Source_Text": "It is late.", "Question": "", "Notes": "", "Context_Status": "READY"}, {"Key": "c", "Source_Text": "Fine", "Question": "", "Notes": "", "Context_Status": "READY"}]
ask = dict(Key="a", Outcome="ASK", Reading_A="reserve", Reading_B="keep pressed", Question="Reserve, or keep pressed?")
new, n, f = sc.apply(C, [ask])
case("an open question holds back its own text only", [r["Context_Status"] for r in new] == ["HOLD", "READY", "READY"] and new[0]["Question"] == ask["Question"] and not f, new)
again, n, f = sc.apply(new, [dict(ask, Answer="reserve", Decided_By="Lan")])
case("an answer frees it and goes into the record", again[0]["Context_Status"] == "READY" and not again[0]["Question"] and "Means: reserve (Lan)" in again[0]["Notes"], again[0])
other, _, _ = sc.apply([dict(new[0], Question="Which screen? | " + ask["Question"])], [dict(ask, Answer="reserve")])
case("another open question stays", other[0]["Context_Status"] == "HOLD" and other[0]["Question"] == "Which screen?", other)
case("a new source text needs a person", "needs the name" in " ".join(sc.apply(C, [dict(Key="b", Outcome="REPAIR", New_Source="The drill is late.")])[2]))
r, n, f = sc.apply(C, [dict(Key="b", Outcome="REPAIR", New_Source="The drill is late.", Decided_By="Lan")])
case("reworded, with the earlier words kept as evidence", r[1]["Source_Text"] == "The drill is late." and "It is late." in r[1]["Evidence"] and C[1]["Source_Text"] == "It is late.", r[1])
r, n, f = sc.apply(C, [dict(Key="b", Outcome="REPAIR", Proposed_Source="The drill is late.")])
case("a proposal alone changes nothing", r[1]["Source_Text"] == "It is late.")
case("an unread sign is counted, a question without readings is refused", sc.apply(C, [dict(Key="c", Outcome="LOOK")])[1]["unread"] == 1 and "both readings" in sc.apply(C, [dict(Key="a", Outcome="ASK", Question="?")])[2][0])
sc.write(TMP / "s.csv", [dict(r, Source_Locale="en") for r in C], list(C[0]) + ["Source_Locale"])
case("a table with answers is not written over", quiet(sc.main, ["look", str(TMP / "s.csv"), "--out", str(TMP / "o.csv")])[0] == 1 and quiet(sc.main, ["look", str(TMP / "s.csv"), "--out", str(TMP / "o.csv")])[0] == 2)

# ---- versions
one = dict(Key="hold", Locale="de-DE", Option="1", Target="Vormerken", Literal="note down", Literal_By="SAME_MODEL_ISOLATED", Differs="not binding", Effect="short", Basis="", Recommended="yes", Reason="fits")
sec = dict(one, Option="2", Target="Reservieren", Literal="reserve", Differs="binding", Recommended="", Reason="")
X = [{"Key": "hold", "Source_Text": "Hold", "Source_Locale": "en", "Role": "button"}]
case("a full table has no fault", lo.check([one, sec], X)[0] == [], lo.check([one, sec], X))
for name, table, word in (("one version", [one], "no choice"), ("four versions", [one, sec, dict(sec, Option="3", Target="A"), dict(sec, Option="4", Target="B")], "three at most"), ("equal words", [one, dict(sec, Target="vormerken ")], "same words"), ("no recommendation", [dict(one, Recommended=""), sec], "exactly one"),
                          ("no reason", [dict(one, Reason=""), sec], "no Reason"), ("no literal meaning", [one, dict(sec, Literal="")], "Literal is empty"), ("nobody named for it", [one, dict(sec, Literal_By="")], "Literal_By"), ("a lost variable", [one, dict(sec, Target="{x} reservieren")], "placeholder")):
    case("refused: " + name, word in " ".join(lo.check(table, X)[0]), lo.check(table, X))
T = [{"Key": "hold", "Locale": "de-DE", "Target": "Unverbindlich vormerken", "Target_Status": "APPROVED", "Back_EN": "reserve"}, {"Key": "x", "Locale": "de-DE", "Target": "Ja", "Target_Status": "AI_CHECKED"}]
d = dict(Key="hold", Locale="de-DE", Seen="Unverbindlich vormerken", Decision="option", Option="1", Target="", Comment="shorter", Decided_By="Lan")
new, o, n = lo.take(T, [d], [one, sec])
case("chosen words go in as DRAFT, never as approved", (new[0]["Target"], new[0]["Target_Status"], new[0]["Back_EN"]) == ("Vormerken", "DRAFT", "") and "Lan" in new[0]["Change_Reason"] and new[1] == T[1] and T[0]["Target_Status"] == "APPROVED", new)
new, o, n = lo.take(T, [dict(d, Seen="Merken")], [one, sec])
case("a decision about other words stays open", new[0]["Target"] == "Unverbindlich vormerken" and "changed since" in o[0]["Issue"], o)
new, o, n = lo.take(T, [dict(d, Decision="ok", Option="")], [])
case("leaving it raises no status", new[0] == T[0] and not o)
case("a wish becomes an open row", "asked to change: shorter" == lo.take(T, [dict(d, Decision="change", Option="")])[1][0]["Issue"])
case("no name, no decision; no version, no choice", "needs a name" in stops(lo.take, T, [dict(d, Decided_By="")], [one]) and "not in the options" in stops(lo.take, T, [d], []))

# ---- the page
txt = lambda i, w, x, y, wide: {"id": i, "name": w, "type": "TEXT", "characters": w, "absoluteBoundingBox": {"x": x, "y": y, "width": wide, "height": 24}, "style": {"fontFamily": "Noto Sans", "fontSize": 16, "textAutoResize": "HEIGHT"}}
DESIGN = {"document": {"id": "0:0", "name": "D", "type": "DOCUMENT", "children": [{"id": "0:1", "name": "P", "type": "CANVAS", "children": [
    {"id": "1:1", "name": "Drill <b>", "type": "FRAME", "absoluteBoundingBox": {"x": 0, "y": 0, "width": 320, "height": 480}, "children": [txt("1:2", "Drill", 16, 20, 280), {"id": "1:3", "name": "Button", "type": "INSTANCE", "componentId": "c", "layoutMode": "HORIZONTAL", "paddingLeft": 16, "paddingRight": 16, "absoluteBoundingBox": {"x": 16, "y": 400, "width": 130, "height": 44}, "children": [txt("1:4", "Hold", 32, 410, 98)]}]}]}]}, "components": {}, "componentSets": {}}
CON = [{"Key": "title", "Source_Text": "Drill", "Source_Locale": "en", "Node_ID": "1:2", "Screen": ""}, {"Key": "hold", "Source_Text": "Hold", "Source_Locale": "en", "Node_ID": "1:4", "Max_Lines": "1", "Role": "button", "Screen": ""}] + [{"Key": "m%d" % i, "Source_Text": "Line %d" % i, "Source_Locale": "en", "Node_ID": "", "Screen": "Mail"} for i in range(10)]
TR = [{"Key": "title", "Locale": "de-DE", "Target": "</script><script>window.hit=1</script>", "Back_EN": "drill"}, {"Key": "hold", "Locale": "de-DE", "Target": "Unverbindlich vormerken", "Back_EN": "reserve"}, {"Key": "hold", "Locale": "ar", "Target": "احجز"}, {"Key": "old", "Locale": "ar", "Target": "x"}]
page, say = rp.make(CON, TR, DESIGN, options=[one, sec], found=[("title", "de-DE", {"text": "odd <img src=x onerror=alert(1)>", "hard": True, "fit": False})])
data = json.loads(re.search(r'id="data">(.*?)</script>', page, re.S).group(1))
case("a text of the project never becomes code of the page", page.count("<script") == 2 and "onerror=alert" not in page.replace("\\u003cimg src=x onerror=alert(1)\\u003e", ""), page.count("<script"))
case("nothing is loaded from outside", "default-src 'none'" in page and not re.search(r"""(?:src|href)=["']?https?:|fetch\(|XMLHttp|WebSocket""", page))
case("a drawn screen, and long lists in pages of eight", [(s["name"], len(s["keys"])) for s in data["screens"]] == [("Drill <b>", 2), ("Mail (1)", 8), ("Mail (2)", 2)], [s["name"] for s in data["screens"]])
case("right to left is known, versions stand with their text", data["rtl"] == ["ar"] and len(data["texts"]["hold"]["to"]["de-DE"]["options"]) == 2)
case("what is left out or cannot be judged is said", any("1 translations belong to no text" in s for s in say) and any("no literal meaning" in s for s in say), say)
case("a design without these texts stops", "stands in this design" in stops(rp.make, [dict(CON[0], Node_ID="9:9")], TR, DESIGN))
case("a second translation of one text stops", "two translations" in stops(rp.make, CON, TR + [TR[1]], DESIGN))
case("a label that lost its {} stops", "f_lines" in stops(rp.make, CON, TR, DESIGN, labels={"f_lines": "zu lang"}))
with open(TMP / "f.csv", "w", newline="", encoding="utf-8") as h:
    csv.writer(h).writerows([["Key", "Verdict", "Finding", "Room_px"], ["hold", "FAIL", "2 lines", "98"], ["title", "PASS", "", "280"]])
case("findings of a table without Locale take the one named", rp.findings(TMP / "f.csv", "de-DE") == [("hold", "de-DE", {"text": "2 lines", "hard": True, "fit": True})] and "Locale" in stops(rp.findings, TMP / "f.csv"))
(TMP / "p.svg").write_text("<svg/>")
case("a picture that could hold code is refused", "PNG" in stops(rp.picture, "p.svg", TMP))
try:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        p.chromium.launch().close()
    ready = True
except Exception:
    ready = False
if ready:
    (TMP / "r.html").write_text(page, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch()
        t = b.new_page(viewport={"width": 1300, "height": 800})
        faults = []
        t.on("pageerror", lambda e: faults.append(str(e)))
        t.goto((TMP / "r.html").as_uri())
        t.wait_for_selector("body[data-ready]")
        case("it opens without a fault and runs nothing of the texts", not faults and t.evaluate("window.hit") is None, faults)
        case("too long is marked by the browser itself", "Does not fit: 1" in t.inner_text("table"), t.inner_text("table"))
        t.keyboard.press("PageDown")
        t.click("text=. Does not fit")
        t.click("text=Take this version >> nth=0")
        case("a chosen version stands in the drawing and is measured again", "Vormerken" in t.inner_text("#stage .col:nth-child(2) .view") and "Does not fit" not in t.inner_text("#stage"), t.inner_text("#stage"))
        t.fill("#comment", "=1+1")
        t.click("#save")
        case("no name: nothing is saved", "need" in t.inner_text("#done"))
        t.fill("#name", "Lan")
        with t.expect_download() as got:
            t.click("#save")
        got.value.save_as(TMP / "decisions.csv")
        b.close()
    rows = lo.read(TMP / "decisions.csv")
    case("the decision comes back as a table, a comment is no formula", len(rows) == 1 and (rows[0]["Decision"], rows[0]["Option"], rows[0]["Decided_By"], rows[0]["Comment"]) == ("option", "1", "Lan", "'=1+1"), rows)
    case("and goes into the translations", lo.take([r for r in TR if r["Key"] == "hold"], rows, [one, sec])[0][0]["Target"] == "Vormerken")
else:
    skipped += 6
    print("SKIPPED the page in a browser: playwright or its browser is missing here (6 cases)")

shutil.rmtree(TMP)
print("%d tests: %s%s" % (done, "ALL PASSED" if not bad else "%d FAILED" % bad, ", %d SKIPPED" % skipped if skipped else ""))
sys.exit(1 if bad else 0)
