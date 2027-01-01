#!/usr/bin/env python3
"""Resource files of a product: take the texts out, put translations back, and prove that nothing else changed. Standard library only, no network.

  python l10n_files.py formats                                                         what is supported, and what is not
  python l10n_files.py take values/strings.xml --out strings.csv [--locale vi-VN] [--with values-vi/strings.xml]
  python l10n_files.py give values/strings.xml translations.csv --locale vi-VN --out delivery/values-vi/strings.xml [--statuses APPROVED,AI_CHECKED]
  python l10n_files.py give Texts.xlsx translations.csv --locale hr_Croatian --out Texts-hr.xlsx      the same for a table of your own
  python l10n_files.py check values/strings.xml                                        can it be read, and does it come back unchanged
  python l10n_files.py same en.json values/strings.xml [--keys keys.csv]               do two files say the same, also in two forms (after a conversion, or there and back)
  python l10n_files.py package values/strings.xml translations.csv --locales vi-VN,de-DE --out delivery [--statuses ...]     files, mapping, what is missing, report

take writes Key, Source_Text, Target, Locale, Policy, Plural, Context, Notes, State, Where. give never writes over the file it was given, changes only the
translated places and leaves everything else as it was, byte for byte in formats marked "in place". A translation that would break the file (variable,
tag, sign, plural form) is not written; it stands in the report, and the exit code is 1. What a file holds and this script does not understand is
named; a file it cannot carry safely is refused.
"""
import collections, csv, html, json, pathlib, re, sys, unicodedata
from xml.parsers import expat
from xml.sax.saxutils import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qa_check as qa

FORMATS = {
    "android": ("Android strings.xml", "one file for each language", "in place", "string, string-array, plurals, translatable=\"false\", styled text, CDATA, comments, namespaces, tools attributes. Not: resources of other types in the same file (they stay as they are)"),
    "qt": ("Qt TS (version 2.0, 2.1)", "source and translation in one file", "in place", "contexts, ids, comments, extracomment, locations, numerus forms, unfinished, vanished and obsolete. Not: <byte>, lengthvariants (named, left as they are)"),
    "xliff": ("XLIFF 1.2, 2.0, 2.1", "source and translation in one file", "in place", "units, segments, notes, inline codes, state, translate=\"no\". Not: alt-trans, sub-flows, segments joined or split (left as they are)"),
    "json": ("JSON, nested or flat", "one file for each language", "written anew in the same order and indent", "texts at any depth, lists. Numbers, true, false and null stay"),
    "arb": ("Flutter ARB", "one file for each language", "written anew in the same order and indent", "ICU messages, @key with description and placeholders, @@locale"),
    "xcstrings": ("Apple .xcstrings (version 1.0)", "all languages in one file", "written anew in the same order and indent", "stringUnit, variations by plural, shouldTranslate, comments, extractionState. Variations by device and substitutions are named and left as they are"),
    "strings": ("Apple .strings", "one file for each language", "in place", "comments, escapes, UTF-8 and UTF-16. .stringsdict is not supported"),
    "po": ("PO, POT", "source and translation in one file", "in place", "msgctxt, plurals, comments, references, fuzzy, texts over several lines, obsolete entries. Plural-Forms with its formula has to be in the header for plural entries: it says which number is which form"),
    "yaml": ("YAML, nested keys with plain, quoted or | > texts", "one file for each language", "in place", "comments and order stay. Files with anchors, aliases, tags, flow maps or several documents are refused"),
    "table": ("XLSX, CSV", "one table, a column or a row for each language", "in place, by project_book.py", "any headings that can be recognised; other sheets, columns, formulas, styles and macros stay as they are; macros are never run"),
    "resx": (".resx, .resw", "one file for each language", "in place", "data with value and comment. Entries with type or mimetype (pictures, objects) stay as they are"),
}
HEADS = ["Key", "Source_Text", "Target", "Source_Locale", "Locale", "Policy", "Plural", "Context", "Notes", "State", "Where"]
READY = ("APPROVED", "AI_CHECKED")
PLURALS = ("zero", "one", "two", "few", "many", "other")


class Refused(ValueError):
    pass


class Unit(dict):
    """One text: the columns of HEADS, and where it stands in the file (span)."""


def decode(raw):
    """(text, how to encode it again)."""
    for bom, name in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be")):
        if raw.startswith(bom):
            return raw[len(bom):].decode(name.replace("-sig", "")), lambda t, b=bom, n=name.replace("-sig", ""): b + t.encode(n)
    m = re.match(rb"<\?xml[^>]*encoding=[\"']([\w-]+)", raw)
    name = m.group(1).decode() if m else "utf-8"
    try:
        return raw.decode(name), lambda t: t.encode(name, "xmlcharrefreplace" if m else "strict")
    except (UnicodeDecodeError, LookupError) as err:
        raise Refused("the encoding cannot be read (%s): %s" % (name, err))


def kind_of(path, text):
    name = str(path).lower()
    for end, k in ((".ts", "qt"), (".xlf", "xliff"), (".xliff", "xliff"), (".arb", "arb"), (".xcstrings", "xcstrings"), (".strings", "strings"), (".po", "po"), (".pot", "po"), (".yaml", "yaml"), (".yml", "yaml"), (".resx", "resx"), (".resw", "resx"), (".json", "json")):
        if name.endswith(end):
            return k
    if name.endswith(".xml"):
        if re.search(r"<resources[\s>]", text):
            return "android"
        if "<xliff" in text:
            return "xliff"
    raise Refused("%s: this kind of file is not supported. `formats` lists what is" % path)


# ---------------------------------------------------------------- XML by places, so that nothing else changes

class Node:
    __slots__ = ("name", "attrs", "start", "inner", "end", "stop", "kids", "up", "empty")

    def __init__(self, name, attrs, start, up):
        self.name, self.attrs, self.start, self.up, self.kids, self.inner, self.end, self.stop, self.empty = name, attrs, start, up, [], None, None, None, False

    def all(self, name):
        for k in self.kids:
            if k.name.split(":")[-1] == name:
                yield k
            yield from k.all(name)

    def child(self, name):
        return next((k for k in self.kids if k.name.split(":")[-1] == name), None)


def tree(text):
    """Elements with their places in the text. No entity of the file is ever expanded, no address in it is opened."""
    raw, p, stack = text.encode("utf-8"), expat.ParserCreate("utf-8"), []
    top = Node("", {}, 0, None)
    stack.append(top)
    at = {}

    def refuse(*a, **k):
        raise Refused("the file declares entities of its own. Such files are not opened")

    def doctype(name, system, public, internal):
        if internal or system or public:
            raise Refused("the file has a DOCTYPE with declarations or an address. Such files are not opened")

    def begin(name, attrs):
        n = Node(name, attrs, p.CurrentByteIndex, stack[-1])
        stack[-1].kids.append(n)
        stack.append(n)

    def finish(name):
        stack.pop().end = p.CurrentByteIndex
    p.EntityDeclHandler = refuse
    p.UnparsedEntityDeclHandler = refuse
    p.ExternalEntityRefHandler = refuse
    p.StartDoctypeDeclHandler = doctype
    p.StartElementHandler, p.EndElementHandler = begin, finish
    try:
        p.Parse(re.sub(rb"^(<\?xml[^>]*?)\s+encoding=([\"'])[\w-]+\2", lambda m: m.group(1) + b" " * (len(m.group(0)) - len(m.group(1))), raw), True)
    except expat.ExpatError as err:
        raise Refused("no well-formed XML: %s" % err)
    ends = {}
    # from bytes to characters
    points, out, n = sorted({x for node in walk(top) for x in (node.start, node.end) if x is not None}), {}, 0
    seen = 0
    for x in points:
        n += len(raw[seen:x].decode("utf-8"))
        seen = x
        out[x] = n
    for node in walk(top):
        if node is top:
            continue
        node.start, node.end = out[node.start], out[node.end]
        q, i = "", node.start
        while text[i] != ">" or q:                                          # the end of the opening tag, not of a > inside of an attribute
            q = ("" if text[i] == q else q) if q else text[i] if text[i] in "\"'" else ""
            i += 1
        node.empty = text[i - 1] == "/"
        node.inner = i + 1
        node.stop = i + 1 if node.empty else text.index(">", node.end) + 1
        if node.empty:
            node.end = node.inner
    return top


def walk(node):
    yield node
    for k in node.kids:
        yield from walk(k)


def comment_before(text, start):
    m = re.search(r"<!--((?:(?!-->).)*)-->\s*$", text[:start][-2000:], re.S)
    return " ".join(m.group(1).split()) if m else ""


def patch(text, changes):
    """changes: {(start, end): new}. Places do not overlap."""
    out, last = [], 0
    for (a, b), new in sorted(changes.items()):
        if a < last:
            raise Refused("two changes touch the same place")
        out += [text[last:a], new]
        last = b
    return "".join(out + [text[last:]])


# ---------------------------------------------------------------- the formats: read(text) -> units, problems; write(text, {key: target}, locale, units) -> text

ANDROID = {"n": "\n", "t": "\t", "'": "'", '"': '"', "@": "@", "?": "?", "\\": "\\"}


def android_in(raw):
    cdata = re.fullmatch(r"\s*<!\[CDATA\[(.*)\]\]>\s*", raw, re.S)
    t = cdata.group(1) if cdata else raw
    quoted = len(t.strip()) > 1 and t.strip()[0] == t.strip()[-1] == '"' and not t.strip().endswith('\\"')
    t = t.strip()[1:-1] if quoted else re.sub(r"\s+", " ", t).strip() if not cdata else t
    return re.sub(r"\\(u[0-9a-fA-F]{4}|.)", lambda m: chr(int(m.group(1)[1:], 16)) if len(m.group(1)) == 5 else ANDROID.get(m.group(1), m.group(0)), t, flags=re.S)


