#!/usr/bin/env python3
"""How wrong a text or a function is, and how much the product risks at that place: two judgements, one decision. Standard library only.

  python release_decision.py start context.csv --out product_risk.csv            a table of places for the owner of the product to fill in
  python release_decision.py decide findings.csv [more.csv ...] --risks product_risk.csv [--context context.csv] [--functional functional.csv]
                                    [--accepted last/decision.csv] --out decision.csv

The rules stand in references/release-decision.md, the columns (ProductRisk, ReleaseDecision) in references/schemas.md.
Severity comes from whoever checked the language or the function. Product risk comes from the owner of the product. The script keeps the two
apart, never works one out from the other, sets a priority of repair beside them, and approves nothing: at most it says that nothing it was shown stops a language.
A decision file is read by findings_book.py (one row for each string) and by l10n_report.py (--decision).
Exit code: 0 nothing stops or waits, 1 something does, 2 wrong call or unreadable file.
"""
import argparse, collections, csv, fnmatch, pathlib, sys

RISKS = ("HIGH", "MEDIUM", "LOW")
LEVELS = ("Critical", "Major", "Minor", "Preference")
MATRIX = {("Critical", "HIGH"): "STOP", ("Critical", "MEDIUM"): "STOP", ("Critical", "LOW"): "DECIDE",
          ("Major", "HIGH"): "STOP", ("Major", "MEDIUM"): "DECIDE", ("Major", "LOW"): "FIX_LATER",
          ("Minor", "HIGH"): "FIX_LATER", ("Minor", "MEDIUM"): "FIX_LATER", ("Minor", "LOW"): "FIX_LATER"}
ORDER = ("STOP", "DECIDE", "ACCEPTED", "FIX_LATER", "NOTE")
PROPOSE = {"1": "HIGH", "2": "MEDIUM", "3": "LOW"}
RISK_HEAD = ["Place", "Texts", "Proposed", "Product_Risk", "Consequence", "Reach", "Can_Be_Undone", "Decided_By"]
HEAD = ["Key", "Locale", "Place", "Kind", "Severity", "Product_Risk", "Risk_Decided_By", "Outcome", "Priority", "Why", "Finding", "Evidence", "Fix", "Owner", "Accepted_By", "Until", "Reason"]
MACHINE = {"ai", "assistant", "claude", "chatgpt", "gpt", "codex", "gemini", "llm"}


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        # up to 1.5.0 put() wrote an empty cell as an apostrophe, and a name nobody gave looked given
        return [{k: "" if (v or "").strip() == "'" else (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "@")) else v for k, v in r.items()} for r in rows)


def person(name):
    return bool(name) and not set(name.lower().replace("-", " ").split()) & MACHINE


def places(row):
    """From the nearest to the widest: the text, its screen, its feature."""
    return [row.get(k, "") for k in ("Key", "Screen", "Feature") if row.get(k)]


def start(context):
    seen = collections.OrderedDict()
    for r in context:
        name = r.get("Feature") or r.get("Screen") or r.get("Key", "")
        seen.setdefault(name, []).append(r.get("Risk", ""))
    out = []
    for name, risks in seen.items():
        given = [PROPOSE[x] for x in risks if x in PROPOSE]
        out.append({"Place": name, "Texts": len(risks), "Proposed": min(given, key=RISKS.index) if given else ""})
    return sorted(out, key=lambda x: (RISKS.index(x["Proposed"]) if x["Proposed"] else 9, x["Place"]))


def read_risks(rows):
    out, faults = [], []
    for i, r in enumerate(rows, 2):
        level = r.get("Product_Risk", "").upper()
        if level and level not in RISKS:
            faults.append('line %d: Product_Risk "%s"; it is one of %s' % (i, r["Product_Risk"], ", ".join(RISKS)))
        if not r.get("Place"):
            faults.append("line %d: no Place" % i)
        out.append(dict(r, Product_Risk=level, Proposed=r.get("Proposed", "").upper()))
    return out, faults


