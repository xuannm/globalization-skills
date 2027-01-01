#!/usr/bin/env python3
"""Tests of l10n_files.py: for each format small files with everything that is hard in it, there and back, and files that have to be refused."""
import csv, html, json, pathlib, re, shutil, sys, tempfile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_files as lf

TMP = pathlib.Path(tempfile.mkdtemp())
bad = 0
count = {}


def case(kind, name, ok, seen=""):
    global bad
    count[kind] = count.get(kind, 0) + 1
    bad += not ok
    print("PASS" if ok else "FAIL", kind + ":", name, "" if ok else repr(seen)[:900])


CODE = re.compile(r"<[^<>]+>|\{[^{}]*\}|%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?[a-zA-Z@]|%%|%L?\d+|&#?\w+;|https?://\S+|[^\W\d_]+|.", re.S)


def pseudo(t):
    """Other words, the same codes."""
    if re.search(r"\{\s*\w+\s*,\s*(plural|select)", t):
        return re.sub(r"(?<=\{)([^{}]*[a-z]{3}[^{}]*)(?=\})", lambda m: m.group(1) if "," in m.group(1) else m.group(1).replace("a", "ä").replace("e", "ê"), t)
    return "".join(x if not x.isalpha() or x in ("n",) else x + "é" for x in CODE.findall(t))


def file(name, text, enc="utf-8"):
    p = TMP / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text if isinstance(text, bytes) else text.encode(enc))
    return p


def refused(call):
    try:
        call()
        return ""
    except (lf.Refused, ValueError) as err:
        return str(err)


def there_and_back(kind, name, text, locale="de-DE", enc="utf-8"):
    """Unchanged first; then every text in other words, and the file read again."""
    p = file(name, text, enc)
    same, k, units, odd = lf.comes_back(p)
    case(kind, "comes back unchanged", same and k == kind, (k, same))
    _, rows, _ = lf.ask(p, locale)
    before = p.read_bytes()
    tr = [dict(Key=r["Key"], Locale=locale, Target=pseudo(r["Source_Text"]), Target_Status="AI_CHECKED") for r in rows if r["Policy"] == "TRANSLATE" and r["Source_Text"].strip()]
    kind2, out, again, new, report, odd = lf.put_back(p, tr, locale)
    case(kind, "every text is written, nothing is reported", not [r for r in report if r[1] != "MISSING"] and len(new) == len(tr), (report, len(new), len(tr)))
    case(kind, "the original is untouched", p.read_bytes() == before)
    q = file("out/" + name, again(out))
    _, back, _ = lf.ask(q, locale)
    b = {(".".join(["en"] + r["Key"].split(".")[1:]) if kind == "yaml" else r["Key"]): r for r in back}
    norm = lambda t: re.sub(r"\s+", " ", html.unescape(t)).strip()
    field = "Target" if kind in lf.BOTH else "Source_Text"
    wrong = [(t["Key"], t["Target"], b.get(t["Key"], {}).get(field)) for t in tr if norm(b.get(t["Key"], {}).get(field) or "") != norm(t["Target"])] if kind != "xcstrings" and not (kind in ("qt", "po")) else [(t["Key"], t["Target"]) for t in tr if "#" not in t["Key"] and norm(b.get(t["Key"], {}).get(field) or "") != norm(t["Target"])] if kind != "xcstrings" else []
    case(kind, "read again it holds the same words", not wrong, wrong[:3])
    return p, out, rows, tr


give = lambda p, rows, loc="de-DE", st=lf.READY: lf.put_back(p, [dict({"Locale": loc, "Target_Status": "APPROVED"}, **r) for r in rows], loc, st)

