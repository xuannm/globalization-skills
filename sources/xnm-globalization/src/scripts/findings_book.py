#!/usr/bin/env python3
"""A workbook for a check of many texts, with two sheets: a dashboard, and one row for each string that says everything that is wrong with it.

  python findings_book.py make findings.csv --out check.xlsx [--strings their.xlsx [--sheet NAME] [--source en-GB]] [--title T] [--says "The answer in one sentence"]

Dashboard: the answer, key figures, charts, languages, problems in short. Strings: the key first, its level, the languages, what is wrong, what to do, then the
text and the level in each language; the worst first, strings without a problem behind them. There is no sheet for each kind of problem.
findings.csv (or .xlsx, .json): one row for each finding, with Key, Locale, Severity (Critical, Major, Minor, Preference; C, M, m are understood) and what was
found; other names of columns are understood where they are usual (StringID, Language, Level, Code, Issue, Suggestion ...).
--strings: the file that was checked, with all its strings and columns; it is never changed. --source: its language of origin. Standard library only.
"""
import argparse, collections, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
from book_charts import F, bars, book

LEVELS = ("Critical", "Major", "Minor", "Preference")
SAME = {"Key": ("key", "stringid", "string_id", "string id", "id"), "Locale": ("locale", "language", "lang", "target locale"), "Severity": ("severity", "level"), "Kind": ("category", "code", "rule", "kind", "check", "type"), "Screen": ("screen", "screenid", "screen_id", "where"),
        "Source": ("source", "source_text", "source text"), "Target": ("target", "translation", "evidence_target", "target_text", "string"), "Finding": ("finding", "issue", "problem", "consequence", "reason", "what"), "Evidence": ("evidence", "measured"), "Fix": ("fix", "suggestion", "proposal", "proposed fix", "better")}
LEVEL = {"c": "Critical", "critical": "Critical", "major": "Major", "minor": "Minor", "preference": "Preference", "suggestion": "Preference", "best practice": "Preference"}
CELL, ROWS = 32000, 1048000                                              # what a cell and a sheet of Excel hold


def level(said):
    said = said.strip()
    found = {"M": "Major", "m": "Minor"}.get(said) or LEVEL.get(said.lower())
    if not found:
        raise ValueError('severity "%s": it is one of %s' % (said, ", ".join(LEVELS)))
    return found


def one_sheet(path, name=""):
    sheets, notes = pb.read_file(path)
    full = [s for s in sheets if s.cells and (not name or s.name == name)]
    if not full:
        raise ValueError("%s: %s" % (path, "no sheet called %s" % name if name else "nothing in it"))
    if len(full) > 1:
        raise ValueError("%s has several sheets (%s): say which with --sheet" % (path, ", ".join(s.name for s in full)))
    return full[0]


def lines(sheet):
    heads, rows = sheet.headers(), sheet.rows()
    return heads, [(r, rows[r]) for r in sorted(rows) if r > sheet.head]


def read_findings(path):
    sheet, known = one_sheet(path), {w for words in SAME.values() for w in words}
    near = sorted(sheet.rows().items())[:20]
    sheet.head = max(near, key=lambda x: (sum(v.strip().lower() in known for v in x[1].values()), -x[0]))[0]          # the row with most names of columns
    heads, rows = lines(sheet)
    names, taken = {}, set()
    for field, words in SAME.items():
        for w in words:
            hit = next((c for c, h in heads.items() if h.strip().lower() == w and c not in taken), None)
            if hit:
                names[hit] = field
                taken.add(hit)
                break
    lacks = [f for f in ("Key", "Locale", "Severity") if f not in names.values()]
    if lacks:
        raise ValueError("%s: no column for %s" % (path, ", ".join(lacks)))
    out = []
    for r, row in rows:
        x = {names.get(c, heads[c]): v for c, v in row.items() if c in heads}
        if not x.get("Key") and not x.get("Severity"):
            continue
        try:
            x["Severity"] = level(x.get("Severity", ""))
        except ValueError as e:
            raise ValueError("%s, row %d: %s" % (path, r, e))
        out.append(x)
    return sorted(out, key=lambda x: (LEVELS.index(x["Severity"]), x.get("Locale", ""), x.get("Key", "")))


def beside(sheet):
    """The team's rows: headers in order, the column of the key, the columns of the languages, and the rows."""
    sheet.head = next((r for r, row in sorted(sheet.rows().items())[:20] if any(v.strip().lower() in SAME["Key"] for v in row.values())), 0)
    heads, rows = lines(sheet)
    at = next((c for w in SAME["Key"] for c, h in heads.items() if h.strip().lower() == w), None)
    if at is None:
        raise ValueError("the strings have no column for the key (%s)" % ", ".join(SAME["Key"][:3]))
    return heads, at, {c: pb.locale_of(h) for c, h in heads.items() if pb.locale_of(h)}, rows


