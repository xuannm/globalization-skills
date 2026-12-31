#!/usr/bin/env python3
"""A short report that explains the quality of a delivery: where to repair first, which language, which kind of fault, what changed since the last version,
what comes from the source, what came back. One HTML file, one question a page, A4 landscape for print or PDF. Standard library only, no network.

  python l10n_quality_report.py make quality.csv --out report.html [--before old/quality.csv ...] [--causes causes.csv] [--names "1.4,1.5"] [--labels labels.json] [--title T]
  python l10n_quality_report.py labels --out labels.json      the words of the report, to be put into the language of the reader

quality.csv is what `l10n_quality.py score` wrote; <name>-findings.csv and <name>-read.csv have to lie beside it. --before: the same of earlier versions,
oldest first; the last one is compared. --names: one for each version, oldest first. --causes: causes.csv with Repaired_In filled in by people.
Beside the report stands <report>-faults.csv with every fault, its place of repair and whether somebody decided that or the script proposes it.
What the pages may and may not say: references/quality-report.md.
"""
import collections, csv, html, json, math, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_quality as lq

LEVELS = ("Critical", "Major", "Minor")
PLACES = ("glossary", "locale-pack", "design-system", "source", "code", "translation")          # the words of Repaired_In
ALSO = {"locale pack": "locale-pack", "pack": "locale-pack", "design system": "design-system", "design": "design-system", "source text": "source", "context": "source", "term": "glossary", "terms": "glossary", "each text": "translation"}
SAME_TEXTS = 0.95                                                       # a language is compared when it read at least this share of the texts of the others
ROWS = 7                                                                # of a table on one page; the rest follows on the next page or stands in the table beside
LABELS = {
    "lang": "en", "dir": "ltr", "title": "Quality report", "page": "Page {n} of {m}", "model": "Model {model}",
    "p_glossary": "Glossary", "p_locale-pack": "Locale pack", "p_design-system": "Design system", "p_source": "Source text", "p_code": "Code", "p_translation": "Each text by itself", "p_unplaced": "Cause not clear",
    "do_glossary": "Settle the term, then correct it in every text.", "do_locale-pack": "Write the rule into the pack of the language, then correct the texts.", "do_design-system": "Give the part more room, or one behaviour for all screens.", "do_source": "Let the owner rewrite the source or add its context, then check every language.", "do_code": "Let the system supply the format or the whole sentence, then check every language.",
    "g_accuracy": "Meaning", "g_fluency": "Language", "g_terminology": "Terms", "g_style": "Style", "g_locale": "Formats of the country", "g_interface": "Interface", "g_technical": "Technical", "g_domain": "Field", "g_source": "Source", "g_not stated": "Not stated",
    "Critical": "Critical", "Major": "Major", "Minor": "Minor", "confirmed": "Confirmed", "suspected": "Suspected, not decided yet",
    "language": "Language", "faults": "Faults", "texts": "Texts read", "text": "Text", "with_fault": "Texts with a fault", "kind": "Kind", "severity": "Severity",
    "q1": "Where to repair first?", "t1": "Fix these places first: {places}", "t1_one": "Fix this place first: {places}", "t1_none": "No fault repeats: correct each text by itself", "t1_zero": "No fault was found in {texts} texts",
    "s1": "{faults} faults in {texts} texts that were read. One repair in a shared place removes many of them. The order follows the Critical and Major faults, then the number.", "c1": "Faults by place of repair", "card": "Faults: {faults}, Critical or Major: {serious}, languages: {languages}", "serious": "Critical or Major", "sure": "Place decided for {decided} of {faults}, proposed for the rest", "start": "Start with", "item": "{what} (faults: {faults}, languages: {languages})", "item_one": "{what} (faults: {faults})",
    "q2": "Which language has the most faults?", "t2": "{a} has the most faults: {x} % of its texts", "t2_close": "No language stands out: {a} and {b} lie too close together", "t2_not": "The languages cannot be compared yet", "t2_zero": "No language has a fault of its own",
    "s2": "Share of texts with at least one fault, by the heaviest fault in the text. Compared on {n} texts that all these languages read. Faults of the source are left out here.", "s2_not": "Too few languages were read on the same texts with the same checks. The figures below stand each for itself.",
    "unranked": "Not compared", "why_small": "too few texts read", "why_texts": "other texts read", "why_checks": "other checks ran",
    "q3": "Which kind causes the most serious faults?", "t3": "Most Critical and Major faults: {a}, {n} of {m}", "t3_tie": "Most Critical and Major faults: {a}, {n} each of {m}", "t3_none": "No fault is Critical or Major", "s3": "Number of faults by kind and severity. The most serious kinds stand first.", "kinds3": "The most serious in detail",
    "q4": "What changed from {old} to {new}?", "t4": "{what}: {who}", "t4_same": "No clear change in any language", "t4_not": "{old} and {new} cannot be compared", "s4": "Share of texts with a fault, only on texts that were read in both versions. Better or worse is said only when the change is larger than chance.",
    "both": "Texts in both", "gone": "Gone", "still": "Still there", "fresh": "New", "score": "Score", "passed": "Scopes passed", "result": "Change", "better": "Better", "worse": "Worse", "same": "No clear change", "incomparable": "Not comparable",
    "w_model": "The quality model changed ({old}, now {new}). Count {name} again with the present model, then make this report again.", "w_texts": "The set of texts changed: {gone} only in {old}, {fresh} only in {new}. These are left out of the comparison, but not of the scores.", "w_source": "The source text changed in {n} of the compared texts.", "w_none": "No text was read in both versions.",
    "q5": "How many faults come from the source text?", "t5": "{n} of {m} faults come from the source text", "t5_none": "No fault is known to come from the source text", "s5": "Source texts to repair, each of them once: {texts}. Faults that may come from the source as well: {maybe}. There the same text went wrong in several languages, and nobody has decided why.",
    "is_source": "From the source", "maybe_source": "Perhaps from the source", "not_source": "Not from the source", "source_text": "Source text", "with_languages": "Languages with a fault", "decided": "Cause", "yes": "Decided", "open": "To be decided",
    "q6": "Which repaired faults came back?", "t6": "Repaired faults that came back: {n}", "t6_none": "No repaired fault came back", "s6": "{fixed} faults were repaired in earlier versions; the texts of {again} of them were read again now.", "c6": "Where the ones that came back have to be repaired", "earlier": "Repaired in", "match": "Recognised by", "m_id": "the same fault", "m_words": "the same words", "m_kind": "same text, same kind: look", "m_cause": "the same cause", 
    "q7": "What does this report not say?", "t7": "What stands behind these figures", "l_suspected": "{n} of {m} faults are suspected only. They change once somebody confirms or withdraws them.", "l_proposed": "The place of repair is a proposal of the script for {n} of {m} faults. It follows from the kind of fault and from how often it repeats, and proves no cause.", "l_read": "Read: {list}. Texts nobody read are not in any figure.", "l_checks": "Nobody recorded which checks ran. A language that was looked at harder shows more faults.", "l_draft": "Nobody has decided the quality model yet: it is a draft.", "l_one": "No earlier version was given, so nothing is said about changes and about faults that came back.", "l_gate": "Open Critical or Major: {list}. They stop their texts whatever this report says.", "l_no_gate": "No Critical or Major is open. That is no release: other checks and people decide it.", "l_counts": "A fault in five languages counts five times here, also when it has one cause.", "of": "{a} of {b}", "more": "{n} more stand in {file}.",
}


