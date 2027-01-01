#!/usr/bin/env python3
"""Tests of i18n_check.py: signs for each platform with the right way beside them, plural forms of a language, known signs, language links, pseudo language. Invented material."""
import contextlib, io, json, pathlib, re, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import i18n_check as ic

TMP = pathlib.Path(tempfile.mkdtemp())
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:600])


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ic.main([str(a) for a in args])
    return code, out.getvalue() + err.getvalue()


def codes(name, text):
    f = TMP / "one" / name
    f.parent.mkdir(exist_ok=True)
    f.write_text(text, encoding="utf-8")
    found = ic.code([f])[0]
    f.unlink()
    return sorted({x["code"] for x in found})


XML = '<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android">\n%s\n</LinearLayout>'
# (what, file, wrong, code, right)
PAIRS = [
    ("Android layout, text", "a.xml", XML % '<TextView android:text="Your cart" />', "I18-01", XML % '<TextView android:text="@string/cart_title" />'),
    ("Android layout, side", "a.xml", XML % '<View android:paddingLeft="8dp" />', "I18-06", XML % '<View android:paddingStart="8dp" />'),
    ("Android layout, capitals", "a.xml", XML % '<Button android:textAllCaps="true" />', "I18-05", XML % '<Button android:textAllCaps="false" />'),
    ("Compose, text", "a.kt", 'Text("Your cart")', "I18-01", "Text(stringResource(R.string.cart_title))"),
    ("Compose, named text", "a.kt", 'Text(text = "Your cart")', "I18-01", "Text(text = stringResource(R.string.cart_title))"),
    ("Kotlin, plural", "a.kt", 'val s = if (n == 1) "item" else "items"', "I18-03", "val s = pluralStringResource(R.plurals.items, n, n)"),
    ("Kotlin, date", "a.kt", 'val f = SimpleDateFormat("dd/MM/yyyy")', "I18-04", "val f = DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM)"),
    ("Kotlin, order", "a.kt", "list.sortedBy { it.name }", "I18-11", "list.sortedWith(compareBy(collator) { it.name })"),
    ("Java, text", "A.java", 'title.setText("Your cart");', "I18-01", "title.setText(R.string.cart_title);"),
    ("Swift, text not looked up", "a.swift", 'label.text = "Your cart"', "I18-01", 'label.text = String(localized: "Your cart")'),
    ("SwiftUI, a literal is looked up by the system", "a.swift", 'Text(verbatim: "Your cart")', "I18-01", 'Text("Your cart")'),
    ("Swift, date", "a.swift", 'f.dateFormat = "dd.MM.yyyy"', "I18-04", "let s = date.formatted(date: .abbreviated, time: .omitted)"),
    ("Swift, number", "a.swift", 'let s = String(format: "%.2f km", d)', "I18-04", "let s = d.formatted(.number.precision(.fractionLength(2)))"),
    ("Swift, side", "a.swift", "a.leftAnchor.constraint(equalTo: b.leftAnchor)", "I18-06", "a.leadingAnchor.constraint(equalTo: b.leadingAnchor)"),
    ("Flutter, text", "a.dart", "child: const Text('Your cart'),", "I18-01", "child: Text(l10n.cartTitle),"),
    ("Flutter, hint of a field", "a.dart", "decoration: InputDecoration(labelText: 'Full name')", "I18-01", "decoration: InputDecoration(labelText: l10n.fullName)"),
    ("Flutter, side", "a.dart", "padding: EdgeInsets.only(left: 16)", "I18-06", "padding: EdgeInsetsDirectional.only(start: 16)"),
    ("Flutter, both sides alike", "a.dart", "alignment: Alignment.centerLeft", "I18-06", "padding: EdgeInsets.symmetric(horizontal: 16)"),
    ("QML, text", "A.qml", 'Text { text: "Range" }', "I18-01", 'Text { text: qsTr("Range") }'),
    ("QML, plural of Qt is no plural by hand", "A.qml", 'text: "%1 file(s)".arg(n)', "I18-03", 'text: qsTr("%n file(s)", "", n)'),
    ("QML, date", "A.qml", 'property string d: Qt.formatDate(x, "dd.MM.yyyy")', "I18-04", "property string d: x.toLocaleDateString(Qt.locale(), Locale.ShortFormat)"),
    ("Qt C++, text", "a.cpp", 'label->setText("Range");', "I18-01", 'label->setText(tr("Range"));'),
    ("web, order", "a.ts", "names.sort()", "I18-11", "names.sort(new Intl.Collator(locale).compare)"),
    ("web, order by hand", "a.ts", "list.sort((a, b) => a.name < b.name ? -1 : 1)", "I18-11", "list.sort((a, b) => collator.compare(a.name, b.name))"),
    ("web, cut text", "a.ts", "const s = title.slice(0, 20) + '...';", "I18-12", "const s = clip(title, 20);"),
    ("web, day without time", "a.ts", 'const d = new Date("2026-03-01");', "I18-13", 'const d = new Date("2026-03-01T12:00:00Z");'),
    ("web, a day of 24 hours", "a.ts", "const next = now + 24 * 60 * 60 * 1000;", "I18-13", "const next = start.add({ days: 1 });"),
    ("web, letters of a name", "a.ts", "const ok = /^[A-Za-z ]+$/.test(name);", "I18-15", "const ok = /^[a-zA-Z0-9_]+$/.test(id);"),
    ("web, class with a side", "a.tsx", '<p className="flex ml-4">{x}</p>', "I18-06", '<p className="flex ms-4">{x}</p>'),
    ("web, class that only looks like one", "a.tsx", '<p className="text-left">{x}</p>', "I18-06", '<p className="mr-auto-fit placeholder">{x}</p>'.replace("mr-auto-fit", "html-4")),
    ("web, text on its own line", "a.tsx", "<p>\n  Your cart is empty\n</p>", "I18-01", "<p>\n  {t('cart.empty')}\n</p>"),
    ("web, an arrow is no tag", "a.tsx", "<p>\n  Your cart\n</p>", "I18-01", "const f = () =>\n  value\n<p>{f()}</p>"),
    ("web, language of the page", "a.html", "<!doctype html>\n<html>\n</html>", "I18-14", '<!doctype html>\n<html lang="vi">\n</html>'),
    ("web, fixed language of the page", "a.tsx", '<html lang="en">', "I18-14", "<html lang={locale} dir={dir}>"),
    ("style sheet, side, also behind an id", "a.css", "#menu { margin-left: 4px }", "I18-06", "#menu { margin-inline-start: 4px }"),
]
for what, name, wrong, code, right in PAIRS:
    a, b = codes(name, wrong), codes(name, right)
    case("%s: %s found, the right way is silent" % (what, code), code in a and code not in b and not b, (a, b))
