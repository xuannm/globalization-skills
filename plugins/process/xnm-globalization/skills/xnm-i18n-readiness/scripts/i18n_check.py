#!/usr/bin/env python3
"""Look for what makes an interface hard to translate, in source code and text files; make a pseudo language. Standard library only.

  python i18n_check.py code file-or-folder ...        texts in code, sentences put together, plurals by hand, fixed formats, left and right, sorting, cutting, days
  python i18n_check.py texts en.json de.json [--locale de]     keys, variables, plural forms of the language, broken letters, direction marks (JSON, ARB)
  python i18n_check.py keys src/ en.json                       web: keys the code asks for and the file lacks, keys nobody asks for, keys made while running
  python i18n_check.py pages site/ --base https://example.com  built HTML: language of the page, links between the language versions (hreflang)
  python i18n_check.py pseudo en.json --out en-XA.json [--rtl]      longer texts with marks, to see in the running product what is fixed or cut

For every change of the code (continuous integration):
  code ... --baseline i18n-baseline.json --write      keep the signs of today as known; a person reads the file before it is committed
  code ... --baseline i18n-baseline.json              only new signs are shown and counted
  --block I18-01,I18-02     only these codes fail the run, the others are shown      --skip '*/legacy/*'     leave files out (repeat for more)
  --report github           the lines that GitHub shows beside the change            --report json           for other tools
A line with i18n-ok and a reason in a comment is left out and counted.

It reads files. Whether something is cut, falls back or is formatted rightly shows only in the running product; it is listed as not checked.
Findings in code are signs: a person looks. Exit code: 0 nothing found (or nothing that blocks), 1 found, 2 wrong call.
"""
import collections, fnmatch, hashlib, json, pathlib, re, sys, unicodedata
from html.parser import HTMLParser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qa_check as qa

CODE = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".html", ".htm", ".swift", ".kt", ".java", ".dart", ".py", ".qml", ".xml", ".css", ".scss", ".less",
        ".cpp", ".cc", ".cxx", ".h", ".hpp", ".m", ".mm"}