def read_version(path, name=""):
    path = pathlib.Path(path)
    beside = [path.with_name(path.stem + x) for x in ("-findings.csv", "-read.csv")]
    for p in beside:
        if not p.is_file():
            raise ValueError("%s is not there. Count this version again with l10n_quality.py score, which writes it" % p)
    lines, found, read = lq.rows_of(path), lq.rows_of(beside[0]), lq.rows_of(beside[1])
    if not lines or not read:
        raise ValueError("%s: nothing was read" % path)
    texts = {(r["Key"], r["Locale"]): r for r in read}
    # the report explains the count, so it goes by the severity that was counted; Said keeps the word of the reviewer for the table
    found = [dict(f, Severity=f.get("Counted_Severity") or f["Severity"], Said=f.get("Said_Severity") or f["Severity"]) for f in found]
    faults = [dict(f, Group=f["Category"].split("/")[0] or "not stated") for f in found if f["Severity"] in LEVELS and f["Confirmation"] != "REJECTED"]
    return {"name": name or path.parent.name or path.stem, "lines": lines, "faults": faults, "texts": texts, "sha": lines[0]["Model_Sha"], "model": lines[0]["Model"], "decided": not lines[0]["Decided_By"].startswith("nobody")}


# ---- where to repair

def place_word(said):
    said = " ".join(said.strip().lower().split())
    return said if said in PLACES else ALSO.get(said, "")


def language(loc):
    return loc.replace("_", "-").split("-")[0].lower()


def propose(f, reach, many):
    """The place where a fault like this is usually repaired once. reach: languages with a fault of this group in the same text. many: texts of this language with
    this kind of fault. What stands alone is corrected where it stands."""
    group, _, kind = f["Category"].partition("/")
    shared, repeats = reach >= 2, many >= 2
    if group == "source":
        return "source"
    if group in ("accuracy", "domain"):
        return "source" if shared else "translation"
    if group == "terminology":
        return "glossary" if shared or repeats else "translation"
    if group == "interface":
        if kind in ("overflow", "component", "cross-screen"):
            return "design-system" if shared or repeats else "translation"
        return "source" if shared else "translation"
    if group == "technical":
        return "code" if shared else "translation"
    if group == "locale":
        return ("source" if kind == "culture" else "code") if shared else "locale-pack" if repeats else "translation"
    if group in ("fluency", "style"):
        return "locale-pack" if repeats else "translation"
    return "unplaced"


def place_all(faults, causes=()):
    """Fills Place and Place_By (decided or proposed) of each fault; returns the words in Repaired_In that name no place."""
    reach, many, odd = collections.defaultdict(set), collections.defaultdict(set), set()
    for f in faults:
        reach[f["Key"], f["Group"]].add(language(f["Locale"]))
        many[f["Locale"], f["Category"]].add(f["Key"])
    by_defect, by_key = {}, {}
    for c in causes:
        if not c.get("Repaired_In"):
            continue
        ids = [x.strip() for x in c.get("Defect_ID", "").split("|") if x.strip()]
        for i in ids:
            by_defect[i] = c["Repaired_In"]
        if not ids:
            for loc in c.get("Locales", "").split(","):
                by_key[c["Key"], loc.strip()] = c["Repaired_In"]
    for f in faults:
        said = f.get("Repaired_In") or by_defect.get(f.get("Defect_ID"), "") or by_key.get((f["Key"], f["Locale"]), "")
        where = place_word(said)
        if said and not where:
            odd.add(said)
        f["Place"], f["Place_By"] = (where, "decided") if where else ("source", "decided") if f["Group"] == "source" else (propose(f, len(reach[f["Key"], f["Group"]]), len(many[f["Locale"], f["Category"]])), "proposed")
    return sorted(odd)