case("a resource file of Android is no layout", codes("strings.xml", '<resources><string name="a">Your cart</string></resources>') == [])
case("a pattern for machines is no fault", codes("a.kt", 'val f = SimpleDateFormat("yyyy-MM-dd")') == [])

# --- known signs: only new ones count
src = TMP / "src"
(src / "legacy").mkdir(parents=True)
(src / "a.jsx").write_text("<h1>Welcome back</h1>\nconst a = 'x';\n<h2>Welcome back</h2>\n")
(src / "legacy/b.jsx").write_text("<h1>Old page</h1>\n")
(src / "ok.jsx").write_text("<h1>Acme Cloud</h1> {/* i18n-ok: name of the product */}\n")
base = TMP / "known.json"
case("the first run keeps what is there", run("code", src, "--baseline", base, "--write")[0] == 0 and sum(json.loads(base.read_text())["signs"].values()) == 3, base.read_text())
code, out = run("code", src, "--baseline", base)
case("known signs do not fail the run and are counted, so is a marked line", code == 0 and "3 known signs not shown" in out and "1 lines are marked i18n-ok" in out, out)
(src / "a.jsx").write_text("\n\n\n<h1>Welcome back</h1>\nconst a = 'x';\n<h2>Welcome back</h2>\n")
case("lines added above change nothing", run("code", src, "--baseline", base)[0] == 0)
(src / "a.jsx").write_text("<h1>Welcome back</h1>\nconst a = 'x';\n<h2>Welcome back</h2>\n<h1>Welcome back</h1>\n")
code, out = run("code", src, "--baseline", base)
case("one more of a known line is new", code == 1 and "1 signs" in out, out)
(src / "a.jsx").write_text("<h1>Welcome back</h1>\n<p>Brand new</p>\n")
code, out = run("code", src, "--baseline", base, "--report", "github")
case("a new sign fails the run, with file and line for GitHub", code == 1 and re.search(r"::error file=.*a\.jsx,line=2,title=I18-01::", out), out)
case("a repaired sign is said, so that the file is written again", "1 known signs are gone" in out, out)
case("a code that does not block is shown and passes", run("code", src, "--baseline", base, "--block", "I18-02")[0] == 0 and "::warning" in run("code", src, "--baseline", base, "--block", "I18-02", "--report", "github")[1])
case("a file left out", "b.jsx" not in run("code", src, "--skip", "*/legacy/*")[1])
case("json for other tools can be read", len(json.loads(run("code", src, "--report", "json")[1].rsplit("]", 1)[0] + "]")) == 3)
(TMP / "no.json").write_text("[]")
case("wrong calls stop", [run(*x)[0] for x in (["code", src, "--baseline", TMP / "no.json"], ["code", src, "--baseline", TMP / "none.json"], ["code", src, "--write"], ["code", src, "--blok", "x"], ["code", src, "--block", "all"], ["code", TMP / "nowhere"], ["pages", src])] == [2] * 7)

