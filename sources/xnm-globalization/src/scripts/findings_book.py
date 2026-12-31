#!/usr/bin/env python3
"""A workbook for a check of many texts, with three sheets: a dashboard, one row for each string, and the list of findings that people work through.

  python findings_book.py make findings.csv --out check.xlsx [--strings their.xlsx [--sheet NAME] [--source en-GB]] [--title T] [--says "The answer in one sentence"] [--labels labels.json]
  python findings_book.py labels --out labels.json      the words of the dashboard, to be put into the language of the reader

Dashboard: the answer, key figures, two charts, what to repair first, languages, kinds of problem. Every figure is a formula over the other sheets; one cell chooses the language.
Strings: the key first, its level, what was found, what to do, then the text and the level in each language; the worst first, strings without a problem behind them.
Findings: one row for each finding. Somebody changes Severity or Status there (Open, Corrected, Resolved, Withdrawn), and the levels and the dashboard follow. Corrected still counts
until it was checked again; Preference is shown and never counted as a problem. There is no sheet for each kind of problem.
findings.csv (or .xlsx, .json): one row for each finding, with Key, Locale, Severity (Critical, Major, Minor, Preference; C, M, m are understood) and what was
found; other names of columns are understood where they are usual (StringID, Language, Level, Code, Issue, Suggestion, State ...). A workbook made here is read again from its sheet Findings.
--strings: the file that was checked, with all its strings and columns; it is never changed. --source: its language of origin. Standard library only.
"""
import argparse, collections, datetime, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
from book_charts import F, LEVEL as COLOUR, book, lying

LEVELS = ("Critical", "Major", "Minor", "Preference")
SAME = {"Key": ("key", "stringid", "string_id", "string id", "id"), "Locale": ("locale", "language", "lang", "target locale"), "Severity": ("severity", "level"), "Kind": ("category", "code", "rule", "kind", "check", "type"), "Screen": ("screen", "screenid", "screen_id", "where"),
        "Source": ("source", "source_text", "source text"), "Target": ("target", "translation", "evidence_target", "target_text", "string"), "Finding": ("finding", "issue", "problem", "consequence", "reason", "what"), "Evidence": ("evidence", "measured"), "Fix": ("fix", "suggestion", "proposal", "proposed fix", "better"),
        "State": ("state", "status"), "Decision": ("decision",), "Priority": ("priority",), "Owner": ("owner",), "Comment": ("comment", "note")}
LEVEL = {"c": "Critical", "critical": "Critical", "major": "Major", "minor": "Minor", "preference": "Preference", "suggestion": "Preference", "best practice": "Preference"}
STATES = ("Open", "Corrected", "Resolved", "Withdrawn")                  # the last two are closed; the words of references/schemas.md
WEIGHT = {"Critical": 10 ** 9, "Major": 10 ** 6, "Minor": 1000, "Preference": 1}      # so far apart that one sum over a string shows its heaviest open finding
FIRST, KINDS, WORK = 5, 10, 5 * 10 ** 7                                 # rows of "repair first"; kinds with a row of their own; comparisons a computer does without a wait
LABELS = {
    "title": "Check of the texts", "todo": "The answer is still to be written: what holds, what stops, what has to be decided.", "none": "No problem was found.",
    "tongues": "languages", "note": "{date} · Every figure is a formula: change Severity or Status on the sheet Findings, or the language on the right, and this page follows.",
    "choose": "Show language", "all": "All", "strings": "Strings checked", "found": "Findings", "problem": "Strings with a problem", "closed": "Closed findings", "of_strings": "of the strings", "of": "of", "open": "open findings", "in_all": "open and closed",
    "chart_languages": "Strings with a problem, by language (heaviest finding)", "chart_kinds": "Open findings, by kind of problem", "first": "Repair first", "languages": "By language", "kinds": "By kind of problem",
    "string": "String", "language": "Language", "severity": "Severity", "kind": "Kind of problem", "issue": "What was found", "fix": "What to do", "with": "With a problem", "count": "Strings", "share": "Share", "done": "Closed", "advice": "What to do in most cases", "other": "Other kinds",
    "good": "Check: every finding is counted in the tables.", "bad": "Check: a finding has a string, a language or a kind that the tables do not know. Make the workbook again from its sheet Findings.",
}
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
    if len(full) > 1 and any(s.name == "Findings" for s in full) and not name:       # a workbook made here, given back
        full = [s for s in full if s.name == "Findings"]
    if len(full) > 1:
        raise ValueError("%s has several sheets (%s): say which with --sheet" % (path, ", ".join(s.name for s in full)))
    return full[0]


