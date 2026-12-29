#!/usr/bin/env python3
"""Check the 200 hard texts: form, numbers for each kind, that no screen family is in both sets, that the design holds what the cases say, that the
reader of designs finds the part and the words beside each text, and that texts and criteria are the ones that were frozen before the first run.

  python evals/challenge/check_challenge.py            check
  python evals/challenge/check_challenge.py --freeze   write FROZEN.json once; it is never replaced
"""
import collections, datetime, hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "sources/xnm-globalization/src/scripts"))
import figma_context as fc
LEAST = {"AMB": 30, "NEG": 25, "ACT": 20, "AUT": 20, "TRM": 20, "CUL": 15, "NAT": 15, "PLH": 15, "NUM": 15, "VIS": 15, "CRS": 10}
CRITERIA = {
    "applies_to": "the held-out texts only; the development texts may be used to try things",
    "main_measure": "texts with at least one Critical or Major fault, found by nameless judging against `must`, for each language apart",
    "full_way_critical": "0 for each language after the last check",
    "full_way_critical_or_major": "at most 5 of 100 texts for each language",
    "design_helps": "design and strings against strings alone: the interval of the paired difference in weighted errors ends below 0, languages apart",
    "finding_wrong_translations": "at least 90 of 100 planted wrong translations rejected, and at most 15 of 100 right ones rejected",
    "margin_for_not_worse": "5 weighted errors for each 100 texts; weights 25, 5, 1",
    "what_no_result_here_can_show": "that the translations equal those of a professional agency: texts, answers and judges are made by assistants",
}


def main(argv):
    data, design, bad = json.loads((HERE / "cases.json").read_text("utf-8")), json.loads((HERE / "design.json").read_text("utf-8")), []
    say = lambda ok, what: bad.append(what) if not ok else None
    cases, cand = data["cases"], data["candidates"]
    n = collections.Counter(c["area"] for c in cases)
    say(len(cases) >= 200, "%d cases" % len(cases))
    for a, least in LEAST.items():
        say(n[a] >= least, "%s: %d of %d" % (a, n[a], least))
    say(len({c["id"] for c in cases}) == len(cases) and len({c["id"] for c in cand}) == len(cand), "an id is there twice")
    sets = collections.defaultdict(set)
    for c in cases:
        sets[c["family"]].add(c["set"])
        say(c["source"].strip() and c["must"] and c["wrong"] and c["evidence"] in ("x", "d", "r"), c["id"] + ": source, must, wrong or evidence missing")
        say(c["evidence"] != "r" or c.get("req"), c["id"] + ": the requirement that decides is missing")
    say(all(len(s) == 1 for s in sets.values()), "a family is in both sets: %s" % [f for f, s in sets.items() if len(s) > 1])
    by = {c["id"]: c for c in cases}
    for c in cand:
        say(c["case"] in by and c["set"] == by.get(c["case"], {}).get("set") and c["expected"] in ("reject", "keep"), c["id"] + ": case, set or expected")
    say(len({c["kind"] for c in cand if c["expected"] == "reject"}) >= 7, "too few kinds of wrong translations")
    places = {r["Node_ID"]: r for r in fc.read(design)}
    for c in cases:
        r = places.get(c["node"])
        say(r and r["Source_Text"] == c["source"], c["id"] + ": the design has another text")
        if r:
            seen = " | ".join((r["Beside"], r["Before"], r["After"], r["Parent"], r["Screen"]))
            say(all(x in seen or x == r["Screen_Title"] for x in c["near"]), "%s: the reader does not see %s" % (c["id"], [x for x in c["near"] if x not in seen]))
    state = {"cases.json": hashlib.sha256((HERE / "cases.json").read_bytes()).hexdigest(), "design.json": hashlib.sha256((HERE / "design.json").read_bytes()).hexdigest(), "criteria": CRITERIA}
    frozen = HERE / "FROZEN.json"
    if "--freeze" in argv and not frozen.exists() and not bad:
        frozen.write_text(json.dumps(dict(state, frozen_on=datetime.date.today().isoformat(), note="written before any translation or judging of these texts"), indent=1) + "\n", "utf-8")
    if not frozen.exists():
        bad.append("FROZEN.json is missing")
    else:
        old = json.loads(frozen.read_text("utf-8"))
        for k, v in state.items():
            say(old[k] == v, "%s is not what was frozen on %s. Old results do not belong to it; make a new set beside it" % (k, old["frozen_on"]))
    for b in bad:
        print("FAIL", b)
    s = collections.Counter(c["set"] for c in cases)
    print("challenge: %d texts (%s), %d candidates: %s" % (len(cases), ", ".join("%d %s" % (v, k) for k, v in s.items()), len(cand), "%d problems" % len(bad) if bad else "ALL PASSED"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
