#!/usr/bin/env python3
"""Tests of l10n_state.py: each kind of change reaches what it has to reach and nothing else."""
import contextlib, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_state as ls

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0
V, S, R, B, X, U = ls.VALID, ls.STALE, ls.RECHECK, ls.BLOCKED, ls.SUPERSEDED, ls.UNSEEN


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:900])


TEXTS = [dict(Key="a", Source_Text="Start the pump", Screen="Pump", Role="button", Width="120", Meaning="Starts the pump", Feature="Pump"), dict(Key="b", Source_Text="The pump is off", Screen="Pump", Role="status", Width="200", Feature="Pump"),
         dict(Key="c", Source_Text="Bring it back by {date}", Screen="Loan", Role="message", Width="300", Feature="Loan"), dict(Key="d", Source_Text="Tool library", Screen="Home", Role="title", Width="300", Feature="Home"), dict(Key="e", Source_Text="Something went wrong", Screen="Loan", Role="error", Width="300", Feature="Loan")]
DONE = [dict(Key=k, Locale=l, Target=t) for l, ts in {"de-DE": dict(a="Pumpe starten", b="Die Pumpe ist aus", c="Bitte bis {date} zurückbringen", d="Werkzeugbibliothek", e="Etwas ging schief"), "vi-VN": dict(a="Bật máy bơm", b="Máy bơm đang tắt", c="Trả lại trước {date}", d="Thư viện dụng cụ", e="Có lỗi xảy ra")}.items() for k, t in ts.items()]
BOOK = {"Project": [["Field", "Value"], ["Project ID", "shed"], ["Source locale", "en-GB"], ["Least check", "STANDARD"]],
        "Terms": [["Source", "Locale", "Target", "Forbidden", "Definition", "Status"], ["pump", "de-DE", "Pumpe", "", "Moves water", "Approved"], ["pump", "vi-VN", "máy bơm", "", "Moves water", "Approved"]],
        "Voice": [["Attribute", "Value", "Locale"], ["Warmth", "Friendly", ""]], "Tone by situation": [["Situation", "Value"], ["error", "Calm"]],
        "Languages": [["Locale", "Rule", "Value", "Status"], ["de-DE", "date order", "day month", "Approved"], ["de-DE", "address", "du", "Approved"]],
        "Translation policy": [["Policy", "Source text", "Status"]], "Constraints": [["Rule", "Value", "Component", "Max Chars"], ["Button", "one line", "button", "18"]], "Domain knowledge": [["Name", "Definition"], ["pump", "Moves water out of the cellar"]]}


def book(name, change=None):
    b = json.loads(json.dumps(BOOK))
    if change:
        change(b)
    p = TMP / (name + ".xlsx")
    if p.exists():
        p.unlink()
    ls.pb.write_book(p, [{"name": k, "rows": v, "head": 1} for k, v in b.items()])
    return str(p)


def fresh(name, approve=True, texts=TEXTS, dims=ls.DIMS[1:-1]):
    p = book(name)
    st = ls.State(TMP / (name + ".db"), p)
    st.record(texts, DONE, p)
    st.checked([dict(Key=t["Key"], Locale=t["Locale"], Target=t["Target"], Dimension=d, Verdict="PASS", Evidence="x") for t in DONE for d in dims])
    if approve:
        st.checked([dict(Key=t["Key"], Locale=t["Locale"], Target=t["Target"], Dimension="Release approval", Verdict="PASS", Approved_By="Invented Person") for t in DONE])
    return st


count = [0]


def after(change=None, texts=None):
    """{(key, locale): {dimension: state}} of the effects."""
    count[0] += 1
    st = fresh("t%d" % count[0])
    p = book("t%dnew" % count[0], change)
    fx = st.impact(texts or TEXTS, p)
    out = {}
    for x in fx:
        out.setdefault((x["Key"], x["Locale"]), {})[x["Dimension"]] = x["State_Now"]
    return out, fx, st, p


def text(k, **m):
    return [dict(x, **m) if x["Key"] == k else x for x in TEXTS]


