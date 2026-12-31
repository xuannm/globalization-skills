#!/usr/bin/env python3
"""Workbooks for people who decide: results, faults, comparison, readiness, terms. Standard library only; charts and sums stay editable in Excel.

  python l10n_report.py make OUT run-de [run-vi ...] [--visual fit/visual.csv ...] [--bench bench judgements-1.csv ...] [--costs costs.csv]
                        [--proposals proposals.csv] [--need checked|person] [--readers reader_test.csv] [--decision decision.csv]

Writes into OUT: 01 Translation-Results.xlsx, 02 Translation-QA-Report.xlsx, 03 Vendor-Comparison.xlsx, 04 Language-Readiness.xlsx,
05 Terminology-Proposals.xlsx. The runs are closed runs of l10n_rounds.py; a bench comes from l10n_benchmark.py.
costs.csv: Way, Item, Value, Unit, Source, with your own figures. Nothing is estimated: without figures the sheet says so.
A text of Risk 1 that a reader misread (--readers) makes its language NOT READY at every level.
A decision of release_decision.py (--decision) weighs faults against the product risk: what may go out no longer holds its language, a STOP always does.
What was not done stands there as NOT_RUN or NOT YET VERIFIED. Files that exist are not replaced.
"""
import collections, datetime, pathlib, re, sys, zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_benchmark as lb
import l10n_readers as rd
import l10n_rounds as lr
import project_book as pb
from book_charts import F, bars, book, table
import findings_book as fb

BOOKS = ("01 Translation-Results.xlsx", "02 Translation-QA-Report.xlsx", "03 Vendor-Comparison.xlsx", "04 Language-Readiness.xlsx", "05 Terminology-Proposals.xlsx")
STEP = {"AI_CHECKED": "checked by separate sessions of an assistant, approved by nobody", "CHECKED": "checked by one session"}


def faults(data):
    """One row for each finding of any role, with a severity that can be counted."""
    out = []
    for sheet in ("Linguistic QA", "Semantic QA", "Visual QA"):
        for x in data[sheet]:
            sev = x.get("Severity", "").strip().title()
            v = x.get("Verdict", "").strip().upper()
            if v.startswith("PASS") and not sev:
                continue
            out.append({"Locale": x["Locale"], "Key": x["Key"], "Severity": sev if sev in ("Critical", "Major", "Minor", "Preference") else "Not clear", "Found_by": x["Role"], "Category": x.get("Category") or x.get("Element", ""), "What": x.get("Reason", ""), "Better": x.get("Better", ""), "Round": x.get("Round", ""), "ID": x.get("ID", "")})
    return out


def choices(data):
    """One row for each correction: what was there, what was proposed, what it won and lost, what was kept and why."""
    src, ctx = {r["Key"]: r["Source_Text"] for r in data["Source strings"]}, {r["Key"]: r for r in data["Context map"]}
    end, open_ = {(r["Key"], r["Locale"]): r for r in data["Final translations"]}, {(r["Key"], r["Locale"]): r.get("Issue", "") for r in data["Open decisions"]}
    terms = lambda k, loc: "; ".join("%s = %s (%s)" % (t["Source"], t["Target"], t["Status"]) for t in data["Terminology"] if t["Locale"] == loc and k in t["Used in"].split(", "))
    out = []
    for h in data["Corrections"]:
        k, loc = h["Key"], h["Locale"]
        f, c = end.get((k, loc), {}), ctx.get(k, {})
        out.append({"Key": k, "Locale": loc, "Source": src.get(k, ""), "Earlier translation": h["Before"], "Proposed correction": h["After"], "Was to correct": h["Fault"], "New fault it brought": h.get("New_Fault", ""), "Kept": {"after": "the correction", "before": "the earlier one"}.get(h.get("Kept", ""), h.get("Checked_Again", "")), "Why": h.get("Reason", ""), "Context": " | ".join(filter(None, [c.get("Meaning", ""), c.get("Condition", ""), c.get("Screen", "")])), "Terms": terms(k, loc), "Checks": f.get("Evidence", ""), "Status": f.get("Target_Status", ""), "Still open": open_.get((k, loc), "")})
    return out


