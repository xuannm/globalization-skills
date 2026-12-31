"""Workbooks with an overview, sums that stay formulas, and charts that stay editable in Excel. Used by l10n_report.py and findings_book.py. Standard library only."""
import pathlib, re, sys, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb

COLOURS = ("1F4E4A", "D98E04", "7A5195", "B23A48", "5B8DB8")
LEVEL = {"Critical": "B72B35", "Major": "EC8A35", "Minor": "4F8AD0", "Preference": "B4BDC7", "Best practice": "B4BDC7", "Not clear": "8A8F98"}      # one colour for one level, in every workbook


class F(str):
    """A formula of ours with its value. Text of a project never becomes one."""
    def __new__(cls, formula, value):
        self = super().__new__(cls, formula)
        self.value = value
        return self


INK, SOFT, DARK, LINE, CARD = "1F2A30", "5B6670", "1F4E4A", "D3DADE", "F3F6F7"
ALIGN = {"": "", "left": 'horizontal="left" ', "center": 'horizontal="center" ', "right": 'horizontal="right" ', "in": 'horizontal="left" indent="1" ', "out": 'horizontal="right" indent="1" '}


def _look(size=11, bold=False, colour=INK, fill="", top="", bottom="", across="", down="center", wrap=False, number=0, left="", right=""):
    side = lambda tag, colour_, kind: '<%s style="%s"><color rgb="FF%s"/></%s>' % (tag, kind, colour_, tag) if colour_ else "<%s/>" % tag
    return ("<font>%s<sz val=\"%s\"/><color rgb=\"FF%s\"/><name val=\"Calibri\"/></font>" % ("<b/>" if bold else "", size, colour), '<fill><patternFill patternType="solid"><fgColor rgb="FF%s"/></patternFill></fill>' % fill if fill else "",
            "<border>%s%s%s%s<diagonal/></border>" % (side("left", left, "thick"), side("right", right, "thick"), side("top", top, "thick"), side("bottom", bottom, "thin")), '<alignment %svertical="%s"%s/>' % (ALIGN[across], down, ' wrapText="1"' if wrap else ""), number)


# The looks of a dashboard by name, for "cells" of a sheet. A card takes two columns: L is its left cell, R its right one; the last word is the colour of its upper edge.
NAMED = {"title": _look(20, True), "says": _look(12, wrap=True, down="top"), "note": _look(9, colour=SOFT, wrap=True), "section": _look(13, True, DARK, bottom=DARK), "head": _look(10, True, "FFFFFF", DARK, across="in", wrap=True), "headn": _look(10, True, "FFFFFF", DARK, across="out", wrap=True),
         "text": _look(10, across="in", wrap=True), "strong": _look(10, True, across="in", wrap=True), "num": _look(10, across="out", number=165), "share": _look(10, across="out", number=164), "field": _look(10, colour=SOFT, across="out"), "input": _look(11, True, "1F4F8A", "FFF8DC", bottom="1F4F8A", across="center"),
         "edit": _look(11, colour="1F4F8A", down="top", wrap=True)}
for _name, _colour in (("plain", DARK), ("Critical", "B72B35"), ("Major", "EC8A35"), ("Minor", "4F8AD0")):
    for _part, _side in (("L", {"left": "FFFFFF"}), ("R", {"right": "FFFFFF"})):
        NAMED["card name %s %s" % (_part, _name)] = _look(10, colour=SOFT, fill=CARD, top=_colour, across="center", **_side)
        NAMED["card value %s %s" % (_part, _name)] = _look(24, True, fill=CARD, across="center", number=3, **_side)
        NAMED["card note %s %s" % (_part, _name)] = _look(9, colour=SOFT, fill=CARD, across="center", **_side)
FIRST = 9                                                                # so many looks project_book.py has of its own
NUMBER = {name: FIRST + i for i, name in enumerate(NAMED)}
BLANK = "\ue000"                                                         # stands for an empty cell that has a look, while the file is made


