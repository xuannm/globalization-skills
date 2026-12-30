#!/usr/bin/env python3
"""Two or three versions of an important text, explained for somebody who does not know the language. Standard library only.

  python l10n_options.py check options.csv --context context.csv [--terms terms.csv]      can the user choose on this table
  python l10n_options.py take translations.csv decisions.csv --options options.csv --out translations-2.csv [--open questions.csv]

options.csv: Key, Locale, Option (1 to 3), Target, Literal, Literal_By, Differs, Effect, Basis, Recommended, Reason (references/options.md).
decisions.csv: Key, Locale, Seen, Decision (ok, option, change, ask), Option, Target, Comment, Decided_By, as review_page.py saves it.

A choice says which of several right wordings is wanted. It is no approval of the language: a row whose words change becomes DRAFT and goes
through its checks again, and nothing is ever set to APPROVED here. Exit code: 0 fine, 1 something open, 2 wrong call or a table with faults.
"""
import collections, csv, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qa_check as qa

HEADS = ["Key", "Locale", "Option", "Target", "Literal", "Literal_By", "Differs", "Effect", "Basis", "Recommended", "Reason"]
METHODS = {"CROSS_MODEL", "SAME_MODEL_ISOLATED", "SAME_CONTEXT", "PERSON"}
YES = {"yes", "y", "x", "1", "true"}
flat = lambda t: " ".join((t or "").split())


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def write(path, rows, heads):
    if pathlib.Path(path).exists():
        raise ValueError("%s exists. Give another name" % path)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def check(options, context=(), terms=()):
    """(faults, remarks). A fault keeps the table from the user."""
    faults, remarks, groups = [], [], collections.OrderedDict()
    place = {r.get("Key"): r for r in context}
    for r in options:
        groups.setdefault((r.get("Key", ""), r.get("Locale", "")), []).append(r)
    for (key, loc), rows in groups.items():
        at = "%s (%s)" % (key or "no Key", loc or "no Locale")
        bad = lambda what: faults.append("%s: %s" % (at, what))
        if not key or not loc:
            bad("Key and Locale are needed")
        if len(rows) == 1:
            bad("one version is no choice: hand it over as the translation")
        if len(rows) > 3:
            bad("%d versions: three at most" % len(rows))
        if len({flat(r.get("Option")) for r in rows}) < len(rows) or not all(flat(r.get("Option")) for r in rows):
            bad("each version needs its own number in Option")
        if len({flat(r.get("Target")).casefold() for r in rows}) < len(rows):
            bad("two versions have the same words")
        best = [r for r in rows if flat(r.get("Recommended")).lower() in YES]
        if len(best) != 1:
            bad("exactly one version is recommended, here %d" % len(best))
        elif not flat(best[0].get("Reason")):
            bad("the recommendation has no Reason")
        for r in rows:
            n = "version %s: " % flat(r.get("Option"))
            for h in ("Target", "Literal", "Differs", "Effect"):
                if not flat(r.get(h)):
                    bad(n + h + " is empty")
            if flat(r.get("Literal_By")) not in METHODS:
                bad(n + "Literal_By says who made the literal meaning: " + ", ".join(sorted(METHODS)))
            src = place.get(key)
            if src is None:
                if context:
                    bad("not in the context")
                    break
                continue
            for level, code, what in qa.check_row(src, r.get("Target", ""), terms, locale=loc):
                (bad if level == "FAIL" else lambda t: remarks.append("%s: %s" % (at, t)))(n + "%s, %s" % (code, what))
        if len({flat(r.get("Literal")).casefold() for r in rows}) < len(rows):
            remarks.append("%s: two versions have the same literal meaning. Differs must say what the user would not see" % at)
        if any(flat(r.get("Literal_By")) == "SAME_CONTEXT" for r in rows):
            remarks.append("%s: the literal meaning comes from the session that wrote the version. Say so to the user" % at)
    return faults, remarks


