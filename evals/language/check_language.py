#!/usr/bin/env python3
"""Check the form of the language cases and count stored results again. It runs no model and judges no text.

  python evals/language/check_language.py
"""
import collections, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
bad = done = 0


def case(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:400])


def count(cases, marks):
    """Per area: met, asked; for QA found, missed, wrongly blamed, left alone."""
    out = collections.defaultdict(collections.Counter)
    for c in cases:
        m, area = marks[c["id"]], c["id"][:2]
        if area == "QA":
            out[area][{("error", "error"): "found", ("error", "good"): "missed", ("good", "error"): "wrongly blamed", ("good", "good"): "left alone"}[c["expected"], m["verdict"]]] += 1
        else:
            out[area]["asked"] += len(c["must"])
            out[area]["met"] += sum(map(bool, m["met"]))
            out[area]["all points"] += all(m["met"])
            out[area]["cases"] += 1
    return {k: dict(v) for k, v in out.items()}


def main():
    data = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    cs = data["cases"]
    n = collections.Counter(c["id"][:2] for c in cs)
    case("enough cases in every area", n["SD"] >= 20 and n["TQ"] >= 20 and n["QA"] >= 20 and n["CR"] >= 15 and n["CU"] >= 10, n)
    case("no case twice, half of them held out", len({c["id"] for c in cs}) == len(cs) and sum(c["set"] == "held-out" for c in cs) * 2 >= len(cs) - 5)
    case("every case says what has to be true", all(c.get("must") or c.get("expected") in ("good", "error") for c in cs) and all(c["why"] for c in cs if c.get("expected") == "error"))
    case("good translations stand among the wrong ones", sum(c.get("expected") == "good" for c in cs) >= 8)
    for f in sorted((HERE.parent / "results").glob("*/language-marks*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        marks = {m["id"]: m for m in r["marks"]}
        case("%s: every case marked, count as published" % f.parent.name, set(marks) == {c["id"] for c in cs} and count(cs, marks) == r["count"], count(cs, marks) if set(marks) == {c["id"] for c in cs} else "cases differ")
    print("%d tests: %s. No model was asked" % (done, "ALL PASSED" if not bad else "%d FAILURES" % bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