AWAY = {"node_modules", "dist", "build", ".git", "Pods", ".dart_tool", ".next", "DerivedData"}
# As in qa_check.py: no space flag ("50% off" is not "% o"), and a percent sign straight after a digit is a percentage, unless it is doubled or has a position.
TOKEN = re.compile(r"\{\{[^{}]*\}\}|\$\{[^{}]*\}|\{[^{}\s][^{}]*\}|(?<!\d)%(?:\d+\$)?[-+0#]*\d*(?:\.\d+)?(?:l?l)?[a-zA-Z@%]|(?<=\d)%(?:%|\d+\$[a-zA-Z@])|</?[A-Za-z][^<>]*>|&\w+;")
ATTR = re.compile(r"""\b(?:placeholder|title|alt|aria-label|label)\s*=\s*(["'])((?:(?!\1).)*[^\W\d_]{2}(?:(?!\1).)*)\1""")
MARKS = {"\u200e", "\u200f", "\u061c", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"}


JS, WEB, STYLE, CPP = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}, {".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx"}, {".css", ".scss", ".less"}, {".cpp", ".cc", ".cxx", ".h", ".hpp"}
WORD = r"(?:(?!\1).)*[^\W\d_]{2}(?:(?!\1).)*"                  # a text with two letters in a row, up to the quote that opened it
Q = r"""(["'])(""" + WORD + r")\1"
UI = r"(?:text|title|label|hint|message|placeholder|caption|description|name)"
# (code, kinds of files, sign, what is said). The calls of one platform only: the general signs stand in code().
PLATFORM = [
    ("I18-01", {".xml"}, re.compile(r"""android:(?:text|hint|title|summary|label|contentDescription|dialogTitle|dialogMessage)=(["'])(?![@?])(""" + WORD + r")\1"), "a text in the layout: %s"),
    ("I18-01", {".kt"}, re.compile(r"\b(?:Text|setText|setTitle|setMessage|makeText)\((?:\s*(?:text\s*=|\w+\s*,))?\s*" + Q), "a text in the code: %s"),
    ("I18-01", {".java"}, re.compile(r"\b(?:setText|setTitle|setMessage|setHint|makeText)\((?:\s*\w+\s*,)?\s*" + Q), "a text in the code: %s"),
    ("I18-01", {".swift"}, re.compile(r"(?:\.(?:text|title|placeholder|message|accessibilityLabel)\s*=|setTitle\(|UIAlertController\(title:|Text\(verbatim:)\s*" + Q), "a text that is not looked up: %s"),
    ("I18-01", {".m", ".mm"}, re.compile(r"(?:\.(?:text|title|placeholder)\s*=|setTitle:)\s*@" + Q), "a text that is not looked up: %s"),
    ("I18-01", {".dart"}, re.compile(r"(?:\bText\(|\b(?:labelText|hintText|helperText|errorText|tooltip|semanticLabel|semanticsLabel|label|title):)\s*(?:const\s+Text\(\s*)?" + Q), "a text in the code: %s"),
    ("I18-01", {".qml"}, re.compile(r"\b(?:text|title|placeholderText|label|informativeText|Accessible\.name)\s*:\s*" + Q), "a text without qsTr: %s"),
    ("I18-01", CPP, re.compile(r"\b(?:setText|setWindowTitle|setToolTip|setTitle|setPlaceholderText|setStatusTip|QLabel|QPushButton|QCheckBox|QAction)\(\s*" + Q), "a text without tr(): %s"),
    ("I18-01", JS, re.compile(r"(?:\b(?:alert|confirm)\(|\.(?:textContent|innerText)\s*=|document\.title\s*=)\s*" + Q), "a text in the code: %s"),
    ("I18-03", {".kt", ".dart", ".swift"}, re.compile(r"""==\s*1\)?\s*\??\s*(["'])[^"']*\1\s*(?:else|:)\s*["']()"""), "plural by hand. Languages have one to six forms: use the plural of the platform%s"),
    ("I18-04", {".kt", ".java", ".swift", ".dart", ".qml"} | CPP, re.compile(r"""(?:SimpleDateFormat|ofPattern|DateFormat|dateFormat\s*=|formatDate(?:Time)?|toString|toLocale(?:Date|Time)?String)\s*\(?[^"'()]*(["'])((?=[^"']*[dMyHh])(?!yyyy-MM-dd)[dMyHhmsaEL .,:/\-]{3,})\1"""), "a fixed pattern for date or time: %s"),
    ("I18-04", {".swift", ".kt", ".java"}, re.compile(r"""String(?:\.format)?\((?:format:\s*)?(["'])([^"']*%[\d.,]*[df][^"']*)\1"""), "a number by a pattern, without saying for which language: %s"),
    ("I18-05", {".kt", ".swift", ".dart"} | CPP, re.compile(r"(\.(?:uppercase|uppercased|lowercased|lowercase|toUpper|toLower)\(())\)"), "capitals by code%s: wrong for Turkish i when the language is not the right one, without meaning for many scripts"),
    ("I18-05", {".xml", ".qml"}, re.compile(r"""(textAllCaps=["']true|Font\.AllUppercase)()"""), "capitals by the style%s: without meaning for many scripts; longer text gets longer still"),
    ("I18-06", {".xml"}, re.compile(r"""(android:(?:layout_)?(?:margin|padding|alignParent|to|align|constraint)\w*(?:Left|Right)(?:Of|_to\w+)?=|(?:gravity|textAlignment)=["'][^"']*\b(?:left|right)\b|app:layout_constraint(?:Left|Right)_)()"""), "left or right is fixed%s: use Start and End"),
    ("I18-06", {".xml"}, re.compile(r"""(android:supportsRtl=["']false)()"""), "the whole app is kept from left to right%s"),
    ("I18-06", {".dart"}, re.compile(r"\b(EdgeInsets\.(?:only|fromLTRB)\([^)]*(?:left|right)|Alignment\.(?:top|center|bottom)(?:Left|Right)|TextAlign\.(?:left|right)|Positioned\([^)]*(?:left|right)|BorderRadius\.only\([^)]*(?:Left|Right))()"), "left or right is fixed%s: use the Directional class, start and end"),
    ("I18-06", {".swift", ".m", ".mm"}, re.compile(r"(\b(?:leftAnchor|rightAnchor)\b|\.textAlignment\s*=\s*(?:\.|NSTextAlignment)(?:left|right|Left|Right))()"), "left or right is fixed%s: leading, trailing, natural"),
    ("I18-06", {".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx"}, re.compile(r"""\bclass(?:Name)?=(["'])(?:(?!\1).)*?((?<![\w-])-?(?:[mp][lr]-[\w.\[]+|(?:left|right)-[\d\[]\S*|text-(?:left|right)|(?:float|rounded|border)-(?:l|r|left|right))(?![\w]))"""), "a class with left or right: %s. Use its start and end form"),
    ("I18-06", STYLE | {".vue", ".svelte", ".html", ".htm"}, re.compile(r"(\bfloat:\s*(?:left|right)|\bborder-(?:top|bottom)-(?:left|right)-radius)()"), "left or right is fixed%s: inline-start and inline-end"),
    ("I18-11", JS, re.compile(r"(\.(?:sort|toSorted)\(\s*())\)"), "sorted by code%s: Z before a, ä after z. Texts for people: a collator of the language"),
    ("I18-11", JS | {".swift", ".dart", ".kt", ".java"}, re.compile(r"(\.%s\s*[<>]\s*[\w$.]+\.%s\b|sorted(?:By|With)?\s*\{\s*it\.%s\s*\}|\.%s\.compareTo\()()" % (UI, UI, UI, UI)), "texts compared by code%s: use the order of the language"),
    ("I18-12", JS | {".java", ".kt", ".dart"}, re.compile(r"""(\.(?:slice|substr|substring|take)\((?:0,\s*)?[\w.]+\)\s*\}?\s*(?:\+\s*["'`]\s*)?(?:\.\.\.|\u2026))()"""), "a text is cut by code units%s: this splits emoji and letters with marks. Let the layout cut, or count graphemes"),
    ("I18-13", JS, re.compile(r"""(new Date\(\s*["'`]\d{4}-\d\d-\d\d["'`]\s*\))()"""), "a date without a time is read as midnight UTC%s: west of Greenwich it shows the day before"),
    ("I18-13", CODE - STYLE - {".xml"}, re.compile(r"([+-]\s*(?:\w+\s*\*\s*)?(?:24\s*\*\s*(?:60\s*\*\s*60|3600)|86_?400(?:_?000)?)\b)()"), "a day counted as 24 hours%s: wrong when the clock changes. Add days in the calendar of the zone"),
    ("I18-14", {".html", ".htm"}, re.compile(r"(<html(?![^>]*\blang=)[^>]*>)()", re.I), "the page does not say its language%s"),
    ("I18-14", {".jsx", ".tsx"}, re.compile(r"""<html[^>]*\blang=(["'])([\w-]+)\1"""), "the language of the page is fixed: %s"),
    ("I18-15", CODE - STYLE - {".xml"}, re.compile(r"(\^\[(?:a-zA-Z|A-Za-z)(?![^\]]*(?:0-9|\\d|_))[^\]]*\][+*{])()"), "only the letters of English pass%s: names and words of other languages are refused"),
]