def by_string(found, strings=None, source=""):
    """One row for each string, its key first: how bad, in which languages, everything that is wrong with it and what to do; then its text in each language."""
    mine = collections.defaultdict(list)
    for x in found:
        mine[x["Key"].strip()].append(x)
    norm = lambda loc: pb.locale_of(loc) or loc
    texts, extra, order, src = collections.defaultdict(dict), collections.defaultdict(dict), [], pb.locale_of(source) if source else ""
    others = []
    if strings:
        heads, at, langs, rows = strings
        kept = [c for c in sorted(heads) if c != at and c not in langs]
        others = [heads[c] for c in kept]
        for _, row in rows:
            k = row.get(at, "").strip()
            if k:
                order.append(k)
                texts[k] = {langs[c]: row.get(c, "") for c in langs}
                extra[k] = {heads[c]: row.get(c, "") for c in kept}
        columns = [langs[c] for c in sorted(langs)]
    else:
        columns = []
    for x in found:
        k, loc = x["Key"].strip(), norm(x.get("Locale", ""))
        if k not in texts or not texts[k].get(loc):
            texts[k][loc] = x.get("Target", "")
        if x.get("Source") and src and not texts[k].get(src):
            texts[k][src] = x["Source"]
        if x.get("Screen"):
            extra[k].setdefault("Screen", x["Screen"])
    lost = [k for k in mine if k not in set(order)] if strings else []
    order += [k for k in mine if k not in set(order)]
    languages = [c for c in dict.fromkeys(columns + sorted({norm(x.get("Locale", "")) for x in found})) if c != src]
    if "Screen" not in others and any(e.get("Screen") for e in extra.values()):
        others = ["Screen"] + others
    has_source = src and any(texts[k].get(src) for k in order) or any(x.get("Source") for x in found)
    said = lambda x: "%s, %s, %s: %s" % (x.get("Locale", ""), x["Severity"], x.get("Kind") or "not said", " ".join(filter(None, [x.get("Finding", ""), "(%s)" % x["Evidence"] if x.get("Evidence") else ""])) or "see the text")
    head = ["String"] + (["Source"] if has_source else []) + ["Level", "Problems", "Languages", "What is wrong", "What to do"]
    for loc in languages:
        head += [loc, loc + " level"]
    rows = []
    for k in order:
        hits = sorted(mine.get(k, []), key=lambda x: (LEVELS.index(x["Severity"]), x.get("Locale", "")))
        worst = {loc: next((x["Severity"] for x in hits if norm(x.get("Locale", "")) == loc), "") for loc in languages}
        row = [k] + ([texts[k].get(src) or next((x["Source"] for x in hits if x.get("Source")), "")] if has_source else [])
        row += [hits[0]["Severity"] if hits else "", len(hits) or "", ", ".join(dict.fromkeys(x.get("Locale", "") for x in hits)), "\n".join(map(said, hits))[:CELL], "\n".join(dict.fromkeys("%s: %s" % (x.get("Locale", ""), x["Fix"]) for x in hits if x.get("Fix")))[:CELL]]
        for loc in languages:
            row += [texts[k].get(loc, ""), worst[loc]]
        rows.append(row + [extra[k].get(h, "") for h in others])
    level_at = head.index("Level")
    rows.sort(key=lambda r: (LEVELS.index(r[level_at]) if r[level_at] else 9, -(r[level_at + 1] or 0)))                 # the worst first; strings without a problem keep their order behind them
    return {"name": "Strings", "rows": [head + others] + rows, "head": 1}, languages, lost, bool(strings)