def styles():
    """The looks of project_book.py with those above behind them; the numbers of the old ones stay."""
    x = pb.STYLES.replace("<fonts ", '<numFmts count="2"><numFmt numFmtId="164" formatCode="0.0%"/><numFmt numFmtId="165" formatCode="#,##0;-#,##0;&quot;–&quot;"/></numFmts><fonts ', 1)
    x = re.sub(r'<xf (?![^>]*fontId)', '<xf fontId="0" ', x)              # some programs take a look without a font for another font
    x = x.replace("<dxfs ", '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles><dxfs ', 1)
    def grow(tag, new):
        nonlocal x
        n = int(re.search(r'<%s count="(\d+)"' % tag, x).group(1))
        x = x.replace('<%s count="%d"' % (tag, n), '<%s count="%d"' % (tag, n + len(new)), 1).replace("</%s>" % tag, "".join(new) + "</%s>" % tag, 1)
        return n
    looks_ = list(NAMED.values())
    font, border = grow("fonts", [k[0] for k in looks_]), grow("borders", [k[2] for k in looks_])
    fills = list(dict.fromkeys(k[1] for k in looks_ if k[1]))
    fill = grow("fills", fills)
    if grow("cellXfs", ['<xf numFmtId="%d" fontId="%d" fillId="%d" borderId="%d" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">%s</xf>' % (k[4], font + i, fill + fills.index(k[1]) if k[1] else 0, border + i, k[3]) for i, k in enumerate(looks_)]) != FIRST:
        raise ValueError("project_book.py has other looks than this script knows")
    return x


def chart(title, sheet, cats, series, axis="", stacked=False):
    """XML of a bar chart. cats and series: cell ranges; each series (name cell, range, names, values)."""
    q = "'%s'!" % sheet.replace("'", "''")
    def ser(i, name, ref, values):
        pts = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, v) for n, v in enumerate(values))
        cat = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, pb.esc(v)) for n, v in enumerate(cats[1]))
        return '<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>%s</c:v></c:pt></c:strCache></c:strRef></c:tx><c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill></c:spPr><c:invertIfNegative val="0"/><c:cat><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="%d"/>%s</c:strCache></c:strRef></c:cat><c:val><c:numRef><c:f>%s</c:f><c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="%d"/>%s</c:numCache></c:numRef></c:val></c:ser>' % (
            i, i, pb.esc(q + name[0]), pb.esc(name[1]), LEVEL.get(name[1], COLOURS[i % len(COLOURS)]), pb.esc(q + cats[0]), len(cats[1]), cat, pb.esc(q + ref), len(values), pts)
    text = lambda s, size: '<c:tx><c:rich><a:bodyPr/><a:p><a:pPr><a:defRPr sz="%d" b="0"/></a:pPr><a:r><a:rPr lang="en-GB" sz="%d" b="0"/><a:t>%s</a:t></a:r></a:p></c:rich></c:tx><c:overlay val="0"/>' % (size, size, pb.esc(s))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><c:roundedCorners val="0"/><c:chart><c:title>%s</c:title><c:autoTitleDeleted val="0"/><c:plotArea><c:layout/><c:barChart><c:barDir val="col"/><c:grouping val="%s"/><c:varyColors val="0"/>%s<c:gapWidth val="80"/>%s<c:axId val="111"/><c:axId val="112"/></c:barChart>'
            '<c:catAx><c:axId val="111"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="b"/><c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="low"/><c:crossAx val="112"/><c:crosses val="autoZero"/></c:catAx><c:valAx><c:axId val="112"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="l"/><c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="DDDDDD"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>%s<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/><c:crossAx val="111"/><c:crosses val="autoZero"/></c:valAx></c:plotArea>%s<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart></c:chartSpace>') % (
        text(title, 1300), "stacked" if stacked else "clustered", "".join(ser(i, *s) for i, s in enumerate(series)), '<c:overlap val="100"/>' if stacked else "", "<c:title>%s</c:title>" % text(axis, 1000) if axis else "", '<c:legend><c:legendPos val="b"/><c:overlay val="0"/></c:legend>' if len(series) > 1 else "")


LEVEL_STYLE = {"Critical": 1, "Major": 2, "Minor": 3, "Preference": 4}                             # number of the look in STYLES of project_book.py