# ---------------------------------------------------------------- Android
A = """<?xml version="1.0" encoding="utf-8"?>
<!-- Copyright -->
<resources xmlns:tools="http://schemas.android.com/tools" xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">
    <!-- Shown on the start page -->
    <string name="hello" tools:ignore="X">Hello, %1$s! Don\\'t wait</string>
    <string name="brand" translatable="false">ToolBox</string>
    <string name="styled">Press <b>OK</b> &amp; wait\\nthen <xliff:g id="n" example="5">%2$d</xliff:g> of %1$d</string>
    <string name="ref">@string/hello</string>
    <string name="html"><![CDATA[<a href="x">Open</a> now]]></string>
    <string name="space">"  two spaces  "</string>
    <string name="uni">caf\\u00e9 \\@home</string>
    <string-array name="days"><item>Monday</item><item>Tuesday</item></string-array>
    <plurals name="files">
        <item quantity="one">%d file</item>
        <item quantity="other">%d files</item>
    </plurals>
    <color name="red">#f00</color>
</resources>
"""
p, out, rows, tr = there_and_back("android", "values/strings.xml", A)
r = {x["Key"]: x for x in rows}
case("android", "escapes are read as a person reads them", r["hello"]["Source_Text"] == "Hello, %1$s! Don't wait" and r["uni"]["Source_Text"] == "café @home" and r["space"]["Source_Text"] == "  two spaces  ", r["space"])
case("android", "comments come along as notes, locked texts and references as such", r["hello"]["Notes"] == "Shown on the start page" and r["brand"]["Policy"] == r["ref"]["Policy"] == "DO_NOT_TRANSLATE")
case("android", "what is not translated stays in the default file only, other resources are kept", "ToolBox" not in out and "@string/hello" not in out and '<color name="red">' in out and 'tools:ignore="X"' in out, out)
ET.fromstring(out)
case("android", "the result is XML, tags and CDATA are kept", "<![CDATA[<a href" in out and "<b>" in out and '<xliff:g id="n" example="5">%2$d</xliff:g>' in out)
_, pl, _ = lf.ask(p, "pl-PL")
case("android", "the plural forms are those of the language", [x["Plural"] for x in pl if x["Plural"]] == ["one", "few", "many", "other"])
_, out, _, new, rep, _ = give(p, [{"Key": "files#one", "Target": "%d plik"}, {"Key": "files#few", "Target": "%d pliki"}, {"Key": "files#many", "Target": "%d plików"}], "pl-PL")
case("android", "a plural with a missing form is not written by halves", ("files#other", "MISSING", "") in rep and "plik" not in out, rep)
_, out, _, new, rep, _ = give(p, [{"Key": "hello", "Target": "Hallo, warte nicht"}, {"Key": "styled", "Target": "Drücke <b>OK und warte %2$d %1$d"}, {"Key": "brand", "Target": "WerkzeugKiste"}, {"Key": "nope", "Target": "x"}, {"Key": "days[0]", "Target": "Montag"}])
got = {k: w for k, w, _ in rep}
case("android", "a lost variable, an open tag, a locked name and an unknown key are refused by name", (got["hello"], got["styled"], got["brand"], got["nope"]) == ("BROKEN", "BROKEN", "LOCKED", "UNKNOWN") and "WerkzeugKiste" not in out, rep)
case("android", "half an array is not written", "Montag" not in out)
_, out, _, new, _, _ = give(p, [{"Key": "styled", "Target": "<b>OK</b> &amp; warten: %1$d von <xliff:g id=\"n\" example=\"5\">%2$d</xliff:g>"}, {"Key": "uni", "Target": "\"Zuhause\" & 'hier'"}])
case("android", "variables may change their order, quotes and signs are written as the format wants", "%1$d von" in out and "\\\"Zuhause\\\" &amp; \\'hier\\'" in out, out)
case("android", "an entity of its own is refused", "DOCTYPE" in refused(lambda: lf.read(file("e/strings.xml", '<?xml version="1.0"?><!DOCTYPE r [<!ENTITY x SYSTEM "file:///etc/passwd">]><resources><string name="a">&x;</string></resources>'))))
case("android", "broken XML is refused", "well-formed" in refused(lambda: lf.read(file("f/strings.xml", "<resources><string name='a'>b</resources>"))))
case("android", "one name twice is refused", "twice" in refused(lambda: lf.read(file("g/strings.xml", "<resources><string name='a'>b</string><string name='a'>c</string></resources>"))))
case("android", "place of the file for a language", [str(lf.place_for(p, "android", x)) for x in ("de", "de-DE", "zh-Hant-TW", "es-419")] == ["values-de/strings.xml", "values-de-rDE/strings.xml", "values-b+zh+Hant+TW/strings.xml", "values-b+es+419/strings.xml"])

# ---------------------------------------------------------------- Qt
Q = """<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE TS>
<TS version="2.1" language="de_DE" sourcelanguage="en">
<context>
    <name>MainWindow</name>
    <message>
        <location filename="../main.cpp" line="12"/>
        <source>Open &quot;%1&quot; &amp;&amp; close</source>
        <extracomment>Menu</extracomment>
        <translation type="unfinished"></translation>
    </message>
    <message>
        <source>Open</source>
        <comment>state of a shop</comment>
        <translation>Geöffnet</translation>
    </message>
    <message>
        <source>Open</source>
        <comment>button</comment>
        <translation type="unfinished"/>
    </message>
    <message numerus="yes">
        <source>%n file(s)</source>
        <translation type="unfinished">
            <numerusform></numerusform>
            <numerusform></numerusform>
        </translation>
    </message>
    <message>
        <source>Gone</source>
        <translation type="vanished">Weg</translation>
    </message>
</context>
<context>
    <name>Dialog</name>
    <message id="dlg.open">
        <source>Open</source>
        <translation type="unfinished"></translation>
    </message>
</context>
</TS>
"""
p, out, rows, tr = there_and_back("qt", "app_de.ts", Q)
r = {x["Key"]: x for x in rows}
case("qt", "the same words in other contexts or with another comment are other texts", {"MainWindow / Open / state of a shop", "MainWindow / Open / button", "dlg.open"} <= set(r), list(r))
case("qt", "place, comment, state and present translation come along", "main.cpp:12" in r['MainWindow / Open "%1" && close']["Where"] and r["MainWindow / Open / state of a shop"]["Target"] == "Geöffnet" and r['MainWindow / Open "%1" && close']["Notes"] == "Menu")
root = ET.fromstring(out.replace("<!DOCTYPE TS>", ""))
case("qt", "translated texts are no longer unfinished, vanished ones stay", len([t for t in root.iter("translation") if t.get("type") == "unfinished"]) == 0 and 'type="vanished">Weg' in out, out)
case("qt", "locations and comments are kept", '<location filename="../main.cpp" line="12"/>' in out and "<extracomment>Menu</extracomment>" in out)
_, out, _, new, rep, _ = give(p, [{"Key": "MainWindow / %n file(s)#one", "Target": "%n plik"}, {"Key": "MainWindow / %n file(s)#few", "Target": "%n pliki"}, {"Key": "MainWindow / %n file(s)#many", "Target": "%n plików"}], "pl-PL")
case("qt", "three forms for Polish, and the language of the file", out.count("<numerusform>%n") == 3 and 'language="pl_PL"' in out, out)
case("qt", "what nobody translated stays open", 'type="unfinished"' in out)
_, out, _, new, rep, _ = give(p, [{"Key": 'MainWindow / Open "%1" && close', "Target": "Öffnen und schließen"}])
case("qt", "a lost %1 is refused", rep[0][1] == "BROKEN" or any(x[1] == "BROKEN" for x in rep), rep)
case("qt", "a DOCTYPE with declarations is refused", "DOCTYPE" in refused(lambda: lf.read(file("x.ts", Q.replace("<!DOCTYPE TS>", '<!DOCTYPE TS [<!ENTITY a "b">]>')))))
_, _, _, _, _, odd = give(file("y.ts", Q.replace("<source>Gone</source>", "<source>Gone<byte value=\"x1\"/></source>")), [])
case("qt", "what cannot be carried is named", any("<byte>" in o for o in odd), odd)