def android_out(target, raw):
    cdata = "<![CDATA[" in raw
    parts = re.split(r"(<[^<>]+>)", target)                                 # quotes inside of a tag stay
    t = "".join(x if x.startswith("<") and x.endswith(">") else re.sub(r"(?<!\\)(['\"])", r"\\\1", x.replace("\\", "\\\\")) for x in parts).replace("\n", "\\n").replace("\t", "\\t")
    t = "\\" + t if t[:1] in "@?" and t else t
    if cdata:
        if "]]>" in t:
            raise Refused("]]> inside of a text")
        return "<![CDATA[%s]]>" % t
    t = re.sub(r"&(?!#?\w+;)", "&amp;", t)
    t = re.sub(r"<(?![A-Za-z/])", "&lt;", t)
    return '"%s"' % t if t != t.strip() or "  " in t else t


def android_read(text):
    units, odd = [], []
    root = tree(text).child("resources")
    if root is None:
        raise Refused("no <resources>")
    no = {k for k in ("translatable",)}
    for n in root.kids:
        name, policy = n.attrs.get("name", ""), "DO_NOT_TRANSLATE" if n.attrs.get("translatable") == "false" or root.attrs.get("translatable") == "false" else "TRANSLATE"
        note = comment_before(text, n.start)
        def add(key, node, plural=""):
            raw = text[node.inner:node.end]
            ref = re.fullmatch(r"\s*[@?][\w+:./]+\s*", raw)
            units.append(Unit(Key=key, Source_Text=android_in(raw), Policy="DO_NOT_TRANSLATE" if ref else policy, Plural=plural, Context=n.name, Notes=note, State="", Where="line %d" % (text.count("\n", 0, node.start) + 1), span=(node.inner, node.end), node=n, raw=raw, group=name if plural else ""))
        if n.name == "string":
            add(name, n)
        elif n.name == "string-array":
            for i, k in enumerate(n.all("item")):
                add("%s[%d]" % (name, i), k)
        elif n.name == "plurals":
            for k in n.all("item"):
                add("%s#%s" % (name, k.attrs.get("quantity", "")), k, k.attrs.get("quantity", ""))
        else:
            odd.append("<%s name=\"%s\"> is no text and stays as it is" % (n.name, name))
    return units, odd


def android_write(text, new, locale, units, drop):
    changes, gone = {}, set()
    byplural = collections.defaultdict(dict)
    for u in units:
        if u["Plural"]:
            byplural[u["group"]][u["Plural"]] = u
            continue
        if u["Key"] in new:
            changes[u["span"]] = android_out(new[u["Key"]], u["raw"])
        elif drop and u["Policy"] == "TRANSLATE" and "[" not in u["Key"]:
            gone.add(u["node"])                                             # the product then shows the text of the default language
        elif drop and u["Policy"] != "TRANSLATE" and "[" not in u["Key"]:
            gone.add(u["node"])                                             # what is not translated stands in the default file only
    arrays = collections.defaultdict(list)
    for u in units:
        if "[" in u["Key"] and not u["Plural"]:
            arrays[id(u["node"])].append(u)
    for us in arrays.values():
        if drop and any(u["Key"] not in new for u in us):                   # half an array would show the wrong items
            gone.add(us[0]["node"])
    for name, forms in byplural.items():
        node = next(iter(forms.values()))["node"]
        mine = {q: new["%s#%s" % (name, q)] for q in PLURALS if "%s#%s" % (name, q) in new}
        if not mine:
            gone.add(node) if drop else None
            continue
        first = next(iter(forms.values()))
        raw = text[node.inner:node.end]
        indent = re.match(r"\s*", raw).group(0)
        tail = re.search(r"\s*$", raw).group(0)
        changes[(node.inner, node.end)] = "".join('%s<item quantity="%s">%s</item>' % (indent, q, android_out(mine[q], first["raw"])) for q in PLURALS if q in mine) + tail
    for n in gone:
        a = n.start
        c = re.search(r"\s*<!--(?:(?!-->).)*-->\s*$", text[:a], re.S)
        a = c.start() if c and "\n\n" not in c.group(0).strip("\n ") else len(text[:a].rstrip())
        changes = {k: v for k, v in changes.items() if not (k[0] >= a and k[1] <= n.stop)}
        changes[(a, n.stop)] = ""
    return patch(text, changes)


def qt_read(text):
    units, odd = [], []
    ts = tree(text).child("TS")
    if ts is None:
        raise Refused("no <TS>")
    get = lambda n, name: html.unescape(text[n.child(name).inner:n.child(name).end]) if n.child(name) is not None else ""
    for c in ts.all("context"):
        name, seen = get(c, "name"), collections.Counter()
        for m in c.all("message"):
            tr, src = m.child("translation"), get(m, "source")
            comment = get(m, "comment")
            state = (tr.attrs.get("type", "") if tr is not None else "unfinished") or "finished"
            key = m.attrs.get("id") or " / ".join(filter(None, [name, src, comment]))
            seen[key] += 1
            key += " (%d)" % seen[key] if seen[key] > 1 else ""
            where = ", ".join("%s:%s" % (l.attrs.get("filename", ""), l.attrs.get("line", "")) for l in m.kids if l.name == "location")
            if tr is None or list(m.all("byte")) or list(m.all("lengthvariant")):
                odd.append("%s: %s, left as it is" % (key, "no <translation>" if tr is None else "<byte> or length variants"))
                continue
            policy = "OBSOLETE" if state in ("vanished", "obsolete") else "TRANSLATE"
            base = dict(Source_Text=src, Policy=policy, Context=name, Notes=" | ".join(filter(None, [comment, get(m, "extracomment"), get(m, "translatorcomment")])), State=state, Where=where, node=tr, message=m)
            if m.attrs.get("numerus") == "yes":
                forms = [k for k in tr.kids if k.name == "numerusform"]
                units.append(Unit(base, Key=key, Target="", Plural="numerus", forms=[html.unescape(text[f.inner:f.end]) for f in forms], group=key, span=(tr.inner, tr.end)))
            else:
                units.append(Unit(base, Key=key, Target=html.unescape(text[tr.inner:tr.end]) if not tr.empty else "", Plural="", span=(tr.inner, tr.end)))
    return units, odd


QT = lambda t: escape(t, {'"': "&quot;", "'": "&apos;"})


def forms_for(locale):
    cats = qa.CARDINAL.get(locale.lower().split("-")[0])
    return None if cats is None else [c for c in PLURALS if c in cats] + ["other"]


def qt_forms(locale):
    """Order of Qt's forms: as in its own tables. Languages whose Qt table differs from CLDR are written down here."""
    lang = locale.lower().split("-")[0]
    own = {"fr": ["one", "other"], "pt": ["one", "other"], "es": ["one", "other"], "it": ["one", "other"], "ca": ["one", "other"], "pl": ["one", "few", "many"], "ru": ["one", "few", "many"], "uk": ["one", "few", "many"], "cs": ["one", "few", "other"], "sk": ["one", "few", "other"], "he": ["one", "other"], "lv": ["one", "other", "zero"], "lt": ["one", "few", "other"], "sr": ["one", "few", "many"], "hr": ["one", "few", "many"]}
    return own.get(lang) or forms_for(locale)


def qt_write(text, new, locale, units, drop):
    changes = {}
    for u in units:
        tr = u["node"]
        if u["Policy"] != "TRANSLATE":
            continue
        if u["Plural"]:
            want = qt_forms(locale)
            mine = [new.get("%s#%s" % (u["Key"], q)) for q in want or []]
            if not want or any(m is None for m in mine):
                continue
            pad = re.match(r"\s*", text[tr.inner:tr.end]).group(0) if tr.kids else "\n            "
            body = "".join("%s<numerusform>%s</numerusform>" % (pad or "", QT(m)) for m in mine) + (re.search(r"\s*$", text[tr.inner:tr.end]).group(0) if tr.kids else "\n        ")
        elif u["Key"] in new:
            body = QT(new[u["Key"]])
        else:
            continue
        head = re.sub(r"\s+type=(\"unfinished\"|'unfinished')", "", text[tr.start:tr.inner])
        changes[(tr.start, tr.stop)] = re.sub(r"\s*/>$", ">", head) + body + "</%s>" % tr.name
    out = patch(text, changes)
    return re.sub(r"(<TS\b[^>]*?\slanguage=)([\"'])[^\"']*\2", lambda m: m.group(1) + m.group(2) + locale.replace("-", "_") + m.group(2), out, count=1) if re.search(r"<TS\b[^>]*\slanguage=", out) else re.sub(r"<TS\b", '<TS language="%s"' % locale.replace("-", "_"), out, count=1)