def stripes(first, last, wide, start=1):
    """Every second row a little darker, counted over the rows that are seen, so that it holds while somebody filters; very long tables count the plain rows."""
    a, b = pb.col_letters(start), pb.col_letters(wide)
    rule = "MOD(SUBTOTAL(103,$%s$%d:$%s%d),2)=0" % (a, first, a, first) if last - first < 3000 else "MOD(ROW(),2)=0"
    return "%s%d:%s%d" % (a, first, b, last), '<cfRule type="expression" dxfId="0" priority="%d"><formula>' + rule + "</formula></cfRule>"


def looks(s):
    """Conditional formats of a sheet: colours of the levels, then the stripes. tables: [(head row, last row, first column, last column)]."""
    out, n = [], 1
    head = s.get("head", 0)
    tables = s.get("tables") or ([(head, len(s["rows"]), 1, len(s["rows"][head - 1]))] if head and len(s["rows"]) > head else [])
    for top, last, a, b in tables:
        if last <= top:
            continue
        area = "%s%d:%s%d" % (pb.col_letters(a), top + 1, pb.col_letters(b), last)
        rules = ""
        if s.get("mute"):
            rules += '<cfRule type="expression" dxfId="4" priority="%d" stopIfTrue="1"><formula>%s</formula></cfRule>' % (n, pb.esc(s["mute"]))
            n += 1
        for word, look in LEVEL_STYLE.items():
            rules += '<cfRule type="cellIs" dxfId="%d" priority="%d" operator="equal"><formula>"%s"</formula></cfRule>' % (look, n, word)
            n += 1
        lines = '<cfRule type="expression" dxfId="5" priority="%d"><formula>TRUE</formula></cfRule>' % (n + 1)                 # thin lines between the columns, also where a cell is empty
        out.append('<conditionalFormatting sqref="%s">%s%s%s</conditionalFormatting>' % (area, rules, stripes(top + 1, last, b, a)[1] % n, lines))
        n += 2
    for area in s.get("bars") or ():
        out.append('<conditionalFormatting sqref="%s"><cfRule type="dataBar" priority="%d"><dataBar><cfvo type="num" val="0"/><cfvo type="num" val="1"/><color rgb="FFB9CBE3"/></dataBar></cfRule></conditionalFormatting>' % (area, n))
        n += 1
    return "".join(out)


def growing(parts, x, i, s):
    """Make the table of a sheet one that Excel lengthens when somebody writes below it; the sums of other sheets then take in the new rows."""
    heads, area = s["rows"][s["head"] - 1], "A%d:%s%d" % (s["head"], pb.col_letters(len(s["rows"][s["head"] - 1])), len(s["rows"]))
    columns = "".join('<tableColumn id="%d" name="%s"%s' % (k, pb.esc(h), "><calculatedColumnFormula>%s</calculatedColumnFormula></tableColumn>" % pb.esc(s["grow"]["formulas"][h]) if h in s["grow"]["formulas"] else "/>") for k, h in enumerate(heads, 1))
    parts["xl/tables/table%d.xml" % i] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><table xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" id="%d" name="%s" displayName="%s" ref="%s" totalsRowShown="0"><autoFilter ref="%s"/><tableColumns count="%d">%s</tableColumns><tableStyleInfo showFirstColumn="0" showLastColumn="0" showRowStripes="0" showColumnStripes="0"/></table>' % (i, s["grow"]["name"], s["grow"]["name"], area, area, len(heads), columns)).encode("utf-8")
    parts["[Content_Types].xml"] = parts["[Content_Types].xml"].replace(b"</Types>", b'<Override PartName="/xl/tables/table%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.table+xml"/></Types>' % i)
    parts["xl/workbook.xml"] = re.sub(rb'<definedName name="_xlnm\._FilterDatabase" localSheetId="%d".*?</definedName>' % (i - 1), b"", parts["xl/workbook.xml"]).replace(b"<definedNames></definedNames>", b"")
    return re.sub(r"<autoFilter[^>]*/>", "", x, count=1).replace("</worksheet>", '<tableParts count="1"><tablePart r:id="rId2"/></tableParts></worksheet>')


