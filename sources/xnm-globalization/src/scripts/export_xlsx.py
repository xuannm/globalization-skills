#!/usr/bin/env python3
"""Merge several CSV files into one .xlsx workbook, one sheet per file. Standard library only.

In Python:
    import export_xlsx
    export_xlsx.build("results.xlsx", [("Translations", "translations.csv"), ("ReviewQueue", "review_queue.csv")])
Command line:  python export_xlsx.py results.xlsx translations.csv review_queue.csv ...

Every cell is written as text: IDs are kept as they are, no formula is ever run, and non-breaking
spaces are preserved. The header row stays when scrolling and filters; every second row is tinted.
"""
import csv
import re
import sys
import unicodedata
import zipfile
from xml.sax.saxutils import escape

BAD = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def _size(text):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def _sheet_xml(rows):
    """Columns as wide as nearly all lines need, long texts wrapped, rows as high as their longest cell; the first row stays and filters, every second row is tinted."""
    count, widths = max([len(r) for r in rows] + [0]), []
    for c in range(count):
        lines = sorted(_size(x) for r in rows[1:] if c < len(r) and r[c] is not None for x in str(r[c]).split("\n") if x)
        name = max([_size(w) for w in str(rows[0][c] if c < len(rows[0]) else "").split()] + [0]) + 5
        widths.append(min(62, max(9, name, (lines[min(len(lines) - 1, int(len(lines) * .97))] if lines else 0) + 2)))
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
           'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>']
    if widths:
        out.append("<cols>" + "".join('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (i + 1, i + 1, w)
                                      for i, w in enumerate(widths)) + "</cols>")
    out.append("<sheetData>")
    for ri, r in enumerate(rows, 1):
        cells, high = [], 1
        for ci, v in enumerate(r, 1):
            v = BAD.sub("", "" if v is None else str(v))
            if v == "":
                continue
            high = max(high, sum(max(1, -(-_size(x) // (widths[ci - 1] - 1))) for x in v.split("\n")))
            cells.append('<c r="%s%d" t="inlineStr"%s><is><t xml:space="preserve">%s</t></is></c>'
                         % (_col(ci), ri, ' s="1"' if ri == 1 else ' s="2"', escape(v)))
        out.append('<row r="%d"%s>%s</row>' % (ri, ' ht="%d" customHeight="1"' % min(409, 15 * high + 3) if high > 1 or ri == 1 else "", "".join(cells)))
    out.append("</sheetData>")
    if len(rows) > 1 and count:
        rule = "MOD(SUBTOTAL(103,$A$2:$A2),2)=0" if len(rows) < 3000 else "MOD(ROW(),2)=0"
        out.append('<autoFilter ref="A1:%s%d"/><conditionalFormatting sqref="A2:%s%d"><cfRule type="expression" dxfId="0" priority="1"><formula>%s</formula></cfRule><cfRule type="expression" dxfId="1" priority="2"><formula>TRUE</formula></cfRule></conditionalFormatting>' % (_col(count), len(rows), _col(count), len(rows), rule))
    out.append("</worksheet>")
    return "".join(out)


def build(path, sheets):
    """sheets: list of (sheet_name, csv_path | list of rows). Returns the row count of each sheet."""
    names, data, counts = [], [], {}
    for name, src in sheets:
        if isinstance(src, str):
            with open(src, encoding="utf-8-sig", newline="") as f:
                rows = list(csv.reader(f))
        else:
            rows = [list(r) for r in src]
        name = re.sub(r"[\[\]\*\?/\\:]", "_", name)[:31] or "Sheet"
        base, n = name, 2
        while name in names:
            name = "%s_%d" % (base[:28], n)
            n += 1
        names.append(name)
        data.append(rows)
        counts[name] = max(0, len(rows) - 1)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                   + "".join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1)
                             for i in range(len(names))) + "</Types>")
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                   "</Relationships>")
        z.writestr("xl/workbook.xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                   'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
                   + "".join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(n, {'"': "&quot;"}), i + 1, i + 1)
                             for i, n in enumerate(names)) + "</sheets></workbook>")
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + "".join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1)
                             for i in range(len(names)))
                   + '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' % (len(names) + 1)
                   + "</Relationships>")
        z.writestr("xl/styles.xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                   '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
                   '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts>'
                   '<fills count="3"><fill><patternFill patternType="none"/></fill>'
                   '<fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF1F4E4A"/></patternFill></fill></fills>'
                   '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
                   '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                   '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
                   '<xf numFmtId="49" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyNumberFormat="1" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf>'
                   '<xf numFmtId="49" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyAlignment="1">'
                   '<alignment vertical="top" wrapText="1"/></xf></cellXfs>'
                   '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles><dxfs count="2"><dxf><fill><patternFill patternType="solid"><bgColor rgb="FFF3F6F7"/></patternFill></fill><border><left style="thin"><color rgb="FFD3DADE"/></left><right style="thin"><color rgb="FFD3DADE"/></right><top/><bottom style="thin"><color rgb="FFE6EAED"/></bottom></border></dxf><dxf><border><left style="thin"><color rgb="FFD3DADE"/></left><right style="thin"><color rgb="FFD3DADE"/></right><top/><bottom style="thin"><color rgb="FFE6EAED"/></bottom></border></dxf></dxfs></styleSheet>')
        for i, rows in enumerate(data):
            z.writestr("xl/worksheets/sheet%d.xml" % (i + 1), _sheet_xml(rows))
    return counts


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    sheets = [(re.sub(r"\.csv$", "", p.replace("\\", "/").split("/")[-1], flags=re.I), p) for p in argv[2:]]
    for name, n in build(argv[1], sheets).items():
        print("%-31s %d rows" % (name, n))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
