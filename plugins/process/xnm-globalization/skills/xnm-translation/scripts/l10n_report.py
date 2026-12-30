#!/usr/bin/env python3
"""Workbooks for people who decide: results, faults, comparison, readiness, terms. Standard library only; charts and sums stay editable in Excel.

  python l10n_report.py make OUT run-de [run-vi ...] [--visual fit/visual.csv ...] [--bench bench judgements-1.csv ...] [--costs costs.csv]
                        [--proposals proposals.csv] [--need checked|person] [--readers reader_test.csv]

Writes into OUT: 01 Translation-Results.xlsx, 02 Translation-QA-Report.xlsx, 03 Vendor-Comparison.xlsx, 04 Language-Readiness.xlsx,
05 Terminology-Proposals.xlsx. The runs are closed runs of l10n_rounds.py; a bench comes from l10n_benchmark.py.
costs.csv: Way, Item, Value, Unit, Source, with your own figures. Nothing is estimated: without figures the sheet says so.
A text of Risk 1 that a reader misread (--readers) makes its language NOT READY at every level.
What was not done stands there as NOT_RUN or NOT YET VERIFIED. Files that exist are not replaced.
"""
import collections, datetime, pathlib, re, sys, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_benchmark as lb
import l10n_readers as rd
import l10n_rounds as lr
import project_book as pb

BOOKS = ("01 Translation-Results.xlsx", "02 Translation-QA-Report.xlsx", "03 Vendor-Comparison.xlsx", "04 Language-Readiness.xlsx", "05 Terminology-Proposals.xlsx")
STEP = {"AI_CHECKED": "checked by separate sessions of an assistant, approved by nobody", "CHECKED": "checked by one session"}
COLOURS = ("1F4E4A", "D98E04", "7A5195", "B23A48", "5B8DB8")


class F(str):
    """A formula of ours with its value. Text of a project never becomes one."""
    def __new__(cls, formula, value):
        self = super().__new__(cls, formula)
        self.value = value
        return self


def chart(title, sheet, cats, series, axis=""):
    """XML of a bar chart. cats and series: cell ranges; each series (name cell, range, names, values)."""
    q = "'%s'!" % sheet.replace("'", "''")
    def ser(i, name, ref, values):
        pts = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, v) for n, v in enumerate(values))
        cat = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, pb.esc(v)) for n, v in enumerate(cats[1]))
        return '<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>%s</c:v></c:pt></c:strCache></c:strRef></c:tx><c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill></c:spPr><c:invertIfNegative val="0"/><c:cat><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="%d"/>%s</c:strCache></c:strRef></c:cat><c:val><c:numRef><c:f>%s</c:f><c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="%d"/>%s</c:numCache></c:numRef></c:val></c:ser>' % (
            i, i, pb.esc(q + name[0]), pb.esc(name[1]), COLOURS[i % len(COLOURS)], pb.esc(q + cats[0]), len(cats[1]), cat, pb.esc(q + ref), len(values), pts)
    text = lambda s, size: '<c:tx><c:rich><a:bodyPr/><a:p><a:pPr><a:defRPr sz="%d" b="0"/></a:pPr><a:r><a:rPr lang="en-GB" sz="%d" b="0"/><a:t>%s</a:t></a:r></a:p></c:rich></c:tx><c:overlay val="0"/>' % (size, size, pb.esc(s))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><c:roundedCorners val="0"/><c:chart><c:title>%s</c:title><c:autoTitleDeleted val="0"/><c:plotArea><c:layout/><c:barChart><c:barDir val="col"/><c:grouping val="clustered"/><c:varyColors val="0"/>%s<c:gapWidth val="80"/><c:axId val="111"/><c:axId val="112"/></c:barChart>'
            '<c:catAx><c:axId val="111"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="b"/><c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="low"/><c:crossAx val="112"/><c:crosses val="autoZero"/></c:catAx><c:valAx><c:axId val="112"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="l"/><c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="DDDDDD"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>%s<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/><c:crossAx val="111"/><c:crosses val="autoZero"/></c:valAx></c:plotArea>%s<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart></c:chartSpace>') % (
        text(title, 1300), "".join(ser(i, *s) for i, s in enumerate(series)), "<c:title>%s</c:title>" % text(axis, 1000) if axis else "", '<c:legend><c:legendPos val="b"/><c:overlay val="0"/></c:legend>' if len(series) > 1 else "")