def heavy(faults):
    return sum(f["Severity"] != "Minor" for f in faults)


def weight(faults):
    return -heavy(faults), -len(faults), -len({f["Locale"] for f in faults})


def ranked_places(faults):
    by = collections.defaultdict(list)
    for f in faults:
        by[f["Place"]].append(f)
    first = sorted((p for p in by if p not in ("translation", "unplaced")), key=lambda p: weight(by[p]) + (PLACES.index(p),))
    return first, by


def items(place, faults, causes=()):
    """What to start with in one place: one cause, one source text, or one kind of fault in one language."""
    told, by = {i.strip(): c["Cause"] for c in causes if c.get("Cause") for i in c.get("Defect_ID", "").split("|") if i.strip()}, collections.defaultdict(list)
    count = collections.Counter(f["Key"] for f in {(f["Key"], language(f["Locale"])): f for f in faults}.values())
    for f in faults:
        one_text = place in ("source", "code") or count[f["Key"]] >= 2
        by[("defect", f["Defect_ID"]) if f.get("Defect_ID") else ("text", f["Key"]) if one_text else ("kind", f["Locale"], f["Category"])].append(f)
    out = []
    for k, fs in sorted(by.items(), key=lambda x: weight(x[1]) + (x[0],)):
        words = list(dict.fromkeys(f["Evidence_Target"] for f in fs if f.get("Evidence_Target")))[:2]
        text = fs[0]["Source"] or fs[0]["Key"]
        out.append((told.get(k[1]) or "\u201c%s\u201d" % text if k[0] != "kind" else "%s, %s%s" % (k[1], k[2], ": " + ", ".join("\u201c%s\u201d" % w for w in words) if words else ""), fs))
    return out


# ---- comparing

def clear(a, b):
    """Is a against b more than chance? Exact two-sided sign test (McNemar) on texts where only one of the two sides has a fault, at 5 %."""
    n = a + b
    return n > 0 and 2 * sum(math.comb(n, i) for i in range(min(a, b) + 1)) / 2 ** n < 0.05


def compared(v):
    """({locale: keys compared}, {locale: why not}, texts all are compared on). Only languages that read the same texts with the same checks."""
    keys, small = collections.defaultdict(set), set()
    for k, loc in v["texts"]:
        keys[loc].add(k)
    for loc in keys:
        main = max((x for x in v["lines"] if x["Locale"] == loc), key=lambda x: int(x["Texts_Read"]))
        if main["Result"] == "TOO_SMALL":
            small.add(loc)
    why = {loc: "why_small" for loc in small}
    able = [loc for loc in keys if loc not in small]
    sets = collections.Counter(frozenset(keys[loc]) for loc in able)
    if not sets:
        return {}, why, set()
    base = max(sets, key=lambda s: (sets[s], len(s), sorted(s)))
    checks = lambda loc: {k: v["texts"][k, loc].get("Checks", "") for k in base & keys[loc]}
    usual = collections.Counter(c for loc in able for k, c in checks(loc).items())
    in_, seen = {}, {}
    for loc in sorted(able):
        if len(keys[loc] & base) < SAME_TEXTS * len(base):
            why[loc] = "why_texts"
        else:
            seen[loc] = checks(loc)
    common = set.intersection(*(set(s) for s in seen.values())) if seen else set()
    if seen:
        ways = {loc: tuple(sorted((k, c) for k, c in s.items() if k in common)) for loc, s in seen.items()}
        count = collections.Counter(ways.values())
        way = max(count, key=lambda w: (count[w], sum(usual[c] for _, c in w), w))
        for loc in seen:
            if ways[loc] == way:
                in_[loc] = common
            else:
                why[loc] = "why_checks"
    return in_, why, common


def own(f):
    """A fault of the language. Only a decided cause takes a fault off it, a proposal does not."""
    return f["Group"] != "source" and not (f["Place"] == "source" and f["Place_By"] == "decided")


def heaviest(faults, loc, keys):
    """{key: heaviest severity} of the faults that belong to the language, not to the source."""
    out = {}
    for f in faults:
        if f["Locale"] == loc and f["Key"] in keys and own(f) and (f["Key"] not in out or LEVELS.index(f["Severity"]) < LEVELS.index(out[f["Key"]])):
            out[f["Key"]] = f["Severity"]
    return out


