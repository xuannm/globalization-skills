#!/usr/bin/env python3
"""Prepare the profile of a language for a project: what a standard says, what is only assumed, what is open. Standard library only; uses the
CLDR data of the package `babel` when it is there, and says so.

  python l10n_locale.py profile th-TH --out profile.csv        rows for the sheet Languages of the project
  python l10n_locale.py samples th-TH --out samples.csv        numbers, dates, plurals to try in the product
  python l10n_locale.py matrix readiness.json --out matrix.csv   readiness by market and language, from evidence only

Basis of a row: STANDARD (from CLDR), OPEN (nobody has said it). Proposals of an assistant are added by hand as PROPOSED, brand and market rules
come from the project. A profile made here is GENERATED. PROVISIONAL, AI_REVIEWED, VALIDATED and PROJECT_APPROVED need their evidence, see
references/globalization-readiness.md. A missing profile stops no draft.
"""
import csv, datetime, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
try:
    import babel
    import babel.dates, babel.numbers, babel.units
except ImportError:
    babel = None

ASK = ("Form of address and pronouns", "Formality in errors and warnings", "Capitals in titles and buttons", "Quotation marks and spaces before marks", "Abbreviations that people know", "Words of the field that stay in English", "Names, order and politeness", "Longest texts against the source", "Font for all signs, line height")
COLUMNS = ("market", "locale", "linguistic", "terminology", "formatting", "cultural", "visual", "technical", "domain")
ONE_FORM = {"vi": "newer CLDR data lists `one` as well; Vietnamese words do not change with the number, and `other` covers every number"}
STATES = ("not started", "in work", "done", "blocked", "not needed")


def tag(name):
    t = pb.locale_of(name) or name.replace("_", "-")
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Z][a-z]{3})?(-([A-Z]{2}|\d{3}))?", t):
        raise ValueError("%s is no language tag such as th-TH" % name)
    return t


def cldr(t):
    if not babel:
        return None
    try:
        return babel.Locale.parse(t.replace("-", "_"))
    except (babel.UnknownLocaleError, ValueError):
        return None


def plural_form(x, n):
    """The plural form of a number, as the other scripts here count them: a language in ONE_FORM has `other` alone."""
    return "other" if x.language in ONE_FORM else x.plural_form(n)


def profile(t):
    x, out = cldr(t), []
    add = lambda rule, value, basis, source="": out.append({"Locale": t, "Rule": rule, "Value": value, "Status": "DRAFT", "Evidence": source, "Note": basis})
    if x:
        src = "CLDR, through babel %s" % babel.__version__
        n = x.number_symbols.get("latn", x.number_symbols)
        add("Name", x.get_display_name("en"), "STANDARD", src)
        add("Direction", "rtl" if x.text_direction == "rtl" else "ltr", "STANDARD", src)
        add("Decimal sign", n.get("decimal", ""), "STANDARD", src)
        add("Group sign", repr(n.get("group", "")) if n.get("group", "").strip() == "" else n["group"], "STANDARD", src)
        add("Percent", babel.numbers.format_percent(0.25, locale=x), "STANDARD", src)
        add("Short date", x.date_formats["short"].pattern, "STANDARD", src)
        add("Medium date", x.date_formats["medium"].pattern, "STANDARD", src)
        add("Short time", x.time_formats["short"].pattern, "STANDARD", src)
        add("First day of the week", x.days["format"]["wide"][x.first_week_day], "STANDARD", src)
        more = x.plural_form.tags - {"other"}
        if x.language in ONE_FORM and more:
            add("Plural forms", "other", "STANDARD, except: " + ONE_FORM[x.language], src)
        else:
            add("Plural forms", " ".join(sorted(more | {"other"})), "STANDARD", src)
        if x.territory:
            c = babel.numbers.get_territory_currencies(x.territory)
            add("Currency of the region", " ".join(c), "STANDARD, says nothing about the price list", src)
            add("Units", babel.units.get_unit_name("length-kilometer", locale=x) or "", "STANDARD name; which system is used is a decision", src)
    else:
        for r in ("Direction", "Decimal sign", "Group sign", "Short date", "Short time", "Plural forms"):
            add(r, "", "OPEN: %s. Take it from cldr.unicode.org and write the version into Evidence" % ("babel is not installed here" if not babel else "not in this CLDR data"))
    for r in ASK:
        add(r, "", "OPEN: for somebody who knows the language, or the guide of the project")
    if "-" not in t:
        add("Region", "", "OPEN: without a region, formats and law differ. Ask only if it changes the text")
    return out


