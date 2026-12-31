#!/usr/bin/env python3
"""Functional QA: does the running product work in each language? Makes the test cases and reads the results. Standard library only.

  python functional_qa.py start --locales "de-DE, ar-SA" [--has payment,mail,search] [--places "Payment, Sign-up"] --out functional.csv
  python functional_qa.py read functional.csv [--faults faults.csv]

It tests nothing itself: a person or a test tool runs the cases in the product and fills in Result, Seen, Severity, Evidence, Build, Tester.
A PASS without evidence, build and tester counts as not shown; a CONFIRMED cause without Cause_Shown_By counts as suspected.
Columns: Functional in references/schemas.md, rules in references/two-tests.md and references/fault-cause.md.
Exit code of read: 0 all cases passed with evidence, 1 something failed or is open, 2 wrong call or unreadable file.
"""
import argparse, collections, csv, pathlib, sys

HEAD = ["Case", "Locale", "Area", "Place", "Do", "Expected", "Build", "Device", "Tester", "Date", "Result", "Severity", "Seen", "Evidence", "Goes_To", "Cause_Kind", "Cause_State", "Cause_Shown_By"]
RESULTS = ("PASS", "FAIL", "BLOCKED", "NOT_RUN", "NOT_NEEDED")
GOES_TO = ("code", "configuration", "build", "content", "translation", "design", "service", "triage")
CAUSES = ("translation", "key", "hard-coded", "build", "configuration", "service", "content", "cache", "loading", "logic", "design")
STATES = ("CONFIRMED", "SUSPECTED", "UNKNOWN")
LEVELS = ("Critical", "Major", "Minor", "Preference")
RTL = {"ar", "he", "fa", "ur", "ps", "yi", "ckb", "dv"}
IME = {"ja", "zh", "ko", "vi", "th", "hi"}
ALWAYS = (
    ("language", "Switch to the language in the settings, close and open again; then set only the device to it", "Every screen changes, also what was open; the choice stays; no mix of languages"),
    ("fallback", "Open a text that has no translation, and a region that is not offered", "The language agreed on, never a key, an empty place or a crash"),
    ("device language", "Set the device to a language the product does not have, and to one whose region differs; install anew and open", "The language agreed on, the same on every screen and in messages; the choice can be changed from there"),
    ("change on the way", "Change the language in the middle of a task: with a field half filled, while something loads or counts down", "What was entered and begun is kept, or it is said what is lost; nothing runs twice"),
    ("input", "Type and paste names, addresses and comments with the letters of this language; edit and delete them", "Taken, stored, shown again and found, unchanged; no rule that lets only English letters pass"),
    ("formats", "Look at dates, clock, numbers, money, units and telephone numbers, and type them the local way", "Shown and understood in the format of the region, the same on every screen and in the stored value"),
    ("numbers in sentences", "Bring counters to 0, 1, 2, 5, 11, 21, 100 and 1000000", "The right form for each number; the value itself is right"),
    ("sorting and search", "Sort a list and search with and without accents or other spellings", "The order people of this language know; what is there is found"),
    ("fonts", "Look at the longest texts, rare letters and the largest text size on the devices sold", "No boxes, no cut letters, no text over text; what is cut can still be read"),
    ("files and messages", "Export, print, share, copy; open the result in another program", "All letters are right there; names of files work"),
    ("links and services", "Follow links to help, terms and support; let the server send an error", "The page and the message are in this language, or in the one agreed on"),
)
DIRECTION = ("direction", "Go through the main tasks with mixed text, numbers, arrows, sliders and gestures", "The page runs from right to left; numbers, codes and players do not; back and forward are the right way round")
KEYBOARD = ("keyboard", "Write with the usual keyboards of this language, with suggestions open; press Enter while a word is not finished", "Unfinished words send nothing, are not cut by the limit and do not trigger the search with each part")
IF_THERE = {
    "payment": ("payment", "Pay, cancel and get money back with the ways and the money of the market", "The amount is the same everywhere, rounded by its rules; the bill is in the language"),
    "mail": ("mail and push", "Cause each mail, message and notification", "In the language of the person, not of the server; subject and sender are readable"),
    "account": ("account", "Sign up, sign in and recover with local names, numbers and addresses", "Works without an answer that does not exist here, such as a state or a second name"),
    "calendar": ("calendar and time", "Book across midnight, the change of the clock and another time zone", "The right day and hour, the week begins as in the region"),
    "voice": ("voice", "Say commands, names and numbers in this language; listen to the answers", "Understood or asked again; read aloud in the right language, numbers and abbreviations too"),
    "offline": ("offline", "Change the language without a connection, and update from the last version", "The language stays, nothing falls back or is lost"),
    "maps": ("maps and places", "Search a place by its local and its foreign name", "Found by both; shown in the script agreed on"),
    "store": ("store and install", "Install from the store of the market", "Listing, permissions and first run are in the language"),
}


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "@")) else v for k, v in r.items()} for r in rows)