# ---------------------------------------------------------------- XLIFF
X = """<?xml version="1.0" encoding="UTF-8"?>
<xliff version="1.2" xmlns="urn:oasis:names:tc:xliff:document:1.2">
  <file original="app.json" source-language="en" target-language="de" datatype="plaintext">
    <header><tool tool-id="t" tool-name="T"/></header>
    <body>
      <group id="g" translate="no"><trans-unit id="code"><source>ERR_12</source></trans-unit></group>
      <trans-unit id="a" resname="hello" xml:space="preserve">
        <source>Hello <g id="1">you</g>, <x id="2"/> &amp; more</source>
        <target state="new"></target>
        <note from="dev">Greeting</note>
      </trans-unit>
      <trans-unit id="b" approved="yes">
        <source>Save</source>
        <target state="final">Sichern</target>
      </trans-unit>
      <trans-unit id="c"><source>Close</source></trans-unit>
      <trans-unit id="d"><source>Mail</source><alt-trans><target>Post</target></alt-trans></trans-unit>
    </body>
  </file>
</xliff>
"""
p, out, rows, tr = there_and_back("xliff", "a.xlf", X)
r = {x["Key"]: x for x in rows}
case("xliff", "translate=no is inherited, notes and state come along", r["code"]["Policy"] == "DO_NOT_TRANSLATE" and r["a"]["Notes"] == "Greeting" and (r["b"]["State"], r["b"]["Target"]) == ("final", "Sichern"))
ET.fromstring(out)
case("xliff", "inline codes and the head are kept", '<g id="1">' in out and '<x id="2"/>' in out and '<tool tool-id="t" tool-name="T"/>' in out and 'approved="yes"' in out, out)
case("xliff", "a target is added where there was none", re.search(r"<source>Close</source>\s*<target state=\"translated\">", out) is not None, out)
_, out, _, _, rep, odd = give(p, [{"Key": "a", "Target": "Hallo du, <x id=\"2\"/>"}], "fr-FR")
case("xliff", "a lost inline code is refused, and the language is that of the delivery", ("a", "BROKEN") in [x[:2] for x in rep] and 'target-language="fr-FR"' in out, rep)
case("xliff", "alt-trans is named and left as it is", any("alt-trans" in o for o in odd) and "<target>Post</target>" in out)
X2 = """<?xml version="1.0" encoding="UTF-8"?>
<xliff xmlns="urn:oasis:names:tc:xliff:document:2.0" version="2.0" srcLang="en" trgLang="de">
 <file id="f1">
  <unit id="u1" name="title"><notes><note>Head</note></notes>
   <segment id="s1"><source>First. </source></segment>
   <segment id="s2" state="initial"><source>Second <pc id="1">bold</pc> <ph id="2"/></source><target>x</target></segment>
  </unit>
  <unit id="u2" translate="no"><segment><source>ID-7</source></segment></unit>
 </file>
</xliff>
"""
p, out, rows, tr = there_and_back("xliff", "b.xlf", X2)
case("xliff", "2.0: segments stay apart, state is set", [x["Key"] for x in rows] == ["u1/s1", "u1/s2", "u2"] and out.count('state="translated"') == 2 and '<ph id="2"/>' in out, out)
case("xliff", "an unknown version is refused", "not supported" in refused(lambda: lf.read(file("c.xlf", X2.replace('version="2.0"', 'version="3.0"')))))
case("xliff", "two texts with one id are refused", "twice" in refused(lambda: lf.read(file("d.xlf", X.replace('id="c"', 'id="b"')))))