ALLD = set(ls.DIMS)
o, *_ = after()
case("nothing changed: nothing to do", o == {}, o)
o, fx, *_ = after(texts=text("a", Source_Text="Start the pump now"))
case("another source text: this text in all languages, nothing else", set(o) == {("a", "de-DE"), ("a", "vi-VN")}, o)
case("its translation and meaning are stale, the picture only to look at", o["a", "de-DE"]["Translation"] == o["a", "de-DE"]["Semantic QA"] == S and o["a", "de-DE"]["Visual QA"] == R)
case("the approval does not survive it, and that is said", o["a", "de-DE"]["Release approval"] == S and any("was approved" in x["Approval"] for x in fx))
o, *_ = after(texts=text("a", Meaning="Starts the pump at once, without a question"))
case("another meaning of the same words: meaning stale, words to look at, technique untouched", o["a", "de-DE"]["Semantic QA"] == S and o["a", "de-DE"]["Translation"] == R and "Technical QA" not in o["a", "de-DE"], o)
o, *_ = after(texts=text("a", Width="80"))
case("a narrower button: only the picture and the approval", o == {("a", l): {"Visual QA": S, "Release approval": R} for l in ("de-DE", "vi-VN")}, o)
o, *_ = after(texts=text("a", Font="Other Sans"))
case("another font: only the picture", set(o["a", "de-DE"]) == {"Visual QA", "Release approval"})
o, *_ = after(texts=text("a", Picture="rev-2"))
case("a new picture of the screen: only the picture", set(o["a", "de-DE"]) == {"Visual QA", "Release approval"})
o, *_ = after(texts=text("b", Role="message"))
case("another part on the screen: words and meaning are looked at, not translated again", o["b", "de-DE"]["Translation"] == R and "Technical QA" not in o["b", "de-DE"], o)
o, *_ = after(texts=text("a", Requirement="The pump starts only when the lid is closed"))
case("another requirement: function and meaning", o["a", "de-DE"]["Domain QA"] == S and o["a", "de-DE"]["Semantic QA"] == R and "Visual QA" not in o["a", "de-DE"], o)
o, *_ = after(texts=text("a", Signal="other"))
case("another signal behind the text: domain", o["a", "de-DE"]["Domain QA"] == S and "Linguistic QA" not in o["a", "de-DE"], o)


def term(i, c, v):
    def f(b):
        b["Terms"][i][c] = v
    return f


o, *_ = after(term(1, 2, "Wasserpumpe"))
case("a term changes in one language: its texts there, not in the other language", set(o) == {("a", "de-DE"), ("b", "de-DE")}, o)
case("the words are to be looked at, picture and technique stay valid", o["a", "de-DE"]["Terminology QA"] == S and o["a", "de-DE"]["Translation"] == R and not {"Visual QA", "Technical QA"} & set(o["a", "de-DE"]), o)
o, *_ = after(term(1, 3, "Pumpe"))
case("the word used is forbidden now: stale", o["a", "de-DE"]["Translation"] == S, o)
o, *_ = after(term(1, 4, "Moves air"))
case("the definition changed: the meaning is looked at", o["a", "de-DE"]["Semantic QA"] == R and ("a", "vi-VN") not in o, o)
o, *_ = after(lambda b: b["Terms"].append(["library", "de-DE", "Bücherei", "", "", "Approved"]))
case("a new term nobody could have recorded is found in the texts", set(o) == {("d", "de-DE")} and o["d", "de-DE"]["Terminology QA"] == S, o)
o, *_ = after(lambda b: b["Terms"].append(["wrong", "de-DE", "schief", "", "", "Approved"]))
case("a new term whose word stands there already: terms only", o == {("e", "de-DE"): {"Terminology QA": R, "Release approval": R}}, o)
o, *_ = after(lambda b: b["Terms"].append(["valve", "de-DE", "Ventil", "", "", "Approved"]))
case("a new term no text uses: nothing", o == {}, o)
o, *_ = after(lambda b: b["Terms"].append(["library", "de-DE", "Bücherei", "", "", "Proposed"]))
case("a proposal changes nothing", o == {}, o)
o, *_ = after(lambda b: b["Terms"].pop(1))
case("a term is taken out: its texts are looked at", set(o) == {("a", "de-DE"), ("b", "de-DE")}, o)
o, *_ = after(lambda b: b["Voice"][1].__setitem__(1, "Formal"))
case("another voice: only the language, everywhere", len(o) == 10 and set(o["c", "vi-VN"]) == {"Linguistic QA", "Release approval"}, o)
o, *_ = after(lambda b: b["Tone by situation"][1].__setitem__(1, "Funny"))
case("another tone for errors: only errors", set(o) == {("e", "de-DE"), ("e", "vi-VN")}, o)
o, *_ = after(lambda b: b["Languages"][1].__setitem__(2, "month day"))
case("another order of dates: texts with values, in this language, technique first", set(o) == {("c", "de-DE")} and o["c", "de-DE"]["Technical QA"] == S and "Semantic QA" not in o["c", "de-DE"], o)
o, *_ = after(lambda b: b["Languages"][2].__setitem__(2, "Sie"))
case("another form of address: this language, only the language check", {l for _, l in o} == {"de-DE"} and set(o["a", "de-DE"]) == {"Linguistic QA", "Release approval"}, o)
o, *_ = after(lambda b: b["Translation policy"].append(["PRODUCT_NAME", "Tool library", "Approved"]))
case("a name is locked that was translated before: stale", o["d", "de-DE"]["Translation"] == S and set(k for k, _ in o) == {"d"}, o)
o, *_ = after(lambda b: b["Constraints"][1].__setitem__(3, "12"))
case("less room on buttons: buttons only, no translation", set(k for k, _ in o) == {"a"} and "Translation" not in o["a", "de-DE"], o)
o, *_ = after(lambda b: b["Domain knowledge"][1].__setitem__(1, "Moves water into the garden"))
case("the function is described anew: texts that name it, meaning and domain", set(k for k, _ in o) == {"a", "b"} and o["a", "de-DE"]["Domain QA"] == S and "Visual QA" not in o["a", "de-DE"], o)
o, *_ = after(lambda b: b["Project"][3].__setitem__(1, "HIGH"))
case("stricter checking: technique again, words stay", len(o) == 10 and "Translation" not in o["a", "de-DE"], o)
o, *_ = after(lambda b: b["Voice"][1].append("a remark"))
case("a remark beside a rule changes nothing", o == {}, o)

