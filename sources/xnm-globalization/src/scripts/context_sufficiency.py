#!/usr/bin/env python3
"""Is what is missing about a text able to change its translation? Only then a person is asked. Standard library only; it calls no model.

  python context_sufficiency.py look context.csv --locales "vi-VN, de-DE" [--terms terms.csv] [--approved translations.csv ...] --out sufficiency.csv
  python context_sufficiency.py apply context.csv sufficiency.csv --out context-2.csv

look: one row for each text, language and missing fact. SUFFICIENT where nothing points at a second reading or an approved term settles the word;
      COMPARE where somebody (the assistant, not the user) writes the translation under each reading.
apply: the same words under both readings: the text goes on. Other words, and nothing rules one reading out: the text waits with one question.
Rules: references/context-sufficiency.md. Columns: Sufficiency in references/schemas.md.
A missing design, a missing specification and Risk 1 are never a reason by themselves. What is lifted here is the wait for context, no other check.
Exit code: 0 nothing waits, 1 something is to be compared or asked, 2 wrong call or unreadable file.
"""
import argparse, collections, csv, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import context_check as cc
import source_check as sc

HEAD = ["Key", "Locale", "Risk", "Source_Text", "Missing", "Sign", "Known", "Reading_A", "Target_A", "Reading_B", "Target_B", "Ruled_Out_By", "Outcome", "Why", "Question", "Compared_By"]
GAPS = {"place": "where it stands and what it is there (button, state, title)", "behaviour": "who acts, on what condition, what follows", "variable": "what stands in the variable", "answer": "the open question", "room": "how much room there is"}
PROOF = ("TERM", "REFERENCE", "MEMORY", "DESIGN", "SPEC", "SOURCE", "ANSWER")
WORDSIGN = {"place": ("SRC-01", "SRC-05", "SRC-11"), "behaviour": ("SRC-02", "SRC-03", "SRC-04")}
says = lambda r, k: str(r.get(k) or "").strip()
same = lambda s: re.sub(r"\s+", " ", s).strip().casefold()


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: "" if (v or "").strip() == "'" else (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "@")) else v for k, v in r.items()} for r in rows)


def source(r):
    return says(r, "Source_Text") or says(r, "EN")


def missing(r):
    """The facts this record does not have."""
    out = []
    if not (says(r, "Screen") or says(r, "Layout_Slot")) or not says(r, "Role") or says(r, "Mapping") in ("PROPOSED", "UNMAPPED"):
        out.append("place")
    if not any(says(r, k) for k in ("Condition", "Consequence", "Spec_Ref", "Action")):
        out.append("behaviour")
    found = cc.PLACEHOLDER.findall(source(r))
    if found and any(not re.search(re.escape(v.strip("{}$%[]")) + r"\W{0,3}(?:=|:|is\b)", says(r, "Variables")) for v in found if v.strip("{}$%[]")):
        out.append("variable")
    if says(r, "Context_Status").upper() == "HOLD" and says(r, "Question"):
        out.append("answer")
    if "Max_Chars" in r and not says(r, "Max_Chars"):
        out.append("room")
    return out


def signs(r, gap, marks):
    """What in the words themselves points at a second reading for this gap."""
    text = source(r)
    bare = re.findall(r"[^\W\d_]+", cc.PLACEHOLDER.sub(" ", text))
    out = [marks[c] for c in WORDSIGN.get(gap, ()) if c in marks]
    if gap == "place":
        if len(bare) == 1 and bare[0].lower() in cc.AMBIGUOUS and not out:
            out.append("one word that can be a command or a state")
        elif 0 < len(bare) <= 2 and not says(r, "Role"):
            out.append("very short, and nobody says what it is")
        if text[:1].islower() or text.rstrip()[-1:] in (":", ","):
            out.append("may be a piece of a sentence")
    if gap == "variable":
        out.append("the words around it may have to agree with it")
    if gap == "answer":
        out.append("a question is open: " + says(r, "Question"))
    return out