def results(path, data, summary):
    n = len(data["Final translations"])
    src = {r["Key"]: r["Source_Text"] for r in data["Source strings"]}
    means = {r["Key"]: r.get("Meaning", "") for r in data["Context map"]}
    order = ("AI_CHECKED", "CHECKED", "DRAFT", "PENDING_REVIEW", "BLOCKED")
    final = [dict({"Key": r["Key"], "Locale": r["Locale"], "Source": src.get(r["Key"], ""), "Meaning_at_this_place": means.get(r["Key"], "")}, **{h: r.get(h, "") for h in ("Target", "Target_Status", "Verification", "Risk", "Rounds", "Review_Reason", "Evidence")}) for r in data["Final translations"]]
    rows = [["Translations, %s" % datetime.date.today().isoformat()], ["Checked by an assistant means: separate sessions found nothing serious. It is no approval by a person, and no comparison with an agency."], [], ["Language", *order, "Total", "Ready for a person"]]
    for i, loc in enumerate(sorted({r["Locale"] for r in final}), 5):
        c = collections.Counter(r["Target_Status"] for r in final if r["Locale"] == loc)
        rows.append([loc] + [F("COUNTIFS(Translations!$B$2:$B$%d,$A%d,Translations!$F$2:$F$%d,%s$4)" % (n + 1, i, n + 1, pb.col_letters(k)), c[s]) for k, s in enumerate(order, 2)] + [F("SUM(B%d:F%d)" % (i, i), sum(c.values())), F("IF(G%d=0,0,(B%d+C%d)/G%d)" % (i, i, i, i), (c["AI_CHECKED"] + c["CHECKED"]) / max(1, sum(c.values())))])
    book(path, [{"name": "Overview", "rows": rows, "head": 4, "styles": {1: 4}, "cells": {(i, 8): "share" for i in range(5, len(rows) + 1)}, "widths": [24, 16, 16, 16, 18, 16, 14, 20], "charts": [bars(rows, 4, "State of the translations", "texts", range(1, 6), len(rows) + 2)]}, table("Translations", final, ""),
                table("Candidates", data["Candidates"], "one candidate only"), table("Before and after", choices(data), "nothing had to be corrected"), table("Open decisions", data["Open decisions"], "no open decision is recorded"), table("Who did what", data["Change log"], "no record of the sessions")])


def quality(path, data, visual):
    """Three pages for people, a dashboard, one row for each string and the list of findings, then the evidence behind them."""
    found = []
    words = {(c["Key"], c["Locale"], c["ID"]): c["Target"] for c in data["Candidates"]}
    stands = {(r["Key"], r["Locale"]): r["Target"] for r in data["Final translations"]}
    for x in faults(data):
        clear = x["Severity"] in fb.LEVELS
        found.append({"Key": x["Key"], "Locale": x["Locale"], "Severity": x["Severity"] if clear else "Minor", "Kind": x["Category"] or x["Found_by"], "Finding": x["What"] + ("" if clear else " (level not clear)"), "Evidence": "found by %s, round %s" % (x["Found_by"], x["Round"]) if x["Round"] else "found by " + x["Found_by"], "Fix": x["Better"],
                      "State": "Resolved" if (x["Key"], x["Locale"], x["ID"]) in words and words[x["Key"], x["Locale"], x["ID"]] != stands.get((x["Key"], x["Locale"])) else "Open"})      # said about words that were replaced since
    found += [{"Key": x.get("Key", ""), "Locale": x.get("Locale", ""), "Severity": "Major", "Kind": "Fit: " + x.get("Verdict", ""), "Finding": x.get("Finding", ""), "Evidence": "room %s px, needs %s px" % (x.get("Room_px", ""), x.get("Needs_px", "")), "Fix": x.get("Try_first", ""), "Screen": x.get("Screen", "")} for x in visual if x.get("Verdict") != "PASS"]
    locs = sorted({r["Locale"] for r in data["Final translations"]})
    end, src = {(r["Key"], r["Locale"]): r for r in data["Final translations"]}, {r["Key"]: r["Source_Text"] for r in data["Source strings"]}
    heads = dict(enumerate(["Key", "Source", *locs], 1))
    rows = [(i, dict(enumerate([k, src.get(k, "")] + [end.get((k, loc), {}).get("Target", "") for loc in locs], 1))) for i, k in enumerate(dict.fromkeys(r["Key"] for r in data["Final translations"]), 2)]
    full, languages, _, whole = fb.by_string(found, (heads, 1, dict(enumerate(locs, 3)), rows))
    says = "Everything found in all rounds. Resolved: the words it was said about were replaced since. Open: they still stand, also where another reviewer did not share the finding. What waits for a person stands in 01, Open decisions."
    first = fb.dashboard(found, full, languages, whole, "Faults found on the way", says) if found else [{"name": "Dashboard", "rows": [["Faults found on the way"], ["No reviewer found a fault."]], "head": 0, "styles": {1: 4}, "widths": [110]}, full]
    proof = [dict({"Check": name}, **x) for name, part in (("Meaning", data["Semantic QA"]), ("Naturalness", [x for x in faults(data) if x["Found_by"] == "fluency"]), ("Back translation", data["Back translation"]), ("Fit", visual)) for x in part]
    missing = [say for part, say in ((data["Semantic QA"], "meaning was not compared in this mode"), (data["Back translation"], "back translation is not part of this mode"), (visual, "nothing was drawn or measured")) if not part]
    book(path, [*first, table("Evidence", proof + [{"Check": "NOT_RUN: " + m} for m in missing], "no check left evidence"), table("Corrections", data["Corrections"], "nothing had to be corrected"), table("Terms", data["Terminology"], "the project keeps no terms")])