def book(path, sheets):
    """A workbook with numbers, formulas (class F) and charts. sheets as in write_book, and "charts": [(row, title, cats, series, axis, stacked, first column, last column)],
    "drawn": [(first row, first column, last row, last column, XML)] for charts made elsewhere, "tables": see looks(), "cells": {(row, column): number or name of a look}, "merge": ["A1:F1"], "heights": {row: points}, "hidden": columns,
    "choices": [(range, list or range of the choices)], "mute": rule for rows that are done, "bars": ranges of shares, "freeze": columns that stay, "one": fits on one page, "grow": {"name", "formulas": {heading: formula}} for a table that takes in new rows. Every table has stripes, lines between the columns and coloured levels; its first row stays and filters."""
    path = pathlib.Path(path)
    if path.exists():
        raise ValueError("%s exists and is not replaced" % path)
    def shown(s):
        rows = [["" if v is None else str(v.value if isinstance(v, F) else v) for v in r] for r in s["rows"]]
        for r, c in s.get("cells") or {}:
            rows[r - 1] += [""] * (c - len(rows[r - 1]))
            rows[r - 1][c - 1] = rows[r - 1][c - 1] or BLANK
        return [[BLANK if isinstance(v, F) and str(v.value) == "" else y for v, y in zip(list(row) + [""] * len(new), new)] for row, new in zip(s["rows"], rows)]
    plain = [dict(s, rows=shown(s)) for s in sheets]
    pb.write_book(path, plain)
    with zipfile.ZipFile(path) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    parts["xl/styles.xml"] = styles().encode("utf-8")
    n = 0
    for i, s in enumerate(sheets, 1):
        name = "xl/worksheets/sheet%d.xml" % i
        x = parts[name].decode("utf-8")
        fresh, look = {}, {at: NUMBER.get(k, k) for at, k in (s.get("cells") or {}).items()}
        for r, row in enumerate(s["rows"], 1):
            for c, v in enumerate(row, 1):
                if isinstance(v, F) or isinstance(v, (int, float)) and not isinstance(v, bool):
                    num = v.value if isinstance(v, F) else v
                    fresh[pb.col_letters(c) + str(r)] = '<c r="%s"%s s="%d">%s<v>%s</v></c>' % (pb.col_letters(c) + str(r), "" if isinstance(num, (int, float)) else ' t="str"', look.get((r, c), 8), "<f>%s</f>" % pb.esc(str(v)) if isinstance(v, F) else "", pb.esc(str(num)))
        styled = {pb.col_letters(c) + str(r): k for (r, c), k in look.items()}
        def put(m):
            ref = m.group(1)
            if ref in fresh:
                return fresh.pop(ref)
            if BLANK in m.group(0):
                return '<c r="%s" s="%d"/>' % (ref, styled[ref])
            return re.sub(r' s="\d+"', "", m.group(0), count=1).replace('<c r="%s"' % ref, '<c r="%s" s="%d"' % (ref, styled[ref]), 1) if ref in styled else m.group(0)
        x = re.sub(r'<c r="([A-Z]+\d+)"[^>]*?(?:/>|>.*?</c>)', put, x, flags=re.S)
        if fresh:
            raise ValueError("cells of %s were not written: %s" % (s["name"], ", ".join(list(fresh)[:5])))
        merge, heights = list(s.get("merge") or []), dict(s.get("heights") or {})
        intro = [r for r, row in enumerate(s["rows"][:max(0, s.get("head", 0) - 1)], 1) if len(row) == 1 and row[0]]
        if intro:                                                        # sentences above a table run over its width
            wide = pb.col_letters(max(2, min(8, len(s["rows"][s["head"] - 1]))))
            merge += ["A%d:%s%d" % (r, wide, r) for r in intro]
            heights.update({r: 24 if r == 1 else 32 for r in intro})
        for r, h in heights.items():
            x = re.sub(r'<row r="%d"(?: ht="[^"]*" customHeight="1")?>' % r, '<row r="%d" ht="%d" customHeight="1">' % (r, h), x, count=1)
        after = ('<mergeCells count="%d">%s</mergeCells>' % (len(merge), "".join('<mergeCell ref="%s"/>' % m for m in merge)) if merge else "") + looks(s)
        lists = "".join('<dataValidation type="list" allowBlank="1" showErrorMessage="1" sqref="%s"><formula1>%s</formula1></dataValidation>' % (a, pb.esc(b if "$" in b else '"%s"' % b)) for a, b in s.get("choices") or [])
        after += '<dataValidations count="%d">%s</dataValidations>' % (len(s["choices"]), lists) if lists else ""
        spot = re.search(r"</sheetData>(?:<autoFilter[^>]*/>)?", x).end()
        x = x[:spot] + after + x[spot:]
        x = x.replace("<sheetViews>", '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews>', 1).replace("</worksheet>", '%s<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/><pageSetup paperSize="9" orientation="landscape" fitToHeight="%d"/></worksheet>' % ('<printOptions horizontalCentered="1"/>' if s.get("one") else "", bool(s.get("one"))))
        for c in s.get("hidden") or ():
            x = x.replace('<col min="%d" max="%d" ' % (c, c), '<col min="%d" max="%d" hidden="1" ' % (c, c), 1)
        if s.get("freeze"):
            k, top = s["freeze"], s["head"]
            x = re.sub(r"<pane [^>]*/>", '<pane xSplit="%d" ySplit="%d" topLeftCell="%s%d" activePane="bottomRight" state="frozen"/>' % (k, top, pb.col_letters(k + 1), top + 1), x, count=1)
        if s.get("plain"):                                                # a page to look at: no lines between the cells
            x = x.replace('<sheetView workbookViewId="0"', '<sheetView showGridLines="0" workbookViewId="0"', 1)
        drawn = [(at, more[1] if len(more) > 1 else 0, at + 17, more[2] if len(more) > 2 else 5, title, chart(title, s["name"], cats, series, axis, bool(more and more[0]))) for at, title, cats, series, axis, *more in s.get("charts") or []] + list(s.get("drawn") or [])
        links = ""
        if drawn:
            anchors, rels = "", ""
            for k, (r1, c1, r2, c2, title, code) in enumerate(drawn, 1):
                n += 1
                parts["xl/charts/chart%d.xml" % n] = code.encode("utf-8")
                anchors += '<xdr:twoCellAnchor><xdr:from><xdr:col>%d</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>%d</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from><xdr:to><xdr:col>%d</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>%d</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:to><xdr:graphicFrame macro=""><xdr:nvGraphicFramePr><xdr:cNvPr id="%d" name="Chart %d" descr="%s"/><xdr:cNvGraphicFramePr/></xdr:nvGraphicFramePr><xdr:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/></xdr:xfrm><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/chart"><c:chart xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" r:id="rId%d"/></a:graphicData></a:graphic></xdr:graphicFrame><xdr:clientData/></xdr:twoCellAnchor>' % (c1, r1, c2, r2, k + 1, k, pb.esc(title), k)
                rels += '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart" Target="../charts/chart%d.xml"/>' % (k, n)
            head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            parts["xl/drawings/drawing%d.xml" % i] = (head + '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">%s</xdr:wsDr>' % anchors).encode("utf-8")
            parts["xl/drawings/_rels/drawing%d.xml.rels" % i] = (head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % rels).encode("utf-8")
            links += '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing%d.xml"/>' % i
            x = x.replace("</worksheet>", '<drawing r:id="rId1"/></worksheet>')
            types = parts["[Content_Types].xml"].decode("utf-8")
            parts["[Content_Types].xml"] = types.replace("</Types>", '<Override PartName="/xl/drawings/drawing%d.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>%s</Types>' % (i, "".join('<Override PartName="/xl/charts/chart%d.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>' % k for k in range(n - len(drawn) + 1, n + 1)))).encode("utf-8")
        if s.get("grow"):
            x = growing(parts, x, i, s)
            links += '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/table" Target="../tables/table%d.xml"/>' % i
        if links:
            parts["xl/worksheets/_rels/sheet%d.xml.rels" % i] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>' % links).encode("utf-8")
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