def term_for(r, locale, terms):
    """The approved word for the whole text at this role, or "". Two different ones settle nothing."""
    hits = [t for t in terms if same(says(t, "Term_Source") or says(t, "Term_EN")) == same(source(r)) and says(t, "Term_Status").upper() == "APPROVED" and says(t, "Locale") in ("", locale) and says(t, "Channel") in ("", says(r, "Channel"))]
    fits = [t for t in hits if not says(t, "Role") or says(t, "Role").lower() == says(r, "Role").lower()]          # a term for one role settles nothing where the role is unknown
    words = {says(t, "Term_Target").split("|")[0].strip() for t in fits if says(t, "Term_Target")}
    return words.pop() if len(words) == 1 else ""


def look(context, locales, terms=(), approved=()):
    by_key = collections.defaultdict(list)
    for t in approved:
        if says(t, "Target_Status").upper() == "APPROVED" and says(t, "Target"):
            by_key[says(t, "Key")].append((says(t, "Locale"), says(t, "Target")))
    marks = collections.defaultdict(dict)
    for x in sc.look([dict(r, Source_Text=source(r)) for r in context]):
        marks[x["Key"]][x["Sign"]] = x["Why"] or sc.NAMES.get(x["Sign"], x["Sign"])
    out = []
    for r in context:
        if says(r, "Context_Status").upper() == "OUT_OF_SCOPE" or not source(r):
            continue
        for gap in missing(r):
            for l in locales:
                word = term_for(r, l, terms)
                known = (["TERM %s" % word] if word else []) + ["REFERENCE %s: %s" % x for x in by_key[says(r, "Key")] if x[0] != l]
                sign = signs(r, gap, marks[says(r, "Key")])
                row = {"Key": says(r, "Key"), "Locale": l, "Risk": says(r, "Risk"), "Source_Text": source(r), "Missing": gap, "Sign": "; ".join(sign), "Known": " | ".join(known)}
                if gap == "room":
                    row.update(Outcome="SUFFICIENT", Why="room decides whether it fits, not what it means; the fit is still to be checked")
                elif word and gap != "answer":
                    row.update(Outcome="SUFFICIENT", Why="an approved term covers the whole text", Ruled_Out_By="TERM " + word)
                elif not sign and sc.lang_of(r) not in sc.WORDS:
                    row.update(Outcome="COMPARE", Why="signs are known for English and Vietnamese sources only: look for a second reading, and write \"none\" if there is none")
                elif not sign and says(r, "Risk") != "1":
                    row.update(Outcome="SUFFICIENT", Why="nothing in the text points at a second reading for which this fact is needed")
                else:
                    row.update(Outcome="COMPARE", Why="write the words under each reading" + ("" if sign else "; Risk 1 without a sign: look for a second reading, and write \"none\" if there is none"))
                out.append(row)
    return out


def conclude(x):
    """The outcome of one row after somebody compared. (outcome, why, fault)"""
    if x.get("Outcome") != "COMPARE":
        return x.get("Outcome", ""), x.get("Why", ""), ""
    a, b = says(x, "Target_A"), says(x, "Target_B")
    if a and not says(x, "Compared_By"):
        return "COMPARE", x["Why"], "nobody is named under Compared_By"
    if a and says(x, "Reading_B").lower() == "none":
        return "SUFFICIENT", "looked for a second reading, there is none", ""
    if not a or not b:
        return "COMPARE", x["Why"], ""
    if same(a) == same(b):
        return "SUFFICIENT", "the words are the same under both readings", ""
    proof = says(x, "Ruled_Out_By")
    if proof:
        kind = proof.split()[0].strip(":,").upper()
        if kind not in PROOF or len(proof.split()) < 2:
            return "ASK", "", 'Ruled_Out_By "%s": it names a source (%s) and what it says' % (proof, ", ".join(PROOF))
        if kind in ("TERM", "REFERENCE") and kind not in says(x, "Known"):
            return "ASK", "", "Ruled_Out_By names a %s, but no approved one was found for this text" % kind.lower()
        return "SUFFICIENT", "the other reading is ruled out: " + proof, ""
    return "ASK", "the missing fact changes the words", "" if says(x, "Question") else "the text has to wait, and no Question is written"