# ---- codes
o, fx, st, p = after(texts=[dict(x, Key="pump.start") if x["Key"] == "a" else x for x in TEXTS])
case("a code with another name keeps its translation", o == {("a", l): {"Release approval": R} for l in ("de-DE", "vi-VN")}, o)
st.apply(fx, [dict(x, Key="pump.start") if x["Key"] == "a" else x for x in TEXTS], p)
case("and goes on under the new one", {r["Key"]: r["Semantic QA"] for r in st.rows("de-DE")}.get("pump.start") == V and "a" not in {r["Key"] for r in st.rows()})
o, *_ = after(texts=TEXTS[1:])
case("a text that is gone is superseded, not deleted", set(o["a", "de-DE"].values()) == {X}, o)
o, *_ = after(texts=TEXTS + [dict(Key="z", Source_Text="Good morning", Screen="Home", Role="title")])
case("a new text touches no other", o == {}, o)
o, *_ = after(texts=[dict(x, Key="q", Screen="Else") if x["Key"] == "a" else x for x in TEXTS])
case("the same words at another place are no renaming", o["a", "de-DE"]["Translation"] == X, o)

# ---- states
o, fx, st, p = after(texts=text("a", Width="80"))
st.apply(fx, text("a", Width="80"), p)
r = {x["Key"]: x for x in st.rows("de-DE")}
case("worked in: one state changed, words kept, the rest valid", (r["a"]["Visual QA"], r["a"]["Semantic QA"], r["a"]["Target"], r["b"]["Visual QA"]) == (S, V, "Pumpe starten", V), r["a"])
case("a second look finds nothing new", st.impact(text("a", Width="80"), p) == [])
ready, held = st.release("de-DE")
case("the one text is held back with its reason, the others may go", len(ready) == 4 and [h["Key"] for h in held] == ["a"] and "Visual QA" in held[0]["Why"], held)
case("a pass that names no words is refused, and nothing changes", "without Target" in st.checked([dict(Key="a", Locale="de-DE", Dimension="visual qa", Verdict="PASS")])[1][0][3] and len(st.release("de-DE")[0]) == 4)
st.checked([dict(Key="a", Locale="de-DE", Target="Pumpe starten", Dimension="visual qa", Verdict="PASS", Evidence="picture 7")])
no = st.checked([dict(Key="a", Locale="de-DE", Target="Pumpe starten", Dimension="Release approval", Verdict="PASS")])[1]
case("no approval without a name", no and "name" in no[0][3], no)
st.checked([dict(Key="a", Locale="de-DE", Target="Pumpe starten", Dimension="Release approval", Verdict="PASS", Approved_By="Invented Person")])
case("checked and approved again: ready", len(st.release("de-DE")[0]) == 5)
case("a result for other words does not count", st.checked([dict(Key="a", Locale="de-DE", Dimension="Semantic QA", Verdict="PASS", Target="Pumpe an")])[1] != [])
st.checked([dict(Key="b", Locale="de-DE", Dimension="Technical QA", Verdict="FAIL")])
r = {x["Key"]: x for x in st.rows("de-DE")}
case("a failed check blocks, the approval has to be looked at", (r["b"]["Technical QA"], r["b"]["Release approval"]) == (B, R), r["b"])
case("a blocked state is not softened by a smaller change", not [x for x in st.impact(text("b", Source_Text="The pump is off."), p) if x["Dimension"] == "Technical QA" and x["Key"] == "b" and x["Locale"] == "de-DE"])
case("an open check does not become less open", st.checked([dict(Key="b", Locale="de-DE", Dimension="Technical QA", Verdict="perhaps")])[1] != [])
st = fresh("part", approve=False, dims=("Technical QA",))
fx = st.impact(text("a", Width="80"), book("part2"))
case("what was never checked is not reported as to be checked again", fx == [], fx)
case("without a check of the meaning nothing is ready", st.release("de-DE")[0] == [])
st = fresh("twice")
case("recording the same again changes nothing", st.record(TEXTS, DONE, book("twice")) == 0 and all(x["Release approval"] == V for x in st.rows()))
case("other words lose every check", st.record(TEXTS, [dict(Key="a", Locale="de-DE", Target="Pumpe an")], book("twice")) == 1 and next(x for x in st.rows("de-DE") if x["Key"] == "a")["Semantic QA"] == U)
try:
    st.record(text("a", Width="80"), [], book("twice"))
    case("a change is not swallowed by recording", False)
