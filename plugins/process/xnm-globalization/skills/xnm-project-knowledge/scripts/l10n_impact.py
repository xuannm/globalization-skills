#!/usr/bin/env python3
"""What a change of the project's knowledge reaches, and where translations or terms do not agree. Standard library only.

  python l10n_impact.py change old/Project-Config.xlsx new/Project-Config.xlsx strings.csv translations.csv [--out impact.csv]
  python l10n_impact.py agree translations.csv strings.csv [--project Project-Config.xlsx]      one text, several translations; one translation, several texts
  python l10n_impact.py candidates requirement.txt --project Project-Config.xlsx [--out proposed.json --file Terms.xlsx --sheet Terms]     words that may be terms and are not in the glossary

`change` compares two states of the project's files; the older one is a copy, for example the backup that project_book.py wrote. It lists only
what is touched. Nothing is marked as changed in the translations by this script, and nothing approved loses its approval: it says what to check.
`candidates` counts words, it does not understand them. What it proposes are rows with the status PROPOSED for project_book.py apply.
"""
import collections, csv, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
import qa_check as qa

OUT = ("Priority", "Kind", "Changed", "Field", "Before", "After", "Key", "Locale", "Screen", "Present_Text", "Present_Status", "Action", "Check_Again", "Approval")
FIELDS = {"terms": ("Target", "Alternatives", "Forbidden", "Do_Not_Translate", "Definition", "Binding", "Status", "Locked"), "voice": ("Value",), "tone": ("Value", "Do", "Dont"), "guidelines": ("Do", "Dont"), "restricted": ("Target",), "locales": ("Value", "Formality", "Direction", "Enabled"), "markets": ("Value", "Enabled"), "constraints": ("Value", "Max_Chars"), "domain": ("Definition",), "content": ("Text",)}
NAME = {"terms": ("Source", "Context", "Locale", "Domain"), "voice": ("Attribute", "Locale"), "tone": ("Situation", "Locale"), "guidelines": ("Rule", "Locale"), "restricted": ("Forbidden", "Locale"), "locales": ("Locale", "Rule"), "markets": ("Market", "Rule", "Locale"), "constraints": ("Rule", "Screen", "Component", "Locale"), "domain": ("Name", "Context"), "content": ("String_ID", "Locale")}


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def table(config):
    p = pb.Project(config)
    rows, faults, _ = p.load()
    out = {}
    for r in rows:
        if r["_kind"] in NAME:
            out[(r["_kind"],) + tuple(pb.plain(r.get(f, "")) if f != "Locale" else r.get(f, "") for f in NAME[r["_kind"]]) + (r["_scope"],)] = r
    return out, faults


def same_place(rule_locale, locale):
    return not rule_locale or rule_locale.casefold() == locale.casefold() or "-" not in rule_locale and rule_locale.casefold() == locale.split("-")[0].casefold()


def reach(kind, row, strings):
    """Keys whose text this entry is about."""
    if kind in ("terms", "domain"):
        word = row.get("Source") or row.get("Name", "")
        return [k for k, s in strings.items() if qa._term_in(word, qa.source_of(s)[0], "en") or word.casefold() in qa.source_of(s)[0].casefold().split()]
    if kind == "tone":
        want = set(pb.plain(row.get("Situation", "")).split())
        return [k for k, s in strings.items() if want & set(pb.plain(" ".join(s.get(c, "") for c in ("Role", "State", "Condition", "Screen", "Feature"))).split())]
    if kind == "constraints":
        return [k for k, s in strings.items() if (not row.get("Screen") or pb.plain(row["Screen"]) == pb.plain(s.get("Screen", ""))) and (not row.get("Component") or pb.plain(row["Component"]) in (pb.plain(s.get("Component", "")), pb.plain(s.get("Role", ""))))]
    if kind == "content":
        return [k for k in strings if k == row.get("String_ID")]
    return list(strings)


def binds(row):
    return (pb.status(row) == "APPROVED" or pb.yes(row.get("Locked", ""))) and pb.plain(row.get("Binding", "")) != "preferred"


DO = {"terms": ("translate the term again, then check", "meaning, terms, length, fit"), "voice": ("read again for the voice", "style"), "tone": ("read again for the tone", "style"), "guidelines": ("read again for the rule", "style"), "restricted": ("replace the word", "terms, style"),
      "locales": ("check form of address, formats and direction", "language, script, fit"), "markets": ("check content for this market", "content"), "constraints": ("check length", "length, fit"), "domain": ("check the meaning", "meaning"), "content": ("check against the approved text", "meaning, style")}


