#!/usr/bin/env python3
"""Look for source texts that can be read in two ways or say too little, before anybody translates them. Standard library only.

  python source_check.py look strings.csv --out source_check.csv [--terms terms.csv]      signs, one row for each
  python source_check.py apply context.csv source_check.csv --out context-2.csv           what was asked and answered goes into the context

strings.csv: Key and Source_Text (or EN); Source_Locale, Role, Variables, Notes, Max_Chars are used where they exist. A context.csv will do.

A sign is a place to read, not a fault: every row starts as LOOK, and somebody who reads the text sets Outcome (references/source-check.md):
ASK (two readings, other translations), REPAIR (clear meaning, weak wording), NOTE (the translator is told), CLEAR (nothing in it).
The script knows signs that hold in any language, and words of English and Vietnamese. Texts without a sign are not proven clear.
apply never changes a file in place, and changes the wording of a source only where Answer holds the new text in New_Source and Decided_By names a person.
Exit code: 0 nothing open, 1 something open, 2 wrong call.
"""
import collections, csv, pathlib, re, sys

HEADS = ["Key", "Source_Text", "Sign", "Found", "Why", "Outcome", "Reading_A", "Reading_B", "Question", "Proposed_Source", "Answer", "New_Source", "Decided_By"]
OUTCOMES = {"LOOK", "ASK", "REPAIR", "NOTE", "CLEAR"}
VAR = re.compile(r"\{\{[^{}]+\}\}|\$\{[^{}]+\}|\{[^{}]*\}|%(?:\d+\$)?(?:\.\d+)?[sdif@]|\[[A-Z][A-Z0-9_]+\]")
ICU = re.compile(r"\{\s*\w+\s*,\s*(?:plural|select|selectordinal)\s*,")
UNNAMED = re.compile(r"^(?:\{\{?\s*\d*\s*\}?\}|%(?:\d+\$)?(?:\.\d+)?[sdif@])$")
COUNTED = re.compile(r"(?:\{\{?\s*(?:\w*_)?(?:\w*count|number|num|total|qty|days|hours|minutes|items|n)(?:_\w*)?\s*\}?\}|%(?:\d+\$)?[di])\s+[^\W\d_]", re.I)
SENTENCE = re.compile(r"(?<=[.!?。！？])\s+")
LONG = 25

# Words with two uses. Only where the text gives no more than these words, or where the word itself has two readings.
WORDS = {
    "en": {
        "alone": {w: "an order or a state" for w in "open close closed on off mute lock clear empty reset".split()} | {w: "a thing or an action" for w in "order charge book record post report park share contact search address display charge test access sign filter print".split()},
        "inside": [(r"\bmay not\b", "a ban, or something that possibly does not happen"), (r"\bmay\b(?! not)", "a permission or a possibility"), (r"\bshould\b", "advice, a duty, or what is expected to happen"), (r"\bonce\b", "one time, or as soon as"),
                   (r"\bsince\b", "from a point in time, or because"), (r"\bwhile\b", "during, or although"), (r"\bup to\b", "is the last value still included"), (r"\b(?:until|by)\s+(?:\d|\{|%|mon|tue|wed|thu|fri|sat|sun)", "is the last day or hour still included"),
                   (r"\bbi-?(?:weekly|monthly|annual\w*)\b", "twice in the time, or every second time"), (r"\b(?:next|this)\s+(?:mon|tues|wednes|thurs|fri|satur|sun)day\b", "the coming one, or that of the week after"), (r"\ball\b[^.!?]*\bnot\b", "none of them, or not every one"),
                   (r"\band/or\b", "both together, or a choice"), (r"\bor\b[^.!?]*\band\b|\band\b[^.!?]*\bor\b", "what belongs together"), (r"\bonly\b", "which word does it limit"), (r"\b(?:soon|shortly|recently|a few|several|some time)\b", "how long or how many")],
        "twice_no": r"\b(?:not|no|never|cannot|can't|don't|won't|isn't|unless|without|except|un(?:able|available|less))\b",
        "points": r"^(?:it|this|that|they|these|those|he|she)\b(?!\s+(?:is not possible|device|app|page|file|item|account|will take))",
        "loose_end": r"\b(?:the|a|an|of|to|for|with|from|by|in|at|and|or|your)\s*[:…]?\s*$",
    },
    "vi": {
        "alone": {w: "an order or a state" for w in "mở đóng bật tắt dừng".split()} | {"khóa": "an order, a state, a lock, a key or a course", "đường": "a road or sugar", "sạc": "an order, a state or the charger", "đặt": "to set, to order or to book"},
        "inside": [(r"\bcó thể\b", "is able to, is allowed to, or possibly"), (r"\bvà/hoặc\b", "both together, or a choice"), (r"\bhoặc\b[^.!?]*\bvà\b|\bvà\b[^.!?]*\bhoặc\b", "what belongs together"), (r"\btối đa\b|\bđến ngày\b|\btrước ngày\b", "is the last value or day still included"), (r"\btất cả\b[^.!?]*\bkhông\b", "none of them, or not every one"),
                   (r"\bchỉ\b", "which word does it limit"), (r"\b(?:sắp|vừa mới|gần đây|một vài|một số)\b", "how long or how many")],
        "twice_no": r"\b(?:không|chưa|đừng|chẳng|trừ khi|ngoại trừ)\b",
        "points": r"^(?:nó|này|đó|điều này|việc này)\b",
        "loose_end": r"\b(?:của|cho|với|từ|và|hoặc|các|những)\s*[:…]?\s*$",
    },
}
NAMES = {"SRC-01": "one word, two uses", "SRC-02": "a word with two readings", "SRC-03": "more than one no", "SRC-04": "points at something that is not there", "SRC-05": "a piece of a sentence", "SRC-06": "a variable that says nothing",
         "SRC-07": "a number with one form of the word", "SRC-08": "a date or time that is read in two ways", "SRC-09": "an abbreviation nobody explained", "SRC-10": "a long sentence", "SRC-11": "the same words in several places", "SRC-12": "not a finished text"}


