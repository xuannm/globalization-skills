#!/usr/bin/env python3
"""Before translating: what is translated, what stays, what needs an answer first. Standard library only.

  python l10n_policy.py classify strings.csv --locale de-DE [--project Project-Config.xlsx] [--memory translations.csv] --out policy.csv
  python l10n_policy.py check translations.csv policy.csv [--project P]        did anything change that had to stay
  python l10n_policy.py conflicts strings.csv --project P [--memory translations.csv] [--out conflicts.csv]

What the project says (sheet Translation policy: one text by its code, one text by its words, or a part of a text) goes before what this script
sees by itself. Every class comes with its reason. Class and risk are two things: a warning is translated, and checked with more care.
The script sees forms, it does not understand: names nobody has listed are not found, and a plain word that is a name here has to be named by the project.
"""
import collections, csv, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
import qa_check as qa

KEEP = {"DO_NOT_TRANSLATE", "LOCKED", "TECHNICAL_IDENTIFIER", "PLACEHOLDER", "RESOURCE_KEY", "BRAND_NAME", "PRODUCT_NAME"}     # the whole text stays
WAIT = {"NEEDS_CONTEXT", "NEEDS_REVIEW", "AMBIGUOUS"}
OUT = ["Key", "Locale", "Source_Text", "Policy", "Protected", "Target", "Decided_By", "Reason", "Risk", "Allowed", "Conflict", "State"]
WORD = r"[^\W\d_]"
SPANS = [("url", r"https?://[^\s<>()\"']+[^\s<>()\"'.,;:!?]"), ("email", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), ("tag", r"</?[A-Za-z][^<>]*>"), ("entity", r"&(?:#\d+|#x[0-9a-fA-F]+|\w+);"), ("escape", r"\\(?:[nrt\"'\\@?]|u[0-9a-fA-F]{4})"),
         ("annotation", r"\[(?:do not translate|dnt)\].*?\[/(?:do not translate|dnt)\]"), ("placeholder", r"%%|%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?(?:hh|h|ll|l|q|z)?[a-zA-Z@](?![a-z])|%L?\d+|\$\{[^{}]*\}|\{\{[^{}]*\}\}|\$[A-Z_]{2,}\$|%[nN]\b"),
         ("identifier", r"\b(?:[A-Z]{2,}[-_]\d+(?:[-_.]\w+)*|[A-Za-z]+(?:_[A-Za-z0-9]+)+|[a-z]+[A-Z]\w*\(\)|[\w./-]+/[\w./-]+\.[a-z]{2,4}|0x[0-9A-Fa-f]+|v\d+(?:\.\d+)+|\w+\.(?:json|xml|txt|csv|pdf|png|zip))\b"),
         ("measure", r"[-\u2212+±]?\d+(?:[.,]\d+)*\s?(?:km/h|mph|kWh|kW|km|kg|mg|ml|cm|mm|m|s|h|min|Hz|GB|MB|kB|V|A|W|°C|°F|%|bar|psi)(?![\w])"), ("operator", r"[<>≤≥≠=±×÷]=?"), ("number", r"\d+(?:[.,:/]\d+)*")]
SHORT = {"open", "close", "home", "back", "charge", "clear", "right", "left", "light", "present", "current", "free", "still", "set", "reset", "on", "off", "record", "address", "order", "run", "watch", "store", "book", "match", "contact", "view", "display", "change", "lead", "file", "track", "post", "like", "follow", "share", "return", "park", "drive", "mode", "level", "low", "high", "empty", "complete", "clean", "secure", "last", "second", "minute", "may", "march"}


def icu(text):
    """Spans of ICU arguments: a plain {name} whole; of a plural or select only its frame, not the sentences in it. ([(start, end)], balanced)"""
    out, stack, frames = [], [], []
    i = 0
    while i < len(text):
        c = text[i]
        if c == "'" and i + 1 < len(text) and text[i + 1] in "{}":                 # quoted braces are text
            j = text.find("'", i + 1)
            i = j + 1 if j > 0 else i + 1
            continue
        if c == "{":
            stack.append(i)
            m = re.match(r"\{\s*\w+\s*,\s*(?:plural|select|selectordinal)\s*,", text[i:])
            frames.append(bool(m) or bool(frames and frames[-1] == "branch"))
            frames[-1] = "frame" if m else "branch" if len(frames) > 1 and frames[-2] == "frame" else "arg"
            if m:
                out.append((i, i + m.end()))
        elif c == "}":
            if not stack:
                return out, False
            a, kind = stack.pop(), frames.pop()
            if kind == "arg":
                out.append((a, i + 1))
        i += 1
    return sorted(out), not stack