def xliff_read(text):
    units, odd = [], []
    x = tree(text).child("xliff")
    if x is None:
        raise Refused("no <xliff>")
    v = x.attrs.get("version", "")
    if v not in ("1.2", "2.0", "2.1"):
        raise Refused("XLIFF version %s is not supported" % (v or "unknown"))
    inner = lambda n: text[n.inner:n.end] if n is not None else ""
    if v == "1.2":
        for f in x.all("file"):
            for u in f.all("trans-unit"):
                if u.child("alt-trans") is not None:
                    odd.append("%s: alt-trans stays as it is" % u.attrs.get("id"))
                if u.child("source") is None:
                    odd.append("%s: no source, left as it is" % u.attrs.get("id"))
                    continue
                up, off = u, False
                while up is not None and up.name:
                    if "translate" in up.attrs:
                        off = up.attrs["translate"] == "no"
                        break
                    up = up.up
                t = u.child("target")
                units.append(Unit(Key=(f.attrs.get("original", "") + "/" if len(list(x.all("file"))) > 1 else "") + u.attrs.get("id", ""), Source_Text=inner(u.child("source")), Target=inner(t), Source_Locale=f.attrs.get("source-language", ""), Locale=f.attrs.get("target-language", ""), Policy="DO_NOT_TRANSLATE" if off else "TRANSLATE", Plural="", Context=u.attrs.get("resname", ""), Notes=" | ".join(html.unescape(inner(n)) for n in u.kids if n.name.split(":")[-1] == "note"), State=(t.attrs.get("state", "") if t is not None else ""), Where=f.attrs.get("original", ""), node=t, after=u.child("source"), v=v, limit=u.attrs.get("maxwidth", "") if u.attrs.get("size-unit") == "char" else ""))
    else:
        for f in x.all("file"):
            for u in f.all("unit"):
                segs = list(u.all("segment"))
                for i, s in enumerate(segs):
                    t = s.child("target")
                    units.append(Unit(Key="/".join(filter(None, [f.attrs.get("id", "") if len(list(x.all("file"))) > 1 else "", u.attrs.get("id", ""), s.attrs.get("id", "") or (str(i + 1) if len(segs) > 1 else "")])), Source_Text=inner(s.child("source")), Target=inner(t), Source_Locale=x.attrs.get("srcLang", ""), Locale=x.attrs.get("trgLang", ""), Policy="DO_NOT_TRANSLATE" if u.attrs.get("translate", f.attrs.get("translate")) == "no" else "TRANSLATE", Plural="", Context=u.attrs.get("name", ""), Notes=" | ".join(html.unescape(inner(n)) for n in u.all("note")), State=s.attrs.get("state", ""), Where=f.attrs.get("original", ""), node=t, after=s.child("source"), v=v, seg=s, limit=""))
    return units, odd


def xliff_write(text, new, locale, units, drop):
    changes, v = {}, units[0]["v"] if units else "1.2"
    for u in units:
        if u["Key"] not in new or u["Policy"] != "TRANSLATE":
            continue
        t, src = u["node"], u["after"]
        pre = src.name[:-len("source")]
        body = re.sub(r"&(?!#?\w+;)", "&amp;", new[u["Key"]])
        body = re.sub(r"<(?![A-Za-z/])", "&lt;", body)
        if t is None:
            pad = re.search(r"\s*$", text[:src.start]).group(0)
            changes[(src.stop, src.stop)] = "%s<%starget%s>%s</%starget>" % (pad, pre, ' state="translated"' if v == "1.2" else "", body, pre)
        else:
            head = text[t.start:t.inner]
            if v == "1.2":
                head = re.sub(r"\sstate=([\"'])[^\"']*\1", ' state="translated"', head) if " state=" in head else head
            changes[(t.start, t.stop)] = re.sub(r"\s*/>$", ">", head) + body + "</%s>" % t.name
        if v != "1.2":
            s = u["seg"]
            head = text[s.start:s.inner]
            changes[(s.start, s.inner)] = re.sub(r"\sstate=([\"'])[^\"']*\1", ' state="translated"', head) if " state=" in head else head[:-1] + ' state="translated">'
    out = patch(text, changes)
    if v == "1.2":
        out = re.sub(r"<((?:\w+:)?file)\b([^>]*)>", lambda m: "<%s%s>" % (m.group(1), re.sub(r"\starget-language=([\"'])[^\"']*\1", ' target-language="%s"' % locale, m.group(2)) if "target-language=" in m.group(2) else re.sub(r"(\ssource-language=([\"'])[^\"']*\2)", r'\1 target-language="%s"' % locale, m.group(2), count=1)), out)
    else:
        out = re.sub(r"(<(?:\w+:)?xliff\b[^>]*?)\strgLang=([\"'])[^\"']*\2", r'\1 trgLang="%s"' % locale, out, count=1) if "trgLang=" in out else re.sub(r"(\ssrcLang=([\"'])[^\"']*\2)", r'\1 trgLang="%s"' % locale, out, count=1)
    return out


def resx_read(text):
    units, odd = [], []
    root = tree(text).child("root")
    if root is None:
        raise Refused("no <root>")
    for d in root.kids:
        if d.name != "data":
            continue
        v, c = d.child("value"), d.child("comment")
        if d.attrs.get("type") or d.attrs.get("mimetype") or v is None:
            odd.append("%s is no text (%s) and stays as it is" % (d.attrs.get("name"), d.attrs.get("type") or d.attrs.get("mimetype") or "no value"))
            continue
        note = html.unescape(text[c.inner:c.end]) if c is not None else ""
        units.append(Unit(Key=d.attrs.get("name", ""), Source_Text=html.unescape(text[v.inner:v.end]), Policy="DO_NOT_TRANSLATE" if re.search(r"\{Locked\}|do not translate|not localizable", note, re.I) else "TRANSLATE", Plural="", Context="", Notes=note, State="", Where="line %d" % (text.count("\n", 0, d.start) + 1), span=(v.inner, v.end), node=d, empty=v.empty, value=v))
    return units, odd


def resx_write(text, new, locale, units, drop):
    changes = {}
    for u in units:
        if u["Key"] in new:
            v = u["value"]
            changes[(v.start, v.stop)] = re.sub(r"\s*/>$", ">", text[v.start:v.inner]) + escape(new[u["Key"]]) + "</value>"
        elif drop:
            changes[(len(text[:u["node"].start].rstrip()), u["node"].stop)] = ""
    return patch(text, changes)


# ---- JSON and what is made of it

def pairs_once(pairs):
    out = collections.OrderedDict()
    for k, v in pairs:
        if k in out:
            raise Refused("the key \"%s\" stands twice in one object" % k)
        out[k] = v
    return out


def load_json(text):
    try:
        return json.loads(text, object_pairs_hook=pairs_once)
    except ValueError as err:
        raise err if isinstance(err, Refused) else Refused("no valid JSON: %s" % err)


def dump_json(data, text):
    m = re.search(r"\n([ \t]+)\S", text)
    sep = (",", " : " if re.search(r"\"\s+:\s", text) else ": ")
    out = json.dumps(data, ensure_ascii=text.isascii() and "\\u" in text, indent=m.group(1) if m else None, separators=sep if m else (", ", ": ") if ", " in text else (",", ":"))
    return out + ("\n" if text.endswith("\n") else "")


def flat(data, at=()):
    if isinstance(data, dict):
        for k, v in data.items():
            yield from flat(v, at + (str(k).replace("\\", "\\\\").replace(".", "\\."),))
    elif isinstance(data, list):
        for i, v in enumerate(data):
            yield from flat(v, at + ("[%d]" % i,))
    else:
        yield ".".join(at).replace(".[", "["), data


def json_read(text):
    data = load_json(text)
    if not isinstance(data, (dict, list)):
        raise Refused("no texts with keys")
    units, odd = [], []
    for k, v in flat(data):
        if isinstance(v, str):
            units.append(Unit(Key=k, Source_Text=v, Policy="TRANSLATE", Plural="", Context="", Notes="", State="", Where=k))
    keys = [u["Key"] for u in units]
    if len(set(keys)) < len(keys):
        raise Refused("two texts have the same path")
    return units, odd


def json_write(text, new, locale, units, drop):
    def go(d, at=()):
        if isinstance(d, dict):
            out = collections.OrderedDict()
            for k, v in d.items():
                x = go(v, at + (str(k).replace("\\", "\\\\").replace(".", "\\."),))
                if x is not DROP:
                    out[k] = x
            return out if out or not d else DROP
        if isinstance(d, list):
            out = [go(v, at + ("[%d]" % i,)) for i, v in enumerate(d)]
            return DROP if any(x is DROP for x in out) else out             # half a list would shift its items
        key = ".".join(at).replace(".[", "[")
        return new[key] if key in new else d if not isinstance(d, str) or not drop else DROP
    DROP = object()
    out = go(load_json(text))
    return dump_json({} if out is DROP else out, text)


def arb_read(text):
    data = load_json(text)
    units, odd = [], []
    for k, v in data.items():
        if k.startswith("@"):
            if k.startswith("@@") is False and k[1:] not in data:
                odd.append("%s describes a text that is not there" % k)
            continue
        about = data.get("@" + k) or {}
        if not isinstance(v, str):
            odd.append("%s is no text and stays as it is" % k)
            continue
        units.append(Unit(Key=k, Source_Text=v, Source_Locale=str(data.get("@@locale", "")).replace("_", "-"), Policy="TRANSLATE", Plural="", Context=about.get("context", ""), Notes=" | ".join(filter(None, [about.get("description", ""), "variables: " + ", ".join(about["placeholders"]) if about.get("placeholders") else ""])), State="", Where=k))
    return units, odd


def arb_write(text, new, locale, units, drop):
    data, out, texts = load_json(text), collections.OrderedDict(), {u["Key"] for u in units}
    for k, v in data.items():
        if k == "@@locale":
            v = locale.replace("-", "_")
        elif k in new:
            v = new[k]
        elif drop and (k in texts or k.startswith("@") and not k.startswith("@@") and k[1:] in texts and k[1:] not in new):
            continue
        out[k] = v
    if "@@locale" not in out:
        out = collections.OrderedDict([("@@locale", locale.replace("-", "_"))] + list(out.items()))
    return dump_json(out, text)


def xc_read(text):
    data = load_json(text)
    if data.get("version") not in ("1.0", "1.1") or "strings" not in data:
        raise Refused("no string catalog of version 1.0")
    src, units, odd = data.get("sourceLanguage", ""), [], []
    for k, e in data["strings"].items():
        locs = e.get("localizations", {}) or {}
        own = locs.get(src, {})
        base = dict(Source_Locale=src, Policy="DO_NOT_TRANSLATE" if e.get("shouldTranslate") is False else "OBSOLETE" if e.get("extractionState") == "stale" else "TRANSLATE", Context="", Notes=e.get("comment", ""), Where=k)
        if any("substitutions" in x or "device" in x.get("variations", {}) for x in locs.values()):
            odd.append("%s: variations by device or substitutions, left as they are" % k)
            continue
        plural = own.get("variations", {}).get("plural") or next((x["variations"]["plural"] for x in locs.values() if "plural" in x.get("variations", {})), None)
        if plural:
            units += [Unit(base, Key="%s#%s" % (k, q), Source_Text=(plural.get(q) or plural.get("other") or {}).get("stringUnit", {}).get("value", ""), Plural=q, State="", group=k, xkey=k) for q in PLURALS if q in plural]
        else:
            units.append(Unit(base, Key=k, Source_Text=own.get("stringUnit", {}).get("value", k), Plural="", State="", xkey=k))
    return units, odd