def text_of(row):
    return row.get("Source_Text") or row.get("EN") or ""


def lang_of(row):
    return (row.get("Source_Locale") or ("en" if row.get("EN") else "")).lower().replace("_", "-").split("-")[0]


def look(rows, terms=()):
    """One dict for each sign. terms: rows with Term_Source; an abbreviation that stands there is explained."""
    known = {w.lower() for t in terms for w in re.findall(r"\w+", " ".join((t.get("Term_Source") or t.get("Term_EN") or "", t.get("Short") or "")))}
    out, same = [], collections.defaultdict(list)
    for r in rows:
        text = text_of(r)
        if not text.strip() or (r.get("Context_Status") or "").strip().upper() == "OUT_OF_SCOPE":
            continue
        say = lambda sign, found, why: out.append(dict({h: "" for h in HEADS}, Key=r.get("Key", ""), Source_Text=text, Sign=sign, Found=found.strip(), Why=why, Outcome="LOOK"))
        words, role = WORDS.get(lang_of(r), {}), (r.get("Role") or "").strip()
        icu = bool(ICU.search(text))
        bare = " ".join(VAR.sub(" ", text).split())
        plain = bare.strip(" .:!?…").lower()
        variables = [] if icu else VAR.findall(text)
        if plain in words.get("alone", {}) and not role:
            say("SRC-01", bare, words["alone"][plain] + ". No role is given")
        for p, why in [] if icu else words.get("inside", []):
            m = re.search(p, text, re.I)
            if m and not (why == "a permission or a possibility" and m.group(0) == "May"):      # the month
                say("SRC-02", m.group(0), why)
        for s in SENTENCE.split(text):
            no = re.findall(words["twice_no"], s, re.I) if words else []
            if len(no) > 1:
                say("SRC-03", ", ".join(no), "a reader has to turn the meaning round twice, a translator easily once")
        m = re.search(words["points"], text.strip(), re.I) if words else None
        if m and not (r.get("Notes") or "").strip():
            say("SRC-04", m.group(0), "other languages need to know what it stands for: its gender, its number")
        if text != text.strip() or words and not icu and re.search(words["loose_end"], text.strip(), re.I) and len(bare.split()) > 1:
            say("SRC-05", text[-30:] if text == text.strip() else "space at the edge", "it seems to be joined with something else in the product: word order and endings differ")
        told = r.get("Variables") or ""
        blind = [v for v in variables if UNNAMED.match(v)]
        if blind and not re.search(r"[=:(]", told):
            say("SRC-06", ", ".join(blind), "what can stand here: a name, a number, a date" + (". Several, and they may have to change places" if len(blind) > 1 else ""))
        if re.search(r"\w\(e?s\)", text) or not icu and COUNTED.search(text):
            m = re.search(r"\w+\(e?s\)", text) or COUNTED.search(text)
            say("SRC-07", m.group(0), "languages have one to six plural forms: the text needs a plural rule, or a wording such as \"Items: 3\"")
        for d in re.findall(r"\b(\d{1,2})[/.-](\d{1,2})[/.-]\d{2,4}\b", text):
            if int(d[0]) <= 12 and int(d[1]) <= 12 and d[0] != d[1]:
                say("SRC-08", re.search(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b", text).group(0), "day or month first")
                break
        m = re.search(r"\b(?:1[0-2]|0?[1-9]):[0-5]\d\b(?!\s*(?:[ap]\.?m|sáng|chiều|tối))", text, re.I)
        if m and lang_of(r) == "en":
            say("SRC-08", m.group(0), "morning or evening, and in which time zone")
        short = [] if bare.isupper() and len(bare.split()) > 1 else [a for a in dict.fromkeys(re.findall(r"\b[A-Z][A-Z0-9]{1,5}\b", VAR.sub(" ", text))) if a.lower() not in known and not a.isdigit() and a not in {"OK", "ID", "PDF", "USB", "SMS", "URL", "QR", "GPS", "AM", "PM", "PIN", "WI", "FI"} and (len(bare) > len(a) or len(a) > 2)]
        if short and not (len(bare.split()) == 1 and len(bare) > 4):
            say("SRC-09", ", ".join(short), "is it translated, kept, or written out")
        for s in SENTENCE.split(bare):
            if len(s.split()) > (LONG if lang_of(r) != "vi" else LONG * 3 // 2):      # Vietnamese writes a space after each syllable
                say("SRC-10", "%d words" % len(s.split()), "a condition or a no in the middle gets lost")
        if re.search(r"\b(?:todo|tbd|fixme|lorem ipsum|xxx+|placeholder text)\b", text, re.I):
            say("SRC-12", re.search(r"(?i)\b(?:todo|tbd|fixme|lorem ipsum|xxx+|placeholder text)\b", text).group(0), "nobody should pay for its translation")
        same[" ".join(text.split()).lower()].append((r, role))
    for group in same.values():
        if len(group) > 1 and (not all(role for _, role in group)):
            for r, _ in group:
                out.append(dict({h: "" for h in HEADS}, Key=r.get("Key", ""), Source_Text=text_of(r), Sign="SRC-11", Found="%d places: %s" % (len(group), ", ".join(x.get("Key", "") for x, _ in group[:4])), Why="equal here, often different in another language. The role of each place is needed", Outcome="LOOK"))
    order = {r.get("Key", ""): n for n, r in reversed(list(enumerate(rows)))}
    return sorted(out, key=lambda x: (order.get(x["Key"], 0), x["Sign"]))


def apply(context, checked):
    """(new context, counts, faults). Open questions hold a row back; answers become part of the record."""
    rows, by, faults, count = [], collections.defaultdict(list), [], collections.Counter()
    keys = {r.get("Key") for r in context}
    for c in checked:
        c = {k: (v or "") for k, v in c.items()}
        out = c.get("Outcome", "").strip().upper()
        if out not in OUTCOMES:
            faults.append("%s: Outcome '%s' is none of %s" % (c.get("Key"), out, ", ".join(sorted(OUTCOMES))))
        elif c.get("Key") not in keys:
            faults.append("%s: stands in the check, not in the context" % c.get("Key"))
        elif out == "ASK" and not (c.get("Question", "").strip() and c.get("Reading_A", "").strip() and c.get("Reading_B", "").strip()):
            faults.append("%s: ASK needs both readings and a question" % c["Key"])
        elif c.get("New_Source", "").strip() and not c.get("Decided_By", "").strip():
            faults.append("%s: a new source text needs the name of the person who decided" % c["Key"])
        else:
            by[c["Key"]].append(dict(c, Outcome=out))
    for k, cs in by.items():
        new = {c["New_Source"].strip() for c in cs if c.get("New_Source", "").strip()}
        if len(new) > 1:
            faults.append("%s: two different new texts" % k)
    if faults:
        return [], count, faults
    for r in context:
        r = dict(r)
        add = lambda col, what, glue=" | ": r.__setitem__(col, glue.join(filter(None, [(r.get(col) or "").strip()] + ([what] if what not in (r.get(col) or "") else []))))
        for c in by.get(r.get("Key"), []):
            if c["Outcome"] == "LOOK":
                count["unread"] += 1
            elif c["Outcome"] == "ASK" and not c.get("Answer", "").strip() and not c.get("New_Source", "").strip():
                add("Question", c["Question"].strip())
                r["Context_Status"] = "HOLD"
                count["open"] += 1
            elif c["Outcome"] in ("ASK", "REPAIR", "NOTE"):
                if c.get("Answer", "").strip():
                    add("Notes", "Means: %s%s" % (c["Answer"].strip(), " (%s)" % c["Decided_By"].strip() if c.get("Decided_By", "").strip() else ""))
                    count["answered"] += 1
                elif c["Outcome"] == "NOTE" and c.get("Reading_A", "").strip():
                    add("Notes", "Read as: %s (assumed)" % c["Reading_A"].strip())
                    count["noted"] += 1
                if c["Outcome"] == "ASK" and c.get("Question", "").strip() and (r.get("Question") or "").strip():      # answered: the question goes, others stay
                    left = [q for q in (x.strip() for x in r["Question"].split("|")) if q and q != c["Question"].strip()]
                    r["Question"] = " | ".join(left)
                    if not left and (r.get("Context_Status") or "").upper() == "HOLD":
                        r["Context_Status"] = "READY"
                if c.get("New_Source", "").strip() and c["New_Source"].strip() != text_of(r).strip():
                    add("Evidence", "source reworded by %s, was: %s" % (c["Decided_By"].strip(), text_of(r)))
                    r["Source_Text" if "Source_Text" in r else "EN"] = c["New_Source"].strip()
                    count["reworded"] += 1
        rows.append(r)
    return rows, count, faults


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def write(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    o = lambda n: argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else ""
    try:
        if len(argv) < 2 or argv[0] not in ("look", "apply") or not o("--out"):
            print(__doc__)
            return 2
        if pathlib.Path(o("--out")).exists():
            raise ValueError("%s exists: answers in it would be lost. Give another name" % o("--out"))
        rows = read(argv[1])
        if not rows or "Key" not in rows[0] or not {"Source_Text", "EN"} & set(rows[0]):
            raise ValueError("%s needs the columns Key and Source_Text" % argv[1])
        if argv[0] == "look":
            found = look(rows, read(o("--terms")) if o("--terms") else ())
            write(o("--out"), found, HEADS)
            print("%d texts, %d signs in %d of them. A sign is a place to read, not a fault" % (len(rows), len(found), len({r["Key"] for r in found})))
            for s, n in sorted(collections.Counter(r["Sign"] for r in found).items()):
                print("  %s %s: %d" % (s, NAMES[s], n))
            other = collections.Counter(lang_of(r) or "language not named" for r in rows if lang_of(r) not in WORDS)
            print("\nNot checked:\n- not checked: whether the texts without a sign are clear. Somebody reads those with a risk")
            for l, n in other.items():
                print("- not checked: words with two readings in %d texts (%s): the script knows them for English and Vietnamese only" % (n, l))
            return 1 if found else 0
        heads = list(rows[0]) + [h for h in ("Notes", "Question", "Evidence", "Context_Status") if h not in rows[0]]
        new, count, faults = apply(rows, read(argv[2]))
        if faults:
            raise ValueError("; ".join(faults[:8]))
        write(o("--out"), new, heads)
        print("%d rows: %d questions open and held back, %d answered, %d assumed readings noted, %d source texts reworded, %d signs nobody has read" % (len(new), count["open"], count["answered"], count["noted"], count["reworded"], count["unread"]))
        if count["reworded"]:
            print("The new wording belongs into the source file as well, with a new Source_Revision. That is for its owner")
        return 1 if count["open"] or count["unread"] else 0
    except (OSError, ValueError, IndexError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