def languages(v):
    """(rows compared, most faults first; rows not compared; the finding: (kind, locales))"""
    in_, why, common = compared(v)
    if len(in_) < 2:
        why, in_ = {**{loc: why.get(loc, "") for loc in in_}, **why}, {}
    rows, rest = [], []
    for loc in sorted({k[1] for k in v["texts"]}):
        keys = common if loc in in_ else {k for k, l in v["texts"] if l == loc}
        worst = heaviest(v["faults"], loc, keys)
        row = {"Locale": loc, "Texts": len(keys), "With": len(worst), "Worst": collections.Counter(worst.values()), "Keys": set(worst), "Faults": sum(f["Locale"] == loc and f["Key"] in keys and own(f) for f in v["faults"]), "Why": why.get(loc, "")}
        (rows if loc in in_ else rest).append(row)
    rows.sort(key=lambda r: (-r["With"], -r["Worst"]["Critical"], -r["Worst"]["Major"], r["Locale"]))
    if not rows:
        said = ("t2_not", [])
    elif not rows[0]["With"]:
        said = ("t2_zero", [])
    else:
        a, b = rows[0], rows[1]
        said = ("t2" if clear(len(a["Keys"] - b["Keys"]), len(b["Keys"] - a["Keys"])) else "t2_close", [a, b])
    return rows, rest, said, len(common)


def change(old, new):
    """Rows for each language on the texts of both versions."""
    out = []
    for loc in sorted({k[1] for k in new["texts"]} | {k[1] for k in old["texts"]}):
        a, b = ({k for k, l in v["texts"] if l == loc} for v in (old, new))
        both = a & b
        was, now = heaviest(old["faults"], loc, both), heaviest(new["faults"], loc, both)
        kinds = lambda v: {(f["Key"], f["Category"]) for f in v["faults"] if f["Locale"] == loc and f["Key"] in both and own(f)}
        x, y = kinds(old), kinds(new)
        other = any(old["texts"][k, loc].get("Checks", "") != new["texts"][k, loc].get("Checks", "") for k in both)
        worse, better = len(set(now) - set(was)), len(set(was) - set(now))
        out.append({"Locale": loc, "Both": len(both), "Only_Old": len(a - b), "Only_New": len(b - a), "Was": len(was), "Now": len(now), "Gone": len(x - y), "Still": len(x & y), "New": len(y - x), "Source_Changed": sum(old["texts"][k, loc].get("Source_Text") != new["texts"][k, loc].get("Source_Text") for k in both),
                    "Says": "incomparable" if other or not both else "same" if not clear(worse, better) else "worse" if worse > better else "better", "Checks": other})
    return out


def came_back(history, now):
    """Faults of now that had been repaired before: [(fault, version, how it was recognised)], repaired ones, those whose text was read again.
    Repaired: the earlier line says corrected or resolved, or the text was read again later without the fault."""
    fixed = []
    for n, v in enumerate(history):
        later = history[n + 1:]
        for f in v["faults"]:
            same = lambda w: any(g["Key"] == f["Key"] and g["Locale"] == f["Locale"] and g["Category"] == f["Category"] for g in w["faults"])
            if f["State"] in ("corrected", "resolved") or any((f["Key"], f["Locale"]) in w["texts"] and not same(w) for w in later):
                fixed.append((f, v["name"]))
    known_open = {f["Finding_ID"] for f in history[-1]["faults"] if f["State"] == "open"} if history else set()
    words = lambda f: " ".join((f.get("Evidence_Target") or "").lower().split())
    out = []
    for f in now["faults"]:
        best = None
        for g, name in fixed:
            how = None
            if f["Finding_ID"] == g["Finding_ID"]:
                how = 0 if f["State"] == "open" else None                # the same line carried on as repaired has not come back
            elif f["Finding_ID"] in known_open:
                how = None                                              # it was never away
            elif (f["Key"], f["Locale"], f["Category"]) == (g["Key"], g["Locale"], g["Category"]):
                how = 1 if words(f) and words(f) == words(g) else 2
            elif f.get("Defect_ID") and f["Defect_ID"] == g.get("Defect_ID"):
                how = 3
            if how is not None and (best is None or how <= best[0]):     # the latest repair
                best = (how, name)
        if best:
            out.append((f, best[1], ("m_id", "m_words", "m_kind", "m_cause")[best[0]]))
    single = {(f["Key"], f["Locale"], f["Category"], words(f)): f for f, _ in fixed}
    return out, len(single), sum((k[0], k[1]) in now["texts"] for k in single)


# ---- the pages