# --- plural forms and files
def texts(source, target, name="pl.json", *more):
    (TMP / "en.json").write_text(json.dumps(source), encoding="utf-8")
    (TMP / name).write_text(json.dumps(target, ensure_ascii=False), encoding="utf-8")
    return {(x["code"], x["where"]) for x in ic.texts(TMP / "en.json", TMP / name, *more)}


ICU = "{n, plural, one {# file} other {# files}}"
case("ICU: a form that Polish needs is missing", texts({"a": ICU}, {"a": "{n, plural, one {# plik} few {# pliki} other {# pliku}}"}) == {("I18-16", "a")})
case("ICU: all forms of Polish", texts({"a": ICU}, {"a": "{n, plural, one {# plik} few {# pliki} many {# plików} other {# pliku}}"}) == set())
case("ICU: Vietnamese needs one form", texts({"a": ICU}, {"a": "{n, plural, other {# tệp}}"}, "vi.json") == set())
case("ICU: the language given goes before the name of the file", texts({"a": ICU}, {"a": "{n, plural, other {# tệp}}"}, "vi.json", "de") == {("I18-16", "a")})
KEYS = {"cart_one": "{{count}} item", "cart_other": "{{count}} items"}
case("keys for each form: more forms than in the source are right", texts(KEYS, {"cart_one": "{{count}} produkt", "cart_few": "{{count}} produkty", "cart_many": "{{count}} produktów", "cart_other": "{{count}} produktu"}) == set())
case("keys for each form: a missing one", texts(KEYS, {"cart_one": "{{count}} produkt", "cart_other": "{{count}} produktu"}) == {("I18-16", "cart")})
case("keys for each form: Japanese has other alone", texts(KEYS, {"cart_other": "{{count}}点"}, "ja.json") == set())
case("keys for each form: a form that is never used", texts(KEYS, {"cart_one": "{{count}}点", "cart_other": "{{count}}点"}, "ja.json") == {("I18-16", "cart")})
case("keys for each form: the number may be missing in one, never in many", texts(KEYS, {"cart_one": "Jeden produkt", "cart_few": "{{count}} produkty", "cart_many": "Produkty", "cart_other": "{{count}} produktu"}) == {("I18-10", "cart_many")})
case("keys for each form: nothing there", texts(KEYS, {}) == {("I18-08", "cart")})
case("a key that only ends like a form is a key", texts({"choose_other": "Choose another"}, {"choose_other": "Wybierz inny"}) == set())
case("ARB: what is said about a text is no text", texts({"@@locale": "en", "a": "Close", "@a": {"description": "Button"}}, {"@@locale": "pl", "a": "Zamknij"}, "app_x.arb") == set())
case("the language of a file", [ic.locale_of(*x) for x in (("de.json", {}), ("app_pt_BR.arb", {}), ("zh-Hant/common.json", {}), ("x.arb", {"@@locale": "sr"}), ("strings.json", {}))] == ["de", "pt-BR", "zh-Hant", "sr", None])
case("without a language the plural forms are said to be not checked", "plural forms NOT CHECKED" in run("texts", TMP / "en.json", TMP / "app_x.arb")[1] or "plural forms NOT CHECKED" in run("texts", TMP / "en.json", TMP / "no2.json")[1] or (TMP / "strings.json").write_text("{}") and "plural forms NOT CHECKED" in run("texts", TMP / "strings.json", TMP / "strings.json")[1])