def state(x):
    """Open, unless the row says in the words of references/schemas.md that it is not."""
    if x.get("Decision", "").strip().lower() == "withdrawn":
        return "Withdrawn"
    said = x.get("State", "").strip().capitalize()
    return said if said in STATES else "Open"


def weight(x):
    return 0 if state(x) in STATES[2:] else WEIGHT[x["Severity"]]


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
        x["Locale"] = x.get("Locale", "").strip() or "not said"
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
    """One row for each string, its key first: how bad, in which languages, everything that was found and what to do; then its text in each language."""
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
    there = set(order)
    lost = [k for k in mine if k not in there] if strings else []
    order += [k for k in mine if k not in there]
    languages = [c for c in dict.fromkeys(columns + sorted({norm(x.get("Locale", "")) for x in found})) if c != src or any(norm(x.get("Locale", "")) == src for x in found)]
    if "Screen" not in others and any(e.get("Screen") for e in extra.values()):
        others = ["Screen"] + others
    has_source = src and any(texts[k].get(src) for k in order) or any(x.get("Source") for x in found)
    said = lambda x: "%s, %s, %s: %s" % (x.get("Locale", ""), x["Severity"], x.get("Kind") or "not said", " ".join(filter(None, [x.get("Finding", ""), "(%s)" % x["Evidence"] if x.get("Evidence") else ""])) or "see the text")
    head = ["String"] + (["Source"] if has_source else []) + ["Level", "Problems", "Languages", "What was found", "What to do"]
    for loc in languages:
        head += [loc, loc + " level"]
    rows = []
    for k in order:
        hits = sorted(mine.get(k, []), key=lambda x: (LEVELS.index(x["Severity"]), x.get("Locale", "")))
        live = [x for x in hits if weight(x)]
        worst = {loc: next((x["Severity"] for x in live if norm(x.get("Locale", "")) == loc), "") for loc in languages}
        row = [k] + ([texts[k].get(src) or next((x["Source"] for x in hits if x.get("Source")), "")] if has_source else [])
        row += [live[0]["Severity"] if live else "", sum(x["Severity"] != "Preference" for x in live) or "", ", ".join(dict.fromkeys(x.get("Locale", "") for x in hits)), "\n".join(map(said, hits))[:CELL], "\n".join(dict.fromkeys("%s: %s" % (x.get("Locale", ""), x["Fix"]) for x in hits if x.get("Fix")))[:CELL]]
        for loc in languages:
            row += [texts[k].get(loc, ""), worst[loc]]
        rows.append(row + [extra[k].get(h, "") for h in others])
    level_at = head.index("Level")
    rows.sort(key=lambda r: (LEVELS.index(r[level_at]) if r[level_at] else 9, -(r[level_at + 1] or 0)))                 # the worst first; strings without a problem keep their order behind them
    return {"name": "Strings", "rows": [head + others] + rows, "head": 1}, languages, lost, bool(strings)


