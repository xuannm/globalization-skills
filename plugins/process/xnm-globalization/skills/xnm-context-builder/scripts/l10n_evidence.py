#!/usr/bin/env python3
"""Statements about one thing from several sources: what holds, what contradicts it, who has to decide. Standard library only; it calls no model.

  python l10n_evidence.py resolve evidence.csv [--today 2027-01-31] [--out decided.csv]          every subject, with what is open
  python l10n_evidence.py join evidence.csv context.csv --out context-2.csv                       what holds goes into the record of each text; a text whose subject is open waits
  python l10n_evidence.py for evidence.csv context.csv --key K                                     only what concerns this text

evidence.csv, one statement in each row: Evidence_ID, Kind, Question, Subject, Claim, and where known Source, Key, Screen, Feature, Product, Market,
Locale, Role, Status, Version, Effective, Expires, Supersedes, Scope, Locked, Explicit (no = read between the lines).
Question: BEHAVIOUR, PLACEMENT, WORDING, STYLE, FORMAT, MEANING. Kind: REQUIREMENT, TERM, CONTENT, VOICE, LOCALE, MARKET, SCREEN, SCREEN_TEXT,
ANNOTATION, PROTOTYPE, MEMORY, INFERENCE, LAYER_NAME.

Who is right depends on the question: a requirement settles what happens, the design what stands where, the terms which word, the voice the tone, the
market and the language profile the formats. Nothing is weighed with a number, and nothing is settled in silence: every contradiction is listed.
CONFIRMED: approved or required. SUPPORTED: seen in the design or in use, not required. PROVISIONAL: a guess or a proposal. UNRESOLVED: ask.
"""
import collections, csv, datetime, pathlib, re, sys

SCOPES = ("generic", "organization", "brand", "industry", "product", "project", "market", "locale", "context")
# for each question: groups of sources, the first one that says something settles it
AUTHORITY = {
    "BEHAVIOUR": (("REQUIREMENT",), ("ANNOTATION",), ("PROTOTYPE",), ("SCREEN", "SCREEN_TEXT"), ("MEMORY",)),
    "PLACEMENT": (("SCREEN",), ("ANNOTATION",), ("PROTOTYPE",), ("REQUIREMENT",)),
    "WORDING": (("TERM",), ("CONTENT",), ("MEMORY",), ("SCREEN_TEXT",)),
    "STYLE": (("VOICE",), ("LOCALE",), ("CONTENT",), ("MEMORY",)),
    "FORMAT": (("MARKET",), ("LOCALE",), ("REQUIREMENT",), ("MEMORY",)),
    "MEANING": (("REQUIREMENT",), ("ANNOTATION",), ("SCREEN_TEXT", "SCREEN", "PROTOTYPE"), ("CONTENT",), ("MEMORY",)),
}
OWNER = {"BEHAVIOUR": "whoever owns the requirement", "PLACEMENT": "design", "WORDING": "whoever owns the terms", "STYLE": "whoever owns the voice", "FORMAT": "the market or the language owner", "MEANING": "the product owner"}
SETTLES = {"REQUIREMENT", "TERM", "CONTENT", "VOICE", "LOCALE", "MARKET"}      # these can confirm, if approved
OUT = ("REJECTED", "DEPRECATED", "SUPERSEDED", "EXPIRED")
PLACE = ("Key", "Screen", "Feature", "Product", "Market", "Locale", "Role")


def says(row, name):
    return str(row.get(name) or "").strip()


def out_of_force(c, claims, today):
    if says(c, "Status").upper() in OUT:
        return "no longer valid (%s)" % says(c, "Status").lower()
    if says(c, "Expires") and says(c, "Expires") < today:
        return "ran out on " + says(c, "Expires")
    if says(c, "Effective") and says(c, "Effective") > today:
        return "valid only from " + says(c, "Effective")
    by = [x for x in claims if says(c, "Evidence_ID") and says(c, "Evidence_ID") in re.split(r"[,;\s]+", says(x, "Supersedes")) and says(x, "Status").upper() not in OUT + ("DRAFT", "PROPOSED")]
    return "replaced by " + says(by[0], "Evidence_ID") if by else ""


def elsewhere(c, place):
    """Why a statement does not concern this place, or ""."""
    for f in PLACE:
        a, b = says(c, f).casefold(), says(place, f).casefold()
        if a and b and a != b and not (f == "Locale" and "-" not in a and b.split("-")[0] == a):
            return "is about another %s: %s" % (f.lower(), says(c, f))
    return ""