for what, en, loc, right in (("a percent sign before a word", "Save 50% off", "de", "50 % Rabatt sichern"), ("in French", "100% deductible", "fr", "D\u00e9ductible \u00e0 100\u00a0%"), ("without a space", "50%OFF", "ja", "50%\u30aa\u30d5"),
                             ("beside a variable", "Save 20% on %s", "de", "20 % auf %s sparen"), ("doubled for printf", "%d%% done", "de", "%d\u00a0%% fertig")):
    case("percent, %s: a right translation is no fault" % what, texts({"a": en}, {"a": right}, loc + ".json") == set(), texts({"a": en}, {"a": right}, loc + ".json"))
for what, en, wrong in (("lost %s", "Save 20% on %s", "20 % sparen"), ("lost %1$d behind a digit", "5%1$d files", "5 Dateien"), ("a doubled sign made single", "100%% of %d", "100 % von %d"), ("lost %@", "Hello %@", "Hallo")):
    case("percent, %s is still found" % what, texts({"a": en}, {"a": wrong}, "de.json") == {("I18-10", "a")})
case("the pseudo language keeps a percentage and a variable apart", "%s" in ic.pseudo("50% of %s") and "% of" not in ic.pseudo("50% of %s"), ic.pseudo("50% of %s"))
case("a list is read, item by item", texts({"a": ["One", "Two"]}, {"a": ["Eins"]}, "de.json") == {("I18-08", "a[1]")})
SEL = "{g, select, male {He left} female {She left} other {They left}}"
case("ICU: names of branches are code", texts({"a": SEL}, {"a": "{g, select, m\u00e4nnlich {Er ging} other {Sie gingen}}"}, "de.json") == {("I18-10", "a")})
case("ICU: what may be right in a language is shown and stops nothing", (lambda _: (lambda r: r[0] == 0 and "lacks female" in r[1])(run("texts", TMP / "en.json", TMP / "de.json")))(texts({"a": SEL}, {"a": "{g, select, male {Er ging} other {Sie gingen}}"}, "de.json")))
APO = {"n": ICU, "a": "Delete {name}"}
FR = {"n": "{n, plural, one {# fichier} other {# fichiers}}", "a": "Suppression d'{name}"}
case("an apostrophe swallows a variable where the file is ICU", texts(APO, FR, "fr.json") == {("I18-10", "a")})
case("not in Flutter, and not where nothing is ICU", texts(dict(APO, **{"@@locale": "en"}), dict(FR, **{"@@locale": "fr"}), "app_fr.arb") == set() and texts({"a": APO["a"]}, {"a": FR["a"]}, "fr.json") == set())
case("two versions of the source: a variable changed under its key", texts({"a": "Hi {name}", "b": "x"}, {"a": "Hi {first}"}, "new.json", "en") == {("I18-08", "b"), ("I18-10", "a")})