except ValueError as err:
    case("a change is not swallowed by recording", "impact" in str(err))
st = fresh("old")
with st.db:
    st.db.execute("DELETE FROM texts")
fx = st.impact(TEXTS, book("old"))
case("no record of how it was made: everything is looked at", len({(x["Key"], x["Locale"]) for x in fx}) == 10 and all(x["Cause"] == "unrecorded" for x in fx), fx[:1])
try:
    ls.State(TMP / "old.db", book("other", lambda b: b["Project"][1].__setitem__(1, "garage")))
    case("a record is not used for another project", False)
except ValueError as err:
    case("a record is not used for another project", "another project" in str(err))

# ---- files
ls.put(TMP / "s.csv", TEXTS, ["Key", "Source_Text", "Screen", "Role", "Width", "Meaning", "Feature"])
ls.put(TMP / "s2.csv", text("a", Width="80"), ["Key", "Source_Text", "Screen", "Role", "Width", "Meaning", "Feature"])
ls.put(TMP / "d.csv", DONE, ["Key", "Locale", "Target"])
ls.put(TMP / "k.csv", [dict(Key=t["Key"], Locale=t["Locale"], Target=t["Target"], Dimension=d, Verdict="PASS") for t in DONE for d in ls.DIMS[1:-1]], ["Key", "Locale", "Dimension", "Verdict", "Target"])
with contextlib.redirect_stdout(io.StringIO()) as say:
    codes = [ls.main(["record", str(TMP / "f.db"), str(TMP / "s.csv"), str(TMP / "d.csv"), "--project", book("f")]), ls.main(["checked", str(TMP / "f.db"), str(TMP / "k.csv")]),
             ls.main(["impact", str(TMP / "f.db"), str(TMP / "s2.csv"), "--project", book("f"), "--out", str(TMP / "i.csv"), "--report", str(TMP / "I.xlsx"), "--apply"]), ls.main(["todo", str(TMP / "f.db"), "--dimension", "Visual QA"]), ls.main(["release", str(TMP / "f.db"), "--locale", "de-DE", "--out", str(TMP / "r.csv")]), ls.main(["impact", str(TMP / "none.db"), str(TMP / "s.csv")])]
case("the whole way with files", codes == [0, 0, 0, 0, 1, 2] and "Visual QA STALE 2" in say.getvalue() and len(ls.rows_of(TMP / "i.csv")) == 2, (codes, say.getvalue()))
case("the workbook opens with its two sheets", [s.name for s in ls.pb.read_file(TMP / "I.xlsx")[0]] == ["Summary", "Affected"] if isinstance(ls.pb.read_file(TMP / "I.xlsx"), tuple) else [s.name for s in ls.pb.read_file(TMP / "I.xlsx")] == ["Summary", "Affected"])

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