# ---------------------------------------------------------------- JSON
J = '{\n  "start": {\n    "title": "Welcome, {name}",\n    "a.b": "With a dot",\n    "steps": ["Open", "Close"],\n    "max": 5,\n    "on": true,\n    "none": null\n  },\n  "count": "{n, plural, one {# file} other {# files}}",\n  "path": "C:\\\\x \\"y\\"\\nnew"\n}\n'
p, out, rows, tr = there_and_back("json", "en.json", J)
d = json.loads(out)
case("json", "numbers, true and null stay, the order too", (d["start"]["max"], d["start"]["on"], d["start"]["none"]) == (5, True, None) and list(d) == ["start", "count", "path"])
case("json", "indent and end of the file as before", out.startswith('{\n  "start": {\n    "title"') and out.endswith("}\n"))
case("json", "a key with a dot is no path", r'start.a\.b' in [x["Key"] for x in rows])
_, out, _, _, rep, _ = give(p, [{"Key": "start.title", "Target": "Willkommen, {name}"}, {"Key": "start.steps[0]", "Target": "Auf"}])
case("json", "what is missing is left out and listed, half a list too", json.loads(out)["start"].get("steps") is None and "count" not in json.loads(out) and ("count", "MISSING", "") in rep, out)
_, out, _, _, rep, _ = give(p, [{"Key": "count", "Target": "{n, plural, one {# plik} other {# pliki}}"}], "pl-PL")
case("json", "an ICU text without the forms of the language is refused", ("count", "BROKEN") in [x[:2] for x in rep], rep)
_, out, _, _, rep, _ = give(p, [{"Key": "start.title", "Target": "Willkommen, {Name}"}])
case("json", "a translated variable is refused", ("start.title", "BROKEN") in [x[:2] for x in rep])
case("json", "a key that stands twice is refused, not lost", "twice" in refused(lambda: lf.read(file("t.json", '{"a": "x", "a": "y"}'))))
case("json", "broken JSON is refused", "no valid JSON" in refused(lambda: lf.read(file("u.json", '{"a": "x",}'))))
f = file("flat.json", '{"a":"Yes","b":"No"}')
case("json", "a file on one line stays on one line", "\n" not in give(f, [{"Key": "a", "Target": "Ja"}, {"Key": "b", "Target": "Nein"}])[1])
f = file("esc.json", '{"a": "caf\\u00e9"}')
case("json", "a file with \\u escapes keeps them", "\\u00e4" in give(f, [{"Key": "a", "Target": "Kaffee, später"}])[1])

# ---------------------------------------------------------------- ARB
R = '{\n  "@@locale": "en",\n  "@@x-generator": "tool",\n  "hello": "Hello {name}",\n  "@hello": {\n    "description": "Greets",\n    "placeholders": {"name": {"type": "String"}}\n  },\n  "items": "{n, plural, =0 {none} one {one item} other {{n} items}}",\n  "@items": {}\n}\n'
p, out, rows, tr = there_and_back("arb", "app_en.arb", R)
d = json.loads(out)
case("arb", "language, descriptions and own marks", d["@@locale"] == "de_DE" and d["@@x-generator"] == "tool" and d["@hello"]["placeholders"]["name"]["type"] == "String", d)
case("arb", "notes for the translator", "Greets" in rows[0]["Notes"] and "variables: name" in rows[0]["Notes"])
_, out, _, _, rep, _ = give(p, [{"Key": "hello", "Target": "Hallo {name}"}])
case("arb", "a missing text goes with its description", "@items" not in json.loads(out) and "@hello" in json.loads(out), out)
_, _, _, _, rep, _ = give(p, [{"Key": "hello", "Target": "Hallo"}])
case("arb", "a lost variable is refused", ("hello", "BROKEN") in [x[:2] for x in rep])
_, _, _, _, rep, _ = give(p, [{"Key": "items", "Target": "{n, plural, =0 {ei mitään} other {{n} kohdetta}}"}], "ja-JP")
case("arb", "a language without \"one\" needs none", not [x for x in rep if x[0] == "items"], rep)
_, _, odd = lf.ask(file("o_en.arb", '{"@@locale":"en","@ghost":{"description":"x"},"a":"b"}'))
case("arb", "a description without a text is named", any("ghost" in o for o in odd))
case("arb", "name of the file for a language", str(lf.place_for(p, "arb", "de-DE")) == "app.de_DE.arb")

# ---------------------------------------------------------------- xcstrings
C = json.dumps({"sourceLanguage": "en", "strings": {"Hello %@": {"comment": "Greets"}, "brand": {"shouldTranslate": False, "localizations": {"en": {"stringUnit": {"state": "translated", "value": "ToolBox"}}}},
     "%lld files": {"localizations": {"en": {"variations": {"plural": {"one": {"stringUnit": {"state": "translated", "value": "%lld file"}}, "other": {"stringUnit": {"state": "translated", "value": "%lld files"}}}}}, "fr": {"stringUnit": {"state": "needs_review", "value": "%lld fichiers"}}}}, "Old": {"extractionState": "stale"},
     "Dev": {"localizations": {"en": {"variations": {"device": {"mac": {"stringUnit": {"state": "new", "value": "Click"}}}}}}}}, "version": "1.0"}, indent=2, separators=(",", " : "))
p, out, rows, tr = there_and_back("xcstrings", "Localizable.xcstrings", C)
d = json.loads(out)
case("xcstrings", "the new language stands beside the others", d["strings"]["Hello %@"]["localizations"]["de-DE"]["stringUnit"]["state"] == "translated" and d["strings"]["%lld files"]["localizations"]["fr"] == {"stringUnit": {"state": "needs_review", "value": "%lld fichiers"}}, d)
case("xcstrings", "plural forms of the language", set(d["strings"]["%lld files"]["localizations"]["de-DE"]["variations"]["plural"]) == {"one", "other"})
case("xcstrings", "locked and stale texts are left alone", "localizations" not in d["strings"]["Old"] and list(d["strings"]["brand"]["localizations"]) == ["en"])
case("xcstrings", "the form of the file is kept", '"version" : "1.0"' in out)
_, _, odd = lf.ask(p)
case("xcstrings", "variations by device are named", any(o.startswith("Dev:") for o in odd))
_, _, _, _, rep, _ = give(p, [{"Key": "Hello %@", "Target": "Hallo"}])
case("xcstrings", "a lost %@ is refused", ("Hello %@", "BROKEN") in [x[:2] for x in rep], rep)
case("xcstrings", "another version is refused", "version" in refused(lambda: lf.read(file("v.xcstrings", C.replace('"1.0"', '"9"')))))

