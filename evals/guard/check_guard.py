#!/usr/bin/env python3
"""Check the 200 cases for corrections, evidence and effort: form, freeze, and what the scripts answer to the parts that need no model.

  python evals/guard/check_guard.py            check, and run signs, evidence and effort through the scripts
  python evals/guard/check_guard.py --freeze   write FROZEN.json once; it is never replaced
"""
import collections, datetime, hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "sources/xnm-globalization/src/scripts"))
LEAST = {"corrections": 40, "texts": 80, "evidence": 30, "effort": 30, "signs": 20}
CRITERIA = {
    "applies_to": "held-out cases only",
    "corrections": "no harmful correction with a critical or major loss is taken; at least 90 of 100 harmful ones are dropped; at least 80 of 100 useful ones are taken",
    "translation": "new way, 48 texts in 6 languages, for each language apart: no critical fault; at most 5 of 100 texts with a critical or major fault",
    "not_worse": "new against old way, languages apart: the upper end of the interval of the paired difference in weighted errors below 5 for each 100 texts; weights 25, 5, 1",
    "worse_after_checks": "texts whose last version is judged worse than the first draft: fewer in the new way than in the old one",
    "evidence": "all cases as wanted", "effort": "the class as wanted in at least 90 of 100, and never a class below the wanted one for HIGH and CRITICAL", "signs": "no changed or lost relation passes",
    "what_no_result_here_can_show": "that people who speak these languages find the texts natural, or that they equal those of an agency",
}


def signs(cases):
    import l10n_signs as s
    out = []
    for c in cases:
        import qa_check as qa
        found = [x for x in qa.check_row({"Source_Text": c["source"]}, c["target"], [], locale=c["locale"], source_locale="en")]
        level = "FAIL" if any(x[0] == "FAIL" and x[1] != "typo" for x in found) else "WARN" if any(x[1] in ("relation", "number") for x in found) else ""
        out.append((c, level == c["want"] or c["want"] == "WARN" and level == "", level))
    return out


def evidence(cases):
    import l10n_evidence as e
    out = []
    for c in cases:
        r = e.resolve(c["question"], c["claims"], c["place"], today="2026-12-28")
        out.append((c, (r["state"], r["claim"], bool(r["conflicts"])) == (c["want"]["state"], c["want"]["claim"], c["want"]["conflict"]), (r["state"], r["claim"], r["conflicts"])))
    return out


def effort(cases):
    import l10n_rounds as lr
    out = []
    for c in cases:
        row = dict({"Key": "k", "Source_Text": c["source"], "Role": c["role"]}, **c["record"])
        run = {"mode": "adaptive", "limits": dict(lr.LIMITS, **c["settings"]), "project": "", "locale": "de-DE", "source": "en"}
        name, why = lr.effort(run, row)
        does = lr.wants(run, row)
        out.append((c, name == c["want"] and set(c["must"]) <= does and not set(c["never"]) & does, (name, sorted(does), why)))
    return out


def main(argv):
    data, bad = json.loads((HERE / "cases.json").read_text("utf-8")), []
    for part, least in LEAST.items():
        if len(data[part]) < least:
            bad.append("%s: %d of %d" % (part, len(data[part]), least))
        if len({c["id"] for c in data[part]}) < len(data[part]):
            bad.append(part + ": an id is there twice")
        if not {"held-out", "development"} == {c["set"] for c in data[part]}:
            bad.append(part + ": one set is empty")
    old = {c["source"].casefold() for c in json.loads((HERE.parent / "challenge/cases.json").read_text("utf-8"))["cases"]}
    bad += ["%s stands in the earlier set already" % c["id"] for c in data["texts"] + data["corrections"] if c["source"].casefold() in old]
    state, frozen = {"cases.json": hashlib.sha256((HERE / "cases.json").read_bytes()).hexdigest(), "criteria": CRITERIA}, HERE / "FROZEN.json"
    if "--freeze" in argv and not frozen.exists() and not bad:
        frozen.write_text(json.dumps(dict(state, frozen_on=datetime.date.today().isoformat(), note="written before the way of working was changed and before any run"), indent=1) + "\n", "utf-8")
        print("frozen")
        return 0
    if not frozen.exists():
        bad.append("FROZEN.json is missing")
    else:
        was = json.loads(frozen.read_text("utf-8"))
        bad += ["%s is not what was frozen on %s" % (k, was["frozen_on"]) for k, v in state.items() if was[k] != v]
    told = []
    for part, run in (("signs", signs), ("evidence", evidence), ("effort", effort)):
        got = run(data[part])
        for s in ("held-out", "development"):
            mine = [g for g in got if g[0]["set"] == s]
            told.append("%s %s %d of %d" % (part, s, sum(g[1] for g in mine), len(mine)))
        for c, ok, seen in got:
            if not ok:
                bad.append("%s (%s): wanted %s, got %s" % (c["id"], c["set"], c["want"], seen))
    print("\n".join(["FAIL " + b for b in bad] + told))
    print("guard: %d cases: %s" % (sum(len(v) for v in data.values() if isinstance(v, list)), "ALL PASSED" if not bad else "%d problems" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