def spans(text, words=()):
    """[{start, end, kind, text, inside}] of what stays; words: [(word, kind)] of the project. Overlaps are named, never cut."""
    found = []
    taken = lambda a, b: any(f["start"] <= a and b <= f["end"] for f in found)
    args, balanced = icu(text)
    found += [{"start": a, "end": b, "kind": "placeholder"} for a, b in args]
    for kind, pattern in SPANS:
        for m in re.finditer(pattern, text, re.I if kind == "annotation" else 0):
            if m.group(0) == "%" or taken(*m.span()) or kind in ("operator",) and any(f["start"] < m.end() and m.start() < f["end"] for f in found):
                continue
            found.append({"start": m.start(), "end": m.end(), "kind": kind})
    for m in re.finditer(r"\[([^\]\[]+)\]\(([^()\s]+)\)", text):                    # a link: the address stays, its words are translated
        if not taken(m.start(2), m.end(2)):
            found.append({"start": m.start(2), "end": m.end(2), "kind": "url"})
    for w, kind in words:
        for m in re.finditer(r"(?<![\w])" + re.escape(w) + r"(?![\w])" if re.match(r"\w", w) else re.escape(w), text):
            found.append({"start": m.start(), "end": m.end(), "kind": kind})
    found.sort(key=lambda f: (f["start"], -f["end"]))
    for n, f in enumerate(found):
        f["text"] = text[f["start"]:f["end"]]
        f["inside"] = next((g["text"] for g in found if g is not f and g.get("start") <= f["start"] and f["end"] <= g["end"] and (g["start"], g["end"]) != (f["start"], f["end"])), "")
        f["overlap"] = next((text[g["start"]:g["end"]] for g in found if g["start"] < f["start"] < g["end"] < f["end"] or f["start"] < g["start"] < f["end"] < g["end"]), "")
    return found, balanced


def rest(text, found):
    out = list(text)
    for f in found:
        out[f["start"]:f["end"]] = " " * (f["end"] - f["start"])
    return "".join(out)


def rules_of(project, locale=""):
    """(rules, terms) of the project for a language, valid today."""
    if not project:
        return [], []
    p = pb.Project(project)
    today = pb.datetime.date.today().isoformat()
    rows, _, _ = p.load("")
    ok = [r for r in rows if not pb.in_force(r, today) and pb.fits(dict(r, Context=""), locale) is not None]
    return [r for r in ok if r["_kind"] == "policy" and r.get("Policy")], [r for r in ok if r["_kind"] in ("terms", "restricted") and r.get("Source")]


def name(text):
    p = re.sub(r"[\s-]+", "_", pb.plain(text)).upper()
    return {"DNT": "DO_NOT_TRANSLATE", "KEEP": "DO_NOT_TRANSLATE", "LOCK": "LOCKED", "BRAND": "BRAND_NAME", "PRODUCT": "PRODUCT_NAME", "PARTIAL": "PARTIAL_TRANSLATION"}.get(p, p)


def pieces(text):
    return [w.strip() for w in (text or "").split("|") if w.strip()]


def split_rules(row, rules):
    """The rules that speak about this whole text, nearest first, and those about parts of it."""
    source, whole, part = row.get("Source_Text", ""), [], []
    for r in rules:
        ctx = pb.plain(r.get("Context", ""))
        if ctx and ctx not in pb.plain(" ".join(row.get(h, "") for h in ("Context", "Screen", "Role", "Domain"))):
            continue
        if r.get("String_ID"):
            if r["String_ID"] == row.get("Key"):
                whole.append((3, r))
        elif r.get("Source"):
            if r["Source"].strip() == source.strip():
                whole.append((2, r))
            elif name(r["Policy"]) in KEEP and re.search(r"(?<!\w)" + re.escape(r["Source"]) + r"(?!\w)", source):
                part.append(r)
        elif r.get("Situation") and pb.plain(r["Situation"]) in pb.plain(row.get("Content_Type", "") + " " + row.get("Role", "")).split():
            whole.append((1, r))
    whole.sort(key=lambda x: (x[0], pb.yes(x[1].get("Locked", "")), pb.rank(x[1]), pb.status(x[1]) == "APPROVED"), reverse=True)
    return whole, part