def resolve(question, claims, place=None, today=None):
    """What holds: {"state", "claim", "by", "conflicts", "left_out", "ask", "why"}."""
    question, place, today = question.upper(), place or {}, today or datetime.date.today().isoformat()
    if question not in AUTHORITY:
        raise ValueError("Question %s: one of %s" % (question, ", ".join(AUTHORITY)))
    left, use = [], []
    for c in claims:
        why = out_of_force(c, claims, today) or elsewhere(c, place) or ("a layer name is no evidence" if says(c, "Kind").upper() == "LAYER_NAME" else "")
        (left.append((says(c, "Evidence_ID"), why)) if why else use.append(c))
    def end(state, claim="", by=(), why="", against=None):
        rivals = [c for c in use if says(c, "Claim").casefold() != claim.casefold()] if against is None else against
        # a guess that is contradicted by something seen is worth a line, a proposal that lost against a decision too
        return {"state": state, "claim": claim, "by": [says(c, "Evidence_ID") for c in by], "conflicts": [{"id": says(c, "Evidence_ID"), "kind": says(c, "Kind"), "claim": says(c, "Claim"), "status": says(c, "Status")} for c in rivals], "left_out": left, "ask": OWNER[question] if state in ("UNRESOLVED", "PROVISIONAL") or rivals and state != "CONFIRMED" else "", "why": why}
    if not use:
        return end("UNRESOLVED", why="nothing that holds here says anything about it")
    decided = lambda c: says(c, "Status").upper() in ("APPROVED", "CONFIRMED")
    firm = lambda c: says(c, "Kind").upper() not in SETTLES or decided(c)
    order = AUTHORITY[question]
    if question == "STYLE" and says(place, "Role").casefold() in ("warning", "alert", "error"):
        order = (("REQUIREMENT",),) + order                                   # a voice does not make a warning unclear
    for kinds in order:
        here = [c for c in use if says(c, "Kind").upper() in kinds]
        if not here:
            continue
        good = [c for c in here if firm(c) and says(c, "Explicit").lower() not in ("no", "inferred")]
        if not good:
            if question == "BEHAVIOUR" and any(says(c, "Kind").upper() == "REQUIREMENT" for c in here):
                other = [c for c in use if c not in here]
                same = {says(c, "Claim").casefold() for c in use}
                return end("UNRESOLVED", why="the requirement is not approved yet and something else is shown", against=use) if other and len(same) > 1 else end("PROVISIONAL", says(here[0], "Claim"), here, "a requirement that nobody has approved")
            continue
        values = {}
        for c in good:
            values.setdefault(says(c, "Claim").casefold(), []).append(c)
        if len(values) > 1:
            level = lambda c: SCOPES.index(says(c, "Scope").lower()) if says(c, "Scope").lower() in SCOPES else 5
            top = max(map(level, good))
            best = [c for c in good if level(c) == top]
            if len({says(c, "Claim").casefold() for c in best}) > 1:
                return end("UNRESOLVED", why="sources of the same standing contradict each other", against=good)
            if any(says(c, "Locked").lower() in ("yes", "true", "1") for c in good if c not in best):
                return end("UNRESOLVED", why="a locked entry of a wider scope says something else", against=good)
            good = best
        c = good[0]
        return end("CONFIRMED" if says(c, "Kind").upper() in SETTLES and decided(c) else "SUPPORTED", says(c, "Claim"), good, "settled by %s: it has the say on %s" % (says(c, "Kind").lower().replace("_", " "), question.lower()))
    weak = [c for c in use if says(c, "Kind").upper() in ("INFERENCE",) or not firm(c)]
    if len({says(c, "Claim").casefold() for c in weak}) == 1:
        return end("PROVISIONAL", says(weak[0], "Claim"), weak, "a guess or a proposal, nobody has decided it")
    return end("UNRESOLVED", why="only guesses, or sources that have no say on this question", against=use)


def subjects(rows):
    out = collections.OrderedDict()
    for r in rows:
        if not says(r, "Subject") or not says(r, "Claim") or says(r, "Question").upper() not in AUTHORITY:
            raise ValueError("%s: every statement needs Question (one of %s), Subject and Claim" % (says(r, "Evidence_ID") or "a row", ", ".join(AUTHORITY)))
        out.setdefault((says(r, "Question").upper(), says(r, "Subject")), []).append(r)
    return out