def xc_write(text, new, locale, units, drop):
    data, done = load_json(text), collections.defaultdict(dict)
    for u in units:
        if u["Policy"] != "TRANSLATE":
            continue
        if u["Plural"]:
            for q in PLURALS:
                if "%s#%s" % (u["xkey"], q) in new:
                    done[u["xkey"]][q] = new["%s#%s" % (u["xkey"], q)]
        elif u["Key"] in new:
            data["strings"][u["xkey"]].setdefault("localizations", collections.OrderedDict())[locale] = {"stringUnit": {"state": "translated", "value": new[u["Key"]]}}
    for k, forms in done.items():
        data["strings"][k].setdefault("localizations", collections.OrderedDict())[locale] = {"variations": {"plural": collections.OrderedDict((q, {"stringUnit": {"state": "translated", "value": forms[q]}}) for q in PLURALS if q in forms)}}
    return dump_json(data, text)


# ---- Apple .strings

STRINGS = re.compile(r'/\*(?P<c>.*?)\*/|//(?P<l>[^\n]*)|(?P<e>(?:"(?P<k>(?:[^"\\]|\\.)*)"|(?P<b>[\w.$-]+))\s*=\s*"(?P<v>(?:[^"\\]|\\.)*)"\s*;)|(?P<s>\s+)|(?P<x>.)', re.S)
BACK = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\", "'": "'"}
quoted_in = lambda t: re.sub(r"\\(U[0-9a-fA-F]{4}|.)", lambda m: chr(int(m.group(1)[1:], 16)) if len(m.group(1)) == 5 else BACK.get(m.group(1), m.group(0)), t, flags=re.S)
quoted_out = lambda t: t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r")


def strings_read(text):
    units, note, seen = [], "", set()
    for m in STRINGS.finditer(text):
        if m.group("x"):
            raise Refused("line %d is no entry of a .strings file" % (text.count("\n", 0, m.start()) + 1))
        if m.group("c") is not None or m.group("l") is not None:
            note = " ".join((m.group("c") or m.group("l") or "").split())
        if m.group("e"):
            k = quoted_in(m.group("k")) if m.group("k") is not None else m.group("b")
            if k in seen:
                raise Refused("the key \"%s\" stands there twice" % k)
            seen.add(k)
            units.append(Unit(Key=k, Source_Text=quoted_in(m.group("v")), Policy="TRANSLATE", Plural="", Context="", Notes=note, State="", Where="line %d" % (text.count("\n", 0, m.start("e")) + 1), span=m.span("v"), whole=m.span("e")))
            note = ""
    return units, []


def strings_write(text, new, locale, units, drop):
    changes = {}
    for u in units:
        if u["Key"] in new:
            changes[u["span"]] = quoted_out(new[u["Key"]])
        elif drop:
            a, b = u["whole"]
            c = re.search(r"\s*/\*(?:(?!\*/).)*\*/\s*$", text[:a], re.S)
            changes[(c.start() if c else len(text[:a].rstrip()), b)] = ""
    return patch(text, changes)


# ---- PO

def po_entries(text):
    """[{field: (value, start, end)}, comments ...] with the places of the values."""
    out, e, field, at = [], None, None, 0
    for line in text.splitlines(keepends=True):
        s, start = line.strip(), at
        at += len(line)
        if not s:
            e = field = None
            continue
        if e is None:
            e = {"fields": collections.OrderedDict(), "comments": [], "old": False, "start": start}
            out.append(e)
        if s.startswith("#~"):
            e["old"] = True
            continue
        if s.startswith("#"):
            if e["fields"]:
                e = {"fields": collections.OrderedDict(), "comments": [], "old": False, "start": start}
                out.append(e)
            e["comments"].append((s, start, start + len(line)))
            continue
        m = re.match(r'(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)?\s*"((?:[^"\\]|\\.)*)"$', s)
        if not m or not m.group(1) and not field:
            raise Refused("line %d is no PO: %s" % (text.count("\n", 0, start) + 1, s[:40]))
        if m.group(1):
            field = m.group(1)
            if field in e["fields"]:
                if field in ("msgctxt", "msgid"):
                    e = {"fields": collections.OrderedDict(), "comments": [], "old": False, "start": start}
                    out.append(e)
                else:
                    raise Refused("line %d: %s stands there twice" % (text.count("\n", 0, start) + 1, field))
            q = line.index('"')
            e["fields"][field] = [quoted_in(m.group(2)), start + q, start + len(line.rstrip("\r\n"))]
        else:
            e["fields"][field][0] += quoted_in(m.group(2))
            e["fields"][field][2] = start + len(line.rstrip("\r\n"))
    return out


def po_read(text):
    units, odd, seen = [], [], set()
    n, rule = 0, ""
    for e in po_entries(text):
        f = e["fields"]
        if e["old"] or "msgid" not in f:
            odd += ["an obsolete entry stays as it is"] if e["old"] else []
            continue
        if f["msgid"][0] == "":
            head = f.get("msgstr", [""])[0]
            m, r = re.search(r"nplurals\s*=\s*(\d+)", head), re.search(r"\bplural\s*=([^;\n]+)", head)
            n, rule = int(m.group(1)) if m else 0, r.group(1).strip() if r else ""
            continue
        key = (f["msgctxt"][0] + "|" if "msgctxt" in f else "") + f["msgid"][0]
        if key in seen:
            raise Refused("\"%s\" stands there twice" % key)
        seen.add(key)
        flags = " ".join(c for c, _, _ in e["comments"] if c.startswith("#,"))
        base = dict(Policy="TRANSLATE", Context=f.get("msgctxt", [""])[0], Notes=" | ".join(c[2:].strip() for c, _, _ in e["comments"] if c.startswith(("#.", "# "))), State="fuzzy" if "fuzzy" in flags else "", Where=" ".join(c[2:].strip() for c, _, _ in e["comments"] if c.startswith("#:")), entry=e)
        if "msgid_plural" in f:
            units.append(Unit(base, Key=key, Source_Text=f["msgid_plural"][0], Singular=f["msgid"][0], Target="", Plural="nplurals=%d" % n, Rule=rule, group=key))
        else:
            units.append(Unit(base, Key=key, Source_Text=f["msgid"][0], Target=f.get("msgstr", [""])[0], Plural=""))
    return units, odd


def po_quote(t):
    if "\n" in t[:-1]:
        return '""\n' + "\n".join('"%s"' % quoted_out(x) for x in t.splitlines(keepends=True))
    return '"%s"' % quoted_out(t)


# ---- plural forms by number. Gettext calls them 0, 1, 2 ...; which number is which form, only the formula in the header says.

# What whole numbers take in each language, CLDR 48, written as gettext writes it. Names in the order of the results. Fractions are left out: gettext has none.
WHOLE = {}
for _langs, _names, _rule in (
        ("vi th id ms ja ko zh km lo my", "other", "0"),
        ("en de nl sv da nb nn no fi et gl eu el hu tr bg ta te mr ur ml ne sw az kk ka uz ky af lb sq", "one other", "n!=1"),
        ("fa hi bn gu kn pa si am hy", "one other", "n>1"), ("fr pt", "one many other", "n<=1 ? 0 : n%1000000==0 ? 1 : 2"),
        ("es it ca", "one many other", "n==1 ? 0 : n!=0 && n%1000000==0 ? 1 : 2"), ("is mk", "one other", "!(n%10==1 && n%100!=11)"),
        ("fil", "one other", "n%10==4 || n%10==6 || n%10==9"),
        ("ru uk be", "one few many", "n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>14) ? 1 : 2"),
        ("pl", "one few many", "n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>14) ? 1 : 2"),
        ("hr sr bs", "one few other", "n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>14) ? 1 : 2"),
        ("cs sk", "one few other", "n==1 ? 0 : n>=2 && n<=4 ? 1 : 2"),
        ("lt", "one few other", "n%10==1 && (n%100<11 || n%100>19) ? 0 : n%10>=2 && (n%100<11 || n%100>19) ? 1 : 2"),
        ("lv", "zero one other", "n%10==0 || (n%100>=11 && n%100<=19) ? 0 : n%10==1 ? 1 : 2"),
        ("ro", "one few other", "n==1 ? 0 : n==0 || (n%100>=1 && n%100<=19) ? 1 : 2"),
        ("sl", "one two few other", "n%100==1 ? 0 : n%100==2 ? 1 : n%100==3 || n%100==4 ? 2 : 3"),
        ("he", "one two other", "n==1 ? 0 : n==2 ? 1 : 2"),
        ("ar", "zero one two few many other", "n<=2 ? n : n%100>=3 && n%100<=10 ? 3 : n%100>=11 ? 4 : 5"),
        ("cy", "zero one two few many other", "n<=3 ? n : n==6 ? 4 : 5"), ("ga", "one two few many other", "n==1 ? 0 : n==2 ? 1 : n>=3 && n<=6 ? 2 : n>=7 && n<=10 ? 3 : 4"),
        ("gd", "one two few other", "n==1 || n==11 ? 0 : n==2 || n==12 ? 1 : n>=3 && n<=19 ? 2 : 3"),
        ("mt", "one two few many other", "n==1 ? 0 : n==2 ? 1 : n==0 || (n%100>=3 && n%100<=10) ? 2 : n%100>=11 && n%100<=19 ? 3 : 4"),
        ("br", "one two few many other", "n%10==1 && n%100!=11 && n%100!=71 && n%100!=91 ? 0 : n%10==2 && n%100!=12 && n%100!=72 && n%100!=92 ? 1 : (n%10==3 || n%10==4 || n%10==9) && (n%100<10 || n%100>19) && (n%100<70 || n%100>79) && n%100<90 ? 2 : n!=0 && n%1000000==0 ? 3 : 4")):
    WHOLE.update({l: (_names.split(), _rule) for l in _langs.split()})