CSS = """:root{color-scheme:light;--ink:#191919;--soft:#5c5c5c;--line:#d9d9d9;--card:#fff;--c:#0e3d7e;--m:#2370cd;--n:#84b9f3;--was:#a3a3a3;--now:#257de0}
*{box-sizing:border-box}body{margin:0;background:#e9ebee;color:var(--ink);font:16px/1.4 system-ui,"Noto Sans",sans-serif}
.page{width:297mm;height:209mm;margin:16px auto;background:var(--card);padding:13mm 15mm 10mm;display:flex;flex-direction:column;break-after:page}.page:last-child{break-after:auto}
.q{color:var(--soft);margin:0}h1{font-size:30px;line-height:1.2;margin:2px 0 8px}.sub{margin:0 0 16px;max-width:92ch;color:var(--soft)}h2{font-size:17px;margin:0 0 6px}footer{margin-top:auto;padding-top:8px;display:flex;justify-content:space-between;color:var(--soft);font-size:15px}
.key{display:flex;flex-wrap:wrap;gap:4px 20px;margin:0 0 8px;font-size:15px}.key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-inline-end:7px}
table{border-collapse:collapse;width:100%}th,td{text-align:start;padding:7px 10px 7px 0;border-bottom:1px solid var(--line);vertical-align:middle}th{font-weight:600;font-size:15px;color:var(--soft)}.pc{white-space:nowrap}.num{text-align:end;padding-inline-end:22px;font-variant-numeric:tabular-nums}table{table-layout:fixed}.heat{table-layout:auto}.cut{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bar{display:flex;gap:2px;height:16px;align-items:stretch}.bar span{display:block;min-width:3px}.bar span:last-child{border-start-end-radius:4px;border-end-end-radius:4px}.bar+.bar{margin-top:3px}.Critical{background:var(--c)}.Major{background:var(--m)}.Minor{background:var(--n)}.was{background:var(--was)}.now{background:var(--now)}
.sure{background:var(--now)}.maybe{background:repeating-linear-gradient(135deg,#84b9f3 0 3px,#dcebfb 3px 6px)}.none{background:#dcdcdc}
.places{display:grid;grid-template-columns:180px 1fr 60px;gap:7px 12px;align-items:center;margin-bottom:16px}.places .num{padding:0;font-weight:600}.places.four{grid-template-columns:180px 1fr 60px 130px}.places .h{color:var(--soft);font-size:15px;font-weight:400}
.cards{display:flex;gap:14px}.card{flex:1 1 0;min-width:0;border:1px solid var(--line);border-radius:8px;padding:11px 14px}.card h2{font-size:19px;margin:0}.card p{margin:3px 0;font-size:15px}.card ul{margin:2px 0 0;padding-inline-start:18px;font-size:15px}.card li span{overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.heat td.h{text-align:center;font-size:19px;font-weight:600;border:2px solid #fff;width:120px;height:42px;padding:0}.heat th.h{text-align:center}.two{display:flex;gap:32px}.two>*{flex:1 1 0;min-width:0}.warn{border:1px solid #b98000;border-inline-start-width:5px;border-radius:6px;padding:8px 14px;margin:0 0 10px}
.share .bar{height:30px;margin-bottom:8px}ul.say{font-size:18px;padding-inline-start:22px;max-width:86ch}ul.say li{margin-bottom:12px}
@media print{@page{size:A4 landscape;margin:0}body{background:#fff}.page{margin:0}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}"""
E = lambda x: html.escape(str(x), quote=True)


def chunks(rows, most=ROWS):
    return [rows[i:i + most] for i in range(0, len(rows), most)] or [[]]


def bar(parts, full, high=""):
    """parts: (class, number, what it says when pointed at). full: what the whole width stands for."""
    return '<div class="bar"%s>%s</div>' % (high, "".join('<span class="%s" style="width:%.2f%%" title="%s"></span>' % (c, 100 * n / full, E("%s: %s" % (says, n))) for c, n, says in parts if n))


def key_of(parts):
    return '<div class="key">%s</div>' % "".join('<span><i class="%s"></i>%s</span>' % (c, E(x)) for c, x in parts)


def table(heads, rows):
    """heads: (text, class, width). Cells are ready HTML."""
    head = "".join('<th class="%s"%s>%s</th>' % (c, ' style="width:%s"' % w if w else "", E(t)) for t, c, w in heads)
    return "<table><tr>%s</tr>%s</table>" % (head, "".join("<tr>%s</tr>" % "".join('<td class="%s">%s</td>' % (heads[i][1], x) for i, x in enumerate(r)) for r in rows))


def cut(x):
    return '<span title="%s">%s</span>' % (E(x), E(x))