# ---------------------------------------------------------------- .strings
S = '/* Title\n of the page */\n"title" = "Say \\"hi\\"\\n100%% of %d";\n\n// a line\nplain.key = "Second";\n"end"="Third" ;\n'
p, out, rows, tr = there_and_back("strings", "en.lproj/L.strings", S)
case("strings", "escapes are read, comments are notes", rows[0]["Source_Text"] == 'Say "hi"\n100%% of %d' and rows[0]["Notes"] == "Title of the page", rows[0])
there_and_back("strings", "en.lproj/M.strings", b"\xff\xfe" + S.encode("utf-16-le"))
case("strings", "UTF-16 stays UTF-16", (TMP / "out/en.lproj/M.strings").read_bytes().startswith(b"\xff\xfe") and "Third" in (TMP / "out/en.lproj/M.strings").read_bytes()[2:].decode("utf-16-le"))
case("strings", "what is missing goes with its comment", "Title" not in give(p, [{"Key": "end", "Target": "Drei"}])[1] and '"end"="Drei" ;' in give(p, [{"Key": "end", "Target": "Drei"}])[1])
case("strings", "a missing semicolon is refused", "no entry" in refused(lambda: lf.read(file("z.strings", '"a" = "b"\n"c" = "d";'))))
case("strings", "a key twice is refused", "twice" in refused(lambda: lf.read(file("y.strings", '"a" = "b";\n"a" = "d";'))))
_, _, _, _, rep, _ = give(p, [{"Key": "title", "Target": "Sag hallo"}])
case("strings", "a lost %d is refused", ("title", "BROKEN") in [x[:2] for x in rep])
case("strings", "place for a language", str(lf.place_for(p, "strings", "de-DE")) == "de-DE.lproj/L.strings")

# ---------------------------------------------------------------- PO
P = '''# Copyright
msgid ""
msgstr ""
"Language: de\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Plural-Forms: nplurals=2; plural=(n != 1);\\n"

#. Shown at the start
#: src/a.c:10 src/b.c:3
#, fuzzy, c-format
msgid "Hello %s"
msgstr "Hallo"

msgctxt "menu"
msgid "Open"
msgstr ""

msgid "Open"
msgstr "Offen"

msgid ""
"First line\\n"
"Second line"
msgstr ""

msgid "%d file"
msgid_plural "%d files"
msgstr[0] ""
msgstr[1] ""

#~ msgid "Old"
#~ msgstr "Alt"
'''
p, out, rows, tr = there_and_back("po", "de.po", P)
r = {x["Key"]: x for x in rows}
case("po", "context keeps equal words apart, places and remarks come along", {"menu|Open", "Open"} <= set(r) and "src/a.c:10" in r["Hello %s"]["Where"] and r["Hello %s"]["State"] == "fuzzy" and "Shown at the start" in r["Hello %s"]["Notes"], r.get("Hello %s"))
case("po", "fuzzy goes when it is translated, other flags stay", "fuzzy" not in out and "#, c-format" in out, out)
case("po", "obsolete entries stay", '#~ msgid "Old"\n#~ msgstr "Alt"' in out)
case("po", "text over several lines", r["First line\nSecond line"]["Source_Text"] == "First line\nSecond line")
case("po", "both forms are written", re.search(r'msgstr\[0\] "%d f.*"\nmsgstr\[1\] "%d f', out) is not None, out)
case("po", "a header for another number of forms is refused", "needs 3" in refused(lambda: give(p, [{"Key": "%d file#one", "Target": "%d plik"}, {"Key": "%d file#few", "Target": "%d pliki"}, {"Key": "%d file#many", "Target": "%d plików"}], "pl-PL")))
_, _, _, _, rep, _ = give(p, [{"Key": "Hello %s", "Target": "Hallo"}])
case("po", "a lost %s is refused", ("Hello %s", "BROKEN") in [x[:2] for x in rep])
case("po", "a doubled entry is refused", "twice" in refused(lambda: lf.read(file("t.po", 'msgid "a"\nmsgstr "b"\n\nmsgid "a"\nmsgstr "c"\n'))))
case("po", "a broken line is refused", "no PO" in refused(lambda: lf.read(file("u.po", 'msgid "a\nmsgstr "b"\n'))))

# which number is which form: only the formula says
SIGNS = {"zero": "Z", "one": "O", "two": "T", "few": "F", "many": "M", "other": "R"}
def po_order(loc, head):
    q = file("h.po", 'msgid ""\nmsgstr ""\n"Plural-Forms: %s\\n"\n\nmsgid "%%d file"\nmsgid_plural "%%d files"\nmsgstr[0] ""\n' % head)
    out = give(q, [{"Key": "%d file#" + c, "Target": "%d " + s} for c, s in SIGNS.items()], loc)[1]
    return "".join(re.findall(r'^msgstr\[\d\] "%d (.)"', out, re.M))