TRIED = list(range(0, 1001)) + [1000000, 2000000]


def c_rule(text):
    """A plural formula as a function of n. It is read sign by sign and never run as code."""
    signs = re.findall(r"\d+|n|\|\||&&|[=!<>]=|[-+*/%<>!?:()]|\S", text)
    at = [0]
    def see():
        return signs[at[0]] if at[0] < len(signs) else ""
    def take(want=None):
        s = see()
        if not s or want and s != want:
            raise ValueError("%s expected, %s found" % (want or "a number", s or "the end"))
        at[0] += 1
        return s
    levels = [("||",), ("&&",), ("==", "!="), ("<", ">", "<=", ">="), ("+", "-"), ("*", "/", "%")]
    do = {"||": lambda a, b: int(bool(a or b)), "&&": lambda a, b: int(bool(a and b)), "==": lambda a, b: int(a == b), "!=": lambda a, b: int(a != b), "<": lambda a, b: int(a < b), ">": lambda a, b: int(a > b),
          "<=": lambda a, b: int(a <= b), ">=": lambda a, b: int(a >= b), "+": lambda a, b: a + b, "-": lambda a, b: a - b, "*": lambda a, b: a * b, "/": lambda a, b: a // b, "%": lambda a, b: a % b}
    def choice():
        cond = binary(0)
        if see() != "?":
            return cond
        take()
        yes = choice()
        take(":")
        no = choice()
        return lambda n: yes(n) if cond(n) else no(n)
    def binary(level):
        if level == len(levels):
            return single()
        left = binary(level + 1)
        while see() in levels[level]:
            left = (lambda f, a, b: lambda n: f(a(n), b(n)))(do[take()], left, binary(level + 1))
        return left
    def single():
        s = take()
        if s == "!":
            inner = single()
            return lambda n: int(not inner(n))
        if s == "(":
            inner = choice()
            take(")")
            return inner
        if s == "n":
            return lambda n: n
        if s.isdigit():
            return lambda n, v=int(s): v
        raise ValueError("%s has no place there" % s)
    if len(signs) > 400:
        raise ValueError("it is too long")
    out = choice()
    if see():
        raise ValueError("%s has no place there" % see())
    return out


def po_forms(unit, locale):
    """The CLDR name of msgstr[0], msgstr[1] ...: for each number the form whose numbers it shares most."""
    lang, n, rule = locale.lower().split("-")[0], int(unit["Plural"].split("=")[1]), unit.get("Rule", "")
    if lang not in WHOLE:
        raise Refused("the plural forms of %s are not known here: %s cannot be written" % (locale, unit["Key"]))
    names, own = WHOLE[lang]
    if not n or not rule:
        raise Refused("%s: Plural-Forms in the header gives no %s. Without it nobody knows which number is which form" % (unit["Key"], "nplurals" if not n else "formula plural="))
    try:
        spot, mine = c_rule(rule), c_rule(own)
        at, called = {x: spot(x) for x in TRIED}, {x: names[mine(x)] for x in TRIED}
    except (ValueError, ZeroDivisionError, RecursionError) as err:
        raise Refused("%s: the formula in Plural-Forms cannot be read: %s" % (unit["Key"], err))
    used = set(at.values())
    if used != set(range(n)):
        raise Refused("%s: the header says nplurals=%d, its formula gives %s. Correct Plural-Forms first" % (unit["Key"], n, ", ".join(map(str, sorted(used)))))
    of = lambda table, v: {x for x in TRIED if table[x] == v}
    out = [max(names, key=lambda c: len(of(at, i) & of(called, c)) / len(of(at, i) | of(called, c))) for i in range(n)]
    lost = [c for c in names if c not in out and not (c == "many" and lang in qa.MANY_OPTIONAL)]
    if lost:
        raise Refused("%s: the header has nplurals=%d, and %s needs %d: no number of its formula stands for %s. Correct Plural-Forms first" % (unit["Key"], n, locale, len(names) - ("many" in names and lang in qa.MANY_OPTIONAL), ", ".join(lost)))
    return out


def po_write(text, new, locale, units, drop):
    changes = {}
    for u in units:
        f = u["entry"]["fields"]
        if u["Plural"]:
            if not any("%s#%s" % (u["Key"], c) in new for c in PLURALS):
                continue
            mine = [new.get("%s#%s" % (u["Key"], c)) for c in po_forms(u, locale)]
            if any(m is None for m in mine):
                continue
            spots = [k for k in f if k.startswith("msgstr")]
            if not spots:
                continue
            changes[(f[spots[0]][1] - len(spots[0]) - 1, f[spots[-1]][2])] = "\n".join("msgstr[%d] %s" % (i, po_quote(m)) for i, m in enumerate(mine))
        elif u["Key"] in new and "msgstr" in f:
            changes[(f["msgstr"][1], f["msgstr"][2])] = po_quote(new[u["Key"]])
        else:
            continue
        for c, a, b in u["entry"]["comments"]:
            if c.startswith("#,") and "fuzzy" in c:
                rest = [x.strip() for x in c[2:].split(",") if x.strip() and x.strip() != "fuzzy"]
                changes[(a, b)] = "#, %s\n" % ", ".join(rest) if rest else ""
    return re.sub(r'("Language: )[^"\\]*(\\n")', lambda m: m.group(1) + locale.replace("-", "_") + m.group(2), patch(text, changes), count=1)


# ---- YAML, the part of it that language files use

YKEY = re.compile(r'^(?P<i> *)(?P<k>"(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\'|[^\s#\'"\[\]{},&*!|>%@`-][^#:]*?|-?\d+)\s*:(?P<r>\s.*|)$')


def yaml_lines(text):
    units, stack, lines, at, i, note = [], [], text.splitlines(keepends=True), 0, 0, ""
    def bad(n, why):
        raise Refused("line %d: %s. This YAML is not carried safely" % (n + 1, why))
    seen = set()
    while i < len(lines):
        raw, start = lines[i], at
        at += len(raw)
        line = raw.rstrip("\r\n")
        i += 1
        if not line.strip() or line.strip() == "---" and i == 1:
            note = ""
            continue
        if line.strip().startswith("#"):
            note = line.strip("# ").strip()
            continue
        if "\t" in line[:len(line) - len(line.lstrip())]:
            bad(i - 1, "a tab in the indent")
        m = YKEY.match(line)
        if not m:
            bad(i - 1, "a list, a document mark or something else that is no \"key: text\"")
        indent, key, rest = len(m.group("i")), m.group("k").strip(), m.group("r")
        key = quoted_in(key[1:-1]) if key[0] == '"' else key[1:-1].replace("''", "'") if key[0] == "'" else key
        while stack and stack[-1][0] >= indent:
            stack.pop()
        path = ".".join([k for _, k in stack] + [key.replace(".", "\\.")])
        if path in seen:
            bad(i - 1, "the key %s stands there twice" % path)
        seen.add(path)
        body = rest.strip()
        off = start + len(line) - len(rest.lstrip()) if rest.strip() else None
        if not body or body.startswith("#"):
            stack.append((indent, key.replace(".", "\\.")))
            note = ""
            continue
        if body[0] in "&*!{[%@`":
            bad(i - 1, "anchors, aliases, tags or flow collections")
        if body[0] in "|>":
            head, block, bstart = body.split("#")[0].strip(), [], at
            if not re.fullmatch(r"[|>][+-]?", head):
                bad(i - 1, "a block with an indent of its own")
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip(" ")) > indent):
                block.append(lines[i])
                at += len(lines[i])
                i += 1
            pad = min((len(b) - len(b.lstrip(" ")) for b in block if b.strip()), default=indent + 2)
            words = "".join(b[pad:] if b.strip() else "\n" for b in block)
            if head[0] == ">":
                words = re.sub(r"(?<=\S)\n(?=\S)", " ", words)
            words = words.rstrip("\n") + ("" if head.endswith("-") else "\n")
            units.append(Unit(Key=path, Source_Text=words, Policy="TRANSLATE", Plural="", Context="", Notes=note, State="", Where="line %d" % i, span=(bstart, at), style=head, pad=pad))
        else:
            if body[0] == '"':
                q = re.match(r'"((?:[^"\\]|\\.)*)"\s*(#.*)?$', body) or bad(i - 1, "a quoted text that goes on")
                value, span = quoted_in(q.group(1)), (off, off + len(q.group(1)) + 2)
            elif body[0] == "'":
                q = re.match(r"'((?:[^']|'')*)'\s*(#.*)?$", body) or bad(i - 1, "a quoted text that goes on")
                value, span = q.group(1).replace("''", "'"), (off, off + len(q.group(1)) + 2)
            else:
                value = re.sub(r"\s+#.*$", "", body)
                span = (off, off + len(value))
                if i < len(lines) and lines[i].strip() and not YKEY.match(lines[i].rstrip("\r\n")) and not lines[i].strip().startswith("#") and len(lines[i]) - len(lines[i].lstrip(" ")) > indent:
                    bad(i, "a text that goes on without a mark")
                if re.fullmatch(r"(?i)true|false|yes|no|on|off|null|~|[-+]?\d[\d_]*(\.\d+)?", value):
                    units.append(Unit(Key=path, Source_Text=value, Policy="NO_TEXT", Plural="", Context="", Notes=note, State="", Where="line %d" % i, span=span, style="plain"))
                    note = ""
                    continue
            units.append(Unit(Key=path, Source_Text=value, Policy="TRANSLATE", Plural="", Context="", Notes=note, State="", Where="line %d" % i, span=span, style=body[0] if body[0] in "\"'" else "plain"))
        note = ""
    return units