def make(now, history=(), causes=(), labels=None, title="", rows_in="report-faults.csv"):
    """(html, faults with place and history, what to say about it)."""
    L = dict(LABELS, **{k: v for k, v in (labels or {}).items() if k in LABELS and str(v).strip()})
    holes = lambda s: set(re.findall(r"\{(\w+)\}", s))
    for k, v in L.items():
        if not holes(v) <= holes(LABELS[k]):
            raise ValueError("labels: %s can hold only %s" % (k, ", ".join("{%s}" % x for x in sorted(holes(LABELS[k]))) or "no {}"))
    T = lambda k, **a: L[k].format(**a)
    remarks, pages = [], []
    for v in list(history) + [now]:
        for f in v["faults"]:
            f["Source"] = v["texts"].get((f["Key"], f["Locale"]), {}).get("Source_Text", "")
        odd = place_all(v["faults"], causes)
        if odd:
            remarks.append("%s: Repaired_In says %s, which is no place. Known: %s" % (v["name"], ", ".join(odd), ", ".join(PLACES)))
    faults, texts = now["faults"], len(now["texts"])
    page = lambda q, t, sub, body: pages.append((q, t, sub, body))
    more = lambda n: "<p class=\"q\">%s</p>" % E(T("more", n=n, file=rows_in)) if n > 0 else ""
    sure = lambda fs: sum(f["Confirmation"] == "CONFIRMED" for f in fs)
    langs = lambda fs: len({language(f["Locale"]) for f in fs})
    split = lambda fs: [("sure", sure(fs), L["confirmed"]), ("maybe", len(fs) - sure(fs), L["suspected"])]
    two = key_of([("sure", L["confirmed"]), ("maybe", L["suspected"])])

    # 1 where to repair first
    first, by = ranked_places(faults)
    top = first[:3]
    names = ", ".join(L["p_" + p] for p in top)
    head = T("t1_zero", texts=texts) if not faults else L["t1_none"] if not top else T("t1_one" if len(top) == 1 else "t1", places=names)
    most = max([len(x) for x in by.values()] or [1])
    order = first + [p for p in ("translation", "unplaced") if p in by]
    body = "" if not faults else "<h2>%s</h2>%s<div class=\"places four\"><span></span><span></span><span class=\"num h\">%s</span><span class=\"num h\">%s</span>%s</div>" % (E(L["c1"]), two, E(L["faults"]), E(L["serious"]), "".join('<span>%s</span><div>%s</div><span class="num">%d</span><span class="num">%d</span>' % (E(L["p_" + p]), bar(split(by[p]), most), len(by[p]), heavy(by[p])) for p in order))
    cards = []
    for n, p in enumerate(top, 1):
        fs = by[p]
        start = "".join("<li><span>%s</span></li>" % E(T("item" if langs(x) > 1 else "item_one", what=w, faults=len(x), **({"languages": langs(x)} if langs(x) > 1 else {}))) for w, x in items(p, fs, causes)[:2])
        cards.append('<div class="card"><h2>%d. %s</h2><p>%s</p><p>%s</p><p><b>%s</b></p><ul>%s</ul><p class="q">%s</p></div>' % (n, E(L["p_" + p]), E(T("card", faults=len(fs), serious=heavy(fs), languages=langs(fs))), E(L["do_" + p]), E(L["start"]), start, E(T("sure", decided=sum(f["Place_By"] == "decided" for f in fs), faults=len(fs)))))
    page(L["q1"], head, T("s1", faults=len(faults), texts=texts) if top else "", body + ('<div class="cards">%s</div>' % "".join(cards) if cards else ""))

    # 2 languages
    rows, rest, (said, who), common = languages(now)
    share = lambda r: 100 * r["With"] / r["Texts"] if r["Texts"] else 0
    head = T(said, a=who[0]["Locale"], x="%.0f" % share(who[0])) if said == "t2" else T(said, a=who[0]["Locale"], b=who[1]["Locale"]) if who else L[said]
    full = max([share(r) for r in rows + rest] or [1]) or 1
    keys = key_of([(s, L[s]) for s in LEVELS])
    heads = [(L["language"], "", "150px"), (L["with_fault"], "", ""), ("", "num pc", "92px"), (L["texts"], "num", "100px"), (L["faults"], "num", "80px")] + [("", "", "190px")] * bool(rest)
    cells = lambda r: [E(r["Locale"]), bar([(s, r["Worst"][s], L[s]) for s in LEVELS], full * r["Texts"] / 100), "%.0f %%" % share(r), "%d" % r["Texts"], "%d" % r["Faults"]] + [E(L["unranked"] + ": " + L[r["Why"]] if r["Why"] else "")] * bool(rest)
    for part in chunks(rows + rest):
        page(L["q2"], head, T("s2", n=common) if rows else L["s2_not"], keys + table(heads, [cells(r) for r in part]))

    # 3 kinds and severity
    grid = collections.defaultdict(collections.Counter)
    for f in faults:
        grid[f["Group"]][f["Severity"]] += 1
    serious = {g: c["Critical"] + c["Major"] for g, c in grid.items()}
    if faults:
        order, whole = sorted(grid, key=lambda g: (-serious[g], -grid[g]["Critical"], -grid[g]["Minor"], g)), sum(serious.values())
        lead = [g for g in order if serious[g] == serious[order[0]]]
        head = L["t3_none"] if not whole else T("t3" if len(lead) == 1 else "t3_tie", a=", ".join(L["g_" + g] for g in lead), n=serious[lead[0]], m=whole)
        most, ramp = max(max(c.values()) for c in grid.values()), ("#cce3fd", "#9dc8f7", "#519ced", "#2370cd", "#0f4a96")
        def cell(n):
            step = min(4, int(5 * n / (most + 1)))
            return '<td class="h" style="background:%s;color:%s">%s</td>' % (ramp[step] if n else "#f4f4f4", "#fff" if step > 2 else "#191919" if n else "#6b6b6b", n)
        heat = '<table class="heat"><tr><th>%s</th>%s</tr>%s</table>' % (E(L["kind"]), "".join('<th class="h">%s</th>' % E(L[s]) for s in LEVELS), "".join("<tr><td>%s</td>%s</tr>" % (E(L["g_" + g]), "".join(cell(grid[g][s]) for s in LEVELS)) for g in order))
        fine = collections.defaultdict(list)
        for f in faults:
            if f["Severity"] != "Minor":
                fine[f["Category"]].append(f)
        detail = table([(L["kinds3"], "", ""), (L["faults"], "num", "80px"), (L["language"], "num", "110px")], [[E(k), "%d" % len(x), "%d" % langs(x)] for k, x in sorted(fine.items(), key=lambda x: (-len(x[1]), x[0]))[:ROWS]]) if fine else ""
        page(L["q3"], head, L["s3"], '<div class="two"><div style="flex-grow:1.5">%s</div><div>%s</div></div>' % (heat, detail))

    # 4 between versions
    back = []
    if history:
        old = history[-1]
        rows, warn = change(old, now), []
        if old["sha"] != now["sha"]:
            page(T("q4", old=old["name"], new=now["name"]), T("t4_not", old=old["name"], new=now["name"]), "", '<p class="warn">%s</p>' % E(T("w_model", old=old["model"], new=now["model"], name=old["name"])))
            remarks.append("%s was counted with another model and is not compared" % old["name"])
        elif not any(r["Both"] for r in rows):
            page(T("q4", old=old["name"], new=now["name"]), T("t4_not", old=old["name"], new=now["name"]), "", '<p class="warn">%s</p>' % E(L["w_none"]))
        else:
            some = lambda s: ", ".join(r["Locale"] for r in rows if r["Says"] == s) if sum(r["Says"] == s for r in rows) <= 3 else "%d" % sum(r["Says"] == s for r in rows)
            if any(r["Only_Old"] or r["Only_New"] for r in rows):
                warn.append(T("w_texts", gone=sum(r["Only_Old"] for r in rows), fresh=sum(r["Only_New"] for r in rows), old=old["name"], new=now["name"]))
            if any(r["Source_Changed"] for r in rows):
                warn.append(T("w_source", n=sum(r["Source_Changed"] for r in rows)))
            single = len({x["Scope"] for v in (old, now) for x in v["lines"]}) == 1
            pct = lambda n, r: 100 * n / r["Both"] if r["Both"] else 0
            full = max(max(pct(r["Was"], r), pct(r["Now"], r)) for r in rows) or 1
            def scores(loc):
                mine = [[x for x in v["lines"] if x["Locale"] == loc] for v in (old, now)]
                return " \u2192 ".join((x[0]["Score"] or "\u2013" if single else E(T("of", a=sum(y["Result"] == "PASS" for y in x), b=len(x)))) if x else "\u2013" for x in mine)
            heads = [(L["language"], "", "90px"), (L["with_fault"], "", ""), ("", "num pc", "92px"), (L["both"], "num", "90px"), (L["gone"], "num", "65px"), (L["still"], "num", "80px"), (L["fresh"], "num", "60px"), (L["score" if single else "passed"], "", "150px"), (L["result"], "", "170px")]
            told = [T("t4", what=L[s], who=some(s)) for s in ("better", "worse", "same", "incomparable") if some(s)]
            head = L["t4_same"] if all(r["Says"] == "same" for r in rows) else ". ".join(told)
            for part in chunks(rows, ROWS - len(warn)):
                page(T("q4", old=old["name"], new=now["name"]), head, L["s4"],
                     "".join('<p class="warn">%s</p>' % E(w) for w in warn) + key_of([("was", old["name"]), ("now", now["name"])]) + table(heads, [[E(r["Locale"]), bar([("was", r["Was"], old["name"])], full * max(r["Both"], 1) / 100) + bar([("now", r["Now"], now["name"])], full * max(r["Both"], 1) / 100), "%.0f %%<br>%.0f %%" % (pct(r["Was"], r), pct(r["Now"], r)), "%d" % r["Both"], "%d" % r["Gone"], "%d" % r["Still"], "%d" % r["New"], scores(r["Locale"]), E(L[r["Says"]] + (": " + L["why_checks"] if r["Checks"] else ""))] for r in part]))

    # 5 from the source
    if faults:
        known, perhaps = ([f for f in by["source"] if (f["Place_By"] == "decided") == x] for x in (True, False))
        parts = [("sure", len(known), L["is_source"]), ("maybe", len(perhaps), L["maybe_source"]), ("none", len(faults) - len(known) - len(perhaps), L["not_source"])]
        bytext = collections.defaultdict(list)
        for f in known + perhaps:
            bytext[f["Key"]].append(f)
        looked = collections.defaultdict(set)
        for k, loc in now["texts"]:
            looked[k].add(language(loc))
        lines = [[cut(fs[0]["Source"] or k), cut(k), E(T("of", a=langs(fs), b=len(looked[k]))), "%d" % len(fs), E(L["yes"] if all(f["Place_By"] == "decided" for f in fs) else L["open"])] for k, fs in sorted(bytext.items(), key=lambda x: (not any(f["Place_By"] == "decided" for f in x[1]),) + weight(x[1]) + (x[0],))]
        for part in chunks(lines)[:1]:
            page(L["q5"], T("t5", n=len(known), m=len(faults)) if known else L["t5_none"], T("s5", texts=len({f["Key"] for f in known}), maybe=len(perhaps)), '<div class="share">%s%s</div>' % (bar(parts, len(faults)), key_of([(c, "%s: %d" % (x, n)) for c, n, x in parts])) + (table([(L["source_text"], "cut", ""), (L["text"], "cut", "210px"), (L["with_languages"], "", "190px"), (L["faults"], "num", "80px"), (L["decided"], "", "140px")], part) if part else "") + more(len(lines) - len(part)))

    # 6 came back
    if history:
        back, fixed, again = came_back(history, now)
        chart = ""
        if back:
            count = collections.Counter(f["Place"] for f, _, _ in back)
            chart = '<h2>%s</h2><div class="places">%s</div>' % (E(L["c6"]), "".join('<span>%s</span><div>%s</div><span class="num">%d</span>' % (E(L["p_" + p]), bar([("sure", n, L["p_" + p])], max(count.values())), n) for p, n in sorted(count.items(), key=lambda x: (-x[1], x[0]))))
        order = {"m_id": 0, "m_words": 1, "m_cause": 2, "m_kind": 3}
        lines = [[cut(f["Source"] or f["Key"]), E(f["Locale"]), E(f["Category"]), E(L[f["Severity"]]), E(name), E(L[how])] for f, name, how in sorted(back, key=lambda x: (order[x[2]], LEVELS.index(x[0]["Severity"]), x[0]["Key"], x[0]["Locale"]))]
        page(L["q6"], T("t6", n=len(back)) if back else L["t6_none"], T("s6", fixed=fixed, again=again), chart + (table([(L["text"], "cut", ""), (L["language"], "", "100px"), (L["kind"], "", "220px"), (L["severity"], "", "100px"), (L["earlier"], "", "120px"), (L["match"], "", "240px")], lines[:ROWS]) if lines else "") + more(len(lines) - ROWS))

    # 7 what stands behind it
    open_, say = [x for x in now["lines"] if int(x["Open_Critical_Major"])], []
    if faults:
        say += [T("l_suspected", n=len(faults) - sure(faults), m=len(faults))] if sure(faults) < len(faults) else []
        guessed = sum(f["Place_By"] == "proposed" for f in faults)
        say += [T("l_proposed", n=guessed, m=len(faults))] if guessed else []
        say.append(L["l_counts"])
    sums = collections.OrderedDict()
    for x in now["lines"]:
        a = sums.setdefault(x["Locale"], [0, 0])
        a[0] += int(x["Texts_Read"])
        a[1] = None if a[1] is None or not x["Texts_In_Scope"].isdigit() else a[1] + int(x["Texts_In_Scope"])
    say.append(T("l_read", list=", ".join("%s %s" % (loc, T("of", a=a, b=b) if b else a) for loc, (a, b) in sums.items())))
    if not any(r.get("Checks") for r in now["texts"].values()):
        say.append(L["l_checks"])
    if not now["decided"]:
        say.append(L["l_draft"])
    if not history:
        say.append(L["l_one"])
    stops = collections.OrderedDict()
    for x in open_:
        stops[x["Locale"]] = stops.get(x["Locale"], 0) + int(x["Open_Critical_Major"])
    say.append(T("l_gate", list=", ".join("%s %d" % x for x in stops.items())) if stops else L["l_no_gate"])
    page(L["q7"], L["t7"], "", '<ul class="say">%s</ul>' % "".join("<li>%s</li>" % E(x) for x in say))

    title = title or "%s, %s" % (L["title"], now["name"])
    sheets = "".join('<section class="page"><p class="q">%s</p><h1>%s</h1>%s%s<footer><span>%s</span><span>%s</span><span>%s</span></footer></section>' % (E(q), E(t), '<p class="sub">%s</p>' % E(sub) if sub else "", b, E(title), E(T("model", model=now["model"])), E(T("page", n=n, m=len(pages)))) for n, (q, t, sub, b) in enumerate(pages, 1))
    came = {f["Finding_ID"]: (name, how) for f, name, how in back}
    listed_ = [dict(f, Severity=f["Said"], Counted_Severity=f["Severity"], Source_Text=f["Source"], Came_Back_From=came.get(f["Finding_ID"], ("", ""))[0], Recognised_By=L[came[f["Finding_ID"]][1]] if f["Finding_ID"] in came else "") for f in sorted(faults, key=lambda f: (f["Place"], f["Key"], f["Locale"]))]
    return '<!doctype html><html lang="%s" dir="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'"><title>%s</title><style>%s</style></head><body>%s</body></html>\n' % (E(L["lang"]), E(L["dir"]), E(title), CSS, sheets), listed_, remarks + [t for _, t, _, _ in dict.fromkeys(pages)]