def book(path, sheets):
    """A workbook with numbers, formulas (class F) and charts. sheets as in write_book, and "charts": [(row, title, cats, series, axis)]."""
    path = pathlib.Path(path)
    if path.exists():
        raise ValueError("%s exists and is not replaced" % path)
    plain = [dict(s, rows=[["" if v is None else str(v.value if isinstance(v, F) else v) for v in r] for r in s["rows"]]) for s in sheets]
    pb.write_book(path, plain)
    with zipfile.ZipFile(path) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    n = 0
    for i, s in enumerate(sheets, 1):
        name = "xl/worksheets/sheet%d.xml" % i
        x = parts[name].decode("utf-8")
        for r, row in enumerate(s["rows"], 1):
            for c, v in enumerate(row, 1):
                if isinstance(v, F) or isinstance(v, (int, float)) and not isinstance(v, bool):
                    ref = pb.col_letters(c) + str(r)
                    num = v.value if isinstance(v, F) else v
                    new = '<c r="%s"%s>%s<v>%s</v></c>' % (ref, "" if isinstance(num, (int, float)) else ' t="str"', "<f>%s</f>" % pb.esc(str(v)) if isinstance(v, F) else "", pb.esc(str(num)))
                    x, hits = re.subn(r'<c r="%s"[^>]*?(?:/>|>.*?</c>)' % ref, lambda m: new, x, count=1, flags=re.S)
                    if not hits:
                        raise ValueError("cell %s of %s was not written" % (ref, s["name"]))
        intro = [r for r, row in enumerate(s["rows"][:max(0, s.get("head", 0) - 1)], 1) if len(row) == 1 and row[0]]
        if intro:                                                        # sentences above a table run over its width
            wide = pb.col_letters(max(2, min(8, len(s["rows"][s["head"] - 1]))))
            for r in intro:
                x = x.replace('<row r="%d">' % r, '<row r="%d" ht="%d" customHeight="1">' % (r, 24 if r == 1 else 32))
            x = x.replace("</worksheet>", "", 1)
            cells = '<mergeCells count="%d">%s</mergeCells>' % (len(intro), "".join('<mergeCell ref="A%d:%s%d"/>' % (r, wide, r) for r in intro))
            x = re.sub(r"(<autoFilter[^>]*/>)", lambda m: m.group(1) + cells, x, count=1) + "</worksheet>"
        x = x.replace("<sheetViews>", '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews>', 1).replace("</worksheet>", '<pageSetup orientation="landscape" fitToHeight="0"/></worksheet>')
        if s.get("charts"):
            anchors, rels = "", ""
            for k, (at, title, cats, series, axis) in enumerate(s["charts"], 1):
                n += 1
                parts["xl/charts/chart%d.xml" % n] = chart(title, s["name"], cats, series, axis).encode("utf-8")
                anchors += '<xdr:twoCellAnchor><xdr:from><xdr:col>0</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>%d</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from><xdr:to><xdr:col>5</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>%d</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:to><xdr:graphicFrame macro=""><xdr:nvGraphicFramePr><xdr:cNvPr id="%d" name="Chart %d" descr="%s"/><xdr:cNvGraphicFramePr/></xdr:nvGraphicFramePr><xdr:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/></xdr:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:chart xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" r:id="rId%d"/></a:graphicData></a:graphic></xdr:graphicFrame><xdr:clientData/></xdr:twoCellAnchor>' % (at, at + 17, k + 1, k, pb.esc(title), k)
                rels += '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart" Target="../charts/chart%d.xml"/>' % (k, n)
            head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            parts["xl/drawings/drawing%d.xml" % i] = (head + '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">%s</xdr:wsDr>' % anchors).encode("utf-8")
            parts["xl/drawings/_rels/drawing%d.xml.rels" % i] = (head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % rels).encode("utf-8")
            parts["xl/worksheets/_rels/sheet%d.xml.rels" % i] = (head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing%d.xml"/></Relationships>' % i).encode("utf-8")
            x = x.replace("</worksheet>", '<drawing r:id="rId1"/></worksheet>')
            types = parts["[Content_Types].xml"].decode("utf-8")
            parts["[Content_Types].xml"] = types.replace("</Types>", '<Override PartName="/xl/drawings/drawing%d.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>%s</Types>' % (i, "".join('<Override PartName="/xl/charts/chart%d.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>' % k for k in range(n - len(s["charts"]) + 1, n + 1)))).encode("utf-8")
        parts[name] = x.encode("utf-8")
    parts["xl/workbook.xml"] = parts["xl/workbook.xml"].replace(b"</workbook>", b'<calcPr calcId="0" fullCalcOnLoad="1"/></workbook>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for k, v in parts.items():
            z.writestr(k, v)


def table(name, rows, why, heads=None):
    if not rows:
        return {"name": name, "rows": [["NOT_RUN: " + why]], "head": 0, "widths": [110]}
    heads = heads or list(dict.fromkeys(k for r in rows for k in r))
    return {"name": name, "rows": [heads] + [[r.get(h, "") for h in heads] for r in rows], "head": 1}


def bars(sheet_rows, head, title, axis, columns, at):
    """A chart over the table that starts at row head (1-based), first column = names, columns = indexes of numbers."""
    rows = sheet_rows[head:]
    a, b = head + 1, head + len(rows)
    value = lambda v: v.value if isinstance(v, F) else v
    span = lambda c: "$%s$%d:$%s$%d" % (pb.col_letters(c + 1), a, pb.col_letters(c + 1), b)
    series = [(("$%s$%d" % (pb.col_letters(c + 1), head), str(sheet_rows[head - 1][c])), span(c), [value(r[c]) for r in rows]) for c in columns]
    return at, title, (span(0), [str(r[0]) for r in rows]), series, axis


def faults(data):
    """One row for each finding of any role, with a severity that can be counted."""
    out = []
    for sheet in ("Linguistic QA", "Semantic QA", "Visual QA"):
        for x in data[sheet]:
            sev = x.get("Severity", "").strip().title()
            v = x.get("Verdict", "").strip().upper()
            if v.startswith("PASS") and not sev:
                continue
            out.append({"Locale": x["Locale"], "Key": x["Key"], "Severity": sev if sev in ("Critical", "Major", "Minor", "Preference") else "Not clear", "Found_by": x["Role"], "Category": x.get("Category") or x.get("Element", ""), "What": x.get("Reason", ""), "Better": x.get("Better", ""), "Round": x.get("Round", "")})
    return out


def choices(data):
    """One row for each correction: what was there, what was proposed, what it won and lost, what was kept and why."""
    src, ctx = {r["Key"]: r["Source_Text"] for r in data["Source strings"]}, {r["Key"]: r for r in data["Context map"]}
    end, open_ = {(r["Key"], r["Locale"]): r for r in data["Final translations"]}, {(r["Key"], r["Locale"]): r.get("Issue", "") for r in data["Open decisions"]}
    terms = lambda k, loc: "; ".join("%s = %s (%s)" % (t["Source"], t["Target"], t["Status"]) for t in data["Terminology"] if t["Locale"] == loc and k in t["Used in"].split(", "))
    out = []
    for h in data["Corrections"]:
        k, loc = h["Key"], h["Locale"]
        f, c = end.get((k, loc), {}), ctx.get(k, {})
        out.append({"Key": k, "Locale": loc, "Source": src.get(k, ""), "Earlier translation": h["Before"], "Proposed correction": h["After"], "Was to correct": h["Fault"], "New fault it brought": h.get("New_Fault", ""), "Kept": {"after": "the correction", "before": "the earlier one"}.get(h.get("Kept", ""), h.get("Checked_Again", "")), "Why": h.get("Reason", ""), "Context": " | ".join(filter(None, [c.get("Meaning", ""), c.get("Condition", ""), c.get("Screen", "")])), "Terms": terms(k, loc), "Checks": f.get("Evidence", ""), "Status": f.get("Target_Status", ""), "Still open": open_.get((k, loc), "")})
    return out


def results(path, data, summary):
    n = len(data["Final translations"])
    src = {r["Key"]: r["Source_Text"] for r in data["Source strings"]}
    means = {r["Key"]: r.get("Meaning", "") for r in data["Context map"]}
    order = ("AI_CHECKED", "CHECKED", "DRAFT", "PENDING_REVIEW", "BLOCKED")
    final = [dict({"Key": r["Key"], "Locale": r["Locale"], "Source": src.get(r["Key"], ""), "Meaning_at_this_place": means.get(r["Key"], "")}, **{h: r.get(h, "") for h in ("Target", "Target_Status", "Verification", "Risk", "Rounds", "Review_Reason", "Evidence")}) for r in data["Final translations"]]
    rows = [["Translations, %s" % datetime.date.today().isoformat()], ["Checked by an assistant means: separate sessions found nothing serious. It is no approval by a person, and no comparison with an agency."], [], ["Language", *order, "Total", "Ready for a person"]]
    for i, loc in enumerate(sorted({r["Locale"] for r in final}), 5):
        c = collections.Counter(r["Target_Status"] for r in final if r["Locale"] == loc)
        rows.append([loc] + [F("COUNTIFS(Translations!$B$2:$B$%d,$A%d,Translations!$F$2:$F$%d,%s$4)" % (n + 1, i, n + 1, pb.col_letters(k)), c[s]) for k, s in enumerate(order, 2)] + [F("SUM(B%d:F%d)" % (i, i), sum(c.values())), F('IF(G%d=0,"",ROUND(100*(B%d+C%d)/G%d,0)&" %%")' % (i, i, i, i), "%d %%" % round(100 * (c["AI_CHECKED"] + c["CHECKED"]) / max(1, sum(c.values()))))])
    book(path, [{"name": "Overview", "rows": rows, "head": 4, "styles": {1: 4}, "widths": [24, 16, 16, 16, 18, 16, 14, 20], "charts": [bars(rows, 4, "State of the translations", "texts", range(1, 6), len(rows) + 2)]}, table("Translations", final, ""),
                table("Candidates", data["Candidates"], "one candidate only"), table("Before and after", choices(data), "nothing had to be corrected"), table("Open decisions", data["Open decisions"], "no open decision is recorded"), table("Who did what", data["Change log"], "no record of the sessions")])


def quality(path, data, visual):
    f = faults(data)
    n, locs = max(2, len(f) + 1), sorted({r["Locale"] for r in data["Final translations"]})
    total = collections.Counter(r["Locale"] for r in data["Final translations"])
    fixed = {l: len({h["Key"] for h in data["Corrections"] if h["Locale"] == l}) for l in locs}
    order = ("Critical", "Major", "Minor", "Preference", "Not clear")
    rows = [["Faults found on the way", ""], ["All findings of all rounds, also those that were repaired and those another reviewer did not share. What is left stands in 01, Open decisions."], [], ["Language", *order, "Texts", "Texts repaired", "Serious findings for 100 texts"]]
    for i, l in enumerate(locs, 5):
        c = collections.Counter(x["Severity"] for x in f if x["Locale"] == l)
        rows.append([l] + [F("COUNTIFS(Findings!$A$2:$A$%d,$A%d,Findings!$C$2:$C$%d,%s$4)" % (n, i, n, pb.col_letters(k)), c[s]) if f else 0 for k, s in enumerate(order, 2)] + [total[l], fixed[l], F("IF(G%d=0,0,ROUND(100*(B%d+C%d)/G%d,1))" % (i, i, i, i), round(100 * (c["Critical"] + c["Major"]) / max(1, total[l]), 1))])
    near = [x for x in f if x["Found_by"] == "fluency"]
    place = [{k: x.get(k, "") for k in ("Key", "Screen", "Role", "Locale", "Source", "Target", "Verdict", "Finding", "Room_px", "Needs_px", "Lines", "Lines_allowed", "Try_first", "Evidence")} for x in visual if x.get("Verdict") != "PASS"]
    looked = collections.Counter((x["Locale"], x["Verdict"], x["Evidence"]) for x in visual)
    book(path, [{"name": "Overview", "rows": rows, "head": 4, "styles": {1: 4}, "widths": [24, 14, 14, 14, 14, 14, 12, 16, 18], "charts": [bars(rows, 4, "Findings by severity", "findings", (1, 2, 3), len(rows) + 2)]}, table("Findings", sorted(f, key=lambda x: order.index(x["Severity"])), "no reviewer found a fault"),
                table("Meaning", [dict(x) for x in data["Semantic QA"]], "meaning was not compared in this mode"), table("Naturalness", near, "nobody read the texts alone in the target language, or nothing was found: see Who did what in 01"), table("Back translation", data["Back translation"], "not part of this mode"),
                table("Fit", place, "nothing was drawn or measured" if not visual else "every measured text had room"), table("Fit, counted", [{"Locale": k[0], "Verdict": k[1], "Evidence": k[2], "Texts": v} for k, v in sorted(looked.items())], "nothing was drawn or measured"), table("Corrections", data["Corrections"], "nothing had to be corrected"), table("Terms", data["Terminology"], "the project keeps no terms")])


def comparison(r, path, costs=()):
    p, arms = r["plan"], r["plan"]["arms"]
    locs = [g for g in r["groups"] if "," not in g["group"]]
    rows = [["Comparison without names, %s" % datetime.date.today().isoformat()], ["Evidence: %s. Reviewers: %s" % (r["evidence"], "; ".join("%s (%s)" % (f, w.get("kind", "not said")) for f, w in r["reviewers"].items()))],
            ["The same quality as %s: %s" % (p["reference"], "see the sheet Claims" if any(g["arms"][a].get("not_worse_than_reference") != "NOT YET VERIFIED" for g in locs for a in arms if a != p["reference"]) else "NOT YET VERIFIED")], [], ["Language", *["Weighted faults for 100 texts, " + a for a in arms]]]
    rows += [[g["group"], *[g["arms"][a]["weighted_per_100"] for a in arms]] for g in locs]
    at = len(rows) + 2
    score_ = [["Group", "Way", "Texts", "Screens", "Critical", "Major", "Minor", "Preference", "Weighted for 100 texts", "Texts with critical or major", "Share", "Texts to change", "Share to change"]]
    for g in r["groups"]:
        for a in arms:
            e, i = g["arms"][a], len(score_) + 1
            score_.append([g["group"], a, g["texts"], g["screens"], e["critical"], e["major"], e["minor"], e["preference"], e["weighted_per_100"], e["texts_with_critical_or_major"], F("ROUND(J%d/C%d,3)" % (i, i), round(e["texts_with_critical_or_major"] / g["texts"], 3)), e["texts_to_rework"], F("ROUND(L%d/C%d,3)" % (i, i), round(e["texts_to_rework"] / g["texts"], 3))])
    pairs = [{"Group": g["group"], "From": q["from"], "To": q["to"], "Difference": q["mean"], "Low": q["low"] if q["low"] is not None else "", "High": q["high"] if q["high"] is not None else "", "Says": q["reads"], **{h: q["choices"].get(k, 0) for h, k in (("First preferred", q["from"]), ("Second preferred", q["to"]), ("Same words", "same"), ("Equal or another", "equal or another"), ("Both unacceptable", "both unacceptable"), ("Reviewers disagree", "reviewers disagree"))}} for g in r["groups"] for q in g["pairs"]]
    kinds = [{"Language": g["group"], "Way": a, "Kind": k, "Findings": v} for g in locs for a in arms for k, v in sorted(g["arms"][a]["by_category"].items(), key=lambda x: -x[1])]
    claims = [{"Group": g["group"], "Way": a, "Not worse than %s" % p["reference"]: g["arms"][a]["not_worse_than_reference"], "Margin": p["margin"], "Missing for it": "; ".join(g["arms"][a]["missing_for_it"])} for g in r["groups"] for a in arms if a != p["reference"]]
    how = [["What this workbook says and does not say"], ["Weights: %s; categories: %s. Fixed in the plan before anybody judged." % (p["weights"], p.get("category_weights", {}))], ["Intervals (95 %) are drawn over whole screens, since texts of one screen resemble each other."], ["\"No difference shown\" is not \"equal\". Only a margin fixed before, enough unseen texts and a qualified person can carry \"not worse\"."], ["Reviewers that are assistants can share blind spots with the assistant that translated."]]
    book(path, [{"name": "Overview", "rows": rows, "head": 5, "styles": {1: 4}, "widths": [24] + [22] * len(arms), "charts": [bars(rows, 5, "Weighted faults for 100 texts (lower is better)", "weighted faults", range(1, len(arms) + 1), at)]}, {"name": "Scorecard", "rows": score_, "head": 1}, table("Pairs", pairs, "one way only"), table("Kinds of faults", kinds, "no fault was found"), table("Claims", claims, ""),
                table("Cost and time", list(costs), "nobody entered figures. They are not estimated here"), {"name": "How to read this", "rows": how, "head": 0, "widths": [120], "styles": {1: 4}}])


GATES = (("Serious faults left", "no text is BLOCKED or waits for a person"), ("Checked by separate sessions", "every text was read by a session that did not write it"), ("Read by another model", "a model of another name read the texts"), ("Looked at in its place", "every text was drawn or seen, and has room"), ("Terms decided", "no term waits for a decision"), ("Read by a person who speaks the language", "a named person"), ("Compared with the agency", "real translations of the agency, judged without names"), ("Understood by readers", "no text of Risk 1 that a reader misread goes out"))


def readiness(path, data, visual, bench, need, readers=()):
    risk = {r["Key"]: r.get("Risk", "") for r in data["Source strings"]}
    seen_by = {(t["Key"], t["Locale"]) for t in readers if t.get("Result", "").upper() not in ("", "NOT_ASKED")}
    after = {(x["Key"], x["Locale"]): x["Target_Status"] for x in rd.gate(readers, [dict(r, Target_Status="") for r in data["Final translations"]], [{"Key": k, "Risk": v} for k, v in risk.items()])[0]} if readers else {}
    rows, detail = [["Readiness of the languages, %s" % datetime.date.today().isoformat()], ["A language is READY only if every gate of the chosen level is passed. Level: %s" % ("a person has read it" if need == "person" else "checked by assistants, for a pilot that people watch")], [], ["Language", "State", *[g[0] for g in GATES]]], []
    for l in sorted({r["Locale"] for r in data["Final translations"]}):
        mine = [r for r in data["Final translations"] if r["Locale"] == l]
        eyes = [v for v in visual if v["Locale"] == l]
        seen = {v["Key"] for v in eyes}
        waiting = [r["Key"] for r in mine if r["Target_Status"] in ("BLOCKED", "PENDING_REVIEW")]
        weak = [r["Key"] for r in mine if r["Target_Status"] == "DRAFT" or r.get("Verification", "") not in ("CROSS_MODEL_REVIEW", "INDEPENDENT_SESSION_REVIEW")]
        other = [r["Key"] for r in mine if r.get("Verification") == "CROSS_MODEL_REVIEW"]
        tight = [v["Key"] for v in eyes if v["Verdict"] == "FAIL"]
        terms = [t["Source"] for t in data["Terminology"] if t["Locale"] == l and t["Status"] not in ("APPROVED",)]
        people = [r for r in mine if "PERSON" in r.get("Evidence", "")]
        g = [("PASSED" if not waiting else "FAILED", "%d texts: %s" % (len(waiting), ", ".join(waiting[:12]))), ("PASSED" if not weak else "FAILED", "%d texts: %s" % (len(weak), ", ".join(weak[:12]))), ("PASSED" if len(other) == len(mine) else "PARTLY" if other else "NOT_RUN", "%d of %d texts" % (len(other), len(mine))),
             ("NOT_RUN" if not eyes else "FAILED" if tight else "PARTLY" if len(seen) < len(mine) or any(v["Verdict"] == "LOOK" for v in eyes) else "PASSED", "%d of %d texts, %d without room%s; %s" % (len(seen & {r["Key"] for r in mine}), len(mine), len(tight), ": " + ", ".join(tight[:12]) if tight else "", ", ".join(sorted({v["Evidence"] for v in eyes})) or "nobody looked")),
             ("PASSED" if not terms else "FAILED", "waiting: %s" % (", ".join(terms[:12]) or "none")), ("PASSED" if len(people) == len(mine) else "NOT_RUN", "%d of %d texts" % (len(people), len(mine))), ("NOT YET VERIFIED" if not bench else "SEE 03", "see 03 Vendor-Comparison" if bench else "no translations of an agency were given")]
        misread = [r["Key"] for r in mine if after.get((r["Key"], l)) in ("BLOCKED", "PENDING_REVIEW")]
        first = [r["Key"] for r in mine if rd.highest(risk.get(r["Key"]))]
        read = [k for k in first if (k, l) in seen_by]
        g.append(("FAILED" if misread else "NOT_RUN" if not any(loc == l for _, loc in seen_by) else "PARTLY" if len(read) < len(first) else "PASSED", "%d stopped%s; %d of %d texts of Risk 1 were read by readers" % (len(misread), ": " + ", ".join(misread[:12]) if misread else "", len(read), len(first))))
        must = [0, 1, 4] + ([3, 5] if need == "person" else []) + ([7] if misread else [])
        rows.append([l, "READY for this level" if all(g[i][0] == "PASSED" for i in must) else "NOT READY", *[x[0] for x in g]])
        detail += [{"Language": l, "Gate": GATES[i][0], "State": x[0], "What it asks": GATES[i][1], "Counts for this level": "yes" if i in must else "no", "What was found": x[1]} for i, x in enumerate(g)]
    book(path, [{"name": "Readiness", "rows": rows, "head": 4, "styles": {1: 4}}, table("Gates", detail, "")])


def proposals(path, data, given):
    use = [dict(t, State={"APPROVED": "decided"}.get(t["Status"], "PROPOSAL, nobody has approved it")) for t in data["Terminology"]]
    odd = [{"Locale": t["Locale"], "Term": t["Source"], "Decided": t["Target"], "Not used in": ", ".join(k for k in t["Used in"].split(", ") if k and k not in t["Found in the translation"].split(", ")), "Question": "another meaning at this place, another form of the word, or a mistake?"} for t in data["Terminology"] if t["Target"] and set(filter(None, t["Used in"].split(", "))) - set(t["Found in the translation"].split(", "))]
    book(path, [table("Proposals", [dict(g, Decision="") for g in given], "nothing was proposed. `l10n_impact.py terms` proposes words that come up often"), table("Used differently", odd, "every decided term was found where the original has it"), table("Terms and their use", use, "the project keeps no terms")])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3 or argv[0] != "make":
        print(__doc__)
        return 2
    now, got = "runs", collections.defaultdict(list)
    for a in argv[2:]:
        if a.startswith("--"):
            now = a[2:]
        else:
            got[now].append(a)
    try:
        out = pathlib.Path(argv[1])
        old = [b for b in BOOKS if (out / b).exists()]
        if old:
            raise ValueError("%s holds %s already. Reports are not replaced: name another folder" % (out, old[0]))
        out.mkdir(parents=True, exist_ok=True)
        data, summary = lr.collect(got["runs"])
        visual = [r for f in got["visual"] for r in lr.rows_of(f)]
        costs = [r for f in got["costs"] for r in lr.rows_of(f)]
        bench = lb.score(got["bench"][0], got["bench"][1:]) if got["bench"] else None
        results(out / BOOKS[0], data, summary)
        quality(out / BOOKS[1], data, visual)
        if bench:
            comparison(bench, out / BOOKS[2], costs)
        else:
            book(out / BOOKS[2], [{"name": "Comparison", "rows": [["NOT YET VERIFIED: whether these translations are as good as those of a professional agency"], ["No translations of an agency were given. The way there: l10n_benchmark.py template, fill in, import, plan, judge without names, score."]], "head": 0, "widths": [120]}, table("Cost and time", costs, "nobody entered figures. They are not estimated here")])
        readiness(out / BOOKS[3], data, visual, bench, (got["need"] or ["person"])[0], [r for f in got["readers"] for r in lr.rows_of(f)])
        proposals(out / BOOKS[4], data, [r for f in got["proposals"] for r in lr.rows_of(f)])
        print("written into %s: %s" % (out, ", ".join(BOOKS)))
        return 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
