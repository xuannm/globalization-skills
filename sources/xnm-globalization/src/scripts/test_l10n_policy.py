#!/usr/bin/env python3
"""Tests of l10n_policy.py: classes with their reason, parts that stay, contradictions, and translations held against the policy."""
import contextlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_policy as lp

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:600])


R = lambda **k: dict({"_at": "Policy!2", "_scope": "project", "_priority": "", "_kind": "policy", "Status": "APPROVED"}, **k)
T = lambda **k: dict({"_at": "Terms!2", "_scope": "project", "_priority": "", "_kind": "terms", "Status": "APPROVED"}, **k)
row = lambda text, **k: dict({"Key": "k", "Source_Text": text}, **k)
D = lambda text, rules=(), terms=(), **k: lp.decide(row(text, **k), rules, terms)

# ---- classes without any help of the project
for text, more, want in (
        ("Save your changes", {}, "TRANSLATE"), ("Do not open the lid", {"Risk": "3"}, "TRANSLATE"), ("%1$s", {}, "PLACEHOLDER"), ("{count}", {}, "PLACEHOLDER"), ("<b>%d</b>", {}, "PLACEHOLDER"), ("ERR_1042", {}, "TECHNICAL_IDENTIFIER"),
        ("https://example.org/help", {}, "TECHNICAL_IDENTIFIER"), ("help@example.org", {}, "TECHNICAL_IDENTIFIER"), ("v2.4.1", {}, "TECHNICAL_IDENTIFIER"), ("@string/ok", {}, "RESOURCE_KEY"), ("home.title", {"Key": "home.title"}, "RESOURCE_KEY"),
        ("120 km/h", {}, "LOCALE_FORMAT"), ("1,234.50", {}, "LOCALE_FORMAT"), ("22:30", {}, "LOCALE_FORMAT"), ("–", {}, "DO_NOT_TRANSLATE"), ("", {}, "DO_NOT_TRANSLATE"), ("ECO", {}, "AMBIGUOUS"), ("Charge", {}, "NEEDS_CONTEXT"), ("Charge", {"Role": "button"}, "TRANSLATE"),
        ("Tools for everybody", {"Content_Type": "slogan"}, "TRANSCREATE"), ("See https://example.org for help", {}, "PARTIAL_TRANSLATION"), ("Error ERR_1042 while saving", {}, "PARTIAL_TRANSLATION"), ("Hello {name", {}, "NEEDS_REVIEW")):
    d = D(text, **more)
    case("%r is %s, with a reason" % (text, want), d["Policy"] == want and d["Reason"], (d["Policy"], d["Reason"]))
case("risk is kept apart from the class", D("Do not open the lid", Risk="3")["Risk"] == "3" and D("Do not open the lid", Risk="3")["State"] == "READY")

# ---- the project decides
case("a locked text stays", D("Air Boost", [R(Policy="LOCKED", Source="Air Boost", Locked="yes")])["Target"] == "Air Boost")
case("a rule for one code goes before a rule for the words", D("Air Boost", [R(Policy="DO_NOT_TRANSLATE", Source="Air Boost"), R(Policy="TRANSLATE", String_ID="k")])["Policy"] == "TRANSLATE")
d = D("Turn on Air Boost now", [R(Policy="PRODUCT_NAME", Source="Air Boost")])
case("a locked part inside a sentence", d["Policy"] == "PARTIAL_TRANSLATION" and d["Protected"] == ["Air Boost"], d)
case("part of a longer word is no locked part", D("Air Boosters are cheap", [R(Policy="PRODUCT_NAME", Source="Air Boost")])["Policy"] == "TRANSLATE")
case("a name from the glossary is a name of its kind", D("Toolbox", terms=[T(Source="Toolbox", Do_Not_Translate="yes", Domain="brand")])["Policy"] == "BRAND_NAME" and D("Toolbox", terms=[T(Source="Toolbox", Do_Not_Translate="yes", Definition="Product of ours")])["Policy"] == "PRODUCT_NAME")
case("binding words", D("Open the loan", terms=[T(Source="loan", Target="Ausleihe", Binding="mandatory")])["Policy"] == "TERMINOLOGY_CONTROLLED")
case("another script on request of the project only", D("Marta Kovač", [R(Policy="TRANSLITERATE", String_ID="k")])["Policy"] == "TRANSLITERATE")
case("a rule holds only where its context fits", D("Return", [R(Policy="DO_NOT_TRANSLATE", Source="Return", Context="keyboard")], Role="button")["Policy"] == "TRANSLATE" and D("Return", [R(Policy="DO_NOT_TRANSLATE", Source="Return", Context="keyboard")], Context="keyboard key")["Policy"] == "DO_NOT_TRANSLATE")
case("a policy nobody knows is not guessed", D("Hello you", [R(Policy="maybe", String_ID="k")])["State"] == "CONFLICT")