def lying(title, sheet, cats, series):
    """XML of stacked bars that lie, the first row on top, with the figure in each part; for long names and for reading an order."""
    q = "'%s'!" % sheet.replace("'", "''")
    words = lambda size, colour, bold=0: '<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="%d" b="%d"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:latin typeface="Calibri"/></a:defRPr></a:pPr><a:endParaRPr lang="en-GB"/></a:p></c:txPr>' % (size, bold, colour)
    out = []
    for i, (name, ref, values, colour) in enumerate(series):
        names = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, pb.esc(v)) for n, v in enumerate(cats[1]))
        points = "".join('<c:pt idx="%d"><c:v>%s</c:v></c:pt>' % (n, v) for n, v in enumerate(values))
        out.append('<c:ser><c:idx val="%d"/><c:order val="%d"/><c:tx><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>%s</c:v></c:pt></c:strCache></c:strRef></c:tx><c:spPr><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:ln w="12700"><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:ln></c:spPr><c:invertIfNegative val="0"/>'
                   '<c:dLbls><c:numFmt formatCode="0;;;" sourceLinked="0"/><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>%s<c:dLblPos val="ctr"/><c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/><c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>'
                   '<c:cat><c:strRef><c:f>%s</c:f><c:strCache><c:ptCount val="%d"/>%s</c:strCache></c:strRef></c:cat><c:val><c:numRef><c:f>%s</c:f><c:numCache><c:formatCode>General</c:formatCode><c:ptCount val="%d"/>%s</c:numCache></c:numRef></c:val></c:ser>' % (
            i, i, pb.esc(q + name[0]), pb.esc(name[1]), colour, words(900, "FFFFFF" if colour in ("B72B35", "4F8AD0") else INK, 1), pb.esc(q + cats[0]), len(cats[1]), names, pb.esc(q + ref), len(values), points))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><c:roundedCorners val="0"/><c:chart><c:title><c:tx><c:rich><a:bodyPr/><a:p><a:pPr><a:defRPr sz="1200" b="1"/></a:pPr><a:r><a:rPr lang="en-GB" sz="1200" b="1"><a:solidFill><a:srgbClr val="%s"/></a:solidFill><a:latin typeface="Calibri"/></a:rPr><a:t>%s</a:t></a:r></a:p></c:rich></c:tx><c:overlay val="0"/></c:title><c:autoTitleDeleted val="0"/><c:plotArea><c:layout/><c:barChart><c:barDir val="bar"/><c:grouping val="stacked"/><c:varyColors val="0"/>%s<c:gapWidth val="45"/><c:overlap val="100"/><c:axId val="111"/><c:axId val="112"/></c:barChart>'
            '<c:catAx><c:axId val="111"/><c:scaling><c:orientation val="maxMin"/></c:scaling><c:delete val="0"/><c:axPos val="l"/><c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="low"/><c:spPr><a:ln w="9525"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln></c:spPr>%s<c:crossAx val="112"/><c:crosses val="autoZero"/></c:catAx><c:valAx><c:axId val="112"/><c:scaling><c:orientation val="minMax"/><c:min val="0"/></c:scaling><c:delete val="1"/><c:axPos val="t"/><c:numFmt formatCode="0" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/><c:crossAx val="111"/><c:crosses val="autoZero"/></c:valAx></c:plotArea><c:legend><c:legendPos val="b"/><c:overlay val="0"/>%s</c:legend><c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart><c:spPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln w="9525"><a:solidFill><a:srgbClr val="%s"/></a:solidFill></a:ln></c:spPr></c:chartSpace>') % (
        INK, pb.esc(title), "".join(out), LINE, words(1000, INK), words(900, SOFT), LINE)


def bars(sheet_rows, head, title, axis, columns, at):
    """A chart over the table that starts at row head (1-based), first column = names, columns = indexes of numbers."""
    rows = sheet_rows[head:]
    a, b = head + 1, head + len(rows)
    value = lambda v: v.value if isinstance(v, F) else v
    span = lambda c: "$%s$%d:$%s$%d" % (pb.col_letters(c + 1), a, pb.col_letters(c + 1), b)
    series = [(("$%s$%d" % (pb.col_letters(c + 1), head), str(sheet_rows[head - 1][c])), span(c), [value(r[c]) for r in rows]) for c in columns]
    return at, title, (span(0), [str(r[0]) for r in rows]), series, axis
