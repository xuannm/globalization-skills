#!/usr/bin/env python3
"""Look for what makes an interface hard to translate, in source code and text files; make a pseudo language. Standard library only.

  python i18n_check.py code file-or-folder ...        texts in code, sentences put together, plurals by hand, fixed formats, left and right
  python i18n_check.py texts en.json de.json          keys, letters that are broken or not in the usual form, direction marks, fallback
  python i18n_check.py pseudo en.json --out en-XA.json [--rtl]      longer texts with marks, to see in the running product what is fixed or cut

It reads files. Whether something is cut, falls back or is formatted rightly shows only in the running product; it is listed as not checked.
Findings in code are signs: a person looks. Exit code: 0 nothing found, 1 found, 2 wrong call.
"""
import collections, json, pathlib, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qa_check as qa

CODE = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".html", ".htm", ".swift", ".kt", ".java", ".dart", ".py", ".qml"}
TOKEN = re.compile(r"\{\{[^{}]*\}\}|\$\{[^{}]*\}|\{[^{}\s][^{}]*\}|%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?(?:l?l)?[a-zA-Z@%]|</?[A-Za-z][^<>]*>|&\w+;")
ATTR = re.compile(r"""\b(?:placeholder|title|alt|aria-label|label)\s*=\s*(["'])((?:(?!\1).)*[^\W\d_]{2}(?:(?!\1).)*)\1""")
MARKS = {"\u200e", "\u200f", "\u061c", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"}


def lines_of(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"(?s)<style\b.*?</style>|/\*.*?\*/|<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    return text.split("\n")


def code(paths):
    out = []
    files = [f for p in paths for f in ([pathlib.Path(p)] if pathlib.Path(p).is_file() else sorted(pathlib.Path(p).rglob("*")))
             if f.suffix.lower() in CODE and not {"node_modules", "dist", "build", ".git"} & set(f.parts)]
    for f in files:
        script = False
        for n, line in enumerate(lines_of(f), 1):
            say = lambda c, t: out.append({"code": c, "where": "%s:%d" % (f, n), "text": t})
            if "<script" in line:
                script = True
            bare = re.sub(r"^\s*(//|#).*", "", line)
            markup = f.suffix.lower() in (".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx")
            if markup and not (script and f.suffix.lower() in (".html", ".htm", ".vue", ".svelte")):
                for t in re.findall(r">([^<>{}]*[^\W\d_]{2}[^<>{}]*)<", bare):
                    if not re.search(r"=>|&&|\|\|", t):
                        say("I18-01", "a text stands in the code: %s" % t.strip()[:60])
                for _, t in ATTR.findall(bare):
                    say("I18-01", "a text in an attribute: %s" % t[:60])
            for m in re.finditer(r"""(?:["'`][^"'`]*[^\W\d_]{2}[^"'`]*\s["'`]\s*\+\s*[\w(])|(?:[\w)]\s*\+\s*["'`]\s[^"'`]*[^\W\d_]{2})""", bare):
                say("I18-02", "a sentence is put together: %s. Other languages have another order" % m.group(0)[:60])
            if re.search(r"""\bt\([^)]*\)\s*\+\s*(?:["'`]|\bt\()""", bare):
                say("I18-02", "translated pieces are put together")
            if re.search(r"""[=!]==?\s*1\s*\?\s*["'`][^"'`]*["'`]\s*:\s*["'`]""", bare) or re.search(r"\(s\)", bare) and re.search(r"[\"'`>]", bare):
                say("I18-03", "plural by hand. Languages have one to six forms: ICU plural")
            if re.search(r"""\.toFixed\(\d\)|format\(\s*["'](?:MM|DD|dd|yyyy|YYYY)[^"']*["']|strftime\(|["'][dDMmyY]{1,4}[/.][dDMmyY]{1,4}[/.][dDMmyY]{2,4}["']""", bare):
                say("I18-04", "a fixed form for number or date: use the format of the language")
            if re.search(r"""(?:["'`>]\s*[$€£]\s*["'`]?\s*\+?\s*[\w{$])""", bare) and "$ {" not in bare and not re.search(r"`[^`]*\$\{", bare):
                say("I18-04", "a currency sign beside a value: place and sign differ")
            if re.search(r"\.to(?:Upper|Lower)Case\(\)|text-transform:\s*uppercase", bare):
                say("I18-05", "capitals by code: wrong for Turkish i, German ß, without meaning for many scripts")
            if re.search(r"\b(?:margin|padding|border)-(?:left|right)\b|\btext-align:\s*(?:left|right)|\b(?:left|right):\s*\d|\.(?:padding|margin)(?:Left|Right)\b", bare):
                say("I18-06", "left or right is fixed: start and end follow the direction")
            if re.search(r"\bdirection:\s*(?:rtl|ltr)", bare):
                say("I18-06", "the direction is fixed in the style: it belongs to the language (dir)")
    return out, len(files)


def flat(data, at=""):
    if isinstance(data, dict):
        return {k2: v2 for k, v in data.items() for k2, v2 in flat(v, at + "." + k if at else k).items()}
    return {at: data} if isinstance(data, str) else {}


def once(pairs):
    keys = [k for k, _ in pairs]
    twice = {k for k in keys if keys.count(k) > 1}
    if twice:
        raise ValueError("a key stands twice: " + ", ".join(sorted(twice)))
    return dict(pairs)


def branches(text):
    """The variables of a message with plural or select, once each, and all branches of it as plain text."""
    out, depth, start = [], 0, 0
    for i, c in enumerate(text):
        if c == "{":
            depth += 1
            start = i if depth == 1 else start
        elif c == "}":
            depth -= 1
            if not depth:
                out.append(text[start:i + 1])
    names = set()
    for part in out:
        m = qa.ICU.match(part)
        if not m:
            names.add(part)
            continue
        names.add("{%s, %s}" % (m.group(1), m.group(2)))
        for inner in re.findall(r"(?:=\d+|\w+)\s*(\{(?:[^{}]|\{[^{}]*\})*\})", part[m.end():-1]):
            names |= branches(inner[1:-1])
    return names | set(re.findall(r"</?[A-Za-z][^<>]*>", text))


def texts(source, target):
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
        if qa.ICU.search(x) or qa.ICU.search(y):
            if y.count("{") != y.count("}"):
                say("I18-10", k, "the braces of the message do not close")
            elif branches(x) != branches(y):
                say("I18-10", k, "variables differ in a message with plural or choice: %s / %s" % (sorted(branches(x)), sorted(branches(y))))
            elif len(re.findall(r"(?<![\w=#])other\s*\{", y)) < len(qa.ICU.findall(y)):
                say("I18-10", k, "the branch other is missing")
            continue
        p, q = TOKEN.findall(x), TOKEN.findall(y)
        if collections.Counter(p) != collections.Counter(q):
            say("I18-10", k, "variables or tags differ: %s / %s" % (p, q))
        elif [t for t in p if re.match(r"%[-+ 0#\d.]*[a-zA-Z@]", t)] != [t for t in q if re.match(r"%[-+ 0#\d.]*[a-zA-Z@]", t)] and len(set(p)) > 1:
            say("I18-10", k, "variables without numbers changed their order: %s / %s. Use %%1$s" % (p, q))
    return out


ACCENT = str.maketrans("aAcCdDeEiInNoOsSuUyYzZ", "åÅçÇđĐéÉîÎñÑöÖšŠûÛýÝžŽ")


def pseudo(text, rtl=False):
    parts, last, out = [], 0, ""
    for m in TOKEN.finditer(text):
        parts += [(text[last:m.start()], False), (m.group(0), True)]
        last = m.end()
    parts.append((text[last:], False))
    out = "".join(t if keep else t.translate(ACCENT) for t, keep in parts)
    more = max(1, round(len(re.sub(TOKEN, "", text)) * (0.8 if len(text) < 12 else 0.4)))
    out = "[" + out + " " + ("ẞ̂one two three four five six "[1:] * 9)[:more].strip().replace("\u0302", "") + "]"
    return "\u2067" + out + "\u2069" if rtl else out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["code"] and len(argv) > 1:
            found, n = code(argv[1:])
            if not n:
                raise ValueError("no source file found")
            not_ = "in %d files. NOT CHECKED, because it needs the running product: text that is cut, fallback, real formats, right to left" % n
        elif argv[:1] == ["texts"] and len(argv) == 3:
            found, not_ = texts(argv[1], argv[2]), "in the text file. NOT CHECKED: glyphs of the font, length on the screen, what the product does with a missing key"
        elif argv[:1] == ["pseudo"] and "--out" in argv:
            data = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8-sig"))
            walk = lambda d: {k: walk(v) for k, v in d.items()} if isinstance(d, dict) else pseudo(d, "--rtl" in argv) if isinstance(d, str) else d
            pathlib.Path(argv[argv.index("--out") + 1]).write_text(json.dumps(walk(data), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("written. Load it in the product: text without brackets is fixed in the code, a missing bracket at the end is cut text")
            return 0
        else:
            print(__doc__)
            return 2
        for f in found:
            print("%s  %s: %s" % (f["code"], f["where"], f["text"]))
        print("%d signs %s" % (len(found), not_))
        return 1 if found else 0
    except (OSError, ValueError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