COUNTED = re.compile(r"\$?\{\s*(?:[\w.]+\.)?(?:n|count|total|length|size|\w+Count)\s*\}\s*\$?\{\s*(?:[\w.]+\.)?\$?t\(", re.ASCII)


def lines_of(path, style=False):
    text = path.read_text(encoding="utf-8", errors="replace")
    away = r"(?s)/\*(?:(?!\*/|i18n-ok).)*\*/|<!--(?:(?!-->|i18n-ok).)*-->" + ("" if style else r"|<style\b.*?</style>")
    text = re.sub(away, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    return text.split("\n")


def code(paths, skip=(), passed=None):
    """(signs, number of files). A line that somebody marked with i18n-ok goes to the list `passed` instead."""
    out = []
    files = [f for p in paths for f in ([pathlib.Path(p)] if pathlib.Path(p).is_file() else sorted(x for x in pathlib.Path(p).rglob("*") if not AWAY & set(x.relative_to(p).parts)))
             if f.suffix.lower() in CODE and not any(fnmatch.fnmatch(f.as_posix(), s) for s in skip)]
    for f in files:
        script, kind = False, f.suffix.lower()
        if kind == ".xml" and not re.search(r"xmlns:android|<manifest", f.read_text(encoding="utf-8", errors="replace")):
            continue                                          # not a layout or manifest: files with texts are read by `texts` or l10n_files.py
        rows = lines_of(f, kind in STYLE)
        for n, line in enumerate(rows, 1):
            start = len(out)
            if "i18n-ok" in line:
                if passed is not None:
                    passed.append("%s:%d" % (f, n))
                continue
            say = lambda c, t: out.append({"code": c, "where": "%s:%d" % (f, n), "text": t, "file": f.as_posix(), "line": n, "source": line.strip()})
            if "<script" in line:
                script = True
            bare = re.sub(r"^\s*(//|#).*" if kind == ".py" else r"^\s*//.*", "", line)
            markup = f.suffix.lower() in (".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx")
            if markup and not (script and f.suffix.lower() in (".html", ".htm", ".vue", ".svelte")):
                for t in re.findall(r">([^<>{}]*[^\W\d_]{2}[^<>{}]*)<", bare):
                    if not re.search(r"=>|&&|\|\|", t):
                        say("I18-01", "a text stands in the code: %s" % t.strip()[:60])
                alone, before, after = bare.strip(), next((x.strip() for x in reversed(rows[:n - 1]) if x.strip()), ""), next((x.strip() for x in rows[n:] if x.strip()), "")
                if re.match(r"[^\W\d_]", alone) and re.search(r"[^\W\d_]{2}", alone) and not re.search(r"[<>{}=;]", alone) and re.search(r"(?<![=\-])>$", before) and after.startswith("<"):
                    say("I18-01", "a text stands in the code: %s" % alone[:60])                       # a text on a line of its own, between two tags
                for _, t in ATTR.findall(bare):
                    say("I18-01", "a text in an attribute: %s" % t[:60])
            for m in re.finditer(r"""(?:["'`][^"'`]*[^\W\d_]{2}[^"'`]*\s["'`]\s*\+\s*[\w(])|(?:[\w)]\s*\+\s*["'`]\s[^"'`]*[^\W\d_]{2})""", bare):
                say("I18-02", "a sentence is put together: %s. Other languages have another order" % m.group(0)[:60])
            if re.search(r"""\bt\([^)]*\)\s*\+\s*(?:["'`]|\bt\()""", bare):
                say("I18-02", "translated pieces are put together")
            if re.search(r"""[=!]==?\s*1\s*\?\s*["'`][^"'`]*["'`]\s*:\s*["'`]""", bare) or re.search(r"\(s\)", bare) and "%n" not in bare and re.search(r"[\"'`>]", bare):
                say("I18-03", "plural by hand. Languages have one to six forms: ICU plural")
            if re.search(r"""\.toFixed\(\d\)|format\(\s*["'](?:MM|DD|dd|yyyy|YYYY)[^"']*["']|strftime\(|["'][dDMmyY]{1,4}[/.][dDMmyY]{1,4}[/.][dDMmyY]{2,4}["']""", bare):
                say("I18-04", "a fixed form for number or date: use the format of the language")
            if re.search(r"""(?:["'`>]\s*[%s]\s*["'`]?\s*\+?\s*[\w{$])""" % ("€£" if kind in (".dart", ".kt") else "$€£"), bare) and "$ {" not in bare and not re.search(r"`[^`]*\$\{", bare):
                say("I18-04", "a currency sign beside a value: place and sign differ")
            if re.search(r"\.to(?:Upper|Lower)Case\(\)|text-transform:\s*uppercase", bare):
                say("I18-05", "capitals by code: wrong for Turkish i, German ß, without meaning for many scripts")
            if kind in JS and COUNTED.search(bare):
                say("I18-02", "a number stands beside a translated text: %s. Put it into the message, with plural" % COUNTED.search(bare).group(0)[:60])
            if re.search(r"\b(?:margin|padding|border)-(?:left|right)\b|\btext-align:\s*(?:left|right)|\b(?:left|right):\s*\d|\.(?:padding|margin)(?:Left|Right)\b", bare):
                say("I18-06", "left or right is fixed: start and end follow the direction")
            if re.search(r"\bdirection:\s*(?:rtl|ltr)", bare):
                say("I18-06", "the direction is fixed in the style: it belongs to the language (dir)")
            told = {x["code"] for x in out[start:]} - {"I18-01"}                               # said once for a line, except texts
            for c, kinds, sign, words in PLATFORM:
                if kind in kinds and c not in told:
                    for t in dict.fromkeys(m.group(2).strip() for m in sign.finditer(bare)):
                        say(c, words % t[:60])
    seen, one = set(), []
    for x in out:                                             # two rules may see the same thing
        if (x["code"], x["where"], x["text"]) not in seen:
            seen.add((x["code"], x["where"], x["text"]))
            one.append(x)
    return one, len(files)


def flat(data, at=""):
    if isinstance(data, dict):
        return {k2: v2 for k, v in data.items() for k2, v2 in flat(v, at + "." + k if at else k).items()}
    if isinstance(data, list):
        return {k2: v2 for i, v in enumerate(data) for k2, v2 in flat(v, "%s[%d]" % (at, i)).items()}
    return {at: data} if isinstance(data, str) else {}


def once(pairs):
    keys = [k for k, _ in pairs]
    twice = {k for k in keys if keys.count(k) > 1}
    if twice:
        raise ValueError("a key stands twice: " + ", ".join(sorted(twice)))
    return dict(pairs)


FORM = re.compile(r"_(zero|one|two|few|many|other)$")
TAG = re.compile(r"[a-z]{2,3}(?:[-_][A-Z][a-z]{3})?(?:[-_](?:[A-Z]{2}|\d{3}))?")


def locale_of(path, data):
    """The language of a file: what it says itself (@@locale), else its name (de.json, app_de.arb, de/common.json). None if neither does."""
    path = pathlib.Path(path)
    for name in [data.get("@@locale", ""), path.stem] + [m.group(0) for m in [re.search(r"(?<=[_.-])%s$" % TAG.pattern, path.stem)] if m] + [path.parent.name]:
        if TAG.fullmatch(name) and re.split("[-_]", name)[0] in qa.CARDINAL:
            return name.replace("_", "-")
    return None


def forms_of(locale):
    """The plural forms that texts of this language need, and those that may be there. None: not known."""
    lang = locale.split("-")[0].lower() if locale else None
    if lang not in qa.CARDINAL:
        return None
    need = qa.CARDINAL[lang] | {"other"}
    return need, need | {"zero"} | ({"many"} if lang in qa.MANY_OPTIONAL else set())


def families(texts_):
    """{key without its ending: {form: text}} for keys such as cart_one, cart_other. A family has the form other."""
    out = collections.defaultdict(dict)
    for k, v in texts_.items():
        m = FORM.search(k)
        if m:
            out[k[:m.start()]][m.group(1)] = v
    return {k: v for k, v in out.items() if "other" in v and len(v) > 1 or "other" in v and re.search(r"\{\{\s*count", v["other"])}


def texts(source, target, locale=None):
    raw = pathlib.Path(target).read_bytes()
    out = []
    say = lambda c, w, t: out.append({"code": c, "where": w, "text": t})
    if raw.startswith(b"\xef\xbb\xbf"):
        say("I18-07", target, "starts with a byte order mark: some readers fail on it")
    try:
        b = flat(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=once))
    except UnicodeDecodeError:
        return [{"code": "I18-07", "where": target, "text": "is not UTF-8"}]
    a = flat(json.loads(pathlib.Path(source).read_text(encoding="utf-8-sig"), object_pairs_hook=once))
    locale = locale or locale_of(target, b)
    a, b = ({k: v for k, v in x.items() if not k.startswith("@")} for x in (a, b))         # ARB: what stands under @ is about a text
    forms, plural = forms_of(locale), families(a)
    for k, given in plural.items():                                                        # i18next and others: one key for each form
        mine = {f: b.pop(k + "_" + f) for f in ("zero", "one", "two", "few", "many", "other") if k + "_" + f in b}
        for f in given:
            a.pop(k + "_" + f)
        if not mine:
            say("I18-08", k, "is missing in all its plural forms: the product will fall back or show the key")
            continue
        if forms and not re.search(r"_ordinal$", k):
            if forms[0] - set(mine):
                say("I18-16", k, "plural forms missing for %s: %s" % (locale, ", ".join(sorted(forms[0] - set(mine)))))
            if set(mine) - forms[1]:
                say("I18-16", k, "plural forms that %s never uses: %s" % (locale, ", ".join(sorted(set(mine) - forms[1]))))
        want = set(TOKEN.findall(given["other"]))
        for f, y in mine.items():
            lost, more = want - set(TOKEN.findall(y)), set(TOKEN.findall(y)) - want
            if more or {x for x in lost if not (f in ("zero", "one", "two") and re.search(r"count", x))}:
                say("I18-10", k + "_" + f, "variables or tags differ from the source: %s" % sorted(more | lost))
            if not unicodedata.is_normalized("NFC", y):
                say("I18-07", k + "_" + f, "letters are taken apart (not NFC): search and comparison fail")
    icu = not str(target).endswith(".arb") and any(qa.ICU.search(v) for x in (a, b) for v in x.values())
    for k in a:
        if k not in b:
            say("I18-08", k, "is missing: the product will fall back or show the key")
    for k in b:
        if k not in a:
            say("I18-08", k, "is not in the source any more")
    for k in a.keys() & b.keys():
        x, y = a[k], b[k]
        if not y.strip() and x.strip():
            say("I18-08", k, "is empty")
        if not unicodedata.is_normalized("NFC", y):
            say("I18-07", k, "letters are taken apart (not NFC): search and comparison fail")
        if "\ufffd" in y or re.search(r"Ã[\x80-\xbf¡-¿]|â€|Ä[\x80-\xbf]|á»", y):
            say("I18-07", k, "broken letters: read in a wrong encoding once: %s" % y[:40])
        opened = sum(c in "\u202a\u202b\u202d\u202e\u2066\u2067\u2068" for c in y) - sum(c in "\u202c\u2069" for c in y)
        if opened:
            say("I18-09", k, "a direction mark is opened and not closed, or the other way round")
        if any(unicodedata.bidirectional(c) in ("R", "AL") for c in y) and TOKEN.search(y) and not MARKS & set(y):
            say("I18-09", k, "text from right to left with a variable: see in the product whether the order holds (isolate it)")
        if icu and qa.quoted_away(y):
            say("I18-10", k, "an apostrophe swallows the variable or tag behind it: %s. Write \u2019 or ''" % ", ".join(dict.fromkeys(qa.quoted_away(y))))
        if qa.ICU.search(x) or qa.ICU.search(y):
            lost = qa.icu_faults(x, y, locale or "")
            if y.count("{") != y.count("}"):
                say("I18-10", k, "the braces of the message do not close")
            elif qa.icu_names(x, y, locale or ""):
                say("I18-10", k, "ICU: " + qa.icu_names(x, y, locale or ""))
            elif len(re.findall(r"(?<![\w=#])other\s*\{", y)) < len(qa.ICU.findall(y)):
                say("I18-10", k, "the branch other is missing")
            else:
                for level, words in lost:
                    say("I18-10", k, words)
                    out[-1]["soft"] = level == "WARN"                                      # may be right in this language: shown, never stops a change
            if forms and y.count("{") == y.count("}"):
                for words in qa._check_plurals(y, locale):
                    say("I18-16", k, words[0].lower() + words[1:])
            continue
        p, q = TOKEN.findall(x), TOKEN.findall(y)
        if collections.Counter(p) != collections.Counter(q):
            say("I18-10", k, "variables or tags differ: %s / %s" % (p, q))
        elif [t for t in p if re.match(r"%[-+0#\d.]*[a-zA-Z@]", t)] != [t for t in q if re.match(r"%[-+0#\d.]*[a-zA-Z@]", t)] and len(set(p)) > 1:
            say("I18-10", k, "variables without numbers changed their order: %s / %s. Use %%1$s" % (p, q))
    return out