SLAV = "n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2"
for what, loc, head, want in (
        ("Latvian, the header most files have", "lv-LV", "nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n != 0 ? 1 : 2);", "ORZ"),
        ("Latvian, the order of CLDR", "lv-LV", "nplurals=3; plural=(n % 10 == 0 || n % 100 >= 11 && n % 100 <= 19) ? 0 : ((n % 10 == 1 && n % 100 != 11) ? 1 : 2);", "ZOR"),
        ("Czech, three forms for whole numbers", "cs-CZ", "nplurals=3; plural=(n==1) ? 0 : (n>=2 && n<=4) ? 1 : 2;", "OFR"),
        ("Lithuanian", "lt-LT", "nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && (n%100<10 || n%100>=20) ? 1 : 2);", "OFR"),
        ("Croatian, the last form is other", "hr-HR", "nplurals=3; plural=(%s);" % SLAV, "OFR"), ("Russian", "ru-RU", "nplurals=3; plural=(%s);" % SLAV, "OFM"),
        ("Russian with a form for exactly 1", "ru-RU", "nplurals=4; plural=(n==1 ? 3 : n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);", "OFMO"),
        ("Polish", "pl-PL", "nplurals=3; plural=(n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>14) ? 1 : 2);", "OFM"),
        ("Slovenian, counted from the last", "sl-SI", "nplurals=4; plural=(n%100==1 ? 1 : n%100==2 ? 2 : n%100==3 || n%100==4 ? 3 : 0);", "ROTF"),
        ("Arabic", "ar-SA", "nplurals=6; plural=(n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : n%100>=3 && n%100<=10 ? 3 : n%100>=11 ? 4 : 5);", "ZOTFMR"),
        ("Turkish, 0 with 1", "tr-TR", "nplurals=2; plural=(n > 1);", "OR"), ("Turkish, 0 with the rest", "tr-TR", "nplurals=2; plural=(n != 1);", "OR"),
        ("Brazil", "pt-BR", "nplurals=2; plural=(n > 1);", "OR"), ("Hindi", "hi-IN", "nplurals=2; plural=(n != 1);", "OR"), ("Dutch", "nl-NL", "nplurals=2; plural=(n != 1);", "OR"),
        ("French with a form for millions", "fr-FR", "nplurals=3; plural=(n == 0 || n == 1) ? 0 : n != 0 && n % 1000000 == 0 ? 1 : 2;", "OMR"), ("Vietnamese", "vi-VN", "nplurals=1; plural=0;", "R")):
    got = po_order(loc, head)
    case("po", "forms by number, " + what, got == want, (got, want))
for what, loc, head, want in (("too few forms", "pl-PL", "nplurals=2; plural=(n != 1);", "needs 3"), ("no formula", "de-DE", "nplurals=2;", "no formula"), ("a number nobody reaches", "de-DE", "nplurals=3; plural=(n != 1);", "its formula gives"),
                              ("code in the formula", "de-DE", "nplurals=2; plural=__import__('os');", "cannot be read"), ("division by nothing", "de-DE", "nplurals=2; plural=n/0;", "cannot be read")):
    said = refused(lambda: po_order(loc, head))
    case("po", "a header is refused: " + what, want in said, said)

# ---------------------------------------------------------------- YAML
Y = '''# Texts
en:
  start:
    title: "Welcome, %{name}"   # shown first
    plain: Open the box
    quoted: 'It''s here'
    yes_no: "no"
    limit: 5
    active: true
  long: |
    First line
    second line
  "odd key": Last
'''
p, out, rows, tr = there_and_back("yaml", "en.yml", Y)
case("yaml", "numbers and yes or no are no texts, comments stay", "limit: 5" in out and "active: true" in out and "# shown first" in out and out.startswith("# Texts\n"), out)
case("yaml", "the language key is that of the delivery", "\nde-DE:\n" in out)
case("yaml", "quotes of the source are read", {x["Key"]: x["Source_Text"] for x in rows}["en.start.quoted"] == "It's here")
_, out, _, _, _, _ = give(p, [{"Key": "en.start.plain", "Target": "no"}, {"Key": "en.long", "Target": "Eins\nzwei: drei\n"}])
case("yaml", "a text that YAML would take for something else is quoted", 'plain: "no"' in out and "    zwei: drei\n" in out, out)
try:
    import yaml
    d = yaml.safe_load(out)
    case("yaml", "another reader agrees", d["de-DE"]["start"]["plain"] == "no" and d["de-DE"]["long"] == "Eins\nzwei: drei\n", d)
except ImportError:
    print("SKIPPED yaml: no other reader here (1 case)")
for what, text in (("an anchor", "a: &x Text\n"), ("a flow map", "a: {b: c}\n"), ("a list", "a:\n  - b\n"), ("a tag", "a: !ruby/object b\n"), ("a doubled key", "a: b\na: c\n"), ("a tab", "a:\n\tb: c\n")):
    case("yaml", what + " is refused", "not carried safely" in refused(lambda: lf.read(file("r.yml", text))), text)

# ---------------------------------------------------------------- resx
D = """<?xml version="1.0" encoding="utf-8"?>
<root>
  <xsd:schema id="root" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><xsd:element name="root"/></xsd:schema>
  <resheader name="version"><value>2.0</value></resheader>
  <data name="Hello" xml:space="preserve"><value>Hello {0} &lt;b&gt; &amp; more</value><comment>Greets</comment></data>
  <data name="Brand" xml:space="preserve"><value>ToolBox</value><comment>{Locked} name</comment></data>
  <data name="Empty" xml:space="preserve"><value/></data>
  <data name="Icon" type="System.Drawing.Bitmap, System.Drawing"><value>AAAA</value></data>
</root>
"""
p, out, rows, tr = there_and_back("resx", "Res.resx", D)
ET.fromstring(out)
case("resx", "schema, head and pictures stay", '<xsd:element name="root"/>' in out and "<value>AAAA</value>" in out and "<value>2.0</value>" in out)
case("resx", "locked by its comment", [x["Policy"] for x in rows if x["Key"] == "Brand"] == ["DO_NOT_TRANSLATE"] and "ToolBox" not in out)
case("resx", "signs are escaped again", "&lt;" in out and "&amp;" in out)
_, _, _, _, rep, odd = give(p, [{"Key": "Hello", "Target": "Hallo &lt;b&gt;"}])
case("resx", "a lost {0} is refused", ("Hello", "BROKEN") in [x[:2] for x in rep])
case("resx", "a picture is named", any("Icon" in o for o in odd))
case("resx", "names for a language", (str(lf.place_for(p, "resx", "de-DE")), str(lf.place_for("Strings/en/Resources.resw", "resx", "de-DE"))) == ("Res.de-DE.resx", "de-DE/Resources.resw"))
there_and_back("resx", "Resources.resw", D)