def yaml_read(text):
    return [u for u in yaml_lines(text) if u["Policy"] != "NO_TEXT"], ["%s is no text (%s) and stays as it is" % (u["Key"], u["Source_Text"]) for u in yaml_lines(text) if u["Policy"] == "NO_TEXT"]


def yaml_write(text, new, locale, units, drop):
    changes = {}
    for u in units:
        if u["Key"] not in new:
            continue                                                        # a line cannot be taken out without reading the whole tree: it keeps the source and is listed
        t = new[u["Key"]]
        if u["style"][0] in "|>":
            changes[u["span"]] = "".join((" " * u["pad"] + x if x.strip() else x) for x in (t.rstrip("\n") + "\n").splitlines(keepends=True))
        elif u["style"] == "'" and "\n" not in t:
            changes[u["span"]] = "'%s'" % t.replace("'", "''")
        else:
            changes[u["span"]] = '"%s"' % quoted_out(t)                     # always quoted: "no", "12" or "a: b" would be read as something else
    out = patch(text, changes)
    first = re.match(r"((?:\s*#[^\n]*\n|---[^\n]*\n|\s*\n)*)([A-Za-z]{2,3}(?:-[A-Za-z]{2,4})?):(\s*\n)", out)
    top = {u["Key"].split(".")[0] for u in units}
    return out[:first.start(2)] + locale + ":" + out[first.start(3):] if first and top == {first.group(2)} else out


READ = {"android": android_read, "qt": qt_read, "xliff": xliff_read, "json": json_read, "arb": arb_read, "xcstrings": xc_read, "strings": strings_read, "po": po_read, "yaml": yaml_read, "resx": resx_read}
WRITE = {"android": android_write, "qt": qt_write, "xliff": xliff_write, "json": json_write, "arb": arb_write, "xcstrings": xc_write, "strings": strings_write, "po": po_write, "yaml": yaml_write, "resx": resx_write}
BOTH = ("qt", "xliff", "po", "xcstrings")                                   # source and translation in one file: what is not translated simply stays open


# ---------------------------------------------------------------- common

def read(path):
    raw = pathlib.Path(path).read_bytes()
    text, again = decode(raw)
    if again(text) != raw:
        raise Refused("%s does not come back the same after reading: not touched" % path)
    kind = kind_of(path, text)
    units, odd = READ[kind](text)
    keys = collections.Counter(u["Key"] for u in units)
    twice = [k for k, n in keys.items() if n > 1]
    if twice:
        raise Refused("%s: %d keys stand there twice, such as \"%s\"" % (path, len(twice), twice[0]))
    return kind, text, again, units, odd


def needed(unit, kind, locale):
    """The keys a unit needs in a language: itself, or one for each plural form."""
    if not unit["Plural"]:
        return [unit["Key"]]
    base = unit["group"]
    if kind == "qt":
        forms = qt_forms(locale)
    elif kind == "po":
        forms = list(dict.fromkeys(po_forms(unit, locale)))
    else:
        forms = [c for c in forms_for(locale) or [] if c != "many" or locale.split("-")[0] not in qa.MANY_OPTIONAL]
    if not forms:
        raise Refused("the plural forms of %s are not known here: %s cannot be written" % (locale, base))
    return ["%s#%s" % (base, f) for f in forms]


def ask(path, locale="", other=""):
    """Rows for translation: plural forms are those of the language."""
    kind, text, _, units, odd = read(path)
    old = {}
    if other:
        k2, _, _, u2, _ = read(other)
        if k2 != kind:
            raise Refused("%s is another kind of file" % other)
        old = {u["Key"]: u["Source_Text"] for u in u2}
    out, done = [], set()
    for u in units:
        if u["Policy"] == "TRANSLATE" and u["Plural"] and locale:
            for k in needed(u, kind, locale):
                if k not in done:
                    done.add(k)
                    q = k.rsplit("#", 1)[1]
                    src = next((x["Source_Text"] for x in units if x["Key"] == k), next((x["Source_Text"] for x in units if x.get("group") == u["group"] and x["Plural"] == "other"), u["Source_Text"]))
                    if q == "one" and u.get("Singular"):
                        src = u["Singular"]
                    out.append(dict({h: u.get(h, "") for h in HEADS}, Key=k, Source_Text=src, Plural=q, Target=old.get(k, ""), Locale=locale))
            continue
        out.append(dict({h: u.get(h, "") for h in HEADS}, Target=u.get("Target") or old.get(u["Key"], ""), Locale=locale or u.get("Locale", "")))
    return kind, out, odd


def fault(unit, target, locale, source="", kind="", singular=False):
    """What would break the file or change a protected thing."""
    if not target.strip() and unit["Source_Text"].strip():
        return "empty"
    src = unit["Source_Text"]
    found = [(l, k, w) for l, k, w in qa.check_row({"Source_Text": src}, target, [], locale=locale, source_locale=source or "en") if l == "FAIL" and k in ("placeholder", "tag", "icu", "plural", "relation") or k == "plural" and "has no" in w or k == "plural" and "missing" in w.lower()]
    own = lambda t: collections.Counter(re.findall(r"%L?\d+|%n\b|%%|\$\{[^}]+\}|%(?:\d+\$)?@|</?(?:g|x|bx|ex|ph|pc|sc|ec|mrk|bpt|ept|it)\b[^>]*>", t))
    a, b = own(src), own(target)
    if a != b and not (unit["Plural"] in ("one", "zero", "two") and not b - a):
        found.append(("FAIL", "placeholder", "codes do not match: %s / %s" % (sorted(a), sorted(b))))
    if unit["Plural"] in ("one", "zero", "two"):                             # "one file" may leave the number out
        found = [f for f in found if f[1] != "placeholder" or collections.Counter(qa.PLACEHOLDER.findall(target)) - collections.Counter(qa.PLACEHOLDER.findall(src))]
    if kind in ("android", "xliff"):
        try:
            tree("<r xmlns:xliff='x' xmlns:tools='y'>%s</r>" % (re.sub(r"<(?![A-Za-z/])", "&lt;", re.sub(r"&(?!#?\w+;)", "&amp;", target)) if not "<![CDATA[" in unit.get("raw", "") else ""))
        except Refused:
            found.append(("FAIL", "tag", "a tag is not closed, or an entity is not known"))
    return "; ".join("%s: %s" % (k, w) for _, k, w in found)


def put_back(path, rows, locale, statuses=READY):
    """(new text, report). rows: Key, Target, Target_Status, Locale. Only the statuses named are written; what is left out is listed with its reason."""
    kind, text, again, units, odd = read(path)
    mine = {}
    for r in rows:
        if r.get("Locale", locale) in ("", locale):
            if r["Key"] in mine and mine[r["Key"]].get("Target") != r.get("Target"):
                raise Refused("%s has two translations for %s" % (r["Key"], locale))
            mine[r["Key"]] = r
    report, new, known = [], {}, set()
    for u in units:
        if u["Policy"] != "TRANSLATE":
            known.add(u["Key"])
            if u["Key"] in mine and mine[u["Key"]].get("Target", "").strip() not in ("", u["Source_Text"].strip()):
                report.append((u["Key"], "LOCKED", "is not to be translated: the translation was not written"))
            continue
        keys = needed(u, kind, locale)
        known |= set(keys)
        got, stop = {}, False
        for k in keys:
            if k in new or any(x[0] == k for x in report):
                continue
            r = mine.get(k)
            why = "MISSING" if not r or not r.get("Target", "").strip() else "NOT READY" if statuses and r.get("Target_Status", "").strip() not in statuses else ""
            if why:
                report.append((k, why, "" if why == "MISSING" else "status %s" % (r.get("Target_Status") or "none")))
                stop = True
                continue
            form = dict(u, Plural=k.rsplit("#", 1)[1]) if u["Plural"] else u
            f = fault(form, r["Target"], locale, u.get("Source_Locale", ""), kind)
            if f:
                report.append((k, "BROKEN", f))
                stop = True
                continue
            got[k] = r["Target"]
        if u["Plural"] and (stop or any(x[0] in keys for x in report)):      # all forms or none
            for k in keys:
                new.pop(k, None)
        else:
            new.update(got)
    report += [(k, "UNKNOWN", "is not in the file") for k in mine if k not in known]
    if kind not in BOTH and kind != "yaml":                                    # half a list would show the wrong items: all of it or none
        lists = collections.defaultdict(list)
        for u in units:
            if u["Policy"] == "TRANSLATE" and re.search(r"\[\d+\]", u["Key"]):
                lists[re.sub(r"\[\d+\].*$", "", u["Key"])].append(u["Key"])
        for name, keys in lists.items():
            if any(k not in new for k in keys):
                report += [(k, "MISSING", "another item of the list %s is missing: the list is all or nothing" % name) for k in keys if new.pop(k, None) is not None]
    out = WRITE[kind](text, new, locale, units, drop=kind not in BOTH)
    # the way back: read what was written and compare
    k2, u2 = kind_of(path, out), READ[kind](out)[0]
    back = {u["Key"]: u for u in u2}
    for k, t in new.items():
        if kind in ("qt", "po") and "#" in k and k not in back:
            continue
        if kind == "xcstrings":
            continue
        seen = back.get(k)
        if seen is None and kind == "yaml":                                 # the first key was the language and is another one now
            seen = back.get(".".join([locale] + k.split(".")[1:]))
        have = (seen.get("Target") if kind in BOTH else seen["Source_Text"]) if seen else None
        if have is None or re.sub(r"\s+", " ", html.unescape(have)).strip() != re.sub(r"\s+", " ", html.unescape(t)).strip():
            raise Refused("%s does not come back as it was written: %r instead of %r. Nothing was written" % (k, have, t))
    return kind, out, again, new, report, odd