def work_list(found, sheet, languages, sel="Dashboard!$N$2", every="Dashboard!$N$1"):
    """The sheet Findings: what people work through. Three hidden columns carry the number of the string, the weight while the finding is open, and its place in "Repair first"."""
    norm = lambda loc: pb.locale_of(loc) or loc
    head, data = sheet["rows"][0], sheet["rows"][1:]
    known = {f for x in found for f in x if x[f]}
    heads = [h for h, f in (("String ID", ""), ("Language", ""), ("Severity", ""), ("Status", ""), ("Priority", "Priority"), ("Kind", ""), ("Screen", "Screen"), ("Source", "Source"), ("Translation", "Target"), ("Issue", ""), ("Fix", ""), ("Owner", ""), ("Comment", "")) if not f or f in known] + ["String no.", "Weight", "Order"]
    at = {h: pb.col_letters(i) for i, h in enumerate(heads, 1)}
    number, first, place = {}, {}, head.index("String") if "String" in head else 0
    for i, r in enumerate(data, 1):
        number.setdefault(r[place], i)
        first.setdefault(r[place].lower(), r[place])
    texts = lambda r: 'SUBSTITUTE(SUBSTITUTE(SUBSTITUTE(A%d,"~","~~"),"*","~*"),"?","~?")' % r
    no = pb.col_letters(len(head) + 1)
    last = len(data) + 1
    def formulas(r):
        w, p = at["Weight"], at.get("Priority")
        return {"String no.": "IFERROR(INDEX(Strings!$%s$2:$%s$%d,MATCH(%s,Strings!$A$2:$A$%d,0)),0)" % (no, no, last, texts(r), last),
                "Weight": 'IF(OR(%s%d="Resolved",%s%d="Withdrawn"),0,IF(%s%d="Critical",1000000000,IF(%s%d="Major",1000000,IF(%s%d="Minor",1000,IF(%s%d="Preference",1,0)))))' % (at["Status"], r, at["Status"], r, *[at["Severity"], r] * 4),
                "Order": 'IF(AND(%s%d>=1000,OR(%s=1,B%d=%s)),%s*100000000+IF(%s%d>=1000000000,1,IF(%s%d>=1000000,2,3))*10000000+ROW(),"")' % (w, r, every, r, sel, 'IFERROR(VALUE(MID(%s%d,2,1)),9)' % (p, r) if p else "0", w, r, w, r)}
    rank = lambda x: int(x["Priority"][1]) if x.get("Priority", "")[1:2].isdigit() else 9
    order = sorted(found, key=lambda x: (rank(x) if "Priority" in at else 0, LEVELS.index(x["Severity"])))
    rows = [heads]
    for r, x in enumerate(order, 2):
        k, f, w = x["Key"].strip(), formulas(r), weight(x)
        x["Row"], x["Order"] = r, (rank(x) if "Priority" in at else 0) * 10 ** 8 + (LEVELS.index(x["Severity"]) + 1) * 10 ** 7 + r if w >= 1000 else ""
        have = {"String ID": k, "Language": norm(x["Locale"]), "Severity": x["Severity"], "Status": state(x), "Priority": x.get("Priority", ""), "Kind": x.get("Kind") or "not said", "Screen": x.get("Screen", ""), "Source": x.get("Source", ""), "Translation": x.get("Target", ""),
                "Issue": issue(x), "Fix": x.get("Fix", ""), "Owner": x.get("Owner", ""), "Comment": x.get("Comment", ""), "Weight": F(f["Weight"], w), "Order": F(f["Order"], x["Order"]),
                "String no.": F(f["String no."], number[k]) if len(k) < 200 and first[k.lower()] == k and "\n" not in k else number[k]}          # what a search of Excel would not tell apart gets its number written in
        rows.append([have[h] for h in heads])
    n = len(rows)
    cells = {(r, heads.index(h) + 1): "edit" for r in range(2, n + 1) for h in ("Severity", "Status", "Owner", "Comment")}
    return {"name": "Findings", "rows": rows, "head": 1, "cells": cells, "hidden": range(len(heads) - 2, len(heads) + 1), "freeze": 2, "at": at, "last": n, "grow": {"name": "FindingsTable", "formulas": formulas(2)},
            "choices": [("%s2:%s%d" % (at["Severity"], at["Severity"], n), ",".join(LEVELS)), ("%s2:%s%d" % (at["Status"], at["Status"], n), ",".join(STATES))], "mute": 'OR($%s2="Resolved",$%s2="Withdrawn")' % (at["Status"], at["Status"])}


def issue(x):
    return (" ".join(filter(None, [x.get("Finding", ""), "(%s)" % x["Evidence"] if x.get("Evidence") else ""])) or "see the text")[:CELL]


