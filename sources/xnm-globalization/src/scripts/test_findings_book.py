#!/usr/bin/env python3
"""Tests of findings_book.py with invented texts: figures, order of the sheets, the team's rows, thousands of rows, wrong files."""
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
    ok("a dashboard and one sheet of strings, none for each kind", n == 4 and names == ["Dashboard", "Strings"] and not notes)
    o = cells(out, "Dashboard")
    ok("key figures", ["10", "", "3", "30 %", "", "1", "", "2", "", "0"] in o)
    ok("figures by language, heaviest first, without the source", ["de-DE", "1", "0", "1", "0", "2", "10", "20 %"] in o and ["vi-VN", "0", "2", "0", "0", "2", "10", "20 %"] in o and not any(x[0] == "en-GB" for x in o))
    ok("problems in short: kind, levels, strings, languages, what to do", any(x[:8] == ["fit", "1", "2", "0", "0", "3", "de-DE, vi-VN", "shorter"] for x in o))
    with zipfile.ZipFile(out) as z:
        one, two = z.read("xl/worksheets/sheet1.xml"), z.read("xl/worksheets/sheet2.xml")
        ok("two charts, whose sums are formulas", sum("charts/chart" in x for x in z.namelist()) == 2 and b"COUNTIF(Strings!" in one)
        ok("a text is never run as a formula", b"<f>=1+1" not in one + two and b"<f>1+1" not in one + two)
        ok("every table has stripes and coloured levels, the strings filter and keep their head", one.count(b"<conditionalFormatting") == 2 and b"SUBTOTAL(103" in two and b"<autoFilter" in two and b'state="frozen"' in two and b'operator="equal"' in two)
        ok("every part of the file is well formed", all(pb.xml(z, x) is not None for x in z.namelist() if x.endswith(".xml")))
    s = cells(out, "Strings")
    h = s[0]
    k2 = next(x for x in s if x[0] == "K2")
    ok("the string is the key, once, with everything that is wrong with it", h[:7] == ["String", "Source", "Level", "Problems", "Languages", "What is wrong", "What to do"] and len(s) == 11 and k2[2:5] == ["Major", "2", "vi-VN, de-DE"] and k2[5].split("\n") == ["vi-VN, Major, fit: =1+1", "de-DE, Minor, unit: miles"])
    ok("text and level stand beside each other for each language", k2[h.index("de-DE")] == "Text 2" and k2[h.index("de-DE level")] == "Minor")
    ok("the worst first, strings without a problem behind", s[1][0] == "K1" and s[4][0] == "K4")
    ok("the checked file is not touched and nothing is replaced", pathlib.Path(strings).read_text(encoding="utf-8").count("K1") == 2 and stops(found, out, strings))
    fb.make(found, str(d / "p.xlsx"), says="x")
    ok("without the strings only those with a finding, and no share", len(cells(str(d / "p.xlsx"), "Strings")) == 4 and "not known" in cells(str(d / "p.xlsx"), "Dashboard")[4 - 1] + cells(str(d / "p.xlsx"), "Dashboard")[3 - 1])
    big = table(d / "b.csv", [["Key", "Locale", "Severity", "Category", "Finding"]] + [["K%d" % i, "de-DE", "Minor", "unit", "x"] for i in range(6000)])
    ok("six thousand strings", fb.make(big, str(d / "b.xlsx"), says="x")[0] == 6000 and len(cells(str(d / "b.xlsx"), "Strings")) == 6001)
    lost = fb.make(table(d / "l.csv", [["Key", "Locale", "Severity"], ["Z", "de-DE", "Major"]]), str(d / "l.xlsx"), strings)[1]
    ok("a key nobody has and a missing conclusion are said", len(lost) == 2 and "Z" in lost[0])
    ok("no finding is a workbook too", fb.make(table(d / "n.csv", [["Key", "Locale", "Severity"]]), str(d / "n.xlsx"))[0] == 0)
    ok("a level nobody knows stops", stops(table(d / "w.csv", [["Key", "Locale", "Severity"], ["K", "de-DE", "huge"]]), str(d / "w.xlsx")))
    ok("a missing column stops", stops(table(d / "m.csv", [["Key", "Severity"], ["K", "Major"]]), str(d / "m.xlsx")))

print("%d tests: %s" % (len(RESULT), "ALL PASSED" if all(RESULT) else "%d FAILED" % RESULT.count(False)))
sys.exit(0 if all(RESULT) else 1)
