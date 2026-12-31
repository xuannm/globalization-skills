#!/usr/bin/env python3
"""Tests of findings_book.py with invented texts: figures, order of the sheets, formulas, the team's rows, thousands of rows, wrong files."""
import csv, pathlib, re, sys, tempfile, zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import findings_book as fb
import project_book as pb

RESULT = []


def ok(what, true):
    RESULT.append(bool(true))
    print("PASS" if true else "FAIL", what)


def table(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    return str(path)


def cells(path, name):
    s = next(s for s in pb.read_file(path)[0] if s.name == name)
    rows = s.rows()
    return [[rows[r].get(c, "") for c in range(1, max(rows[r]) + 1)] for r in sorted(rows)]


def stops(*a, **k):
    try:
        fb.make(*a, **k)
    except ValueError:
        return True
    return False


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    strings = table(d / "s.csv", [["StringID", "en-GB", "de-DE", "vi-VN"]] + [["K%d" % i, "Text %d" % i, "Text %d" % i, "Chữ %d" % i] for i in range(1, 11)])
    found = table(d / "f.csv", [["StringID", "Language", "Level", "Code", "Issue", "Suggestion", "Width"], ["K1", "de-DE", "C", "fit", "cut", "shorter", "214"], ["K2", "de-DE", "m", "unit", "miles", "km", ""], ["K2", "vi-VN", "M", "fit", "=1+1", "shorter", ""], ["K3", "vi-VN", "M", "fit", "cut", "wider", ""]])
    out = str(d / "o.xlsx")
    n, notes = fb.make(found, out, strings, says="Two languages, one of them stops", source="en-GB")
    names = [s.name for s in pb.read_file(out)[0]]
    ok("a dashboard, the strings and the list of findings, no sheet for each kind", n == 4 and names == ["Dashboard", "Strings", "Findings"] and not notes)
    o = cells(out, "Dashboard")
    said = [[v for v in row if v != ""] for row in o]
    ok("key figures", ["10", "3", "1", "2", "1", "0"] in said and any("30 % of the strings" in x for x in said))
    ok("figures by language, heaviest first, without the source", ["de-DE", "1", "0", "1", "0", "2", "10", "0.2"] in said and ["vi-VN", "0", "2", "0", "0", "2", "10", "0.2"] in said and not any("en-GB" in x for x in said))
    ok("kinds of problem: levels, closed, what to do", ["fit", "1", "2", "0", "0", "0", "shorter"] in said)
    ok("what to repair first, the worst at the top", [x[:4] for x in said[next(i for i, x in enumerate(said) if x == ["Repair first"]) + 2:]][:2] == [["K1", "de-DE", "Critical", "fit"], ["K2", "vi-VN", "Major", "fit"]])
    with zipfile.ZipFile(out) as z:
        one, two, three = (z.read("xl/worksheets/sheet%d.xml" % i) for i in (1, 2, 3))
        ok("two charts, whose sums are formulas", sum("charts/chart" in x for x in z.namelist()) == 2 and b"COUNTIF(Strings!" in one)
        numbers = re.findall(rb'<c r="[B-M](\d+)"[^>]*?>(<f>)?[^<]*(?:</f>)?<v>', one)
        ok("every figure of the dashboard is a formula", len(numbers) > 40 and all(f for _, f in numbers))
        ok("levels of the strings and the weight of a finding are formulas, and the list grows", b"LOOKUP(SUMIFS(Findings!" in two and b"<f>IF(OR(" in three and "xl/tables/table3.xml" in z.namelist() and b"calculatedColumnFormula" in z.read("xl/tables/table3.xml"))
        ok("severity, status and the language are chosen from a list", three.count(b"<dataValidation ") == 2 and b"Open,Corrected,Resolved,Withdrawn" in three and b"All,de-DE,vi-VN" in one)
        ok("a text is never run as a formula", b"<f>=1+1" not in one + two + three and b"<f>1+1" not in one + two + three)
        ok("every table has stripes and coloured levels, the strings filter and keep their head", one.count(b"<conditionalFormatting") == 4 and b"SUBTOTAL(103" in two and b"<autoFilter" in two and b'state="frozen"' in two and b'operator="equal"' in two)
        ok("every part of the file is well formed", all(pb.xml(z, x) is not None for x in z.namelist() if x.endswith(".xml")))
    s = cells(out, "Strings")
    h = s[0]
    k2 = next(x for x in s if x[0] == "K2")
    ok("the string is the key, once, with everything that is wrong with it", h[:7] == ["String", "Source", "Level", "Problems", "Languages", "What was found", "What to do"] and len(s) == 11 and k2[2:5] == ["Major", "2", "vi-VN, de-DE"] and k2[5].split("\n") == ["vi-VN, Major, fit: =1+1", "de-DE, Minor, unit: miles"])
    ok("text and level stand beside each other for each language", k2[h.index("de-DE")] == "Text 2" and k2[h.index("de-DE level")] == "Minor")
    ok("the worst first, strings without a problem behind", s[1][0] == "K1" and s[4][0] == "K4")
    ok("the checked file is not touched and nothing is replaced", pathlib.Path(strings).read_text(encoding="utf-8").count("K1") == 2 and stops(found, out, strings))
    fb.make(found, str(d / "p.xlsx"), says="x")
    ok("without the strings only those with a finding, and no share", len(cells(str(d / "p.xlsx"), "Strings")) == 4 and ["Findings", "Strings with a problem"] == [v for v in cells(str(d / "p.xlsx"), "Dashboard")[3] if v][:2] and not any("Share" in x for x in cells(str(d / "p.xlsx"), "Dashboard")))
    more = table(d / "st.csv", [["Key", "Locale", "Severity", "Category", "State", "Decision", "Priority"], ["K1", "de-DE", "Critical", "fit", "resolved", "", "P1"], ["K2", "de-DE", "Major", "Fit", "corrected", "", "P3"], ["K3", "de-DE", "Minor", "fit", "", "withdrawn", "P1"], ["K4", "de-DE", "Minor", "unit", "APPROVED", "", "P2"], ["K5", "de-DE", "Preference", "tone", "", "", ""]])
    fb.make(more, str(d / "st.xlsx"), strings, says="x")
    o = [[v for v in x if v != ""] for x in cells(str(d / "st.xlsx"), "Dashboard")]
    ok("closed findings do not count, corrected ones do, a preference is no problem", ["10", "2", "0", "1", "1", "2"] in o and ["fit", "0", "1", "0", "0", "2"] in o and ["de-DE", "0", "1", "1", "1", "2", "10", "0.2"] in o)
    ok("the order of repair of a release decision goes first", [x[0] for x in o[next(i for i, x in enumerate(o) if x == ["Repair first"]) + 2:]][:2] == ["K4", "K2"])
    fb.make(str(d / "st.xlsx"), str(d / "again.xlsx"), strings, says="x")
    ok("a workbook made here is read again from its findings, with what people wrote", cells(str(d / "again.xlsx"), "Findings") == cells(str(d / "st.xlsx"), "Findings"))
    odd = ["btn.ok", "BTN.OK", "a*b", "axb", "001", "1", ">5", "k" * 300]
    fb.make(table(d / "od.csv", [["Key", "Locale", "Severity"]] + [[k, "de-DE", "Major"] for k in odd]), str(d / "od.xlsx"), says="x")
    with zipfile.ZipFile(d / "od.xlsx") as z:
        three = z.read("xl/worksheets/sheet3.xml").decode("utf-8")
    ok("keys that Excel cannot tell apart carry their number", [bool(re.search(r'<c r="J%d"[^>]*><f>' % r, three)) for r in range(2, 10)].count(False) == 2)
    fb.make(table(d / "k.csv", [["Key", "Locale", "Severity", "Category"]] + [["K%d" % i, "de-DE", "Major", "kind %d" % i] for i in range(14)]), str(d / "k.xlsx"), says="x")
    o = [[v for v in x if v != ""] for x in cells(str(d / "k.xlsx"), "Dashboard")]
    ok("many kinds: ten rows, the rest in one", ["Other kinds", "0", "5", "0", "0", "0"] in o and sum(x[0].startswith("kind ") for x in o[-13:] if x) == 9)
    fb.make(found, str(d / "v.xlsx"), says="x", labels={"first": "Sửa trước", "all": 'Tất "cả"'})
    ok("the dashboard speaks the language of the reader", ["Sửa trước"] in cells(str(d / "v.xlsx"), "Dashboard") + [[v for v in x if v] for x in cells(str(d / "v.xlsx"), "Dashboard")])
    big = table(d / "b.csv", [["Key", "Locale", "Severity", "Category", "Finding"]] + [["K%d" % i, "de-DE", "Minor", "unit", "x"] for i in range(6000)])
    ok("six thousand strings", fb.make(big, str(d / "b.xlsx"), says="x")[0] == 6000 and len(cells(str(d / "b.xlsx"), "Strings")) == 6001)
    lost = fb.make(table(d / "l.csv", [["Key", "Locale", "Severity"], ["Z", "de-DE", "Major"]]), str(d / "l.xlsx"), strings)[1]
    ok("a key nobody has and a missing conclusion are said", len(lost) == 2 and "Z" in lost[0])
    ok("no finding is a workbook too", fb.make(table(d / "n.csv", [["Key", "Locale", "Severity"]]), str(d / "n.xlsx"))[0] == 0)
    ok("a level nobody knows stops", stops(table(d / "w.csv", [["Key", "Locale", "Severity"], ["K", "de-DE", "huge"]]), str(d / "w.xlsx")))
    ok("a missing column stops", stops(table(d / "m.csv", [["Key", "Severity"], ["K", "Major"]]), str(d / "m.xlsx")))

print("%d tests: %s" % (len(RESULT), "ALL PASSED" if all(RESULT) else "%d FAILED" % RESULT.count(False)))
sys.exit(0 if all(RESULT) else 1)