WEB_CODE = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".mjs"}
MAKER = re.compile(r"""(?:const|let|var)\s+(?:\{\s*t\s*(?::\s*(\w+))?[^}=]*\}|\[\s*(\w+)[^\]]*\]|(\w+))\s*=\s*(?:await\s+)?(?:useTranslations?|getTranslations)\(([^()]*)\)""")
NAMED = re.compile(r"""(?:\bformatMessage\(\s*\{\s*id:|<FormattedMessage\b[^>]*?\bid=|\bi18nKey=|<i18n-t\b[^>]*?\bkeypath=|\bid:(?=\s*["'][^"']+["']\s*,\s*(?:defaultMessage|description):))\s*\{?\s*(["'])([^"'`]+)\1""")


def keys(folder, files, skip=()):
    """(findings, notes). Keys the code of a web product asks for, against the file of the source language. Only what stands in the code can be seen."""
    have = {}
    for f in files:
        data = flat(json.loads(pathlib.Path(f).read_text(encoding="utf-8-sig"), object_pairs_hook=once))
        have.update({(pathlib.Path(f).stem + ":" + k if len(files) > 1 else k): k for k in data if not k.startswith("@")})
    bare = collections.defaultdict(set)                                     # key without file name and plural form -> names in the files
    for name, k in have.items():
        for x in {k, FORM.sub("", k), FORM.sub("", k).replace("_ordinal", "")}:
            bare[x].add(name)
            if len(files) > 1:
                bare[name.split(":")[0] + ":" + x].add(name)
                bare[name.split(":")[0] + "." + x].add(name)
    used, out, made, unsure, calls = set(), [], [], [], 0
    root = pathlib.Path(folder)
    for f in [root] if root.is_file() else sorted(x for x in root.rglob("*") if not AWAY & set(x.relative_to(root).parts)):
        if f.suffix.lower() not in WEB_CODE or any(fnmatch.fnmatch(f.as_posix(), s) for s in skip):
            continue
        rows = [re.sub(r"^\s*//.*", "", line) for line in lines_of(f)]
        text = "\n".join(rows)
        makers = [(m.start(), m.group(1) or m.group(2) or m.group(3) or "t", m.group(4)) for m in MAKER.finditer(text)]
        names = "|".join(sorted({re.escape(n) for _, n, _ in makers} | {"t", r"\$t", r"\$tc"}, key=len, reverse=True))
        found = [(m.start(), m.group(2), None) for m in NAMED.finditer(text)]
        for m in re.finditer(r"(?<![\w$])(%s)(?:\.(?:rich|markup|raw|has))?\(\s*" % names, text):
            before = [x for x in makers if x[0] < m.start() and x[1] == m.group(1)]
            found.append((m.start(), text[m.end():m.end() + 300], before[-1][2] if before and text[m.start() - 1:m.start()] != "." else ""))
        used |= {n for x in re.findall(r"""["'`]([^"'`\s]+)["'`]""", text) if x in bare for n in bare[x]}                 # the key stands there, in a table or a constant
        for at, rest, scope in sorted(found, key=lambda x: x[0]):
            line = text.count("\n", 0, at) + 1
            where, prefix, space = "%s:%d" % (f, line), "", ""
            if scope is None:
                key = rest
            else:
                m = re.match(r"""(["'`])((?:(?!\1)[^\\\n])*)\1\s*([,)+?])?""", rest)
                stem = re.match(r"""["'`]([\w.:-]*)""", rest)
                first, kp = re.match(r"""\s*["']([^"']+)["']""", scope or ""), re.search(r"""(?:keyPrefix|namespace):\s*["']([^"']+)["']""", scope or "")
                if re.search(r"[^\s]", scope or "") and not first and not kp:
                    unsure.append(where)
                    continue
                space = first.group(1) if first else ""
                prefix = kp.group(1) + "." if kp else ""
                if not m or "${" in m.group(2) or m.group(3) in ("+", None):
                    if re.match(r"[)\s]*$", rest[:1]):
                        continue
                    calls += 1
                    made.append(where)
                    start = prefix + (stem.group(1) if stem else "")
                    if start and (stem and stem.group(1) or prefix):
                        used |= {n for x, ns in bare.items() if x.startswith(start) or space and x.startswith(space + "." + start) for n in ns}
                    continue
                key = m.group(2)
            calls += 1
            tries = [prefix + key] + ([space + "." + prefix + key, space + ":" + prefix + key] if space else [])
            hit = [bare[x] for x in tries if x in bare] or [ns for x, ns in bare.items() if any(x.startswith(t + "_") for t in tries)]      # context of i18next: friend_male
            if hit:
                used |= set().union(*hit)
            elif scope == "" and any(x.endswith("." + key) for x in bare):
                unsure.append(where)                                        # the function came from elsewhere: its area is not known here
                used |= {n for x, ns in bare.items() if x.endswith("." + key) for n in ns}
            else:
                out.append({"code": "I18-08", "where": where, "text": "the code asks for %s%s, the file has no such key" % (prefix + key, " in %s" % space if space else ""), "file": f.as_posix(), "line": line, "source": rows[line - 1].strip()})
    if not calls and not unsure:
        raise ValueError("no call for a text found: t(), $t(), formatMessage, FormattedMessage, i18nKey are known")
    idle = sorted(set(have) - used)
    notes = ["%d calls compared with %d keys" % (calls - len(made), len(have))]
    if made:
        notes.append("%d keys are made while running and could not be compared: %s" % (len(made), ", ".join(made[:5]) + (" ..." if len(made) > 5 else "")))
    if unsure:
        notes.append("%d calls whose area is not known here: %s" % (len(unsure), ", ".join(unsure[:5]) + (" ..." if len(unsure) > 5 else "")))
    if idle:
        notes.append("%d keys that nobody seems to ask for (no proof: server, other repositories and keys made while running are not seen): %s" % (len(idle), ", ".join(idle[:10]) + (" ..." if len(idle) > 10 else "")))
    return out, notes