# ---- parts
S = lambda text, *w: [(f["text"], f["kind"]) for f in lp.spans(text, w)[0]]
case("named variable, percent sign after it, second variable", [x for x, k in S("Charge to {target_percent}% before {departure_time}.") if k == "placeholder"] == ["{target_percent}", "{departure_time}"], S("Charge to {target_percent}% before {departure_time}."))
case("the frame of a plural stays, its sentences do not", "file" not in " ".join(x for x, k in S("{n, plural, one {# file} other {# files in {place}}}")) and "{place}" in [x for x, k in S("{n, plural, one {# file} other {# files in {place}}}")], S("{n, plural, one {# file} other {# files in {place}}}"))
case("quoted braces are text", not [k for x, k in S("Write '{'name'}' here") if k == "placeholder"], S("Write '{'name'}' here"))
case("the address of a link stays, its words do not", S("Read [the guide](https://example.org/a)") == [("https://example.org/a", "url")], S("Read [the guide](https://example.org/a)"))
case("a sign is not a variable because it is a sign", S("Save 50% today & tomorrow (free)") == [("50%", "measure")], S("Save 50% today & tomorrow (free)"))
case("100 % sure: no variable", not [k for x, k in S("100% sure") if k == "placeholder"], S("100% sure"))
case("a variable inside of a tag is inside", [f["inside"] for f in lp.spans('<a href="{url}">Open</a>')[0] if f["text"] == "{url}"] == ['<a href="{url}">'], lp.spans('<a href="{url}">Open</a>')[0])
d = D("Use Air Boost Pro Max", [R(Policy="LOCKED", Source="Air Boost Pro"), R(Policy="LOCKED", Source="Pro Max")])
case("two locked parts that overlap are a question", d["State"] == "CONFLICT" and "overlap" in d["Conflict"][0], d["Conflict"])
case("a locked part inside a longer locked part is no question", D("Use Air Boost Pro", [R(Policy="LOCKED", Source="Air Boost Pro"), R(Policy="LOCKED", Source="Air Boost")])["State"] == "READY")
case("a note for translators inside the text stays", S("Press [dnt]Ctrl S[/dnt] now") == [("[dnt]Ctrl S[/dnt]", "annotation")], S("Press [dnt]Ctrl S[/dnt] now"))
case("limits and signs are seen", ("≤", "operator") in S("If the pressure is ≤ 2 bar, stop") and ("-5 °C", "measure") in S("Below -5 °C"), S("Below -5 °C"))
case("a text in two scripts", D("接続 ToolBox に", [R(Policy="BRAND_NAME", Source="ToolBox")])["Protected"] == ["ToolBox"])

# ---- contradictions
d = D("Air Boost", [R(Policy="DO_NOT_TRANSLATE", Source="Air Boost")], [T(Source="Air Boost", Target="Luftschub", Binding="mandatory")])
case("keep it, says the policy; translate it, says the glossary", d["State"] == "CONFLICT" and "Luftschub" in d["Conflict"][0] and not d["Target"], d)
d = D("Start Air Boost", [R(Policy="LOCKED", Source="Air Boost")], [T(Source="Air Boost", Target="Luftschub")])
case("the same for a part of a sentence", d["State"] == "CONFLICT", d)
case("translate it, says the policy; keep it, says the glossary", D("Air Boost", [R(Policy="TRANSLATE", String_ID="k")], [T(Source="Air Boost", Do_Not_Translate="yes")])["State"] == "CONFLICT")
case("two policies of the same weight", D("Go", [R(Policy="TRANSLATE", String_ID="k"), R(Policy="LOCKED", String_ID="k", _at="Policy!3")])["State"] == "CONFLICT")
case("a wider rule that is locked is not overridden in silence", D("Go", [R(Policy="TRANSLATE", String_ID="k"), R(Policy="DO_NOT_TRANSLATE", Source="Go", _scope="brand", Locked="yes")])["State"] == "CONFLICT")
case("an earlier translation of what is locked now", "Luftschub" in lp.reassess(D("Air Boost", [R(Policy="LOCKED", Source="Air Boost")]), "Luftschub") and not lp.reassess(D("Air Boost", [R(Policy="LOCKED", Source="Air Boost")]), "Air Boost"))
case("an earlier sentence that translated the name", "Air Boost" in lp.reassess(D("Start Air Boost", [R(Policy="LOCKED", Source="Air Boost")]), "Luftschub starten"))