def comparison(r, path, costs=()):
    p, arms = r["plan"], r["plan"]["arms"]
    locs = [g for g in r["groups"] if "," not in g["group"]]
    rows = [["Comparison without names, %s" % datetime.date.today().isoformat()], ["Evidence: %s. Reviewers: %s" % (r["evidence"], "; ".join("%s (%s)" % (f, w.get("kind", "not said")) for f, w in r["reviewers"].items()))],
            ["The same quality as %s: %s" % (p["reference"], "see the sheet Claims" if any(g["arms"][a].get("not_worse_than_reference") != "NOT YET VERIFIED" for g in locs for a in arms if a != p["reference"]) else "NOT YET VERIFIED")], [], ["Language", *["Weighted faults for 100 texts, " + a for a in arms]]]
    rows += [[g["group"], *[g["arms"][a]["weighted_per_100"] for a in arms]] for g in locs]
    at = len(rows) + 2
    score_ = [["Group", "Way", "Texts", "Screens", "Critical", "Major", "Minor", "Preference", "Weighted for 100 texts", "Texts with critical or major", "Share", "Texts to change", "Share to change"]]
    for g in r["groups"]:
        for a in arms:
            e, i = g["arms"][a], len(score_) + 1
            score_.append([g["group"], a, g["texts"], g["screens"], e["critical"], e["major"], e["minor"], e["preference"], e["weighted_per_100"], e["texts_with_critical_or_major"], F("ROUND(J%d/C%d,3)" % (i, i), round(e["texts_with_critical_or_major"] / g["texts"], 3)), e["texts_to_rework"], F("ROUND(L%d/C%d,3)" % (i, i), round(e["texts_to_rework"] / g["texts"], 3))])
    pairs = [{"Group": g["group"], "From": q["from"], "To": q["to"], "Difference": q["mean"], "Low": q["low"] if q["low"] is not None else "", "High": q["high"] if q["high"] is not None else "", "Says": q["reads"], **{h: q["choices"].get(k, 0) for h, k in (("First preferred", q["from"]), ("Second preferred", q["to"]), ("Same words", "same"), ("Equal or another", "equal or another"), ("Both unacceptable", "both unacceptable"), ("Reviewers disagree", "reviewers disagree"))}} for g in r["groups"] for q in g["pairs"]]
    kinds = [{"Language": g["group"], "Way": a, "Kind": k, "Findings": v} for g in locs for a in arms for k, v in sorted(g["arms"][a]["by_category"].items(), key=lambda x: -x[1])]
    claims = [{"Group": g["group"], "Way": a, "Not worse than %s" % p["reference"]: g["arms"][a]["not_worse_than_reference"], "Margin": p["margin"], "Missing for it": "; ".join(g["arms"][a]["missing_for_it"])} for g in r["groups"] for a in arms if a != p["reference"]]
    how = [["What this workbook says and does not say"], ["Weights: %s; categories: %s. Fixed in the plan before anybody judged." % (p["weights"], p.get("category_weights", {}))], ["Intervals (95 %) are drawn over whole screens, since texts of one screen resemble each other."], ["\"No difference shown\" is not \"equal\". Only a margin fixed before, enough unseen texts and a qualified person can carry \"not worse\"."], ["Reviewers that are assistants can share blind spots with the assistant that translated."]]
    book(path, [{"name": "Overview", "rows": rows, "head": 5, "styles": {1: 4}, "widths": [24] + [22] * len(arms), "charts": [bars(rows, 5, "Weighted faults for 100 texts (lower is better)", "weighted faults", range(1, len(arms) + 1), at)]}, {"name": "Scorecard", "rows": score_, "head": 1}, table("Pairs", pairs, "one way only"), table("Kinds of faults", kinds, "no fault was found"), table("Claims", claims, ""),
                table("Cost and time", list(costs), "nobody entered figures. They are not estimated here"), {"name": "How to read this", "rows": how, "head": 0, "widths": [120], "styles": {1: 4}}])