def apply(context, rows):
    """(context, rows, faults). A text waits only for what changes its words, and for all languages at once if the source is the reason."""
    faults, by = [], collections.defaultdict(list)
    for x in rows:
        out, why, fault = conclude(x)
        x = dict(x, Outcome=out, Why=why or x.get("Why", ""))
        if fault:
            faults.append("%s, %s, %s: %s" % (x["Key"], x["Locale"], x["Missing"], fault))
        by[x["Key"]].append(x)
    done = []
    for r in context:
        r, mine = dict(r), by.get(says(r, "Key"), [])
        ask, left = [x for x in mine if x["Outcome"] == "ASK"], [x for x in mine if x["Outcome"] == "COMPARE"]
        held = says(r, "Context_Status").upper() == "HOLD"
        if ask:
            r.update(Context_Status="HOLD", Question=" | ".join(dict.fromkeys([says(x, "Question") for x in ask if says(x, "Question")])) or says(r, "Question"), Sufficiency="INSUFFICIENT")
        elif left:
            r["Sufficiency"] = "NOT_COMPARED"
        elif mine:
            r["Sufficiency"] = "SUFFICIENT"
            if held and any(x["Missing"] == "answer" for x in mine):
                r["Context_Status"] = "READY"
                r["Notes"] = " | ".join(filter(None, [says(r, "Notes"), "open and without effect on the words: " + says(r, "Question")]))
                r["Question"] = ""
        if mine:
            r["Sufficiency_Why"] = " | ".join(dict.fromkeys("%s: %s" % (x["Missing"], x["Why"]) for x in (ask or left or mine)))
        done.append(r)
    return done, [x for k in by for x in by[k]], faults


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("look", "apply"))
    ap.add_argument("files", nargs="+")
    ap.add_argument("--locales", default=""), ap.add_argument("--terms"), ap.add_argument("--approved", nargs="*", default=[]), ap.add_argument("--out", required=True)
    try:
        a = ap.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    try:
        context = rows_of(a.files[0])
        if not context or not says(context[0], "Key") and "Key" not in context[0]:
            raise ValueError("%s has no rows with a Key" % a.files[0])
        if a.what == "look":
            locales = [x.strip() for x in a.locales.split(",") if x.strip()]
            if not locales:
                raise ValueError("--locales is missing: whether a fact matters depends on the language")
            rows = look(context, locales, rows_of(a.terms) if a.terms else (), [r for f in a.approved for r in rows_of(f)])
            put(a.out, rows, HEAD)
            c = collections.Counter(x["Outcome"] for x in rows)
            texts = {x["Key"] for x in rows if x["Outcome"] == "COMPARE"}
            print("%d gaps in %d texts. SUFFICIENT %d. COMPARE %d, in %d texts: write the words under each reading, then apply" % (len(rows), len({x["Key"] for x in rows}), c["SUFFICIENT"], c["COMPARE"], len(texts)))
            return int(bool(texts))
        if len(a.files) != 2:
            raise ValueError("apply needs context.csv and sufficiency.csv")
        before = sum(says(r, "Context_Status").upper() == "HOLD" for r in context)
        done, rows, faults = apply(context, rows_of(a.files[1]))
        heads = list(dict.fromkeys(list(context[0]) + ["Question", "Notes", "Sufficiency", "Sufficiency_Why"]))
        put(a.out, done, heads)
        for f in faults:
            print("STOP", f)
        c = collections.Counter(says(r, "Sufficiency") for r in done)
        after = sum(says(r, "Context_Status").upper() == "HOLD" for r in done)
        print("Texts that wait for a person: %d before, %d now. SUFFICIENT %d, INSUFFICIENT %d, NOT_COMPARED %d. Written: %s" % (before, after, c["SUFFICIENT"], c["INSUFFICIENT"], c["NOT_COMPARED"], a.out))
        print("Only the wait for context is decided here. Checks by risk, terms, variables and fit stay as they are")
        return 2 if faults else int(bool(after or c["NOT_COMPARED"]))
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