def comes_back(path):
    """Written again without a change: ("bytes", "content" when only line breaks and indents differ, or "" ; kind, units, odd). Formats that are written anew are taken apart and put together; the language named in the file stays."""
    kind, text, again, units, odd = read(path)
    if kind in ("json", "arb", "xcstrings"):
        same = dump_json(load_json(text), text)
    else:
        same = WRITE[kind](text, {}, "xx", units, drop=False)
        own = lambda s: re.sub(r"(?:\s(?:target-language|trgLang|language)=[\"'][^\"']*[\"'])|(?<=\"Language: )[^\"\\]*", "", s, count=2)
        if kind == "yaml":
            own = lambda s: re.sub(r"(?m)^[A-Za-z]{2,3}(?:-[A-Za-z]{2,4})?:(?=\s*$)", "xx:", s, count=1)
        if own(same) == own(text):                                          # only the name of the language would be another one
            same = text
    how = "bytes" if again(same) == pathlib.Path(path).read_bytes() else "content" if kind in ("json", "arb", "xcstrings") and json.dumps(load_json(same)) == json.dumps(load_json(text)) else ""
    return how, kind, units, odd


# ---- tables: CSV and Excel with any headings, read and written by project_book.py

VAR = re.compile(r"\{\{\s*([\w.]+)[^{}]*\}\}|\$\{([^{}]+)\}|\{\s*([\w.]+)[^{}]*\}|%(\d+)\$(?:[-+0#]*[\d.]*)(?:l?l)?[a-zA-Z@]|%L?(\d+)|(?<!\d)%(?:[-+0#]*[\d.]*)(?:l?l)?([a-zA-Z@])")
I18NEXT = re.compile(r"^(.+?)(?:_(zero|one|two|few|many|other))$")


def sentences(path, locale=""):
    """({key: {branches: (words, [variables])}}, {key: note}, [what could not be read]): a file as the sentences it can become, whatever its form."""
    kind, _, _, units, odd = read(path)
    if kind in ("po", "qt") or kind == "xcstrings" and locale:
        raise Refused("%s: %s holds plural forms by number or all languages in one place and is not compared here. Put its texts into a file of another form with `take` and `give` first" % (path, FORMATS[kind][0]))
    if kind == "xliff" and locale:
        odd = odd + ["%d units without a target" % n for n in [sum(not u["Target"].strip() for u in units)] if n]
        units = [Unit(u, Source_Text=u["Target"]) for u in units if u["Target"].strip()]
    icu = kind in ("json", "arb") and any(qa.ICU.search(u["Source_Text"]) for u in units)
    texts, notes = collections.defaultdict(dict), {}
    forms = collections.defaultdict(set)
    for u in units:
        m = I18NEXT.match(u["Key"]) if kind == "json" else None
        if m:
            forms[m.group(1)].add(m.group(2))
    for u in units:
        key, form = (u["group"], u["Plural"]) if u["Plural"] else (u["Key"], "")
        m = I18NEXT.match(key) if kind == "json" else None
        if m and "other" in forms[m.group(1)] and len(forms[m.group(1)]) > 1:
            key, form = m.groups()
            form = "=0" if form == "zero" else form                         # i18next takes it for the number 0 in every language
        if u.get("Notes") or u.get("Context") not in ("", "string", "plurals", None):
            notes[key] = u.get("Notes") or u.get("Context")
        text = unicodedata.normalize("NFC", u["Source_Text"])
        if kind == "android":
            if text.startswith("@") and u["Policy"] != "TRANSLATE":
                continue                                                    # a reference to another text
            text = re.sub(r"</?xliff:g\b[^>]*>", "", text)
        if icu:
            try:
                for sel, line in qa.icu_readings(qa.icu_parts(text)[0]):
                    words = "".join(x if isinstance(x, str) else x[1] if x[0] == "tag" else "\0" for x in line)
                    texts[key][tuple(sel.values())] = (words, [x[1] for x in line if not isinstance(x, str) and x[0] == "var"])
                continue
            except ValueError as err:
                odd.append("%s: %s" % (key, err))
        names, n = [], 0
        for m in VAR.finditer(text):
            name = next((g for g in m.groups()[:5] if g), None)
            if name is None:
                n += m.group(6) != "n"
                name = "n" if m.group(6) == "n" else str(n)
            names.append(name)
        texts[key][(form,) if form else ()] = (VAR.sub("\0", text), names)
    return texts, notes, odd


def compare(a, b, keys=None, locale=""):
    """(faults, notes) of b against a. Equal are words, branches and the place of each variable; names of variables and the spelling of keys may differ."""
    x, note_x, odd_x = sentences(a, locale)
    y, note_y, odd_y = sentences(b, locale)
    plain = lambda k: re.sub(r"[^\w]+", "_", k).strip("_").casefold()
    for one, name in ((x, a), (y, b)):
        twice = [k for k, n in collections.Counter(plain(k) for k in one).items() if n > 1]
        if twice and not keys:
            raise Refused("%s: two keys are one without dots and capitals, such as %s. Give --keys with the columns From and To" % (name, twice[0]))
    there = {k if keys else plain(k): k for k in y}
    faults, met = [], set()
    for k, mine in x.items():
        k2 = there.get((keys.get(k, k)) if keys else plain(k))
        if k2 is None:
            faults.append((k, "MISSING", ""))
            continue
        met.add(k2)
        other, names = y[k2], {}
        for branch in sorted(set(mine) | set(other)):
            at = " (%s)" % ", ".join(branch) if branch else ""
            if branch not in other:
                faults.append((k, "LOST", "the sentence for%s: \"%s\"" % (at or " all cases", mine[branch][0].replace("\0", "{}"))))
                continue
            if branch not in mine:
                faults.append((k, "ADDED", "a sentence for%s that the other file does not have" % (at or " all cases")))
                continue
            (w1, v1), (w2, v2) = mine[branch], other[branch]
            if w1 != w2:
                space = re.sub(r"\s+", "", w1) == re.sub(r"\s+", "", w2)
                faults.append((k, "SPACES" if space else "WORDS", "%s\"%s\" / \"%s\"" % (at.strip() + " " if at else "", w1.replace("\0", "{}"), w2.replace("\0", "{}"))))
            for p, q in zip(v1, v2) if len(v1) == len(v2) else ():
                if names.setdefault(p, q) != q or sum(v == q for v in names.values()) > 1:
                    faults.append((k, "VARIABLES", "%s{%s} stands for %s here and for something else in another place" % (at.strip() + " " if at else "", p, q)))
                    break
    faults += [(k, "ADDED", "not in the first file") for k in y if k not in met]
    notes = ["%d notes for translators are not in the second file" % n for n in [len({plain(k) for k in note_x} - {plain(k) for k in note_y})] if n]
    return faults, notes + ["left as it is: " + o for o in odd_x + odd_y], len(x)


def table_read(path, locale=""):
    """[(sheet, mapping, rows)] of the sheets that hold texts. A sheet that cannot be understood is named, not guessed."""
    import project_book as pb
    sheets, odd, out = pb.read_file(path)[0], [], []
    for s in sheets:
        kind = pb.guess_kind(s) if s.headers() else ""
        first = kind if kind in ("strings", "memory", "terms") else ""
        m = pb.map_columns(s, first or "strings")
        if not first and "Source" not in m["fields"]:
            continue
        if kind == "terms" and ("Definition" in m["fields"] or "Forbidden" in m["fields"]):
            odd.append("sheet %s: a glossary, not texts" % s.name)
            continue
        if m["unclear"]:
            raise Refused("sheet %s: %s" % (s.name, "; ".join(m["unclear"])))
        if "String_ID" not in m["fields"]:
            m2 = pb.map_columns(s, "strings")
            m = m2 if "String_ID" in m2["fields"] and not m2["unclear"] else m
        out.append((s, m))
    if not out:
        raise Refused("no sheet with a column for the source text")
    return out, odd


def table_take(path, locale=""):
    import project_book as pb
    rows, (sheets, odd) = [], table_read(path)
    for s, m in sheets:
        f, cells = m["fields"], s.rows()
        for n in sorted(cells):
            get = lambda h: cells[n].get(f.get(h, 0), "").strip()
            if n <= s.head or not get("Source"):
                continue
            k = get("String_ID") or "%s!%d" % (s.name, n)
            tags = [pb.locale_of(get("Locale")) or get("Locale")] if "Locale" in f else [locale] if locale else list(m["locales"]) or [""]
            for tag in tags:
                if locale and tag != locale:
                    continue
                now = get("Target") if "Target" in f else cells[n].get(m["locales"].get(tag, 0), "").strip()
                rows.append({"Key": k, "Source_Text": get("Source"), "Target": now, "Locale": tag, "Policy": "TRANSLATE", "Plural": "", "Context": get("Context") or get("Screen"), "Notes": get("Note"), "State": get("Status"), "Where": "%s!%d" % (s.name, n), "Source_Locale": ""})
    seen = collections.Counter((r["Key"], r["Locale"]) for r in rows)
    twice = [k for k, c in seen.items() if c > 1]
    if twice:
        raise Refused("the code %s stands twice" % twice[0][0])
    return rows, odd