def samples(t):
    x = cldr(t)
    if not x:
        raise ValueError("no CLDR data for %s here: the samples cannot be made" % t)
    d = datetime.datetime(2027, 3, 4, 17, 5)
    N, D = babel.numbers, babel.dates
    out = [("number", "1234567.891", N.format_decimal(1234567.891, locale=x)), ("small number", "0.5", N.format_decimal(0.5, locale=x)), ("negative", "-12.3", N.format_decimal(-12.3, locale=x)), ("percent", "0.25", N.format_percent(0.25, locale=x)),
           ("date", "2027-03-04", D.format_date(d, "short", x)), ("long date", "2027-03-04", D.format_date(d, "long", x)), ("time", "17:05", D.format_time(d, "short", locale=x))]
    if x.territory and N.get_territory_currencies(x.territory):
        c = N.get_territory_currencies(x.territory)[0]
        out.append(("money", "1234.5 " + c, N.format_currency(1234.5, c, locale=x)))
    seen = {}
    for n in list(range(0, 130)) + [200, 1000, 1000000]:
        seen.setdefault(plural_form(x, n), []).append(n)
    out += [("plural " + f, ", ".join(map(str, v[:4])), "the text for the form " + f) for f, v in sorted(seen.items())]
    return [{"Locale": t, "What": a, "Given": b, "Expected": c} for a, b, c in out]


def matrix(data):
    """Rows for each market and language. A state counts only with evidence; otherwise it is 'not shown'."""
    out = []
    for r in data["rows"]:
        row, open_, proof = {"Market": r["market"], "Locale": tag(r["locale"])}, list(r.get("open", [])), []
        for c in COLUMNS[2:]:
            v = r.get(c) or {}
            s = v.get("state", "not started")
            if s not in STATES:
                raise ValueError("%s, %s: %s is not one of %s" % (r["locale"], c, s, ", ".join(STATES)))
            if s == "done" and not v.get("evidence"):
                s = "not shown"
                open_.append("%s is called done, without evidence" % c)
            if s == "done" and c in ("cultural", "domain") and v.get("by", "").upper() in ("", "AI"):
                s = "in work"
                open_.append("%s: checked by AI only, a person of the market or field is needed" % c)
            row[c.title()] = s
            if v.get("evidence"):
                proof.append("%s: %s" % (c, v["evidence"]))
        left = [c for c in COLUMNS[2:] if row[c.title()] not in ("done", "not needed")]
        stop = [c for c in left if row[c.title()] == "blocked"]
        row.update({"Open_Issues": "; ".join(open_), "Evidence": "; ".join(proof), "Next": r.get("next") or ("clear: " + ", ".join(stop) if stop else "next: " + left[0] if left else "for the people who release to decide")})
        out.append(row)
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) < 4 or argv[0] not in ("profile", "samples", "matrix") or "--out" not in argv:
            print(__doc__)
            return 2
        rows = matrix(json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))) if argv[0] == "matrix" else {"profile": profile, "samples": samples}[argv[0]](tag(argv[1]))
        with open(argv[argv.index("--out") + 1], "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows({k: pb.safe(v) for k, v in r.items()} for r in rows)
        if argv[0] == "profile":
            print("%s: %d rows from CLDR, %d open. State: GENERATED" % (tag(argv[1]), sum(r["Note"].startswith("STANDARD") for r in rows), sum(r["Note"].startswith("OPEN") for r in rows)))
        else:
            print("%d rows written" % len(rows))
        return 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