GATES = (("Serious faults left", "no text is BLOCKED or waits for a person"), ("Checked by separate sessions", "every text was read by a session that did not write it"), ("Read by another model", "a model of another name read the texts"), ("Looked at in its place", "every text was drawn or seen, and has room"), ("Terms decided", "no term waits for a decision"), ("Read by a person who speaks the language", "a named person"), ("Compared with the agency", "real translations of the agency, judged without names"), ("Understood by readers", "no text of Risk 1 that a reader misread goes out"), ("Faults weighed against the product risk", "no STOP, and nothing that waits for a decision"))


def readiness(path, data, visual, bench, need, readers=(), decision=None):
    risk = {r["Key"]: r.get("Risk", "") for r in data["Source strings"]}
    asked = collections.defaultdict(list)
    for t in rd.tests_of(readers):
        asked[t["Key"], t["Locale"]].append(t)
    after = {(x["Key"], x["Locale"]): x["Target_Status"] for x in rd.gate(readers, [dict(r, Target_Status="") for r in data["Final translations"]], [{"Key": k, "Risk": v} for k, v in risk.items()])[0]} if readers else {}
    rows, detail = [["Readiness of the languages, %s" % datetime.date.today().isoformat()], ["A language is READY only if every gate of the chosen level is passed. Level: %s" % ("a person has read it" if need == "person" else "checked by assistants, for a pilot that people watch")], [], ["Language", "State", *[g[0] for g in GATES]]], []
    said = collections.defaultdict(set)
    for x in decision or ():
        said[(x.get("Key", ""), x["Locale"])].add(x["Outcome"])
    may_go = {k for k, v in said.items() if k[0] and not v & {"STOP", "DECIDE"}}                       # weighed, and nothing holds it
    for l in sorted({r["Locale"] for r in data["Final translations"]}):
        mine = [r for r in data["Final translations"] if r["Locale"] == l]
        eyes = [v for v in visual if v["Locale"] == l]
        words = {r["Key"]: r.get("Target", "").strip() for r in mine}
        seen = {v["Key"] for v in eyes if v.get("Target", "").strip() == words.get(v["Key"])}             # a picture of other words shows nothing about these
        waiting = [r["Key"] for r in mine if r["Target_Status"] == "PENDING_REVIEW" or r["Target_Status"] == "BLOCKED" and (r["Key"], l) not in may_go]
        weak = [r["Key"] for r in mine if r["Target_Status"] == "DRAFT" or r.get("Verification", "") not in ("CROSS_MODEL_REVIEW", "INDEPENDENT_SESSION_REVIEW")]
        other = [r["Key"] for r in mine if r.get("Verification") == "CROSS_MODEL_REVIEW"]
        tight = [v["Key"] for v in eyes if v["Verdict"] == "FAIL"]
        terms = [t["Source"] for t in data["Terminology"] if t["Locale"] == l and t["Status"] not in ("APPROVED",)]
        people = [r for r in mine if "PERSON" in r.get("Evidence", "")]
        g = [("PASSED" if not waiting else "FAILED", "%d texts: %s" % (len(waiting), ", ".join(waiting[:12]))), ("PASSED" if not weak else "FAILED", "%d texts: %s" % (len(weak), ", ".join(weak[:12]))), ("PASSED" if len(other) == len(mine) else "PARTLY" if other else "NOT_RUN", "%d of %d texts" % (len(other), len(mine))),
             ("NOT_RUN" if not eyes else "FAILED" if tight else "PARTLY" if len(seen) < len(mine) or any(v["Verdict"] == "LOOK" for v in eyes) else "PASSED", "%d of %d texts, %d without room%s; %s" % (len(seen & {r["Key"] for r in mine}), len(mine), len(tight), ": " + ", ".join(tight[:12]) if tight else "", ", ".join(sorted({v["Evidence"] for v in eyes})) or "nobody looked")),
             ("PASSED" if not terms else "FAILED", "waiting: %s" % (", ".join(terms[:12]) or "none")), ("PASSED" if len(people) == len(mine) else "NOT_RUN", "%d of %d texts" % (len(people), len(mine))), ("NOT YET VERIFIED" if not bench else "SEE 03", "see 03 Vendor-Comparison" if bench else "no translations of an agency were given")]
        misread = [r["Key"] for r in mine if after.get((r["Key"], l)) in ("BLOCKED", "PENDING_REVIEW")]
        first = [r["Key"] for r in mine if rd.highest(risk.get(r["Key"]))]
        now = {r["Key"] for r in mine if rd.read_now(asked[r["Key"], l], r)}
        read = [k for k in first if k in now]
        g.append(("FAILED" if misread else "NOT_RUN" if not now else "PARTLY" if len(read) < len(first) else "PASSED", "%d stopped%s; %d of %d texts of Risk 1 were read by readers in their present words" % (len(misread), ": " + ", ".join(misread[:12]) if misread else "", len(read), len(first))))
        held = collections.Counter(x["Outcome"] for x in decision or () if x["Locale"] == l)
        g.append(("NOT_RUN" if decision is None else "FAILED" if held["STOP"] or held["DECIDE"] else "PASSED", "nobody has weighed the faults against the product risk" if decision is None else "%d STOP, %d wait for a decision, %d accepted by a person, %d for the next version" % tuple(held[k] for k in ("STOP", "DECIDE", "ACCEPTED", "FIX_LATER"))))
        must = [0, 1, 4] + ([3, 5] if need == "person" else []) + ([7] if misread else []) + ([8] if decision is not None else [])
        rows.append([l, "READY for this level" if all(g[i][0] == "PASSED" for i in must) else "NOT READY", *[x[0] for x in g]])
        detail += [{"Language": l, "Gate": GATES[i][0], "State": x[0], "What it asks": GATES[i][1], "Counts for this level": "yes" if i in must else "no", "What was found": x[1]} for i, x in enumerate(g)]
    book(path, [{"name": "Readiness", "rows": rows, "head": 4, "styles": {1: 4}}, table("Gates", detail, "")])