def start(locales, has=(), places=()):
    unknown = [x for x in has if x not in IF_THERE]
    if unknown:
        raise ValueError('"%s" is not known; --has takes %s. Other areas are added as rows by hand' % (unknown[0], ", ".join(IF_THERE)))
    out = []
    for l in locales:
        lang = l.split("-")[0].lower()
        cases = list(ALWAYS) + ([DIRECTION] if lang in RTL else []) + ([KEYBOARD] if lang in IME else []) + [IF_THERE[x] for x in has]
        rows = [(area, "", do, want) for area, do, want in cases]
        rows += [("main task", p, "Do the whole task in this language, with data of the market, to the end and with one mistake on the way", "It can be finished without help; the mistake is explained in this language and can be put right") for p in places]
        out += [{"Case": "FQ-%s-%02d" % (l, i), "Locale": l, "Area": a, "Place": p, "Do": do, "Expected": want, "Result": "NOT_RUN"} for i, (a, p, do, want) in enumerate(rows, 1)]
    return out


def read(rows):
    """(faults of form, by language, failed). What is not proved is said to be not shown."""
    wrong, by, failed = [], collections.OrderedDict(), []
    for i, r in enumerate(rows, 2):
        res = r.get("Result", "").upper() or "NOT_RUN"
        if res not in RESULTS:
            wrong.append('line %d: Result "%s"; it is one of %s' % (i, r["Result"], ", ".join(RESULTS)))
            continue
        if res == "PASS" and not all(r.get(k) for k in ("Evidence", "Build", "Tester")):
            res = "NOT_SHOWN"
        if res == "NOT_NEEDED" and not r.get("Seen"):
            wrong.append("line %d: NOT_NEEDED without a reason in Seen" % i)
        if res == "FAIL":
            if r.get("Severity", "").title() not in LEVELS:
                wrong.append("line %d: FAIL without a Severity (%s)" % (i, ", ".join(LEVELS)))
            if not r.get("Seen"):
                wrong.append("line %d: FAIL without what was seen" % i)
            if r.get("Goes_To") and r["Goes_To"] not in GOES_TO:
                wrong.append('line %d: Goes_To "%s"; it is one of %s' % (i, r["Goes_To"], ", ".join(GOES_TO)))
            if r.get("Cause_Kind") and r["Cause_Kind"] not in CAUSES:
                wrong.append('line %d: Cause_Kind "%s"; it is one of %s' % (i, r["Cause_Kind"], ", ".join(CAUSES)))
            state = r.get("Cause_State", "").upper()
            if state and state not in STATES:
                wrong.append('line %d: Cause_State "%s"; it is one of %s' % (i, r["Cause_State"], ", ".join(STATES)))
            if state in ("CONFIRMED", "SUSPECTED") and not r.get("Cause_Kind"):
                wrong.append("line %d: %s without a Cause_Kind" % (i, state))
            failed.append(r)
        by.setdefault(r.get("Locale", ""), collections.Counter())[res] += 1
    return wrong, by, failed


def cause_state(r):
    """How sure the cause is. Confirmed needs what shows it; what nobody wrote is not known."""
    state = r.get("Cause_State", "").upper() or ("SUSPECTED" if r.get("Cause_Kind") else "UNKNOWN")
    return "SUSPECTED" if state == "CONFIRMED" and not r.get("Cause_Shown_By") else state


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("start", "read"))
    ap.add_argument("file", nargs="?")
    for x in ("--locales", "--has", "--places", "--out", "--faults"):
        ap.add_argument(x, default="")
    try:
        a = ap.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    cut = lambda s: [x.strip() for x in s.split(",") if x.strip()]
    try:
        if a.what == "start":
            if not cut(a.locales) or not a.out:
                raise ValueError("--locales and --out are needed")
            if pathlib.Path(a.out).exists():
                raise ValueError("%s is there already and is not replaced" % a.out)
            rows = start(cut(a.locales), cut(a.has), cut(a.places))
            put(a.out, rows, HEAD)
            print("%s: %d cases for %d languages, all NOT_RUN" % (a.out, len(rows), len(cut(a.locales))))
            return 0
        if not a.file:
            raise ValueError("which file?")
        rows = rows_of(a.file)
        if not rows:
            raise ValueError("%s has no cases, so nothing is shown" % a.file)
        wrong, by, failed = read(rows)
        for w in wrong:
            print("STOP", w)
        for l, c in by.items():
            print("%s: %s" % (l or "(no language)", ", ".join("%s %d" % (k, c[k]) for k in ("FAIL", "BLOCKED", "NOT_RUN", "NOT_SHOWN", "PASS", "NOT_NEEDED") if c[k])))
        words = [r for r in failed if r.get("Goes_To") == "translation"]
        if words:
            print("%d of the faults are wording: they go to the check of the language and are repaired there, not in the code" % len(words))
        if failed:
            sure = collections.Counter(cause_state(r) for r in failed)
            print("cause of the faults: %s" % ", ".join("%s %d" % (k, sure[k]) for k in STATES if sure[k]))
            early = [r.get("Case", "") for r in failed if cause_state(r) != "CONFIRMED" and r.get("Goes_To") not in ("triage", "", None)]
            if early:
                print("%d have an owner for the repair although the cause is not shown; to triage until it is: %s" % (len(early), ", ".join(early)))
            nobody = [r.get("Case", "") for r in failed if not r.get("Goes_To")]
            if nobody:
                print("%d go to nobody; without a shown cause they go to triage: %s" % (len(nobody), ", ".join(nobody)))
        if a.faults:
            put(a.faults, failed, HEAD)
        if wrong:
            return 2
        return int(any(c[k] for c in by.values() for k in ("FAIL", "BLOCKED", "NOT_RUN", "NOT_SHOWN")))
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
