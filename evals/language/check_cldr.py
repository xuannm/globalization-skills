#!/usr/bin/env python3
"""Do the tables, scripts and packs of the library say what CLDR says? Compared with cldr.json, a reading of CLDR that is stored beside this file.

python evals/language/check_cldr.py             compares; no network, nothing to install
python evals/language/check_cldr.py --command   the line that reads CLDR anew, after a language or pack was added or CLDR has a new version (needs Node)
It shows that numbers, plural forms and signs are those of CLDR. It shows nothing about wording.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "sources/xnm-globalization/src"
sys.path.insert(0, str(SRC / "scripts"))
import l10n_files as lf
import qa_check as qa

NAMES = {"z": "zero", "1": "one", "2": "two", "f": "few", "m": "many", "o": "other"}
TRIED = list(range(200)) + [1000, 1003, 1011, 1000000, 2000000]
# what a pack leaves out or writes in another way on purpose, with the reason
ELSEWHERE = {("fr-FR", "number"): "the pack shows 1 000 km", ("fr-FR", "unit"): "shown with other units", ("fr-FR", "money"): "not in the pack", ("fr-CA", "number"): "records only what differs from fr-FR",
             ("fr-CA", "percent"): "a rule in words", ("fr-CA", "unit"): "a rule in words", ("fr-CA", "money"): "shown with another amount", ("fr-CA", "date"): "as in fr-FR",
             ("en-GB", "unit"): "the pack asks for a space, CLDR writes 21.5kg", ("en-US", "date"): "shown with another day", ("vi-VN", "money"): "shown with another amount"}
plain = lambda t: re.sub(r"[\u061c\u200e\u200f]", "", re.sub(r"[\u00a0\u202f]", " ", t))


def numbers(cell):
    """"3 to 10, 103, 1000" as numbers. None: the cell holds something else."""
    out = []
    for part in cell.split(","):
        m = re.fullmatch(r"\s*(\d+)(?:\s+to\s+(\d+))?\s*", part)
        if not m:
            return None
        out += range(int(m.group(1)), int(m.group(2) or m.group(1)) + 1)
    return out


def rule_of(data, lang):
    """The plural form of any whole number below 1,000 and of the larger ones that were read. What CLDR decides by the last two digits holds for 200 to 999 too."""
    known = dict(zip(TRIED, (NAMES[c] for c in data["languages"][lang]["plural"])))
    return lambda n: known.get(n) or (known[100 + n % 100] if n < 1000 else None)


def compare(data, packs):
    bad, seen = [], 0
    say = lambda ok, text: bad.append(text) if not ok else None
    for lang, now in data["languages"].items():
        cats = lambda table: " ".join(sorted(table.get(lang, {"?"}) | {"other"} | ({"many"} if table is qa.CARDINAL and lang in qa.MANY_OPTIONAL else set())))
        say(cats(qa.CARDINAL) == now["cardinal"], "%s: qa_check.py has the plural forms %s, CLDR %s" % (lang, cats(qa.CARDINAL), now["cardinal"]))
        say(cats(qa.ORDINAL) == now["ordinal"], "%s: qa_check.py has the ordinal forms %s, CLDR %s" % (lang, cats(qa.ORDINAL), now["ordinal"]))
        comma = now["decimal"] == ","
        say(comma == (lang in qa.DECIMAL_COMMA) and comma != (lang in qa.DECIMAL_POINT), "%s: the decimal sign is %s in CLDR" % (lang, now["decimal"]))
        names, rule = lf.WHOLE.get(lang, (["other"], "0"))
        f = lf.c_rule(rule)
        wrong = [n for n, c in zip(TRIED, now["plural"]) if names[f(n)] != NAMES[c]]
        say(lang in lf.WHOLE and not wrong, "%s: l10n_files.py takes another form than CLDR for %s" % (lang, wrong[:5]))
        seen += 4
    for lang in sorted(set(qa.CARDINAL) - set(data["languages"])):
        bad.append("%s is not in cldr.json: read CLDR anew (--command)" % lang)
    for tag, text in sorted(packs.items()):
        if tag not in data["packs"]:
            bad.append("%s is not in cldr.json: read CLDR anew (--command)" % tag)
            continue
        for what, sample in data["packs"][tag].items():
            seen += 1
            say((tag, what) in ELSEWHERE or plain(sample) in plain(text), "%s: the pack does not show the %s as CLDR writes it: %s" % (tag, what, plain(sample)))
        of, head = rule_of(data, tag.split("-")[0]), None
        for row in text.split("\n"):
            cells = [c.strip() for c in row.strip().strip("|").split("|")] if row.startswith("|") else []
            if not cells:
                head = None
            elif cells[0] == "Branch" and "Numbers" in cells:
                head = cells.index("Numbers")
            elif head is not None and cells[0] in NAMES.values() and re.match(r"\d", cells[head]):
                given = numbers(cells[head])
                seen += 1
                wrong = [n for n in given or [] if of(n) != cells[0]]
                say(given is not None and not wrong, "%s: the table puts %s under %s, CLDR under %s" % (tag, wrong[:5] if given else cells[head], cells[0], sorted({str(of(n)) for n in wrong})))
    return bad, seen


def main():
    packs = {p.stem: p.read_text(encoding="utf-8") for p in (SRC / "refs/locales").glob("*.md") if p.stem != "_template"}
    if "--command" in sys.argv:
        print('node evals/language/cldr.js "%s" "%s" > evals/language/cldr.json' % (" ".join(sorted(qa.CARDINAL)), " ".join(sorted(packs))))
        return 0
    data = json.loads((ROOT / "evals/language/cldr.json").read_text(encoding="utf-8"))
    bad, seen = compare(data, packs)
    # the check itself: a fault put in on purpose has to be found
    plant = dict(packs, **{"ar-SA": packs["ar-SA"].replace("| many | 11 to 99,", "| many | 11 to 103,"), "de-DE": packs["de-DE"].replace("1.234.567,5", "1,234,567.5")})
    found = [x for x in compare(data, plant)[0] if x not in bad]
    if len(found) != 2 or not any("103" in x for x in found):
        bad.append("the check does not find the two faults that were planted: %s" % found)
    for x in bad:
        print("FAIL  " + x)
    print("%d comparisons with CLDR %s, 2 planted faults: %s" % (seen, data["cldr"], "ALL PASSED" if not bad else "%d FAILURES" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