ACCENT = str.maketrans("aAcCdDeEiInNoOsSuUyYzZ", "åÅçÇđĐéÉîÎñÑöÖšŠûÛýÝžŽ")
LONGER = "one two three four five six " * 9


def close_of(text, i):
    """The place of the brace that closes the one at i, or -1."""
    depth = 0
    for j in range(i, len(text)):
        depth += (text[j] == "{") - (text[j] == "}")
        if not depth:
            return j
    return -1


def accents(text):
    """Letters of the texts changed; variables, tags and the words that steer a message with plural or choice kept."""
    out, i = "", 0
    while i < len(text):
        m = qa.ICU.match(text, i)
        end = close_of(text, i) if m else -1
        if end > 0:
            out += m.group(0)
            i = m.end()
            while i < end:                                                                 # name of a branch, then its text
                if text[i] == "{":
                    stop = close_of(text, i)
                    out += "{" + accents(text[i + 1:stop]) + "}"
                    i = stop + 1
                else:
                    out += text[i]
                    i += 1
            continue
        m = TOKEN.match(text, i)
        out += m.group(0) if m else text[i].translate(ACCENT)
        i = m.end() if m else i + 1
    return out


def pseudo(text, rtl=False):
    seen = re.sub(TOKEN, "", text)
    more = max(1, round(len(seen) * (0.8 if len(seen) < 12 else 0.4)))
    out = "[" + accents(text) + " " + LONGER[:more].strip() + "]"
    return "\u2067" + out + "\u2069" if rtl else out


