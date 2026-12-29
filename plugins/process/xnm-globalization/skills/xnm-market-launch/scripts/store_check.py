#!/usr/bin/env python3
"""Check the texts of a listing in an app store, for every language: too long, missing, the same as the source. Standard library only.

  python store_check.py listing.csv [--source en-US] [--locales "de-DE, ar-SA"] [--limits my-limits.json] [--out findings.csv]
  python store_check.py --show [--limits my-limits.json]                 the stores, fields and limits that are known, with source and date

listing.csv or .xlsx: Store, Field, Locale, Text. One line for each field and language. Limits: references/store-limits.json; a file of the project in the same form
goes before it, for another store or a changed number. Length is counted as the store counts, mostly in characters, for some fields in bytes. It says nothing about
whether a text is good, allowed, or found in a search. Exit code: 0 nothing found, 1 found, 2 wrong call.
"""
import argparse, collections, csv, json, pathlib, re, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import project_book as pb

SAME = {"title": "name", "app name": "name", "full description": "description", "long description": "description", "whats new": "what s new", "release notes": "what s new", "promo text": "promotional text"}
field = lambda t: SAME.get(pb.plain(t), pb.plain(t))
STORE = {"apple": "app store", "apple app store": "app store", "ios": "app store", "play store": "google play", "google play store": "google play", "android": "google play"}
store = lambda t: STORE.get(pb.plain(t), pb.plain(t))


def limits(own=""):
    base = next((p for p in (HERE.parent / "references/store-limits.json", HERE.parent / "refs/store-limits.json") if p.is_file()), None)
    if not base:
        raise OSError("store-limits.json is not beside this script")
    out = {}
    for p in [base] + ([pathlib.Path(own)] if own else []):
        for name, s in json.loads(p.read_text(encoding="utf-8-sig"))["stores"].items():
            here = out.setdefault(store(name), {"name": name, "fields": {}})
            here.update({k: s[k] for k in ("source", "read") if k in s})
            here["fields"].update({field(f): dict(x, name=f) for f, x in s["fields"].items()})
    return out


def table(path):
    sheets, _ = pb.read_file(path)
    rows = []
    for s in sheets:
        cells = s.rows()
        if not cells:
            continue
        head = {pb.plain(v): c for c, v in cells[min(cells)].items()}
        if {"store", "field", "locale", "text"} <= set(head):
            rows += [{k: cells[r].get(head[k], "").strip() for k in ("store", "field", "locale", "text")} for r in sorted(cells) if r != min(cells)]
    if not rows:
        raise ValueError("%s: the columns Store, Field, Locale and Text are needed" % path)
    return rows


def check(rows, known, source="", locales=()):
    out, has = [], collections.defaultdict(dict)
    tag = lambda t: t.replace("_", "-").casefold()
    say = lambda r, level, what: out.append({"Severity": level, "Store": r["store"], "Field": r["field"], "Locale": r["locale"], "Finding": what})
    for r in rows:
        k, f = store(r["store"]), field(r["field"])
        if not r["text"]:
            continue                                                   # counted as missing below
        if tag(r["locale"]) in has[(k, f)]:
            say(r, "FAIL", "stands twice")
            continue
        has[(k, f)][tag(r["locale"])] = r
        x = known.get(k, {}).get("fields", {}).get(f)
        if not x:
            say(r, "NOT_CHECKED", "no limit is known for this %s. Put it into a file for --limits" % ("field" if k in known else "store"))
            continue
        n = len(r["text"].encode("utf-8")) if x.get("count") == "bytes" else len(unicodedata.normalize("NFC", r["text"]))
        unit = x.get("count", "characters")
        if n > x["max"]:
            say(r, "FAIL", "%d %s, %d are allowed: %d too many" % (n, unit, x["max"], n - x["max"]))
        elif n < x.get("min", 0):
            say(r, "FAIL", "%d %s, at least %d are needed" % (n, unit, x["min"]))
        if re.search(r"\{\w*\}|%\d*\$?[sd@]|TODO|lorem ipsum", r["text"], re.I):
            say(r, "FAIL", "a variable or a filler text is left")
    named = {tag(x): x for x in list(locales) or sorted({r["locale"] for v in has.values() for r in v.values()})}
    for (k, f), v in has.items():
        some = next(iter(v.values()))
        for l, written in named.items():
            if l not in v:
                say(dict(some, locale=written), "FAIL", "is missing")
            elif source and l.split("-")[0] != tag(source).split("-")[0] and tag(source) in v and v[l]["text"] == v[tag(source)]["text"] and f != "name":
                say(v[l], "REVIEW", "is the same as the source: not translated?")
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("listing", nargs="?"); p.add_argument("--show", action="store_true")
    for x in ("source", "locales", "limits", "out"):
        p.add_argument("--" + x, default="")
    try:
        o = p.parse_args(argv)
    except SystemExit as stop:
        return 0 if stop.code == 0 else 2
    try:
        known = limits(o.limits)
        if o.show or not o.listing:
            for s in known.values():
                print("%s, read %s: %s" % (s["name"], s.get("read", "not said"), s.get("source", "no source")))
                for x in s["fields"].values():
                    print("  %-20s %d %s" % (x["name"], x["max"], x.get("count", "characters")))
            return 0 if o.show else 2
        rows = table(o.listing)
        found = check(rows, known, o.source, [x.strip() for x in re.split("[,;]", o.locales) if x.strip()])
        if o.out:
            if pathlib.Path(o.out).exists():
                raise ValueError("%s exists and is not overwritten" % o.out)
            with open(o.out, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, ["Severity", "Store", "Field", "Locale", "Finding"])
                w.writeheader()
                w.writerows({k: pb.safe(v) for k, v in r.items()} for r in found)
        for r in found:
            print("%-11s %s, %s, %s: %s" % (r["Severity"], r["Store"], r["Field"], r["Locale"], r["Finding"]))
        print("%d texts, %d findings. Limits as read on the day in store-limits.json, not asked of the store now" % (len(rows), len(found)))
        return 1 if found else 0
    except (OSError, ValueError, KeyError, pb.zipfile.BadZipFile, pb.ET.ParseError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