def risk_at(names, risks):
    """(level, who decided, place). The nearest place wins. What no person has decided is never read as harmless: at least MEDIUM."""
    for name in names + ["*"]:
        for r in risks:
            if r["Place"] == name or name != "*" and "*" in r["Place"] and r["Place"] != "*" and fnmatch.fnmatchcase(name, r["Place"]):
                if r["Product_Risk"] and person(r.get("Decided_By", "")):
                    return r["Product_Risk"], r["Decided_By"], r["Place"]
                guess = r["Product_Risk"] or r["Proposed"]
                return "HIGH" if guess == "HIGH" else "MEDIUM", "", r["Place"]
    return "MEDIUM", "", ""


def level(said):
    s = {"c": "critical", "suggestion": "preference", "best practice": "preference"}.get(said.strip().lower(), said.strip().lower()).title()
    if said.strip() in ("M", "m"):
        s = "Major" if said.strip() == "M" else "Minor"
    if s not in LEVELS:
        raise ValueError('severity "%s": it is one of %s' % (said, ", ".join(LEVELS)))
    return s


def severities(f):
    """(what the reviewer said, what the quality model counts it as). Tables of l10n_quality.py up to 1.5.0 had the raised one under Severity and the reviewer's under Said_Severity."""
    said = level(f.get("Said_Severity") or f.get("Severity", ""))
    return said, level((f["Severity"] if f.get("Said_Severity") else f.get("Counted_Severity")) or said)


def priority(outcome, severity, risk):
    """The order of repair. It changes neither the severity nor the outcome, and stays when a person lets something go out."""
    return {"STOP": "P1", "DECIDE": "P2", "NOTE": ""}.get(outcome, "P3" if (severity, risk) in (("Minor", "HIGH"), ("Major", "LOW")) else "P4")


def decide(findings, risks, context=(), functional=(), accepted=()):
    where = {r.get("Key"): r for r in context}
    before = {(x["Key"], x["Locale"], x["Kind"], x["Finding"]): x for x in accepted}
    out = []

    def add(row, names, kind, severity, stopped=False, counted=""):
        risk, by, place = risk_at(names, risks)
        outcome = "STOP" if stopped else "NOTE" if severity == "Preference" else MATRIX[(severity, risk)]
        why = "readers misread it, and only new words and a new round lift that" if stopped else "%s fault, product risk %s%s" % (severity, risk, "" if by else " (nobody has decided it; taken as at least MEDIUM)")
        if not stopped and counted and counted != severity:              # two views of the words, not of the place: a person settles it, no rule does
            held = "NOTE" if counted == "Preference" else MATRIX[(counted, risk)]
            if ORDER.index(held) < ORDER.index(outcome):
                outcome = min(outcome, held if held != "STOP" else "DECIDE", key=ORDER.index)
                why += "; the quality model counts this kind as %s. Settle the severity" % counted
        x = {"Key": row.get("Key", ""), "Locale": row.get("Locale", ""), "Place": place or (names[-1] if names else ""), "Kind": kind, "Severity": severity, "Product_Risk": risk, "Risk_Decided_By": by, "Outcome": outcome, "Priority": priority(outcome, severity, risk), "Why": why,
             "Finding": row.get("Finding") or row.get("Reason") or row.get("Consequence") or row.get("Seen", ""), "Evidence": row.get("Evidence") or row.get("Evidence_Target", ""), "Fix": row.get("Fix", ""), "Owner": row.get("Owner", ""), "Accepted_By": "", "Until": "", "Reason": ""}
        old = before.get((x["Key"], x["Locale"], x["Kind"], x["Finding"]))
        if old and old.get("Accepted_By"):
            x.update({k: old.get(k, "") for k in ("Accepted_By", "Until", "Reason")})
            if outcome == "DECIDE" and by and person(old["Accepted_By"]) and old.get("Until") and old.get("Reason"):
                x["Outcome"] = "ACCEPTED"
            elif outcome == "STOP":
                x["Why"] += "; a signature does not lift a STOP"
            elif outcome == "DECIDE":
                x["Why"] += "; an acceptance needs a decided risk, a person, a date and a reason"
        out.append(x)

    for f in findings:
        if f.get("State", "").lower() == "resolved" or f.get("Decision", "").lower() == "withdrawn":
            continue
        names = places(dict(where.get(f.get("Key"), {}), **{k: v for k, v in f.items() if v}))
        said, counted = severities(f)
        add(f, names, "language", said, bool(f.get("Lifted_By")), counted)
    tested = set()
    for t in functional:
        done = t.get("Result", "").upper()
        if done not in ("", "PASS", "FAIL", "BLOCKED", "NOT_RUN", "NOT_NEEDED"):
            raise ValueError('functional QA, %s: Result "%s"; it is one of PASS, FAIL, BLOCKED, NOT_RUN, NOT_NEEDED' % (t.get("Case") or "a row", t["Result"]))
        if t.get("Evidence") and (done == "FAIL" or done == "PASS" and t.get("Build") and t.get("Tester")):       # a pass counts for a build, as in functional_qa.py
            tested.add((t.get("Locale", ""), t.get("Place", "")))
        if done == "FAIL":
            add(dict(t, Key=t.get("Case", ""), Finding=t.get("Seen", "")), [t["Place"]] if t.get("Place") else [], "function", level(t.get("Severity", "")))
        elif done == "BLOCKED":
            add(dict(t, Key=t.get("Case", ""), Finding="could not be tested: " + t.get("Seen", "")), [t["Place"]] if t.get("Place") else [], "function", "Major")
    # A place can be dangerous although no fault is known there: nobody has looked.
    if functional:
        for l in sorted({t.get("Locale", "") for t in functional}):
            for r in risks:
                if (r["Product_Risk"] or r["Proposed"]) == "HIGH" and r["Place"] != "*" and (l, r["Place"]) not in tested:
                    out.append({"Key": "", "Locale": l, "Place": r["Place"], "Kind": "not tested", "Severity": "", "Product_Risk": "HIGH", "Risk_Decided_By": r.get("Decided_By", ""), "Outcome": "DECIDE", "Priority": "P2",
                                "Why": "high product risk, and no test in this language with evidence, build and tester", "Finding": "", "Evidence": "", "Fix": "test it", "Owner": "", "Accepted_By": "", "Until": "", "Reason": ""})
    return sorted(out, key=lambda x: (x["Locale"], ORDER.index(x["Outcome"]), RISKS.index(x["Product_Risk"]), LEVELS.index(x["Severity"]) if x["Severity"] else 9, x["Key"]))