REGION = re.compile(r"[a-z]{2}(?:-[A-Z][a-z]{3})?(?:-[A-Z]{2})?", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang, self.links, self.canonical, self.html = None, [], None, False

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "html":
            self.html, self.lang = True, a.get("lang", "").strip() or None
        if tag == "link" and "hreflang" in a and "alternate" in a.get("rel", "").lower().split():
            self.links.append((a["hreflang"].strip(), a.get("href", "").strip()))
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical = a.get("href", "").strip()


FULL = re.compile(r"https?://", re.I)


def full(base, u):
    """The whole address of a link that stands on the first page of base. Text only, nothing is opened."""
    if FULL.match(u):
        return u
    if u.startswith("//"):
        return base.split(":")[0] + ":" + u
    return "/".join(base.split("/")[:3]) + u if u.startswith("/") else base + (u[2:] if u.startswith("./") else u)


def pages(folder, base):
    """Signs in built pages. The rules for hreflang are those of Google Search Central, "Localized versions of your page"."""
    root, out, seen = pathlib.Path(folder), [], {}
    if not FULL.match(base) or not root.is_dir():
        raise ValueError("a folder with built pages and --base https://... are needed")
    base = base.rstrip("/") + "/"
    same = lambda u: re.sub(r"(?:/index\.html?|/|\.html?)$", "", full(base, u).split("#")[0])
    for f in sorted(root.rglob("*.htm*")):
        p = Page()
        p.feed(f.read_text(encoding="utf-8", errors="replace"))
        if p.html:
            seen[same(f.relative_to(root).as_posix() if f.stem != "index" or f.parent != root else "")] = (f, p)
    for url, (f, p) in seen.items():
        say = lambda t: out.append({"code": "I18-14", "where": f.as_posix(), "text": t, "file": f.as_posix(), "line": 1, "source": t})
        if not p.lang:
            say("the page does not say its language (html lang)")
        codes = [c.lower() for c, _ in p.links]
        for c in sorted({c for c in codes if codes.count(c) > 1}):
            say("two links for the language %s" % c)
        for c, href in p.links:
            if c.lower() != "x-default" and (not REGION.fullmatch(c) or c.lower().split("-")[-1] in ("uk", "eu", "un") and "-" in c):
                say("hreflang %s is not read by search engines: language of two letters, then script or country (en-GB, zh-Hant)" % c)
            if not FULL.match(href):
                say("the link for %s has no full address: %s" % (c, href[:80]))
            other = seen.get(same(href))
            if other and other[1] is not p and url not in {same(h) for _, h in other[1].links}:
                say("%s does not link back: search engines ignore both links" % href[:80])
        if p.links and url not in {same(h) for _, h in p.links}:
            say("the page is not among its own language links")
        if p.links and p.canonical and same(p.canonical) != url and same(p.canonical) in {same(h) for _, h in p.links}:
            say("canonical points to another language: this version may not be shown in search")
        own = [c for c, h in p.links if same(h) == url and c.lower() != "x-default"]
        if p.lang and own and not any(c.split("-")[0].lower() == p.lang.split("-")[0].lower() for c in own):
            say("the page says it is %s, its link says %s" % (p.lang, own[0]))
    return out, len(seen)


def mark(f):
    """What a sign is known by: code, file and the line itself, not its number, so that lines added above change nothing."""
    return "%s|%s|%s" % (f["code"], f["file"], hashlib.sha256(re.sub(r"\s+", " ", f["source"]).encode()).hexdigest()[:16])


def known(path):
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("signs"), dict):
        raise ValueError("%s is no file of known signs: make one with --write" % path)
    return collections.Counter(data["signs"])