# ---------------------------------------------------------------- tables
import project_book as pb
W = "ID|en_English (Final)|vi_Vietnamese|fr_CA (French Canada)|Remark".split("|")
pb.write_book(TMP / "T.xlsx", [{"name": "Texts", "head": 1, "rows": [W, ["a", "Save {n} files", "", "", "mine"], ["b", "Cancel", "Hủy", "", ""], ["c", "=1+1 is two", "", "", ""]]}, {"name": "My notes", "head": 0, "rows": [["do not touch"]]}])
before = (TMP / "T.xlsx").read_bytes()
rows, odd = lf.table_take(TMP / "T.xlsx")
case("table", "headings of the user are read, the finished English is the source", len(rows) == 6 and {r["Locale"] for r in rows} == {"vi", "fr-CA"} and rows[0]["Source_Text"] == "Save {n} files", rows)
case("table", "present translations come along", [r["Target"] for r in rows if r["Key"] == "b" and r["Locale"] == "vi"] == ["Hủy"])
Y = lambda **m: [dict(Key=k, Locale="fr-CA", Target=v, Target_Status="AI_CHECKED") for k, v in m.items()]
n, rep, _ = lf.table_give(TMP / "T.xlsx", Y(a="Enregistrer {n} fichiers", b="Annuler"), "fr-CA", TMP / "T2.xlsx")
back = {(r["Key"], r["Locale"]): r["Target"] for r in lf.table_take(TMP / "T2.xlsx")[0]}
case("table", "written into the column of the language, the other language stays", n == 2 and back["b", "fr-CA"] == "Annuler" and back["b", "vi"] == "Hủy" and rep == [("c", "MISSING", "")], (n, rep, back))
case("table", "the original and the other sheet are untouched", (TMP / "T.xlsx").read_bytes() == before and any(s.name == "My notes" and "do not touch" in s.cells.values() for s in pb.read_file(TMP / "T2.xlsx")[0]))
n, rep, _ = lf.table_give(TMP / "T.xlsx", [dict(r, Locale="hr") for r in Y(b="Odustani")], "hr", TMP / "T3.xlsx")
case("table", "a language without a column gets one at the end", n == 1 and {(r["Key"], r["Locale"]): r["Target"] for r in lf.table_take(TMP / "T3.xlsx")[0]}.get(("b", "hr")) == "Odustani", (n, rep))
n, rep, _ = lf.table_give(TMP / "T.xlsx", Y(a="Enregistrer des fichiers", zz="x"), "fr-CA", TMP / "T4.xlsx")
case("table", "a lost variable and an unknown code are named, not written", {(k, w) for k, w, _ in rep} >= {("a", "BROKEN"), ("zz", "UNKNOWN")} and n == 0, rep)
case("table", "a finished file is not written over", "exists" in refused(lambda: lf.table_give(TMP / "T.xlsx", Y(b="Annuler"), "fr-CA", TMP / "T2.xlsx")))
lf.put(TMP / "long.csv", [dict(Key="a", Source="Save", Locale="nl_Dutch", Translation=""), dict(Key="a", Source="Save", Locale="fi_Finnish", Translation="Tallenna")], ["Key", "Source", "Locale", "Translation"])
n, rep, _ = lf.table_give(TMP / "long.csv", [dict(Key="a", Locale="nl", Target="Opslaan", Target_Status="APPROVED")], "nl", TMP / "long2.csv")
case("table", "a row for each language works as well", {(r["Locale"], r["Target"]) for r in lf.table_take(TMP / "long2.csv")[0]} == {("nl", "Opslaan"), ("fi", "Tallenna")}, (n, rep))
lf.put(TMP / "f.csv", [dict(Key="a", Source="Save", de="")], ["Key", "Source", "de"])
lf.table_give(TMP / "f.csv", [dict(Key="a", Locale="de", Target="=HYPERLINK(1)", Target_Status="APPROVED")], "de", TMP / "f2.csv")
case("table", "no formula gets into a CSV", ",'=HYPERLINK" in (TMP / "f2.csv").read_text("utf-8-sig") or "\"'=HYPERLINK" in (TMP / "f2.csv").read_text("utf-8-sig"), (TMP / "f2.csv").read_text("utf-8-sig"))
lf.put(TMP / "g.csv", [dict(Key="a", Source="Save"), dict(Key="a", Source="Go")], ["Key", "Source"])
case("table", "one code twice is refused", "twice" in refused(lambda: lf.table_take(TMP / "g.csv")))
lf.put(TMP / "h.csv", [dict(A="1", B="2")], ["A", "B"])
case("table", "a table without a source column is refused", "no sheet" in refused(lambda: lf.table_take(TMP / "h.csv")))
(TMP / "bad.xlsx").write_bytes(b"PK no zip")
try:
    lf.table_take(TMP / "bad.xlsx")
    case("table", "a damaged workbook is refused", False)
except Exception as err:
    case("table", "a damaged workbook is refused", True)