FAULTS = ["Finding_ID", "Defect_ID", "Key", "Locale", "Scope", "Source_Text", "Severity", "Counted_Severity", "Category", "Confirmation", "State", "Place", "Place_By", "Came_Back_From", "Recognised_By", "Evidence_Target", "Reason"]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    take, old, files, i = {}, [], [], 1
    while i < len(argv):
        if argv[i] in ("--out", "--before", "--causes", "--names", "--labels", "--title") and i + 1 < len(argv):
            old.append(argv[i + 1]) if argv[i] == "--before" else take.__setitem__(argv[i][2:], argv[i + 1])
            i += 2
        elif argv[i].startswith("--"):
            print("stopped: %s is not known, or its value is missing" % argv[i])
            return 2
        else:
            files.append(argv[i])
            i += 1
    try:
        if argv[:1] == ["labels"] and "out" in take:
            lq.new(take["out"]).write_text(json.dumps(LABELS, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("%s written. Translate the values; what stands in {} stays" % take["out"])
            return 0
        if argv[:1] != ["make"] or len(files) != 1 or "out" not in take:
            print(__doc__)
            return 2
        names = [x.strip() for x in take.get("names", "").split(",") if x.strip()]
        if names and len(names) != len(old) + 1:
            raise ValueError("--names has %d names for %d versions" % (len(names), len(old) + 1))
        names = names or [""] * (len(old) + 1)
        history, now = [read_version(p, n) for p, n in zip(old, names)], read_version(files[0], names[-1])
        out = lq.new(take["out"])
        beside = lq.new(out.with_name(out.stem + "-faults.csv"))
        page, listed_, says = make(now, history, lq.rows_of(take["causes"]) if "causes" in take else [], json.loads(pathlib.Path(take["labels"]).read_text(encoding="utf-8-sig")) if "labels" in take else None, take.get("title", ""), beside.name)
        out.write_text(page, encoding="utf-8")
        lq.put(beside, listed_, FAULTS)
    except (OSError, ValueError, KeyError, csv.Error) as err:
        print("stopped: %s" % err)
        return 2
    print("\n".join(dict.fromkeys(says)))
    print("%s and %s written. They hold texts of the project. The report explains and opens no gate" % (out, beside))
    return 0


if __name__ == "__main__":
    sys.exit(main())