def concerns(claims, row):
    """Statements name their place. One that names none concerns no single text: it would only distract."""
    named = [c for c in claims if any(says(c, f) for f in ("Key", "Screen", "Feature"))]
    return [c for c in named if not elsewhere(c, row) and any(says(c, f) and says(c, f).casefold() == says(row, f).casefold() for f in ("Key", "Screen", "Feature"))]


def join(rows, context, today=None):
    """context rows with what holds for each; returns (rows, notes)."""
    notes, all_ = [], subjects(rows)
    for row in context:
        for (question, subject), claims in all_.items():
            if not concerns(claims, row):
                continue
            r = resolve(question, claims, row, today)
            if r["state"] == "UNRESOLVED":
                row["Question"] = "; ".join(filter(None, [row.get("Question", ""), "%s: %s (%s)" % (subject, r["why"], " / ".join("%s says %s" % (c["id"], c["claim"]) for c in r["conflicts"]) or "no source")]))
                row["Context_Status"] = "HOLD" if question in ("BEHAVIOUR", "MEANING", "WORDING") else row.get("Context_Status", "")
            else:
                f = "Condition" if question in ("BEHAVIOUR", "MEANING") else "Notes"
                row[f] = " | ".join(filter(None, [row.get(f, ""), "%s: %s [%s, %s]" % (subject, r["claim"], ", ".join(r["by"]), r["state"].lower())]))
            if r["conflicts"]:
                notes.append({"Key": row.get("Key", ""), "Question": question, "Subject": subject, "State": r["state"], "Holds": r["claim"], "By": ", ".join(r["by"]), "Against": " | ".join("%s (%s): %s" % (c["id"], c["kind"], c["claim"]) for c in r["conflicts"]), "Ask": r["ask"], "Why": r["why"]})
    return context, notes


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    get = lambda n, d="": argv[argv.index(n) + 1] if n in argv and argv.index(n) + 1 < len(argv) else d
    try:
        if len(argv) < 2 or argv[0] not in ("resolve", "join", "for"):
            print(__doc__)
            return 2
        rows, today = rows_of(argv[1]), get("--today") or None
        if not rows:
            raise ValueError("%s has no statements, so nothing was compared" % argv[1])
        if argv[0] == "resolve":
            out = []
            for (question, subject), claims in subjects(rows).items():
                r = resolve(question, claims, {}, today)
                out.append({"Question": question, "Subject": subject, "State": r["state"], "Holds": r["claim"], "By": ", ".join(r["by"]), "Against": " | ".join("%s (%s): %s" % (c["id"], c["kind"], c["claim"]) for c in r["conflicts"]), "Left_out": " | ".join("%s %s" % x for x in r["left_out"]), "Ask": r["ask"], "Why": r["why"], "Affected": ", ".join(sorted({says(c, "Key") or says(c, "Screen") or says(c, "Feature") for c in claims} - {""}))})
                print("%-11s %s, %s: %s%s" % (r["state"], question.lower(), subject, r["claim"] or r["why"], ". Against it: " + out[-1]["Against"] if out[-1]["Against"] else ""))
            if get("--out"):
                put(get("--out"), out, list(out[0]))
            return 1 if any(o["State"] == "UNRESOLVED" for o in out) else 0
        context = rows_of(argv[2])
        if argv[0] == "for":
            row = next(r for r in context if r["Key"] == get("--key"))
            for (question, subject), claims in subjects(rows).items():
                if concerns(claims, row):
                    r = resolve(question, claims, row, today)
                    print("%s %s: %s (%s) %s" % (r["state"], subject, r["claim"], ", ".join(r["by"]), r["why"]))
            return 0
        done, notes = join(rows, context, today)
        put(get("--out", "context-2.csv"), done, list(dict.fromkeys(k for r in done for k in r)))
        if notes:
            put(pathlib.Path(get("--out", "context-2.csv")).with_name("contradictions.csv"), notes, list(notes[0]))
        print("%d texts, %d wait for an answer, %d contradictions" % (len(done), sum(r.get("Context_Status", "").upper() == "HOLD" for r in done), len(notes)))
        return 0
    except (OSError, ValueError, KeyError, StopIteration) as err:
        print("stopped: %s" % (err or "no such text"))
        return 2


if __name__ == "__main__":
    sys.exit(main())