def change(old, new, strings, done):
    before, f1 = table(old)
    after, f2 = table(new)
    strings = {s["Key"]: s for s in strings}
    out = []
    for key in list(before) + [k for k in after if k not in before]:
        a, b = before.get(key), after.get(key)
        kind, row = key[0], b or a
        diff = [f for f in FIELDS[kind] if (a or {}).get(f, "") != (b or {}).get(f, "")]
        if a and b and not diff:
            continue
        firmer = False
        if kind == "terms" and a and b and set(diff) <= {"Status", "Locked", "Binding"} and pb.status(b) != "DEPRECATED":
            if binds(a) or not binds(b):
                continue
            firmer = True                                                  # the word is the same, but from now on it has to stand there
        keys = set(reach(kind, row, strings))
        for t in done:
            if t["Key"] not in keys or not same_place(row.get("Locale", ""), t["Locale"]):
                continue
            text, st = t.get("Target", ""), t.get("Target_Status", "")
            what, again = DO[kind]
            if kind == "terms":
                old_word, new_word = (a or {}).get("Target", ""), (b or {}).get("Target", "")
                if firmer:
                    if not new_word or any(qa._term_in(w, text, t["Locale"]) for w in [new_word] + b.get("Alternatives", "").split("|")):
                        continue
                    what = "the term binds from now on: is this another form or another meaning? If not, put it in"
                if new_word and qa._term_in(new_word, text, t["Locale"]) and not (old_word and old_word != new_word and qa._term_in(old_word, text, t["Locale"])):
                    what = "holds the new term already: check only"
                bad = [w.strip() for w in (b or {}).get("Forbidden", "").split("|") if w.strip()]
                if a and b and "Definition" in diff:
                    what = "the term means something else now: read the meaning, also where the word stays"
                if any(qa._term_in(w, text, t["Locale"]) for w in bad):
                    what = "holds a word that is not allowed now: replace it"
            if kind == "restricted" and not qa._term_in(row["Forbidden"], text, t["Locale"]):
                continue
            risk = (strings[t["Key"]].get("Risk") or "2").strip()
            out.append({"Priority": "1" if risk == "1" or "not allowed" in what else "3" if again == "style" else "2", "Kind": kind, "Changed": " / ".join(x for x in (row.get(f, "") for f in NAME[kind]) if x), "Field": ", ".join(diff) if a and b else "added" if b else "removed",
                        "Before": " | ".join(x for x in ((a or {}).get(f, "") for f in diff) if x) if a else "", "After": " | ".join(x for x in ((b or {}).get(f, "") for f in diff) if x) if b else "", "Key": t["Key"], "Locale": t["Locale"], "Screen": strings[t["Key"]].get("Screen", ""), "Present_Text": text, "Present_Status": st, "Action": what, "Check_Again": again,
                        "Approval": "was approved by a person: the approval was for the old state, ask again" if st == "APPROVED" else ""})
    for t in done:
        s = strings.get(t["Key"])
        if s and s.get("Source_Revision") and t.get("Source_Revision") and s["Source_Revision"] != t["Source_Revision"]:
            out.append({"Priority": "1", "Kind": "source", "Changed": t["Key"], "Field": "Source_Revision", "Before": t["Source_Revision"], "After": s["Source_Revision"], "Key": t["Key"], "Locale": t["Locale"], "Screen": s.get("Screen", ""), "Present_Text": t.get("Target", ""), "Present_Status": t.get("Target_Status", ""), "Action": "the source changed: translate again or confirm", "Check_Again": "meaning", "Approval": "ask again" if t.get("Target_Status") == "APPROVED" else ""})
    out.sort(key=lambda x: (x["Priority"], x["Kind"], x["Locale"], x["Key"]))
    return out, f1 + f2


def agree(done, strings):
    strings = {s["Key"]: s for s in strings}
    one, many = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(lambda: collections.defaultdict(list))
    for t in done:
        s = strings.get(t["Key"])
        if s and t.get("Target", "").strip():
            src = qa.source_of(s)[0].strip()
            one[src.casefold(), t["Locale"]][t["Target"].strip()].append((t["Key"], s.get("Role", ""), s.get("Screen", "")))
            many[t["Target"].strip().casefold(), t["Locale"]][src].append(t["Key"])
    out = []
    for (src, loc), v in one.items():
        if len(v) > 1:
            roles = {t: {pb.plain(r) for _, r, _ in ks} for t, ks in v.items()}
            clear = all(not (a & b) for i, a in enumerate(roles.values()) for b in list(roles.values())[i + 1:]) and all(r != {""} for r in roles.values())
            out.append({"type": "one text, several translations", "text": src, "locale": loc, "found": {t: [k for k, _, _ in ks] for t, ks in v.items()}, "perhaps_right": clear, "why": "each belongs to another role" if clear else "same role: one meaning or two"})
    for (t, loc), v in many.items():
        if len(v) > 1:
            out.append({"type": "one translation, several texts", "text": t, "locale": loc, "found": dict(v), "perhaps_right": True, "why": "can be right; a user cannot tell them apart"})
    return out