def table_give(path, rows, locale, out, statuses=READY):
    """A copy of the table with the translations in the column of their language; a missing column is added at the end. (written, report). Everything else stays."""
    import shutil
    import project_book as pb
    sheets, odd = table_read(path)
    mine = {}
    for r in rows:
        if r.get("Locale", locale) in ("", locale):
            if r["Key"] in mine and mine[r["Key"]].get("Target") != r.get("Target"):
                raise Refused("%s has two translations for %s" % (r["Key"], locale))
            mine[r["Key"]] = r
    steps, report, known = [], [], set()
    for s, m in sheets:
        f, cells = m["fields"], s.rows()
        long_ = "Locale" in f and "Target" in f
        col = f["Target"] if long_ or "Target" in f and not m["locales"] else m["locales"].get(locale)
        fresh = col is None
        if fresh:
            col = max(s.headers()) + 1
        put_ = {}
        for n in sorted(cells):
            get = lambda h: cells[n].get(f.get(h, 0), "").strip()
            if n <= s.head or not get("Source") or long_ and (pb.locale_of(get("Locale")) or get("Locale")) != locale:
                continue
            k = get("String_ID") or "%s!%d" % (s.name, n)
            known.add(k)
            r = mine.get(k)
            why = ("MISSING", "") if not r or not r.get("Target", "").strip() else ("NOT READY", "status %s" % (r.get("Target_Status") or "none")) if statuses and r.get("Target_Status", "").strip() not in statuses else None
            if not why:
                bad = fault({"Source_Text": get("Source"), "Plural": ""}, r["Target"], locale)
                why = ("BROKEN", bad) if bad else ("FORMULA", "the cell holds a formula and is not written over") if (n, col) in s.formulas else None
            if why:
                report.append((k,) + why)
            elif cells[n].get(col, "") != r["Target"]:
                put_[n] = r["Target"]
        if put_ and fresh:
            steps.append({"sheet": s, "row": s.head, "set": {col: locale}, "new": False})
        steps += [{"sheet": s, "row": n, "set": {col: v}, "new": False} for n, v in put_.items()]
    report += [(k, "UNKNOWN", "is not in the table") for k in mine if k not in known]
    out = pathlib.Path(out)
    if out.exists() or out.resolve() == pathlib.Path(path).resolve():
        raise Refused("%s exists and is not replaced" % out)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, out)
    if steps:
        try:
            data = pb.write_steps(out, steps)
            ok = pb.verify(out, data, steps)
        except Exception:
            out.unlink()
            raise
        if not ok:
            out.unlink()
            raise Refused("the table does not come back as it was written. Nothing was written")
        out.write_bytes(data)
    return len([x for x in steps if x["row"] not in [s.head for s, _ in sheets]]), report, odd


TABLES = (".xlsx", ".xlsm", ".csv")


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def place_for(path, kind, locale):
    """Where the file of a language usually stands."""
    p, lang = pathlib.Path(path), locale.split("-")
    if kind == "android":
        return pathlib.Path("values-" + (lang[0] if len(lang) == 1 else "%s-r%s" % (lang[0], lang[1]) if len(lang) == 2 and len(lang[1]) == 2 else "b+" + "+".join(lang))) / p.name
    if kind == "strings":
        return pathlib.Path(locale + ".lproj") / p.name
    if kind == "resx":
        return pathlib.Path(locale) / p.name if p.suffix == ".resw" else pathlib.Path("%s.%s%s" % (p.stem, locale, p.suffix))
    return pathlib.Path("%s.%s%s" % (re.sub(r"[._-][a-z]{2}([_-][A-Z]{2})?$", "", p.stem), locale.replace("-", "_") if kind in ("arb", "qt") else locale, p.suffix))


def pb_locales(text, project=""):
    import project_book as pb
    return pb.locales_of(text, project)


def norm(rows):
    return [dict(r, Locale=(pb_locales(r["Locale"]) or [""])[0]) if r.get("Locale") else r for r in rows]


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def write_new(path, data, sources):
    p = pathlib.Path(path)
    if any(p.resolve() == pathlib.Path(s).resolve() for s in sources):
        raise Refused("the result would replace the file it was made from")
    if p.exists():
        raise Refused("%s exists and is not replaced" % p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["formats"]:
            for k, (name, files, how, what) in FORMATS.items():
                print("%-10s %s; %s; %s\n           %s" % (k, name, files, how, what))
            return 0
        if argv[:1] == ["same"] and len(argv) > 2:
            keys = {r["From"]: r["To"] for r in rows_of(option(argv, "--keys"))} if option(argv, "--keys") else None
            faults, notes, n = compare(argv[1], argv[2], keys, (pb_locales(option(argv, "--locale")) or [""])[0])
            print("\n".join("%s %s %s" % (w, k, why) for k, w, why in faults))
            print("%d texts compared, %d differences. NOT COMPARED: how numbers and dates are formatted, what the product makes of the file%s" % (n, len(faults), "".join("\n" + x for x in notes)))
            return 1 if faults else 0
        if len(argv) < 2 or argv[0] not in ("take", "give", "check", "package"):
            print(__doc__)
            return 2
        if pathlib.Path(argv[1]).suffix.lower() in TABLES and argv[0] in ("check", "take"):
            loc = (pb_locales(option(argv, "--locale")) or [""])[0]
            rows, odd = table_take(argv[1], loc)
            if argv[0] == "take":
                put(option(argv, "--out", "strings.csv"), rows, HEADS)
            print("Table: %d texts, %d translated already, languages: %s%s" % (len({r["Key"] for r in rows}), sum(bool(r["Target"]) for r in rows), ", ".join(sorted({r["Locale"] for r in rows if r["Locale"]})) or "none yet", "".join("\nleft as it is: " + o for o in odd)))
            return 0
        if argv[0] == "give" and pathlib.Path(argv[1]).suffix.lower() in TABLES:
            loc = (pb_locales(option(argv, "--locale")) or [""])[0]
            n, report, odd = table_give(argv[1], norm(rows_of(argv[2])), loc, option(argv, "--out"), () if option(argv, "--statuses") == "any" else tuple(x for x in option(argv, "--statuses", ",".join(READY)).split(",") if x))
            print("\n".join("%s %s %s" % (w, k, why) for k, w, why in report))
            print("%s: %d translations written, %d not" % (option(argv, "--out"), n, len(report)))
            return 1 if report else 0
        if argv[0] == "check":
            same, kind, units, odd = comes_back(argv[1])
            print("%s: %d texts, %d not to be translated%s" % (FORMATS[kind][0], len(units), sum(u["Policy"] != "TRANSLATE" for u in units), "".join("\nleft as it is: " + o for o in odd)))
            print({"bytes": "comes back unchanged, byte for byte", "content": "comes back with the same content in the same order; line breaks or indents inside of short lists differ"}.get(same, "does NOT come back unchanged"))
            return 0 if same else 1
        if argv[0] == "take":
            kind, rows, odd = ask(argv[1], (pb_locales(option(argv, "--locale")) or [""])[0], option(argv, "--with"))
            put(option(argv, "--out", "strings.csv"), rows, HEADS)
            print("%s: %d texts, %d of them not to be translated, %d translated already%s" % (FORMATS[kind][0], len(rows), sum(r["Policy"] != "TRANSLATE" for r in rows), sum(bool(r["Target"].strip()) for r in rows), "".join("\nleft as it is: " + o for o in odd)))
            return 0
        rows, statuses = norm(rows_of(argv[2])), tuple(x for x in option(argv, "--statuses", ",".join(READY)).split(",") if x)
        if statuses == ("any",):
            statuses = ()
        if argv[0] == "give":
            kind, out, again, new, report, odd = put_back(argv[1], rows, (pb_locales(option(argv, "--locale")) or [""])[0], statuses)
            write_new(option(argv, "--out"), again(out), [argv[1], argv[2]])
            print("\n".join("%s %s %s" % (w, k, why) for k, w, why in report + [(o, "left as it is:", "") for o in odd]))
            print("%s: %d translations written, %d not" % (option(argv, "--out"), len(new), len(report)))
            return 1 if report else 0
        root, all_ = pathlib.Path(option(argv, "--out", "delivery")), []
        if root.exists():
            raise Refused("%s exists and is not replaced" % root)
        done = []
        for loc in pb_locales(option(argv, "--locales"), option(argv, "--project")):
            try:
                kind, out, again, new, report, odd = put_back(argv[1], rows, loc, statuses)
            except Refused as err:
                done.append((loc, None, 0, [("", "REFUSED", str(err))], {}, []))       # one language that cannot be written does not stop the others
                continue
            done.append((loc, place_for(argv[1], kind, loc), again(out), report, new, odd))
        for loc, where, data, report, new, odd in done:
            if where is not None:
                write_new(root / where, data, [argv[1]])
            st = {r["Key"]: r for r in rows if r.get("Locale", loc) == loc}
            all_ += [{"Key": k, "Locale": loc, "File": str(where), "Result": "written", "Reason": "", "Status": st[k].get("Target_Status", ""), "Checked": st[k].get("Verification", ""), "Target": t} for k, t in new.items()]
            all_ += [{"Key": k, "Locale": loc, "File": str(where or ""), "Result": w, "Reason": why, "Status": st.get(k, {}).get("Target_Status", ""), "Checked": "", "Target": st.get(k, {}).get("Target", "")} for k, w, why in report]
        put(root / "mapping.csv", all_, ["Key", "Locale", "File", "Result", "Reason", "Status", "Checked", "Target"])
        n = lambda loc, *w: sum(a["Locale"] == loc and a["Result"] in w for a in all_)
        lines = ["# Delivery", "", "Made from `%s`. Written were only texts with the status %s." % (pathlib.Path(argv[1]).name, " or ".join(statuses) or "any, on request: this is no release"), "", "| Language | File | Written | Missing | Not ready | Broken or refused | Locked or unknown | Complete |", "|---|---|---|---|---|---|---|---|"]
        lines += ["| %s | %s | %d | %d | %d | %d | %d | %s |" % (loc, where or "none", n(loc, "written"), n(loc, "MISSING"), n(loc, "NOT READY"), n(loc, "BROKEN", "REFUSED"), n(loc, "LOCKED", "UNKNOWN"), "yes" if where and not report else "NO") for loc, where, data, report, new, odd in done]
        lines += ["", "`mapping.csv` names every text. AI_CHECKED is no approval by a person. Whether this is released is decided by whoever owns the product.", ""] + ["- left as it is: " + o for o in dict.fromkeys(o for d in done for o in d[5])]
        (root / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines[4:6 + len(done)]))
        return 1 if any(d[3] for d in done) else 0
    except (Refused, OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
