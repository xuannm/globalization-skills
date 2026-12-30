#!/usr/bin/env python3
"""Tests of l10n_market.py and store_check.py: the table of the project goes before what is shipped, any market can be added, nothing is called done without proof."""
import contextlib, csv, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_market as lm
import store_check as sc

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:700])


def book(*rows, heads=lm.HEADS + ["Locked"]):
    p = TMP / ("m%d.csv" % len(list(TMP.iterdir())))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, heads)
        w.writeheader()
        w.writerows(rows)
    return str(p)


R = lambda market, rule="", value="", **m: dict(Market=market, Rule=rule, Value=value, **m)
M = lambda *rows: lm.Markets(book(*rows))


def run(module, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main([str(x) for x in a])
    return code, out.getvalue()


value = lambda m, market, rule, locale="": m.holds(market, locale)[0].get(rule, {}).get("value")
plain = lm.Markets()
case("every country can be shown, none is left out of the list", all(plain.holds(c)[0] for c in plain.data["countries"]) and len(plain.data["countries"]) > 240)
case("facts of the standard", (value(plain, "US", "temperature"), value(plain, "SA", "weekend"), value(plain, "IN", "weekend"), value(plain, "VN", "currency")) == ("fahrenheit", "fri-sat", "sun", "VND"))
case("where the standard has no entry of its own for a weekend, an official source goes before it", [value(plain, c, "weekend") for c in ("BD", "MV", "DJ", "PS", "BN", "VN")] == ["fri-sat"] * 4 + ["fri, sun", "sat-sun"], [value(plain, c, "weekend") for c in ("BD", "MV", "DJ", "PS", "BN", "VN")])
fixed = plain.data.get("corrections", [])
case("each correction is in the table of countries, has a source and a day, and is not called CLDR", fixed and all(plain.data["countries"][x["market"]][x["rule"]] == x["value"] and x["source"].startswith("https://") and x["read"] and x["source"] in plain.holds(x["market"])[0][x["rule"]]["from"] for x in fixed))
case("no market is in use without a table", plain.used() == [])
case("names, codes and short names", [plain.expand(x) for x in ("de", "Germany", "UK", "Viet Nam")] == [["DE"], ["DE"], ["GB"], ["VN"]])
case("notes of a group reach its members only", any("GDPR" in x["text"] for x in plain.holds("FR")[3]) and not plain.holds("CH")[3])
case("each note has a source and a day", all(x["source"].startswith("https://") and x["read"] for x in plain.data["notes"]))
m = M(R("*", "Clock", "24 hours"), R("European Union", "Clock", "x"), R("DE", "Clock", "y"), R("DE", "Clock", "z", Locale="de-DE"))
case("the nearer line wins: all, group, country, language", (value(m, "US", "clock"), value(m, "FR", "clock"), value(m, "DE", "clock"), value(m, "DE", "clock", "de-DE")) == ("24 hours", "x", "y", "z"))
case("what went before is still named", m.holds("DE")[0]["clock"]["over"] == "24 hours")
m = M(R("DE", "Clock", "a"), R("DE", "time", "b"))
case("two lines for one thing need a decision", m.holds("DE")[1] and value(m, "DE", "clock") == "", m.holds("DE")[1])
m = M(R("*", "Clock", "a", Locked="yes"), R("DE", "Clock", "b"))
case("a locked line does not give way in silence", value(m, "DE", "clock") == "a" and m.holds("DE")[1])
m = M(R("DE", "Clock", "a", Status="PROPOSED"), R("DE", "Currency", ""), R("DE", "Paper", "A5", Status="REJECTED"))
case("proposed, empty and rejected lines do not hold", (value(m, "DE", "clock"), value(m, "DE", "currency"), value(m, "DE", "paper")) == ("24 hours", "EUR", "A4"))
m = M(R("Quebec", "Based on", "CA", Enabled="yes"), R("Quebec", "Languages", "fr-CA"), R("CA", "Clock", "c"))
case("a market of your own stands on a country", (value(m, "Quebec", "languages"), value(m, "Quebec", "currency"), value(m, "Quebec", "clock")) == ("fr-CA", "CAD", "c") and m.used() == ["Quebec"], m.used())
m = M(R("North", "Includes", "SE, Norway, Quebec", Enabled="yes"), R("Quebec", "Based on", "CA"), R("NO", Enabled="no"), R("North", "Greeting", "hej"))
case("a group of your own, one country left out", m.used() == ["Quebec", "SE"] and value(m, "SE", "greeting") == "hej", (m.used(), m.faults))
m = M(R("Southeast Asia", "Includes", "VN, TH", Enabled="yes"))
case("a shipped group made anew by the project", m.used() == ["TH", "VN"], m.used())
m = M(R("European Union", "Greeting", "x"), R("DE", Enabled="yes"))
case("a rule for a group does not open its countries", m.used() == ["DE"] and value(m, "DE", "greeting") == "x", m.used())
case("a table without Enabled: the countries it names", M(R("DE", "Greeting", "x"), R("FR", "Greeting", "y")).used() == ["DE", "FR"])
case("a name nobody knows is reported, the rest goes on", (lambda x: x.faults and x.used() == ["DE"])(M(R("Atlantis", "Clock", "x", Enabled="yes"), R("DE", Enabled="yes"))))
case("a country cannot be turned into another", M(R("DE", "Based on", "FR")).faults and M(R("DE", "Includes", "FR")).faults)

state = lambda m, market, topic: next(x["State"] for x in m.ready(market)[0] if x["Topic"] == topic)
m = M(R("*", "Topic: field", "not needed", Note="no regulated field"), R("*", "Topic: dealers", "open"), R("DE", "Topic: formats", "done", Evidence="run 4", Enabled="yes"), R("DE", "Topic: store", "done"),
      R("DE", "Topic: privacy", "done", Evidence="mail", Reviewer="Claude"), R("DE", "Topic: names", "done", Evidence="search", Reviewer="Mia"), R("DE", "Topic: access", "not needed"), R("DE", "Topic: support", "fine"))
case("states: with proof, without, by an assistant, by a person", [state(m, "DE", t) for t in ("formats", "store", "privacy", "names")] == ["done", "not shown", "in work", "done"])
case("not needed wants a reason, a word of no state is open", [state(m, "DE", t) for t in ("field", "access", "support", "payment")] == ["not needed", "open", "open", "open"])
case("a topic of your own is asked for", state(m, "DE", "dealers") == "open")

out = TMP / "new.csv"
code, said = run(lm, "start", "European Union, SA, Quebec=CA", "--out", out)
case("start writes a table that can be read", code == 0 and len(lm.Markets(str(out)).used()) == 29, said)
case("start does not overwrite", run(lm, "start", "DE", "--out", out)[0] == 2)
case("start refuses a name nobody knows", run(lm, "start", "Atlantis", "--out", TMP / "x.csv")[0] == 2 and not (TMP / "x.csv").exists())
one = book(R("DE", "Greeting", "x", Enabled="yes", Locked="yes", Evidence="p. 3"))
code, said = run(lm, "add", one, "DE, IN", "--out", TMP / "more.xlsx")
m = lm.Markets(str(TMP / "more.xlsx"))
case("add keeps every line, also in Excel", code == 0 and m.used() == ["DE", "IN"] and m.holds("DE")[0]["greeting"]["evidence"] == "p. 3" and any(r.get("Locked") or r["_extra"].get("Locked") for r in m.rows), said)
case("check: exit codes", (run(lm, "check", one)[0], run(lm, "check", book(R("Atlantis", "Clock", "x")))[0]) == (0, 1))
case("ready is never called ready by the script", "for the people who release to decide" in run(lm, "ready", book(R("DE", Enabled="yes"), *[R("DE", "Topic: " + t, "done", Evidence="e", Reviewer="Mia") for t in plain.data["topics"]]))[1])
case("compare shows only what differs", (lambda s: "temperature" in s and "\nmeasures " not in s.split("US")[0])(run(lm, "compare", "DE", "US")[1]))
case("compare: a table for a spreadsheet", run(lm, "compare", "DE", "US", "--out", TMP / "c.csv")[0] == 0 and (TMP / "c.csv").read_text(encoding="utf-8-sig").startswith("Rule,DE,US"))

known = sc.limits()
L = lambda f, l, t, s="App Store": {"store": s, "field": f, "locale": l, "text": t}
found = lambda *rows, **k: [(x["Severity"], x["Locale"]) for x in sc.check(list(rows), k.pop("known", known), **k)]
case("store: thirty letters fit, one more does not", found(L("Name", "de", "x" * 30)) == [] and found(L("Title", "de", "x" * 31)) == [("FAIL", "de")])
case("store: keywords are counted in bytes", found(L("Keywords", "en", "a" * 100)) == [] and found(L("Keywords", "hi", "क" * 34)) == [("FAIL", "hi")])
case("store: a missing language", found(L("Subtitle", "en-US", "Ride"), locales=["en-US", "th-TH"]) == [("FAIL", "th-TH")])
case("store: not translated", found(L("Subtitle", "en-US", "Ride"), L("Subtitle", "de-DE", "Ride"), source="en-US") == [("REVIEW", "de-DE")])
case("store: one nobody knows is not passed", found(L("Name", "de", "x", "Other store")) == [("NOT_CHECKED", "de")])
(TMP / "own.json").write_text(json.dumps({"stores": {"Other store": {"fields": {"name": {"max": 5}}}, "App Store": {"fields": {"name": {"max": 40}}}}}), encoding="utf-8")
mine = sc.limits(str(TMP / "own.json"))
case("store: limits of the project go first, the others stay", found(L("Name", "de", "x" * 6, "Other store"), known=mine) == [("FAIL", "de")] and found(L("Name", "de", "x" * 40), known=mine) == [] and found(L("Subtitle", "de", "x" * 31), known=mine) == [("FAIL", "de")])

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