def state(rows):
    c = collections.Counter(x["Outcome"] for x in rows)
    return "STOPPED" if c["STOP"] else "WAITS FOR DECISIONS" if c["DECIDE"] else "NOTHING SHOWN STOPS IT", c


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("start", "decide"))
    ap.add_argument("files", nargs="+")
    for x in ("--risks", "--context", "--functional", "--accepted"):
        ap.add_argument(x)
    ap.add_argument("--out", required=True)
    try:
        a = ap.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    try:
        if a.what == "start":
            if pathlib.Path(a.out).exists():
                raise ValueError("%s is there already and is not replaced" % a.out)
            rows = start(rows_of(a.files[0]))
            put(a.out, rows, RISK_HEAD)
            print("%s: %d places. Proposed comes from the care level of the texts and is no decision. The owner of the product fills in Product_Risk, Consequence and Decided_By" % (a.out, len(rows)))
            return 0
        if not a.risks:
            raise ValueError("--risks is missing: without it nobody has said what the product risks. `start` makes the table")
        risks, faults = read_risks(rows_of(a.risks))
        if faults:
            raise ValueError("; ".join(faults[:5]))
        findings, tests = [r for f in a.files for r in rows_of(f)], rows_of(a.functional) if a.functional else ()
        if a.functional and not tests:
            raise ValueError("%s has no test cases. Leave --functional out when nothing was tested" % a.functional)
        rows = decide(findings, risks, rows_of(a.context) if a.context else (), tests, rows_of(a.accepted) if a.accepted else ())
        put(a.out, rows, HEAD)
        worst = 0
        for l in sorted({x["Locale"] for x in rows}):
            said, c = state([x for x in rows if x["Locale"] == l])
            worst |= said != "NOTHING SHOWN STOPS IT"
            print("%s: %s. %s" % (l or "(no language)", said, ", ".join("%s %d" % (k, c[k]) for k in ORDER if c[k])))
        open_ = sum(not x["Risk_Decided_By"] for x in rows)
        if open_:
            print("%d of %d rows rest on a product risk that nobody has decided" % (open_, len(rows)))
        if not findings:
            print("No findings were given. That says nothing about which texts were checked")
        if not a.functional:
            print("No results of functional QA were given: what the product does in these languages is not shown")
        print("Written: %s. A person releases, not this table" % a.out)
        return int(worst)
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