def proposals(path, data, given):
    use = [dict(t, State={"APPROVED": "decided"}.get(t["Status"], "PROPOSAL, nobody has approved it")) for t in data["Terminology"]]
    odd = [{"Locale": t["Locale"], "Term": t["Source"], "Decided": t["Target"], "Not used in": ", ".join(k for k in t["Used in"].split(", ") if k and k not in t["Found in the translation"].split(", ")), "Question": "another meaning at this place, another form of the word, or a mistake?"} for t in data["Terminology"] if t["Target"] and set(filter(None, t["Used in"].split(", "))) - set(t["Found in the translation"].split(", "))]
    book(path, [table("Proposals", [dict(g, Decision="") for g in given], "nothing was proposed. `l10n_impact.py terms` proposes words that come up often"), table("Used differently", odd, "every decided term was found where the original has it"), table("Terms and their use", use, "the project keeps no terms")])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3 or argv[0] != "make":
        print(__doc__)
        return 2
    now, got = "runs", collections.defaultdict(list)
    for a in argv[2:]:
        if a.startswith("--"):
            now = a[2:]
        else:
            got[now].append(a)
    try:
        out = pathlib.Path(argv[1])
        old = [b for b in BOOKS if (out / b).exists()]
        if old:
            raise ValueError("%s holds %s already. Reports are not replaced: name another folder" % (out, old[0]))
        out.mkdir(parents=True, exist_ok=True)
        data, summary = lr.collect(got["runs"])
        visual = [r for f in got["visual"] for r in lr.rows_of(f)]
        costs = [r for f in got["costs"] for r in lr.rows_of(f)]
        bench = lb.score(got["bench"][0], got["bench"][1:]) if got["bench"] else None
        results(out / BOOKS[0], data, summary)
        quality(out / BOOKS[1], data, visual)
        if bench:
            comparison(bench, out / BOOKS[2], costs)
        else:
            book(out / BOOKS[2], [{"name": "Comparison", "rows": [["NOT YET VERIFIED: whether these translations are as good as those of a professional agency"], ["No translations of an agency were given. The way there: l10n_benchmark.py template, fill in, import, plan, judge without names, score."]], "head": 0, "widths": [120]}, table("Cost and time", costs, "nobody entered figures. They are not estimated here")])
        readiness(out / BOOKS[3], data, visual, bench, (got["need"] or ["person"])[0], [r for f in got["readers"] for r in lr.rows_of(f)], [r for f in got["decision"] for r in lr.rows_of(f)] if got["decision"] else None)
        proposals(out / BOOKS[4], data, [r for f in got["proposals"] for r in lr.rows_of(f)])
        print("written into %s: %s" % (out, ", ".join(BOOKS)))
        return 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