def decide(row, rules=(), terms=()):
    """One dict: Policy, Protected (list), Reason, Decided_By, Conflict (list), State READY, WAIT or CONFLICT."""
    text, why, clash = row.get("Source_Text", ""), [], []
    whole, part = split_rules(row, rules)
    out = {"Key": row.get("Key", ""), "Source_Text": text, "Risk": row.get("Risk", ""), "Allowed": "", "Decided_By": "script", "Target": ""}
    for r in whole + [(0, r) for r in part]:
        if name(r[1]["Policy"]) not in pb.POLICIES:
            clash.append("%s: \"%s\" is no policy" % (r[1]["_at"], r[1]["Policy"]))
    whole = [x for x in whole if name(x[1]["Policy"]) in pb.POLICIES]
    keep = [(r["Source"], "name") for r in terms if pb.yes(r.get("Do_Not_Translate", "")) and r["Source"].strip() != text.strip()] + [(r["Source"], "locked") for r in part] + [(w, "locked") for _, r in whole for w in pieces(r.get("Protected"))] + [(w, "locked") for w in pieces(row.get("Protected"))]
    found, balanced = spans(text, dict(keep).items())
    free = rest(text, found).strip()
    letters = re.sub(r"[\W\d_]+", "", free)
    known = [t for t in terms if t["Source"].strip() == text.strip()]
    names = [t for t in known if pb.yes(t.get("Do_Not_Translate", ""))]
    bound = [t for t in terms if t.get("Target") and not pb.yes(t.get("Do_Not_Translate", "")) and qa._term_in(t["Source"], text)]
    if whole:
        top = whole[0][1]
        policy, out["Decided_By"] = name(top["Policy"]), top["_at"]
        why.append(top.get("Reason") or "the project says so")
        out["Allowed"], out["Risk"] = top.get("Allowed", ""), top.get("Risk") or out["Risk"]
        same = [r for s, r in whole if s == whole[0][0] and pb.rank(r) == pb.rank(top)]
        if len({name(r["Policy"]) for r in same}) > 1:
            clash.append("two policies for the same text: " + ", ".join("%s (%s)" % (name(r["Policy"]), r["_at"]) for r in same))
        for _, r in whole[1:]:
            if pb.yes(r.get("Locked", "")) and name(r["Policy"]) != policy and not pb.yes(top.get("Locked", "")):
                clash.append("%s is locked as %s (%s)" % (r.get("Source") or r.get("String_ID"), name(r["Policy"]), r["_at"]))
        if pb.status(top) in ("DRAFT", "PROPOSED", "IN_REVIEW"):
            why.append("the rule is %s" % pb.status(top).lower())
    elif not text.strip():
        policy = "DO_NOT_TRANSLATE"
        why.append("empty")
    elif text.strip() == row.get("Key", "") and re.search(r"[._]", text) or re.fullmatch(r"[@?]\w*[:/]?\w+/\w+", text.strip()):
        policy = "RESOURCE_KEY"
        why.append("the text is a code of the resources")
    elif not letters and found:
        kinds = {f["kind"] for f in found if not f["inside"]}
        policy = "PLACEHOLDER" if kinds <= {"placeholder", "tag", "entity", "escape"} else "LOCALE_FORMAT" if kinds & {"measure", "number"} and not kinds & {"url", "email", "identifier", "name", "locked"} else "TECHNICAL_IDENTIFIER" if not kinds & {"name", "locked"} else "DO_NOT_TRANSLATE"
        why.append({"PLACEHOLDER": "only variables and tags", "LOCALE_FORMAT": "only numbers and units: the value stays, the form follows the language"}.get(policy, "only " + ", ".join(sorted(kinds))))
    elif not letters:
        policy = "DO_NOT_TRANSLATE"
        why.append("only signs")
    elif names:
        told = pb.plain(" ".join(names[0].get(h, "") for h in ("Domain", "Part_of_Speech", "Definition", "Note")))
        policy, out["Decided_By"] = "BRAND_NAME" if "brand" in told else "PRODUCT_NAME" if "product" in told else "DO_NOT_TRANSLATE", names[0]["_at"]
        why.append("the glossary keeps this word")
    elif not balanced:
        policy = "NEEDS_REVIEW"
        why.append("a brace is open or closed too often: the source has to be corrected first")
    elif re.fullmatch(r"[A-Z][A-Z0-9]{1,5}", text.strip()) and not known:
        policy = "AMBIGUOUS"
        why.append("an abbreviation or a word in capitals: name of a mode, or to be translated? Say it on the policy sheet")
    elif pb.plain(text) in SHORT and not any(row.get(h, "").strip() for h in ("Role", "Context", "Screen", "Meaning", "Component", "Notes")):
        policy = "NEEDS_CONTEXT"
        why.append("one word with several meanings, and nothing says where it stands")
    elif pb.plain(row.get("Content_Type", "") + " " + row.get("Role", "")) and re.search(r"\b(slogan|tagline|claim|campaign|headline ad)\b", pb.plain(row.get("Content_Type", "") + " " + row.get("Role", ""))):
        policy = "TRANSCREATE"
        why.append("a slogan: the effect counts, not the words; somebody has to confirm the promise")
    elif any(f["kind"] in ("name", "locked", "identifier", "url", "email", "annotation") for f in found):
        policy = "PARTIAL_TRANSLATION"
        why.append("translated around: " + ", ".join(dict.fromkeys(f["text"] for f in found if f["kind"] in ("name", "locked", "identifier", "url", "email", "annotation"))))
    elif [t for t in bound if pb.yes(t.get("Locked", "")) or pb.plain(t.get("Binding", "")) == "mandatory"]:
        policy = "TERMINOLOGY_CONTROLLED"
        why.append("binding words: " + ", ".join(dict.fromkeys(t["Source"] for t in bound)))
    else:
        policy = "TRANSLATE"
        why.append("a text for people")
    for t in known + (bound if policy in KEEP else []):
        if policy in KEEP and t.get("Target") and t["Target"] != t["Source"] and not pb.yes(t.get("Do_Not_Translate", "")) and t["Source"].strip() == text.strip():
            clash.append("policy %s (%s), but the glossary translates it as \"%s\" (%s)" % (policy, out["Decided_By"], t["Target"], t["_at"]))
        if policy not in KEEP and pb.yes(t.get("Do_Not_Translate", "")):
            clash.append("policy %s (%s), but the glossary keeps the word (%s)" % (policy, out["Decided_By"], t["_at"]))
    for r in part:
        t = next((t for t in terms if t["Source"] == r["Source"] and t.get("Target") and t["Target"] != t["Source"] and not pb.yes(t.get("Do_Not_Translate", ""))), None)
        if t:
            clash.append("\"%s\" is to stay (%s), but the glossary translates it as \"%s\" (%s)" % (r["Source"], r["_at"], t["Target"], t["_at"]))
    crossing = [f for f in found if f["overlap"]]
    if crossing:
        clash.append("parts to keep that overlap: " + ", ".join("\"%s\" and \"%s\"" % (f["text"], f["overlap"]) for f in crossing[:2]))
    out.update(Policy=policy, Spans=found, Protected=[text] if policy in KEEP and text else list(dict.fromkeys(f["text"] for f in found if f["kind"] not in ("number", "measure", "operator") and not f["inside"])), Reason="; ".join(why), Conflict=clash)
    if policy in KEEP and not clash:
        out["Target"] = text
    out["State"] = "CONFLICT" if clash else "WAIT" if policy in WAIT else "READY"
    return out