def report(found, style):
    if style == "json":
        print(json.dumps([{k: v for k, v in f.items() if k != "source"} for f in found], ensure_ascii=False, indent=1))
        return
    esc = lambda s, more="": "".join("%%%02X" % ord(c) if c in "%\r\n" + more else c for c in str(s))
    for f in found:
        if style == "github":
            place = "file=%s,line=%d," % (esc(f["file"], ":,"), f["line"]) if "file" in f else ""
            print("::%s %stitle=%s::%s" % ("error" if f.get("blocks") else "warning", place, f["code"], esc(f["text"] if place else f["where"] + ": " + f["text"])))
        else:
            print("%s  %s: %s" % (f["code"], f["where"], f["text"]))


def options(argv):
    """(what stands alone, {option: value})"""
    one, many, flags, alone = {}, [], set(), []
    todo = list(argv)
    while todo:
        x = todo.pop(0)
        if x in ("--rtl", "--write"):
            flags.add(x[2:])
        elif x in ("--baseline", "--block", "--report", "--locale", "--base", "--out", "--skip"):
            if not todo:
                raise ValueError("%s needs a value" % x)
            many.append(todo.pop(0)) if x == "--skip" else one.__setitem__(x[2:], todo.pop(0))
        elif x.startswith("--"):
            raise ValueError("%s is not known" % x)
        else:
            alone.append(x)
    if one.get("report", "text") not in ("text", "github", "json"):
        raise ValueError("--report takes text, github or json")
    if "write" in flags and "baseline" not in one:
        raise ValueError("--write needs --baseline <file>")
    return alone, one, many, flags


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        alone, opt, skip, flags = options(argv)
        style, notes, passed = opt.get("report", "text"), [], []
        if alone[:1] == ["code"] and len(alone) > 1:
            for p in alone[1:]:
                if not pathlib.Path(p).exists():
                    raise ValueError("%s is not there" % p)
            found, n = code(alone[1:], skip, passed)
            if not n:
                raise ValueError("no source file found")
            not_ = "in %d files. NOT CHECKED, because it needs the running product: text that is cut, fallback, real formats, right to left" % n
            if passed:
                notes.append("%d lines are marked i18n-ok and left out" % len(passed))
        elif alone[:1] == ["texts"] and len(alone) == 3:
            found, not_ = texts(alone[1], alone[2], opt.get("locale")), "in the text file. NOT CHECKED: glyphs of the font, length on the screen, what the product does with a missing key"
            lang = opt.get("locale") or locale_of(alone[2], flat(json.loads(pathlib.Path(alone[2]).read_text(encoding="utf-8-sig"))))
            if not forms_of(lang):
                notes.append("plural forms NOT CHECKED: the language of the file is not known here. Name it with --locale")
        elif alone[:1] == ["keys"] and len(alone) > 2:
            if not pathlib.Path(alone[1]).exists():
                raise ValueError("%s is not there" % alone[1])
            found, notes = keys(alone[1], alone[2:], skip)
            not_ = "between code and text file"
        elif alone[:1] == ["pages"] and len(alone) == 2:
            found, n = pages(alone[1], opt.get("base", ""))
            if not n:
                raise ValueError("no page found")
            not_ = "in %d pages. NOT CHECKED: language links in a sitemap or in HTTP headers, pages outside this folder, what the server sends to whom" % n
        elif alone[:1] == ["pseudo"] and len(alone) == 2 and "out" in opt:
            data = json.loads(pathlib.Path(alone[1]).read_text(encoding="utf-8-sig"))
            walk = lambda d: {k: v if k.startswith("@") else walk(v) for k, v in d.items()} if isinstance(d, dict) else [walk(x) for x in d] if isinstance(d, list) else pseudo(d, "rtl" in flags) if isinstance(d, str) else d
            data = walk(data)
            if "@@locale" in data:
                data["@@locale"] = "ar_XB" if "rtl" in flags else "en_XA"
            pathlib.Path(opt["out"]).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("written. Load it in the product: text without brackets is fixed in the code, a missing bracket at the end is cut text")
            return 0
        else:
            print(__doc__)
            return 2
        if "baseline" in opt:
            if alone[0] != "code":
                raise ValueError("--baseline goes with code")
            now = collections.Counter(mark(f) for f in found)
            if "write" in flags:
                pathlib.Path(opt["baseline"]).write_text(json.dumps({"about": "Known signs of i18n_check.py, by code, file and line of text. Read before committing. New signs fail the check; repair old ones and write again.",
                                                                     "signs": dict(sorted(now.items()))}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print("%d signs kept as known in %s. Read them: a real fault among them stays hidden from now on" % (len(found), opt["baseline"]))
                return 0
            old = known(opt["baseline"])
            left, new = collections.Counter(old), []
            for f in found:
                if left[mark(f)] > 0:
                    left[mark(f)] -= 1
                else:
                    new.append(f)
            notes.append("%d known signs not shown" % (len(found) - len(new)))
            if sum(left.values()):
                notes.append("%d known signs are gone: write the file again, so that they cannot come back" % sum(left.values()))
            found = new
        block = {c.strip() for c in opt["block"].split(",")} if "block" in opt else None
        if block and [c for c in block if not re.fullmatch(r"I18-\d\d", c)]:
            raise ValueError("--block takes codes such as I18-01,I18-10")
        for f in found:
            f["blocks"] = (block is None or f["code"] in block) and not f.pop("soft", False)
        report(found, style)
        stops = sum(f["blocks"] for f in found)
        end = "%d signs%s %s" % (len(found), ", %d of them block," % stops if block is not None or stops < len(found) else "", not_)
        print("\n".join([end] + notes), file=sys.stderr if style == "json" else sys.stdout)
        return 1 if stops else 0
    except (OSError, ValueError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