def dashboard(found, sheet, languages, whole, title, says):
    """The first page: the answer, key figures, two charts, the languages and the problems in short."""
    head, last = sheet["rows"][0], len(sheet["rows"])
    at = lambda h: pb.col_letters(head.index(h) + 1)
    span = lambda h: "Strings!$%s$2:$%s$%d" % (at(h), at(h), last)
    data = sheet["rows"][1:]
    li = head.index("Level")
    total, bad = len(data), sum(bool(r[li]) for r in data)
    n = collections.Counter(r[li] for r in data if r[li])
    cells, merge, heights, styles, tables = {}, [], {}, {}, []
    rows = [[title], [says or "The answer is still to be written: what holds, what stops, what has to be decided."], []]
    styles[1], heights[1], heights[2] = 4, 30, 36
    merge += ["A1:J1", "A2:J2"]
    figures = [("Strings checked", F("COUNTA(%s)" % span("String"), total) if whole else "not known"), ("With a problem", F('COUNTIF(%s,"?*")' % span("Level"), bad)), ("Share", F('ROUND(100*C5/A5,1)&" %"', "%g %%" % round(100 * bad / max(1, total), 1)) if whole else "not known")] + [(lv, F('COUNTIF(%s,"%s")' % (span("Level"), lv), n[lv])) for lv in LEVELS[:3]]
    spots = [1, 3, 4, 6, 8, 10]                                           # columns of the six figures
    top, low = [""] * 10, [""] * 10
    for c, (name, v) in zip(spots, figures):
        top[c - 1], low[c - 1] = name, v
        cells[(4, c)], cells[(5, c)] = 5, 6
    rows += [top, low, []]
    heights[5] = 32
    here = len(rows) + 1
    rows += [[] for _ in range(19)]
    # languages
    rows.append(["By language: strings with a problem, by the heaviest one"])
    styles[len(rows)], heights[len(rows)] = 7, 26
    by = {loc: collections.Counter(r[head.index(loc + " level")] for r in data) for loc in languages}
    order = sorted(languages, key=lambda loc: tuple(-by[loc][lv] for lv in LEVELS))
    rows.append(["Language", *LEVELS, "With a problem"] + (["Strings", "Share"] if whole else []))
    a1 = len(rows)
    styles[a1] = 1
    for loc in order:
        i, c, hit = len(rows) + 1, by[loc], sum(by[loc][lv] for lv in LEVELS)
        have = sum(bool(r[head.index(loc)]) for r in data)
        rows.append([loc] + [F("COUNTIF(%s,%s$%d)" % (span(loc + " level"), pb.col_letters(k), a1), c[lv]) for k, lv in enumerate(LEVELS, 2)] + [F("SUM(B%d:E%d)" % (i, i), hit)] + ([F('COUNTIF(%s,"?*")' % span(loc), have), F('IF(G%d=0,"",ROUND(100*F%d/G%d,1)&" %%")' % (i, i, i), "%g %%" % round(100 * hit / have, 1) if have else "")] if whole else []))
    z1 = len(rows)
    tables.append((a1, z1, 1, len(rows[a1 - 1])))
    rows.append([])
    # problems in short
    rows.append(["Problems in short: what lies behind most of it"])
    styles[len(rows)], heights[len(rows)] = 7, 26
    kinds = collections.defaultdict(list)
    for x in found:
        kinds[x.get("Kind") or "not said"].append(x)
    names = sorted(kinds, key=lambda k: tuple(-sum(x["Severity"] == lv for x in kinds[k]) for lv in LEVELS))
    rows.append(["Problem", *LEVELS, "Strings", "Languages", "What to do", "", "Example"])
    a2 = len(rows)
    styles[a2] = 1
    merge.append("H%d:I%d" % (a2, a2))
    for k in names:
        mine = kinds[k]
        c, fix = collections.Counter(x["Severity"] for x in mine), collections.Counter(x["Fix"] for x in mine if x.get("Fix")).most_common(1)
        rows.append([k, *[c[lv] for lv in LEVELS], len({x["Key"] for x in mine}), ", ".join(sorted({x.get("Locale", "") for x in mine})), fix[0][0] if fix else "", "", "%s, %s: %s" % (mine[0]["Key"], mine[0].get("Locale", ""), mine[0].get("Finding") or mine[0].get("Evidence", ""))])
        merge.append("H%d:I%d" % (len(rows), len(rows)))
        wraps = [-(-pb.size(str(rows[-1][c])) // w) for c, w in ((0, 29), (6, 19), (7, 46), (9, 46))]
        heights[len(rows)] = 15 * max(1, *wraps) + 5
    tables.append((a2, len(rows), 1, 10))
    charts = [bars(rows[:z1], a1, "Strings with a problem, by language", "strings", (1, 2, 3), here - 1) + (True, 0, 5), bars(rows[:a2 + 8], a2, "Findings by kind of problem", "findings", (1, 2, 3), here - 1) + (True, 5, 10)]
    return {"name": "Dashboard", "rows": rows, "head": 0, "plain": True, "styles": styles, "cells": cells, "merge": merge, "heights": heights, "tables": tables, "widths": [30, 13, 13, 13, 13, 16, 20, 24, 24, 48], "charts": charts}


def make(findings, out, strings="", sheet="", title="", says="", source="", found=None):
    found = read_findings(findings) if found is None else found
    if len(found) > ROWS:
        raise ValueError("%d findings do not fit on a sheet: divide them by language" % len(found))
    notes, title = [], title or "Check of the texts"
    theirs = beside(one_sheet(strings, sheet)) if strings else None
    full, languages, lost, whole = by_string(found, theirs, source)
    if lost:
        notes.append("%d strings with findings are not in %s, such as %s" % (len(lost), strings, ", ".join(lost[:3])))
    if not found:
        book(out, [{"name": "Dashboard", "rows": [[title], [says or "No problem was found."]], "head": 0, "styles": {1: 4}, "widths": [110]}] + ([full] if len(full["rows"]) > 1 else []))
    else:
        book(out, [dashboard(found, full, languages, whole, title, says), full])
    if found and not says:
        notes.append("the answer on the dashboard is still to be written: --says")
    return len(found), notes


def main(argv=None):
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", choices=("make",))
    ap.add_argument("findings")
    ap.add_argument("--out", required=True)
    for x in ("--strings", "--sheet", "--title", "--says", "--source"):
        ap.add_argument(x, default="")
    a = ap.parse_args(argv)
    try:
        n, notes = make(a.findings, a.out, a.strings, a.sheet, a.title, a.says, a.source)
    except (ValueError, OSError) as x:
        print("Stopped: %s" % x, file=sys.stderr)
        return 2
    for x in notes:
        print("LOOK  " + x)
    print("Wrote %s: %d findings" % (a.out, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