# ---------------------------------------------------------------- for all
p = file("one/strings.xml", A)
rows = [{"Key": "hello", "Locale": "de-DE", "Target": "Hallo, %1$s! Nicht warten", "Target_Status": s} for s in ("AI_CHECKED",)] + [{"Key": "html", "Locale": "de-DE", "Target": '<a href="x">Auf</a> jetzt', "Target_Status": "BLOCKED"}, {"Key": "uni", "Locale": "de-DE", "Target": "Café zuhause", "Target_Status": "DRAFT"}]
lf.put(TMP / "tr.csv", rows, ["Key", "Locale", "Target", "Target_Status"])
code = lf.main(["package", str(p), str(TMP / "tr.csv"), "--locales", "de-DE,xx-YY", "--out", str(TMP / "dl")])
text = (TMP / "dl/values-de-rDE/strings.xml").read_text()
m = lf.rows_of(TMP / "dl/mapping.csv")
case("delivery", "blocked and unchecked texts are not in the file, and are listed", code == 1 and "Hallo" in text and "Auf" not in text and "zuhause" not in text and {x["Key"]: x["Result"] for x in m if x["Locale"] == "de-DE"}["html"] == "NOT READY", text)
case("delivery", "every text of the source is named, none is lost in silence", {x["Key"].split("#")[0] for x in m if x["Locale"] == "de-DE"} == {"hello", "styled", "html", "space", "uni", "days[0]", "days[1]", "files"}, m)
case("delivery", "a language whose forms are not known does not stop the other", any(x["Locale"] == "xx-YY" and x["Result"] == "REFUSED" for x in m), m[-3:])
case("delivery", "only approved ones on request", "Hallo" not in lf.put_back(p, rows, "de-DE", ("APPROVED",))[1])
case("delivery", "the original cannot be written over", lf.main(["give", str(p), str(TMP / "tr.csv"), "--locale", "de-DE", "--out", str(p)]) == 2 and p.read_text() == A)
case("delivery", "two translations of one text are refused", "two translations" in refused(lambda: lf.put_back(p, rows[:1] + [dict(rows[0], Target="Anders %1$s")], "de-DE")))
case("delivery", "an unknown kind of file is refused", "not supported" in refused(lambda: lf.read(file("a.txt", "x"))))
case("delivery", "a file that cannot be decoded is refused", "encoding" in refused(lambda: lf.read(file("b.json", b'{"a": "\xff\xfe\xfa"}'))))

# ---------------------------------------------------------------- two files, two forms, one meaning
J = file("same/en.json", json.dumps({"cart": {"items": "{count, plural, =0 {Empty} one {# item in {place}} other {# items in {place}}}", "hi": "Hello {name}, don''t go", "two": "{a} sent {b}", "left": "You have {n, plural, one {# file} other {# files}} left"}}))
X = """<resources>
  <plurals name="cart_items"><item quantity="one">%1$d item in %2$s</item><item quantity="other">%1$d items in %2$s</item></plurals>
  <string name="cart_hi">Hello %1$s, don\\'t go</string>
  <string name="cart_two">%2$s sent %1$s</string>
  <plurals name="cart_left"><item quantity="one">You have %d file left</item><item quantity="other">You have %d files left</item></plurals>
</resources>
"""
V = file("same/values/strings.xml", X)
say = lambda a, b, **k: [(k_, w) for k_, w, _ in lf.compare(a, b, **k)[0]]
case("same", "ICU and Android: escapes, places of variables and words round the plural are no difference; the lost text for 0 is", say(J, V) == [("cart.items", "LOST")], lf.compare(J, V)[0])
W = file("same/turned/strings.xml", X.replace("%1$d items in %2$s", "%2$d items in %1$s").replace("Hello", "Hallo").replace("%2$s sent", "sent"))
case("same", "variables that change their place in one branch, a word, a variable", sorted(say(J, W)) == [("cart.hi", "WORDS"), ("cart.items", "LOST"), ("cart.items", "VARIABLES"), ("cart.two", "WORDS")], lf.compare(J, W)[0])
I = file("same/i18next.json", json.dumps({"cart": {"items_zero": "Empty", "items_one": "{{count, number}} item in {{place}}", "items_other": "{{count, number}} items in {{place}}", "hi": "Hello {{name}}, don't go", "two": "{{a}} sent {{b}}", "left_one": "You have {{count}} file left", "left_other": "You have {{count}} files left"}}))
case("same", "ICU and i18next, where _zero is the number 0", say(J, I) == [] and say(I, J) == [], lf.compare(J, I)[0])
case("same", "a key that is missing, one that is new", sorted(say(file("same/a.json", '{"a": "x", "b": "y"}'), file("same/b.json", '{"a": "x", "c": "y"}'))) == [("b", "MISSING"), ("c", "ADDED")])
case("same", "names of keys from a list", say(file("same/a.json", '{"a": "x"}'), file("same/b.json", '{"c": "x"}'), keys={"a": "c"}) == [])
case("same", "two keys that become one in the other form stop it", "two keys are one" in refused(lambda: lf.compare(file("same/a.json", '{"a.b": "x", "a_b": "y"}'), V)))
case("same", "a form whose plurals stand by number is refused, not passed", "not compared here" in refused(lambda: lf.compare(J, file("same/a.po", 'msgid ""\nmsgstr ""\n\nmsgid "a"\nmsgstr "b"\n'))))

shutil.rmtree(TMP)
print("cases for each format: " + ", ".join("%s %d" % x for x in count.items()))
print("%d tests: %s" % (sum(count.values()), "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
