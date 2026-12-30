#!/usr/bin/env python3
"""Finds texts that go wrong in several languages, so that the cause is repaired once. Standard library only.

  python l10n_causes.py findings.csv [--strings strings.csv] [--min 2] [--out causes.csv]
  python l10n_causes.py review.csv --candidates candidates.csv [--strings strings.csv]

findings.csv: Findings, FormatChecks or Review of the schemas, for one or more locales; several files may be named. Rows that passed, and rows
that are only a Suggestion, are left out. --strings gives the texts and the locales that were looked at (column Locale), if there is one.
The output names places to look at first, never a cause: several drafts of one model share their mistakes without any fault of the source.
"""
import collections, csv, pathlib, sys

LANGUAGE = {"grammar", "style", "spacing", "decimal", "diacritics", "typo", "punct", "quote", "culture"}
LOOK_AT = (                                                                            # (look at, categories and checks that point there, what to ask)
    ("source", {"source", "icu", "variable", "variables", "tag", "tags", "placeholder"}, "Is the source text itself wrong, put together from pieces, or hard to build a sentence from?"),
    ("context", {"meaning", "role", "urgency"}, "Can the source be read in two ways? Is place, role, actor or condition missing in the context?"),
    ("term", {"terminology", "glossary", "forbidden"}, "Is the term defined, one thing for one word, and approved in every language?"),
    ("space", {"length", "fit", "lines"}, "Is the room too small for any longer language? Change the design or the limit, not each translation."),
    ("format", {"format", "number", "unit", "plural"}, "Is a number, date or plural fixed in the text instead of coming from the system?"),
)


GROUP = {"accuracy": "meaning", "fluency": "grammar", "interface": "role", "domain": "urgency", "technical": "variable", "locale": "format"}      # groups of quality.md, written group/kind
KIND = {"interface/overflow": "fit", "locale/culture": "culture"}


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def kinds(r):
    """What went wrong in a row: categories of a reader and checks of the script; empty when nothing did."""
    out = []
    if r.get("Severity", "").lower() in ("suggestion", "preference") or r.get("Decision", "").lower() == "withdrawn" or r.get("Verdict", "").upper() == "PASS":
        reader = ""
    else:
        reader = r.get("Category", "").lower().replace(": ", "/")
        reader = KIND.get(reader) or GROUP.get(reader.split("/")[0], reader.split("/")[0])
    if reader:
        out.append(reader)
    if r.get("Check") and r.get("Result", "").upper().startswith("FAIL"):
        out.append(r["Check"].lower())
    out += [part.strip()[5:].split(" ")[0].lower() for part in r.get("QA_Issues", "").split(" | ") if part.strip().startswith("FAIL:")]
    return out


def collect(findings, candidates=()):
    """{key: {locale: set of kinds}}, and rows that cannot be placed."""
    by_id, out, lost = {c["Cand_ID"]: c for c in candidates}, collections.OrderedDict(), []
    for r in list(findings) + [c for c in candidates if c.get("QA_Issues")]:
        c = by_id.get(r.get("Cand_ID", "") or r.get("Key", ""), {})
        key, loc, what = c.get("Source_Key") or r.get("Source_Key") or r.get("Key", ""), r.get("Locale") or c.get("Locale", ""), kinds(r)
        if not what:
            continue
        if not key or not loc:
            lost.append(r)
            continue
        out.setdefault(key, collections.OrderedDict()).setdefault(loc.replace("_", "-"), set()).update(what)
    return out, lost


def language(loc):
    return loc.split("-")[0].lower()


def causes(found, least=2, texts=None, looked=None):
    """Rows for causes.csv: most languages first. Two regions of one language count once."""
    out = []
    for key, locs in found.items():
        langs = {language(x) for x in locs}
        if len(langs) < least:
            continue
        count = collections.Counter(k for ks in ({k for l, ks in locs.items() if language(l) == lang for k in ks} for lang in sorted(langs)) for k in ks)
        votes = []
        for order, (place, words, ask) in enumerate(LOOK_AT):
            n = len({language(l) for l, ks in locs.items() if ks & words})
            if n >= least:
                votes.append((-n, order, place, ask))
        votes.sort()
        shared = [k for k, n in count.items() if n >= least]
        if votes:
            place, ask = " + ".join(v[2] for v in votes), " ".join(v[3] for v in votes)
        elif shared and set(shared) <= LANGUAGE:
            place, ask = "translation", "The same slip in several languages: look at the instruction and the guidance the translations were made with."
        else:
            place, ask = "unclear", "Different faults in one text: read the source as somebody who does not know the product."
        out.append({"Key": key, "Languages_With_Fault": len(langs), "Languages_Looked_At": len({language(x) for x in looked.get(key, ())}) if looked and looked.get(key) else "", "Locales": ", ".join(sorted(locs)),
                    "Faults": ", ".join("%s %d" % x for x in sorted(count.items(), key=lambda x: (-x[1], x[0]))), "Look_At": place, "Ask": ask, "Source_Text": (texts or {}).get(key, ""), "Cause": "", "Repaired_In": "", "Defect_ID": ""})
    return sorted(out, key=lambda r: (-r["Languages_With_Fault"], r["Key"]))


HEADS = ["Key", "Source_Text", "Languages_With_Fault", "Languages_Looked_At", "Locales", "Faults", "Look_At", "Ask", "Cause", "Repaired_In", "Defect_ID"]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    take, files, i = {}, [], 0
    while i < len(argv):
        if argv[i] in ("--strings", "--candidates", "--min", "--out") and i + 1 < len(argv):
            take[argv[i][2:]] = argv[i + 1]
            i += 2
        elif argv[i].startswith("--"):
            print("stopped: %s is not known, or its value is missing" % argv[i])
            return 2
        else:
            files.append(argv[i])
            i += 1
    if not files:
        print(__doc__)
        return 2
    try:
        least = int(take.get("min", 2))
        if least < 2:
            raise ValueError("--min is at least 2: one language says nothing about the source")
        findings = [r for f in files for r in rows(f)]
        cands = rows(take["candidates"]) if "candidates" in take else []
        strings = rows(take["strings"]) if "strings" in take else []
        found, lost = collect(findings, cands)
        texts = {r.get("Key") or r.get("Source_Key", ""): r.get("Source_Text", "") for r in cands + strings}
        looked = collections.defaultdict(set)
        for r in findings + cands + strings:
            key = r.get("Source_Key") or r.get("Key", "")
            if key and r.get("Locale"):
                looked[key].add(r["Locale"])
        out = causes(found, least, texts, looked)
        for r in out:                                                    # a code people gave already; none is made up here
            r["Defect_ID"] = " | ".join(sorted({f["Defect_ID"] for f in findings if f.get("Defect_ID") and f.get("Key") == r["Key"] and f.get("Decision", "").lower() != "withdrawn"}))
        if "out" in take:
            with open(pathlib.Path(take["out"]), "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=HEADS)
                w.writeheader()
                w.writerows(out)
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2
    for r in out[:40]:
        print("%s: %d languages (%s), %s. Look at: %s" % (r["Key"], r["Languages_With_Fault"], r["Locales"], r["Faults"], r["Look_At"]))
    if lost:
        print("%d rows have no key or no locale and were not counted" % len(lost))
    print("%d texts with a fault, %d of them in %d languages or more. A place to look, no proof of the cause" % (len(found), len(out), least))
    return 0


if __name__ == "__main__":
    sys.exit(main())