# --- keys of the code against the file
SRC = TMP / "src_keys"
SRC.mkdir()
(SRC / "a.tsx").write_text("""const t = useTranslations('cart');
const tNav = useTranslations("nav");
t('title'); t('lost'); tNav('home'); t.rich('terms', {});
t(`state.${s}`); t(code);
<p>{t("items", {count})}</p>
""", encoding="utf-8")
(SRC / "b.tsx").write_text("""export function B({t}) { return t('home') + t('nope') + split('x') }
<FormattedMessage id="nav.about" />; intl.formatMessage({ id: "gone.key" })
""", encoding="utf-8")
(SRC / "c.ts").write_text("""const { t, i18n } = useTranslation('common', { keyPrefix: 'cart' });
t('title'); t('bad'); i18n.t('friend', { context: 'male' });
""", encoding="utf-8")
(TMP / "keys.json").write_text(json.dumps({"cart": {"title": "T", "terms": "x", "items_one": "a", "items_other": "b", "state": {"open": "o"}}, "nav": {"home": "H", "about": "A"}, "old": {"x": "y"}, "friend_male": "m"}))
found, notes = ic.keys(SRC, [TMP / "keys.json"])
case("keys: asked for and not there, with the area of the function", sorted(re.search(r"asks for (\S+?)(?: in|,)", x["text"]).group(1) for x in found) == ["cart.bad", "gone.key", "lost", "nope"], found)
case("keys: made while running are counted, not guessed", any(n.startswith("2 keys are made while running") for n in notes), notes)
case("keys: nobody asks for one; plural forms, contexts and families of made keys are asked for", any("1 keys that nobody" in n and n.endswith("old.x") for n in notes), notes)
case("keys: no call at all is no pass", run("keys", TMP / "keys.json", TMP / "keys.json")[0] == 2)
case("a number beside a translated text", codes("n.tsx", "<p>{count} {t('cart.items')}</p>") == ["I18-02"] and codes("n.tsx", "<p>{name} {t('cart.items')}</p>") == [], codes("n.tsx", "<p>{count} {t('cart.items')}</p>"))

# --- pseudo language
x = ic.pseudo("{n, plural, =0 {No files} one {# file in {place}} other {# files}} left")
case("pseudo: a message with plural stays a message", x.startswith("[{n, plural, =0 {") and " one {# fîlé" in x and "{place}" in x and " other {# " in x and "files" not in x, x)
case("pseudo: choice inside plural", "{who, select, other {" in ic.pseudo("{n, plural, other {{who, select, other {Files}}}}"))
(TMP / "app_en.arb").write_text(json.dumps({"@@locale": "en", "a": "Close", "@a": {"description": "Button"}, "l": ["One"]}))
run("pseudo", TMP / "app_en.arb", "--out", TMP / "app_xa.arb")
d = json.loads((TMP / "app_xa.arb").read_text(encoding="utf-8"))
case("pseudo: ARB keeps its descriptions and gets a language of its own, lists are read", d["@@locale"] == "en_XA" and d["@a"] == {"description": "Button"} and d["a"][0] == "[" and d["l"][0][0] == "[", d)

# --- links between languages
B = "https://example.com"


def page(name, lang, links, more=""):
    f = TMP / "site" / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("<!doctype html><html%s><head>%s%s</head></html>" % (' lang="%s"' % lang if lang else "", "".join('<link rel="alternate" hreflang="%s" href="%s">' % x for x in links), more), encoding="utf-8")


def faults():
    return sorted((x["where"].split("site/")[1], x["text"]) for x in ic.pages(TMP / "site", B)[0])


ALL = [("en", B + "/en/"), ("de", B + "/de/"), ("x-default", B + "/")]
page("index.html", "en", ALL); page("en/index.html", "en", ALL); page("de/index.html", "de", ALL)
case("language links that point to each other", faults() == [], faults())
page("de/index.html", "de", [("de", B + "/de/")])
case("a link that does not come back", any("does not link back" in t for _, t in faults()), faults())
page("de/index.html", "de", [("en", B + "/en/"), ("x-default", B + "/")])
case("a page that leaves itself out", ("de/index.html", "the page is not among its own language links") in faults(), faults())
page("de/index.html", None, [("en-UK", "/en/"), ("de", B + "/de/"), ("es-419", B + "/es/")], '<link rel="canonical" href="%s/en/">' % B)
t = " ".join(x for f, x in faults() if f == "de/index.html")
case("codes that search engines do not read, no full address, no language, canonical of another language", all(s in t for s in ("en-UK is not read", "es-419 is not read", "no full address", "does not say its language", "canonical points")), t)
shutil.rmtree(TMP)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