def reassess(decision, target):
    """An earlier translation against today's policy: "" when it can be used."""
    if not target:
        return ""
    if decision["State"] == "CONFLICT":
        return "the policy is not settled"
    if decision["Policy"] in KEEP and target.strip() != decision["Source_Text"].strip():
        return "has to stay as it is, the earlier translation says \"%s\"" % target
    lost = missing(decision, target)
    return "has to keep " + ", ".join(lost) if lost else ""


def missing(decision, target):
    have, need = target, []
    for f in decision["Spans"]:
        if f["kind"] in ("name", "locked", "identifier", "url", "email", "annotation") and not f["inside"]:
            if f["text"] in have:
                have = have.replace(f["text"], "\0", 1)
            else:
                need.append("\"%s\"" % f["text"])
    return need


def verify(decision, target, locale="", source_locale="en"):
    """Faults of a translation against its policy: [(level, text)]. Order of variables may change where the format can say which is which."""
    source, out = decision["Source_Text"], []
    if decision["State"] == "CONFLICT":
        out.append(("FAIL", "translated although the policy is not settled: " + "; ".join(decision["Conflict"])))
    if decision["Policy"] in KEEP:
        if target != source:
            out.append(("FAIL", "%s: has to stay \"%s\"" % (decision["Policy"], source)))
        return out
    if decision["Policy"] in WAIT:
        out.append(("WARN", "%s: %s" % (decision["Policy"], decision["Reason"])))
    out += [("FAIL", "%s is missing" % m) for m in missing(decision, target)]
    for level, kind, say in qa.check_row({"Source_Text": source}, target, [], locale=locale, source_locale=source_locale):
        if kind in ("placeholder", "tag", "icu", "relation") or kind == "number" and decision["Policy"] == "LOCALE_FORMAT":
            out.append((level, say))
    order = lambda t: re.findall(r"%[-+0#]*\d*(?:\.\d+)?[a-zA-Z@](?![a-z])", t)
    a, b = order(source), order(target)
    if len(set(a)) > 1 and a != b and sorted(a) == sorted(b) and not any("order" in x[1].lower() for x in out):
        out.append(("FAIL", "variables without a number stand in another order: %s, %s" % (" ".join(a), " ".join(b))))
    return out


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def table(d, locale=""):
    return dict(d, Locale=locale, Protected=" | ".join(d["Protected"]), Conflict="; ".join(d["Conflict"]))