SMALL = set("a an the and or of to in on at by for with from is are was be been has have had not no it its this that these those if when then than as can may must shall should will would do does each all any one two three first second new more most other only same such into out up down off over under after before between per via etc".split())


def candidates(text, project, least=2):
    known = {pb.plain(r.get("Source", "")) for r in pb.Project(project).load("terms")[0]}
    found, where = collections.Counter(), {}
    for n, line in enumerate(text.splitlines(), 1):
        for part in re.split(r"[.;:,()\[\]\"“”!?/]|\s-\s", line):
            w = re.findall(r"[^\W\d_][\w-]*", part)
            for size in (3, 2, 1):
                for i in range(len(w) - size + 1):
                    g = w[i:i + size]
                    if g[0].lower() in SMALL or g[-1].lower() in SMALL or len(g[-1]) < 3:
                        continue
                    found[" ".join(g).casefold()] += 1
                    where.setdefault(" ".join(g).casefold(), (n, " ".join(g)))
    out = []
    for g, c in found.most_common():
        if c < least or pb.plain(g) in known:
            continue
        if any(g != h and (" " + g + " ") in " " + h + " " and found[h] == c for h in found):
            continue
        out.append({"term": where[g][1], "count": c, "line": where[g][0], "contains_known": sorted(k for k in known if k and (" " + k + " ") in " " + pb.plain(g) + " ")})
    return out


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["change"] and len(argv) >= 5:
            rows, faults = change(argv[1], argv[2], rows_of(argv[3]), rows_of(argv[4]))
            for k, f, t in faults:
                if k != "note":
                    print("%s: %s: %s" % (k, f, t))
            for r in rows:
                print("%s %-11s %s (%s): \"%s\" -> \"%s\"  %s %s \"%s\": %s%s" % (r["Priority"], r["Kind"], r["Changed"], r["Field"], r["Before"], r["After"], r["Key"], r["Locale"], r["Present_Text"], r["Action"], ". " + r["Approval"] if r["Approval"] else ""))
            print("%d translations touched of %d. The others stay as they are" % (len({(r["Key"], r["Locale"]) for r in rows}), len(rows_of(argv[4]))))
            if option(argv, "--out"):
                with open(option(argv, "--out"), "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=OUT)
                    w.writeheader()
                    w.writerows({k: pb.safe(v) for k, v in r.items()} for r in rows)
            return 0
        if argv[:1] == ["agree"] and len(argv) >= 3:
            found = agree(rows_of(argv[1]), rows_of(argv[2]))
            for x in found:
                print("%s %s, %s \"%s\": %s. %s" % ("look at" if x["perhaps_right"] else "CONFLICT", x["locale"], x["type"], x["text"], "; ".join("%s (%s)" % (t, ", ".join(k)) for t, k in x["found"].items()), x["why"]))
            print("%d found, %d of them conflicts" % (len(found), sum(not x["perhaps_right"] for x in found)))
            return 1 if any(not x["perhaps_right"] for x in found) else 0
        if argv[:1] == ["candidates"] and option(argv, "--project"):
            found = candidates(pathlib.Path(argv[1]).read_text(encoding="utf-8-sig"), option(argv, "--project"))
            for x in found:
                print("%3d x %-32s line %d%s" % (x["count"], x["term"], x["line"], ", holds a known term: " + ", ".join(x["contains_known"]) if x["contains_known"] else ""))
            if option(argv, "--out"):
                pathlib.Path(option(argv, "--out")).write_text(json.dumps({"changes": [{"file": option(argv, "--file"), "sheet": option(argv, "--sheet", "Terms"), "add": True, "find": {"Source": x["term"]}, "set": {"Source": x["term"], "Status": "PROPOSED"}, "reason": "%d times in %s" % (x["count"], pathlib.Path(argv[1]).name)} for x in found]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("%d words to look at. Counted, not understood: definitions and translations are still missing" % len(found))
            return 0
        print(__doc__)
        return 2
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