def take(translations, decisions, options=()):
    """(new translations, open questions, counts). Nothing is guessed: a decision about words that have changed since stays open."""
    given = {(o["Key"], o["Locale"], flat(o["Option"])): o["Target"] for o in options}
    by, new, open_, count = {}, [], [], collections.Counter()
    for d in decisions:
        kind, at = flat(d.get("Decision")).lower(), (d.get("Key", ""), d.get("Locale", ""))
        if kind not in ("ok", "option", "change", "ask"):
            raise ValueError("%s: Decision '%s' is none of ok, option, change, ask" % (at[0], d.get("Decision")))
        if not flat(d.get("Decided_By")):
            raise ValueError("%s: Decided_By is empty. A decision needs a name" % at[0])
        if at in by:
            raise ValueError("%s (%s): two decisions" % at)
        if kind == "option" and given.get(at + (flat(d.get("Option")),)) is None:
            raise ValueError("%s (%s): version %s is not in the options" % (at + (d.get("Option"),)))
        by[at] = dict(d, Decision=kind)
    seen = set()
    for r in translations:
        r, at = dict(r), (r.get("Key", ""), r.get("Locale", ""))
        d = by.get(at)
        if d:
            seen.add(at)
            ask = lambda issue: open_.append({"Key": at[0], "Locale": at[1], "Target": r.get("Target", ""), "Issue": issue, "Options": d.get("Option", ""), "Owner": d["Decided_By"]})
            if flat(d.get("Seen")) != flat(r.get("Target")):
                ask("the words have changed since the decision (%s): look again" % d["Decision"])
                count["changed since"] += 1
            elif d["Decision"] == "option":
                words = given[at + (flat(d["Option"]),)]
                note = "version %s chosen by %s%s" % (flat(d["Option"]), flat(d["Decided_By"]), ": " + flat(d["Comment"]) if flat(d.get("Comment")) else "")
                r["Change_Reason"] = " | ".join(filter(None, [r.get("Change_Reason", ""), note]))
                if words != r.get("Target"):
                    r.update(Target=words, Target_Status="DRAFT", QA_Issues="", Review_Reason="", Back_EN="", Isolation="")
                    count["reworded"] += 1
                else:
                    count["kept"] += 1
            elif d["Decision"] == "ok":
                count["seen"] += 1
            else:
                ask(("asked to change: " if d["Decision"] == "change" else "for somebody who knows the language: ") + (flat(d.get("Comment")) or "no comment"))
                count["open"] += 1
        new.append(r)
    lost = [k for k in by if k not in seen]
    if lost:
        raise ValueError("decisions without a translation: " + ", ".join("%s (%s)" % k for k in lost[:5]))
    return new, open_, count


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    o = lambda n: argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else ""
    try:
        if len(argv) >= 2 and argv[0] == "check":
            options = read(argv[1])
            missing = [h for h in HEADS if not options or h not in options[0]]
            if missing:
                raise ValueError("%s is empty or lacks: %s" % (argv[1], ", ".join(missing)))
            faults, remarks = check(options, read(o("--context")) if o("--context") else (), read(o("--terms")) if o("--terms") else ())
            for x in faults:
                print("FAULT " + x)
            for x in remarks:
                print("look  " + x)
            print("%d texts with versions to choose from, %d faults, %d remarks%s" % (len({(r["Key"], r["Locale"]) for r in options}), len(faults), len(remarks), "" if o("--context") else "\n- not checked: variables, numbers, length: no --context was given"))
            return 2 if faults else 0
        if len(argv) >= 3 and argv[0] == "take" and o("--out"):
            rows = read(argv[1])
            if not rows or not {"Key", "Locale", "Target"} <= set(rows[0]):
                raise ValueError("%s needs Key, Locale, Target" % argv[1])
            new, open_, count = take(rows, read(argv[2]), read(o("--options")) if o("--options") else ())
            write(o("--out"), new, list(rows[0]) + [h for h in ("Target_Status", "Change_Reason", "QA_Issues", "Review_Reason", "Back_EN", "Isolation") if h not in rows[0] and count["reworded"] + count["kept"]])
            if open_:
                write(o("--open") or str(pathlib.Path(o("--out")).with_suffix("")) + "-open.csv", open_, ["Key", "Locale", "Target", "Issue", "Options", "Owner"])
            print("%d rows: %d reworded (DRAFT, their checks run again), %d chosen as they stood, %d seen and left, %d open, %d changed since they were seen" % (len(new), count["reworded"], count["kept"], count["seen"], count["open"], count["changed since"]))
            return 1 if open_ else 0
        print(__doc__)
        return 2
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