# ---- translations against the policy
F = lambda text, target, rules=(), loc="de-DE": [s for l, s in lp.verify(D(text, rules, Role="x"), target, loc) if l == "FAIL"]
case("a name that was translated", F("Turn on Air Boost", "Luftschub einschalten", [R(Policy="PRODUCT_NAME", Source="Air Boost")]))
case("a name that stayed", not F("Turn on Air Boost", "Air Boost einschalten", [R(Policy="PRODUCT_NAME", Source="Air Boost")]))
case("a variable that is gone, one that was translated", F("Hello {name}", "Hallo") and F("Hello {name}", "Hallo {Name}"))
case("numbered variables may change places, others may not", not F("%1$s of %2$d", "%2$d von %1$s") and F("%s of %d", "%d von %s"), (F("%1$s of %2$d", "%2$d von %1$s"), F("%s of %d", "%d von %s")))
case("named variables may change places", not F("{a} before {b}", "{b} nach {a}"))
case("an address that was changed", F("See https://example.org/en", "Siehe https://example.org/de"))
case("the form of a number follows the language, its value does not change", not F("1,234.50", "1.234,50") and F("1,234.50", "1.234,55"), (F("1,234.50", "1.234,50"), F("1,234.50", "1.234,55")))
case("a code that was changed", F("ERR_1042", "FEHLER_1042"))
case("nothing translated counts while the policy is open", F("Go", "Los", [R(Policy="TRANSLATE", String_ID="k"), R(Policy="LOCKED", String_ID="k")]))

# ---- with the files of a project
lp.pb.write_book(TMP / "P.xlsx", [{"name": "Project", "rows": [["Field", "Value"], ["Source locale", "en-GB"]], "head": 1}, {"name": "Translation policy", "head": 1, "rows": [["Policy", "String ID", "Source text", "Protected spans", "Reason", "Owner", "Status", "Locked", "Locale"], ["do not translate", "", "Air Boost", "", "Name of a function", "Invented Person", "Approved", "yes", ""], ["TRANSLITERATE", "u.name", "", "", "Name of a person", "", "Approved", "", "ja-JP"]]},
                                 {"name": "Terms", "head": 1, "rows": [["Source", "de-DE", "Binding"], ["Boost level", "Schubstufe", "mandatory"]]}])
lp.put(TMP / "s.csv", [dict(Key="a", Source_Text="Air Boost"), dict(Key="b", Source_Text="Start Air Boost"), dict(Key="u.name", Source_Text="Marta Example"), dict(Key="d", Source_Text="Boost level: {n}")], ["Key", "Source_Text"])
lp.put(TMP / "m.csv", [dict(Key="a", Locale="de-DE", Target="Luftschub"), dict(Key="b", Locale="de-DE", Target="Air Boost starten")], ["Key", "Locale", "Target"])
with contextlib.redirect_stdout(io.StringIO()):
    code = lp.main(["classify", str(TMP / "s.csv"), "--project", str(TMP / "P.xlsx"), "--locale", "de-DE,ja-JP", "--memory", str(TMP / "m.csv"), "--out", str(TMP / "p.csv")])
    lp.put(TMP / "t.csv", [dict(Key="a", Locale="de-DE", Target="Luftschub"), dict(Key="d", Locale="de-DE", Target="Schubstufe: {n}")], ["Key", "Locale", "Target"])
    code2 = lp.main(["check", str(TMP / "t.csv"), str(TMP / "p.csv")])
p = {(r["Key"], r["Locale"]): r for r in lp.rows_of(TMP / "p.csv")}
case("the sheet of the project is read, with the words people write", p["a", "ja-JP"]["Policy"] == "DO_NOT_TRANSLATE" and p["a", "ja-JP"]["Decided_By"].startswith("Translation policy!2"), p["a", "ja-JP"])
case("a rule for one language does not reach the other", p["u.name", "ja-JP"]["Policy"] == "TRANSLITERATE" and p["u.name", "de-DE"]["Policy"] == "TRANSLATE", p["u.name", "de-DE"])
case("the glossary binds in its language", p["d", "de-DE"]["Policy"] == "TERMINOLOGY_CONTROLLED" and p["d", "ja-JP"]["Policy"] == "TRANSLATE")
case("the earlier translation is to be looked at again, and the run says so", code == 1 and p["a", "de-DE"]["State"] == "REASSESS" and p["b", "de-DE"]["State"] == "READY", p["a", "de-DE"])
case("the check of the tables finds it as well", code2 == 1)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