def levels_live(sheet, languages, work):
    """Level and number of problems of each string as formulas over the sheet Findings; in very large files only where something was found."""
    head, span = sheet["rows"][0], lambda h: "Findings!$%s$2:$%s$%d" % (work["at"][h], work["at"][h], work["last"])
    own, li = pb.col_letters(len(head) + 1), head.index("Level")
    everywhere = len(sheet["rows"]) * (len(languages) + 2) * work["last"] <= WORK
    word = 'LOOKUP(%s,{0,1,1000,1000000,1000000000},{"","Preference","Minor","Major","Critical"})'
    touched = {x[0] for x in work["rows"][1:]}
    pairs = {(x[0], x[1]) for x in work["rows"][1:]}
    seen, rows = {}, [head + ["No."]]
    for r, row in enumerate(sheet["rows"][1:], 2):
        row, mine = list(row), "$%s%d" % (own, r)
        if everywhere or row[0] in touched:
            row[li] = F(word % "SUMIFS(%s,%s,%s)" % (span("Weight"), span("String no."), mine), row[li])
            row[li + 1] = F('IF(COUNTIFS(%s,%s,%s,">=1000")=0,"",COUNTIFS(%s,%s,%s,">=1000"))' % ((span("String no."), mine, span("Weight")) * 2), row[li + 1])
        for loc in languages:
            c = head.index(loc + " level")
            if everywhere or (row[0], loc) in pairs:
                row[c] = F(word % "SUMIFS(%s,%s,%s,%s,%s$1)" % (span("Weight"), span("String no."), mine, span("Language"), pb.col_letters(c)), row[c])
        rows.append(row + [seen.setdefault(row[0], len(rows))])
    return dict(sheet, rows=rows, hidden=[len(head) + 1], freeze=1, widths=[12 if h == "Level" or h.endswith(" level") and h[:-6] in languages else None for h in head] + [6])