def option(argv, name_, default=""):
    return argv[argv.index(name_) + 1] if name_ in argv and argv.index(name_) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        project, out = option(argv, "--project"), option(argv, "--out")
        if argv[:1] in (["classify"], ["conflicts"]) and len(argv) > 1:
            rows = [dict(r, Key=r.get("Key") or r.get("String_ID", ""), Source_Text=r.get("Source_Text") or r.get("Source", "")) for r in rows_of(argv[1])]
            memory = rows_of(option(argv, "--memory")) if option(argv, "--memory") else []
            done = []
            for loc in pb.locales_of(option(argv, "--locale"), project) if option(argv, "--locale") else sorted({m["Locale"] for m in memory}) or [""]:
                rules, terms = rules_of(project, loc)
                old = {m["Key"]: m["Target"] for m in memory if m.get("Locale") == loc}
                for r in rows:
                    d = decide(r, rules, terms)
                    again = reassess(d, old.get(r["Key"], ""))
                    if again:
                        d["Conflict"].append("earlier translation: " + again)
                        d["State"] = "CONFLICT" if d["State"] == "CONFLICT" else "REASSESS"
                    done.append(table(d, loc))
            if argv[0] == "conflicts":
                done = [d for d in done if d["Conflict"]]
            if out:
                put(out, done, OUT)
            for d in [d for d in done if d["State"] != "READY"][:40]:
                print("%s %s %s: %s" % (d["State"], d["Locale"], d["Key"], d["Conflict"] or d["Reason"]))
            print("; ".join("%s %d" % x for x in collections.Counter(d["Policy"] for d in done).most_common()) or "no conflicts")
            print("%d ready, %d wait for an answer, %d in conflict, %d earlier translations to look at again" % tuple(sum(d["State"] == s for d in done) for s in ("READY", "WAIT", "CONFLICT", "REASSESS")))
            return 1 if any(d["State"] in ("CONFLICT", "REASSESS") for d in done) else 0
        if argv[:1] == ["check"] and len(argv) > 2:
            policy, faults, n = {(r["Key"], r.get("Locale", "")): r for r in rows_of(argv[2])}, [], 0
            for t in rows_of(argv[1]):
                p = policy.get((t["Key"], t["Locale"])) or policy.get((t["Key"], ""))
                if not p:
                    faults.append(("FAIL", t, "has no policy"))
                    continue
                n += 1
                d = {"Source_Text": p["Source_Text"], "Policy": p["Policy"], "Reason": p["Reason"], "Conflict": [p["Conflict"]] if p["Conflict"] else [], "State": p["State"], "Spans": [{"kind": "locked", "text": w, "inside": ""} for w in pieces(p["Protected"]) if not re.match(r"[{%<&\\$]", w)]}
                faults += [(l, t, s) for l, s in verify(d, t["Target"], t["Locale"])]
            for l, t, s in faults[:40]:
                print("%s %s %s: %s" % (l, t["Locale"], t["Key"], s))
            if not n and not faults:
                raise ValueError("%s has no translations, so nothing was checked" % argv[1])
            print("%d translations held against their policy, %d faults" % (n, sum(l == "FAIL" for l, _, _ in faults)))
            return 1 if any(l == "FAIL" for l, _, _ in faults) else 0
        print(__doc__)
        return 2
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