def dashboard(found, sheet, languages, whole, title, says, labels=None):
    """[the first page, the strings, the findings]: the answer, key figures, two charts, what to repair first, the languages and the kinds of problem; every figure is a formula."""
    L = dict(LABELS, **{k: str(v) for k, v in (labels or {}).items() if k in LABELS and str(v).strip()})
    q = lambda k: '"%s"' % L[k].replace('"', '""')
    work = work_list(found, sheet, languages)
    full = levels_live(sheet, languages, work)
    head, data = sheet["rows"][0], sheet["rows"][1:]
    span = lambda h: "Strings!$%s$2:$%s$%d" % (pb.col_letters(head.index(h) + 1), pb.col_letters(head.index(h) + 1), len(data) + 1)
    on = lambda h: "Findings!$%s$2:$%s$%d" % (work["at"][h], work["at"][h], work["last"])
    COLUMNS = 13                                                          # B to M carry the page, twelve of one width; N is hidden and holds what was chosen
    rows, cells, merge, heights, tables, shares = [], {}, [], {}, [], []
    def row(values=None, high=0, looks=None):
        """values and looks by column; returns the number of the row."""
        rows.append([(values or {}).get(c, "") for c in range(1, max([1, *(values or {})]) + 1)])
        r = len(rows)
        cells.update({(r, c): k for c, k in (looks or {}).items()})
        if high:
            heights[r] = high
        return r
    def join(r, a, b):
        if b > a:
            merge.append("%s%d:%s%d" % (pb.col_letters(a), r, pb.col_letters(b), r))
    listed = lambda cols, look: {c: look[i] if isinstance(look, (list, tuple)) else look for i, (a, b) in enumerate(cols) for c in range(a, b + 1)}

    # the head: what was checked, the answer, the choice of a language
    row({2: title, 11: L["choose"], 13: L["all"], 14: F('IF(OR($M$1="",$M$1=%s),1,0)' % q("all"), 1)}, 34, {2: "title", 11: "field", 12: "field", 13: "input"})
    join(1, 2, 10), join(1, 11, 12)
    says = says or L["todo"]
    row({2: says, 14: F('IF($N$1=1,"*",$M$1)', "*")}, max(20, 16 * -(-pb.size(says) // 150) + 4), {2: "says"})
    join(2, 2, 13)
    row({2: L["note"].replace("{date}", datetime.date.today().isoformat())}, 16, {2: "note"})
    join(3, 2, 13)
    row({}, 8)

    # key figures: six cards of two columns
    live = [x for x in found if weight(x)]
    many = lambda lv: sum(x["Severity"] == lv for x in live)
    li, total = head.index("Level"), len(data)
    bad = sum(r[li] in LEVELS[:3] for r in data)
    tall = max(12, min(24, 5 + max(len(languages), min(KINDS, len({x.get("Kind", "").lower() for x in found})))))      # rows of the charts
    a1 = 8 + tall + 1 + 2 + FIRST + 1 + 2                                 # head row of the table of languages, which the key figures read; checked below
    z1 = a1 + len(languages)
    pick = lambda c: "IFERROR(INDEX($%s$%d:$%s$%d,MATCH($M$1,$B$%d:$B$%d,0)),0)" % (c, a1 + 1, c, z1, a1 + 1, z1)
    counted = lambda *more: "COUNTIFS(%s,$N$2%s)" % (on("Language"), "".join(",%s,%s" % m for m in more))
    closed = len(found) - len(live)
    figures = [(L["strings"], F("IF($N$1=1,COUNTA(%s),%s)" % (span("String"), pick("I")), total), F('IF($N$1=1,"%d "&%s,$M$1)' % (len(languages), q("tongues")), "%d %s" % (len(languages), L["tongues"]))) if whole else (L["found"], F(counted(), len(found)), L["in_all"]),
               (L["problem"], F("IF($N$1=1,%s,%s)" % ("+".join('COUNTIF(%s,"%s")' % (span("Level"), lv) for lv in LEVELS[:3]), pick("H")), bad), F('IF(B6=0,"",ROUND(100*D6/B6,1)&" % "&{0})'.format(q("of_strings")), "%g %% %s" % (round(100 * bad / max(1, total), 1), L["of_strings"])) if whole else "")]
    figures += [(lv, F(counted((on("Weight"), WEIGHT[lv])), many(lv)), L["open"]) for lv in LEVELS[:3]]
    figures.append((L["closed"], F(counted((on("Weight"), 0)), closed), F('%s&" "&%s' % (q("of"), counted()), "%s %d" % (L["of"], len(found)))))
    for part, high, i in (("name", 20, 0), ("value", 36, 1), ("note", 18, 2)):
        looks = {}
        for k, name in enumerate(("plain", "plain", *LEVELS[:3], "plain")):
            looks[2 + 2 * k], looks[3 + 2 * k] = "card %s L %s" % (part, name), "card %s R %s" % (part, name)
        r = row({2 + 2 * k: f[i] for k, f in enumerate(figures)}, high, looks)
        for k in range(6):
            join(r, 2 + 2 * k, 3 + 2 * k)
    row({}, 10)
    drawing = len(rows)
    for _ in range(tall):
        row({}, 16)
    under = len(rows)

    def section(name):
        r = row({2: name}, 24, listed([(2, 13)], "section"))
        join(r, 2, 13)
    def table(cols, names, numbers=()):
        r = row({a: n for (a, _), n in zip(cols, names)}, 32 if any(b == a and len(n) > 11 for (a, b), n in zip(cols, names)) else 20, listed(cols, ["headn" if i in numbers else "head" for i in range(len(cols))]))
        for a, b in cols:
            join(r, a, b)
        return r
    row({}, 10)

    # what to repair first
    section(L["first"])
    cols = [(2, 3), (4, 4), (5, 5), (6, 7), (8, 10), (11, 13)]
    top = table(cols, [L[k] for k in ("string", "language", "severity", "kind", "issue", "fix")])
    urgent = sorted((x for x in found if x["Order"] != ""), key=lambda x: x["Order"])[:FIRST]
    norm = lambda loc: pb.locale_of(loc) or loc
    for i in range(FIRST):
        x, r = urgent[i] if i < len(urgent) else None, len(rows) + 1
        show = dict(zip(("String ID", "Language", "Severity", "Kind", "Issue", "Fix"), (x["Key"].strip(), norm(x["Locale"]), x["Severity"], x.get("Kind") or "not said", issue(x), x.get("Fix", "")))) if x else {}
        values = {a: F('IF($N%d=0,"",INDEX(Findings!$%s:$%s,$N%d)&"")' % (r, work["at"][h], work["at"][h], r), show.get(h, "")) for (a, _), h in zip(cols, ("String ID", "Language", "Severity", "Kind", "Issue", "Fix"))}
        values[14] = F("IFERROR(MOD(SMALL(%s,%d),10000000),0)" % (on("Order"), i + 1), x["Row"] if x else 0)
        row(values, 15 * min(4, max(1, *[-(-pb.size(str(show.get(h, ""))) // w) for h, w in (("String ID", 23), ("Kind", 23), ("Issue", 42), ("Fix", 42))])) + 5, listed(cols, ["strong"] + ["text"] * 5))
        for a, b in cols:
            join(r, a, b)
    tables.append((top, len(rows), 2, 13))
    row({}, 10)

    # languages
    section(L["languages"])
    by = {loc: collections.Counter(r[head.index(loc + " level")] for r in data) for loc in languages}
    order = sorted(languages, key=lambda loc: tuple(-by[loc][lv] for lv in LEVELS))
    cols = [(2, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 8)] + ([(9, 9), (10, 13)] if whole else [])
    if table(cols, [L["language"], *LEVELS, L["with"]] + ([L["count"], L["share"]] if whole else []), range(1, 8)) != a1:
        raise ValueError("the table of languages is not where the key figures look for it")
    for loc in order:
        r, c, have = len(rows) + 1, by[loc], sum(bool(x[head.index(loc)]) for x in data)
        hit = sum(c[lv] for lv in LEVELS[:3])
        values = {2: loc, **{k: F('COUNTIF(%s,"%s")' % (span(loc + " level"), lv), c[lv]) for k, lv in enumerate(LEVELS, 4)}, 8: F("SUM(D%d:F%d)" % (r, r), hit)}
        if whole:
            values.update({9: F('COUNTIF(%s,"?*")' % span(loc), have), 10: F("IF(I%d=0,0,H%d/I%d)" % (r, r, r), hit / have if have else 0)})
        row(values, 17, listed(cols, ["strong"] + ["num"] * 6 + ["share"]))
        join(r, 2, 3)
        if whole:
            join(r, 10, 13)
    tables.append((a1, len(rows), 2, cols[-1][1]))
    shares += ["J%d:M%d" % (a1 + 1, z1)] if whole else []
    row({}, 10)

    # kinds of problem
    section(L["kinds"])
    kinds, spelled = collections.defaultdict(list), {}
    for x in found:
        k = x.get("Kind") or "not said"
        kinds[spelled.setdefault(k.lower(), k)].append(x)                 # Excel takes capitals for the same
    names = sorted(kinds, key=lambda k: tuple(-sum(x["Severity"] == lv and weight(x) > 0 for x in kinds[k]) for lv in LEVELS))
    own, rest = (names, []) if len(names) <= KINDS else (names[:KINDS - 1], names[KINDS - 1:])
    cols = [(2, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 8), (9, 13)]
    a2 = table(cols, [L["kind"], *LEVELS, L["done"], L["advice"]], range(1, 6))
    chosen = "(($N$1=1)+(%s=$N$2)>0)" % on("Language")
    for k in own + ([None] if rest else []):
        mine, r = kinds[k] if k else [x for n in rest for x in kinds[n]], len(rows) + 1
        fix = collections.Counter(x["Fix"] for x in mine if x.get("Fix")).most_common(1) if k else []
        n = {lv: sum(x["Severity"] == lv and weight(x) > 0 for x in mine) for lv in LEVELS}
        def count(c, w, value):
            if k:
                return F("SUMPRODUCT((%s=$B%d)*(%s=%d)*%s)" % (on("Kind"), r, on("Weight"), w, chosen), value)
            return F("%s-SUM(%s%d:%s%d)" % (counted((on("Weight"), w)), c, a2 + 1, c, r - 1), value)
        advice = fix[0][0] if fix else ""
        row({2: k or L["other"], **{c: count(pb.col_letters(c), WEIGHT[lv], n[lv]) for c, lv in enumerate(LEVELS, 4)}, 8: count("H", 0, len(mine) - sum(n.values())), 9: advice}, 15 * max(1, -(-pb.size(advice) // 66), -(-pb.size(k or "") // 25)) + 3, listed(cols, ["strong"] + ["num"] * 5 + ["text"]))
        join(r, 2, 3), join(r, 9, 13)
    z2 = len(rows)
    tables.append((a2, z2, 2, 13))
    row({}, 8)
    sound = "AND(SUM($D$%d:$H$%d)=%s,SUMPRODUCT(COUNTIF($B$%d:$B$%d,%s))=COUNTA(%s),COUNTIF(%s,0)=0)" % (a2 + 1, z2, counted(), a1 + 1, z1, on("Language"), on("Language"), on("String no."))
    r = row({2: F("IF(%s,%s,%s)" % (sound, q("good"), q("bad")), L["good"])}, 16, {2: "note"})
    join(r, 2, 13)

    value = lambda v: v.value if isinstance(v, F) else v
    def picture(name, first, last):
        return lying(name, "Dashboard", ("$B$%d:$B$%d" % (first + 1, last), [str(rows[i][1]) for i in range(first, last)]), [(("$%s$%d" % (pb.col_letters(c), first), lv), "$%s$%d:$%s$%d" % (pb.col_letters(c), first + 1, pb.col_letters(c), last), [value(rows[i][c - 1]) for i in range(first, last)], COLOUR[lv]) for c, lv in enumerate(LEVELS[:3], 4)])
    page = {"name": "Dashboard", "rows": rows, "head": 0, "plain": True, "one": True, "cells": cells, "merge": merge, "heights": heights, "tables": tables, "widths": [2] + [13] * 12 + [9], "hidden": [14], "bars": shares,
            "drawn": [(drawing, 1, under, 7, L["chart_languages"], picture(L["chart_languages"], a1, z1)), (drawing, 7, under, COLUMNS, L["chart_kinds"], picture(L["chart_kinds"], a2, z2))]}
    names_ = ",".join([L["all"], *order])
    page["choices"] = [("M1", names_ if len(names_) < 250 and "," not in "".join(order) else "$B$%d:$B$%d" % (a1 + 1, z1))]
    return [page, full, work]


def make(findings, out, strings="", sheet="", title="", says="", source="", found=None, labels=None):
    found = read_findings(findings) if found is None else found
    if len(found) > ROWS:
        raise ValueError("%d findings do not fit on a sheet: divide them by language" % len(found))
    words = dict(LABELS, **(labels or {}))
    notes, title = [], title or words["title"]
    theirs = beside(one_sheet(strings, sheet)) if strings else None
    full, languages, lost, whole = by_string(found, theirs, source)
    if lost:
        notes.append("%d strings with findings are not in %s, such as %s" % (len(lost), strings, ", ".join(lost[:3])))
    if not found:
        book(out, [{"name": "Dashboard", "rows": [[title], [says or words["none"]]], "head": 0, "styles": {1: 4}, "widths": [110]}] + ([full] if len(full["rows"]) > 1 else []))
    else:
        book(out, dashboard(found, full, languages, whole, title, says, labels))
    if found and not says:
        notes.append("the answer on the dashboard is still to be written: --says")
    return len(found), notes


def main(argv=None):
    for x in (sys.stdout, sys.stderr):
        x.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", choices=("make", "labels"))
    ap.add_argument("findings", nargs="?", default="")
    ap.add_argument("--out", required=True)
    for x in ("--strings", "--sheet", "--title", "--says", "--source", "--labels"):
        ap.add_argument(x, default="")
    a = ap.parse_args(argv)
    try:
        if a.job == "labels":
            with open(a.out, "x", encoding="utf-8") as f:
                json.dump(LABELS, f, ensure_ascii=False, indent=1)
            print("%s written. Translate the values; {date} stays. Severity and Status keep their words, other tools read them" % a.out)
            return 0
        if not a.findings:
            raise ValueError("which findings? python findings_book.py make findings.csv --out check.xlsx")
        n, notes = make(a.findings, a.out, a.strings, a.sheet, a.title, a.says, a.source, labels=json.loads(pathlib.Path(a.labels).read_text(encoding="utf-8-sig")) if a.labels else None)
    except (ValueError, OSError) as x:
        print("Stopped: %s" % x, file=sys.stderr)
        return 2
    for x in notes:
        print("LOOK  " + x)
    print("Wrote %s: %d findings" % (a.out, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
