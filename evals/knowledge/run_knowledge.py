#!/usr/bin/env python3
"""Run the small situations of cases.json through the scripts of the skills and compare with the outcome written there. No model takes part.

  python evals/knowledge/run_knowledge.py [--only WR]
"""
import collections, contextlib, csv, importlib.util, io, json, pathlib, re, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parents[1] / "sources/xnm-globalization/src/scripts"
sys.path.insert(0, str(S))
sys.dont_write_bytecode = True
import i18n_check as ic
import l10n_impact as li
import l10n_locale as ll
import l10n_memory as lm
import project_book as pb

DAY = "2026-12-28"


def lay(root, files):
    for name, x in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(x, str):
            p.write_text(x, encoding="utf-8")
        elif name.endswith(".json"):
            p.write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
        else:
            pb.write_book(p, [{"name": k, "rows": rows, "head": next((i for i, r in enumerate(rows, 1) if len(r) > 1), 1 if rows and rows[0] else 0)} for k, rows in x.items()])


def table(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return path


def saw(c, t):
    """What the scripts say to this situation, in the words of `expect`."""
    do, w = c["do"], c["expect"]
    lay(t, c["files"])
    first = t / (c.get("config") or next(iter(c["files"]), "p.xlsx"))
    if do in ("look", "rows"):
        s = pb.read_file(first)[0][0]
        kind = c.get("kind", "")
        m = pb.map_columns(s, kind or pb.guess_kind(s) or "terms")
        if do == "rows":
            r = pb.records(s, m)[0]
            return {"first": {k: r.get(k) for k in w["first"]}}
        return {k: {"fields": sorted(m["fields"]), "unclear": int(bool(m["unclear"])), "unknown": m["unknown"]}[k] for k in w}
    if do == "kinds":
        return {"kinds": sorted({x["kind"] for x in pb.Project(first).load()[2]})}
    if do == "faults":
        return {"faults": sorted({f[0] for f in pb.Project(first).load()[1]} - {"note"})}
    if do == "hold":
        if c.get("first"):
            pb.get(pb.Project(t / c["first"]), "terms", c.get("locale", ""), today=DAY)
        held, unclear, _, faults, _ = pb.get(pb.Project(first), "terms", c.get("locale", ""), context=c.get("context", ""), domain=c.get("domain", ""), today=DAY)
        got = {"held": {r["Source"]: r.get("Target", "") for r in held}, "asked": [g[0]["Source"] for g in unclear], "faults": sorted({f[0] for f in faults} - {"note"})}
        return {k: got[k] for k in w}
    if do == "conflicts":
        found = pb.conflicts(pb.Project(first).load()[0], DAY)
        got = {"decide": sorted({x["what"] for x in found if x["result"] == "needs a decision" and x["kind"] != "id"}), "settled": {x["what"]: x["in_force"] for x in found if x["result"] != "needs a decision"}, "ids": sum(x["kind"] == "id" for x in found)}
        return {k: v for k, v in got.items() if v}
    if do == "write":
        folder = t / c.get("folder", "")
        (folder / "job.json").write_text(json.dumps({"changes": c["changes"]}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            pb.main(["apply", str(folder / "job.json")] + (["--mode", c["mode"]] if "mode" in c else []) + (["--approved-by", c["by"]] if "by" in c else []))
        text = out.getvalue()
        got = {"written": int(re.search(r"(\d+) written", text).group(1))}
        if "says" in w:
            got["says"] = w["says"] if w["says"] in text else text
        if {"cells", "kept", "no_formula"} & set(w):
            s = pb.read_file(folder / "t.xlsx")[0][0]
            r = pb.records(s, pb.map_columns(s, "terms"))
            if "cells" in w:
                got["cells"] = {x["Source"]: x.get("Target", "") for x in r if x["Source"] in w["cells"]}
            if "kept" in w:
                got["kept"] = [v for v in (s.rows()[n].get(6, "") for n in sorted(s.rows())[1:]) if v]
            if "no_formula" in w:
                got["no_formula"] = not s.formulas
        return got
    if do == "candidates":
        found = {x["term"].casefold() for x in li.candidates((t / "r.txt").read_text(encoding="utf-8"), t / "t.xlsx")}
        return {k: [x for x in v if (x in found) == (k == "has")] for k, v in w.items()}
    if do == "agree":
        rows = c["pairs"]
        return {"conflicts": sum(not x["perhaps_right"] for x in li.agree([{"Key": k, "Locale": "de-DE", "Target": z} for k, _, _, z in rows], [{"Key": k, "Source_Text": s, "Role": r} for k, s, r, _ in rows]))}
    if do == "impact":
        for n in ("old", "new"):
            lay(t / n, {"p.xlsx": {"Project": [["Field", "Value"], ["Source locale", "en-GB"]], c["sheet"]: [c["head"]] + c[n]}})
        rows, _ = li.change(t / "old/p.xlsx", t / "new/p.xlsx", [dict(zip(("Key", "Source_Text", "Role", "Risk"), s)) for s in c["strings"]], [dict(zip(("Key", "Locale", "Target", "Target_Status"), d)) for d in c["done"]])
        got = {"touched": sorted({"%s %s" % (r["Key"], r["Locale"]) for r in rows}), "first": rows[0]["Priority"] if rows else "", "again": sorted({"%s %s" % (r["Key"], r["Locale"]) for r in rows if r["Approval"]})}
        return {k: got[k] for k in w}
    if do == "memory":
        base = {"Source_Text": "Bring the ladder back by Friday", "Target": "Leiter bis Freitag zurückbringen", "Locale": "de-DE", "Source_Locale": "en-GB", "Role": "message", "Channel": "web", "Concept_ID": "", "Condition": "", "Approval_Level": "APPROVED", "Source_Revision": "2", "Project": "meadow", "Entry_ID": "1"}
        return {"reuse": reuse(t, [dict(base, **c.get("tm", {}))] + [dict(base, Entry_ID=str(i), **m) for i, m in enumerate(c.get("more", []), 2)], dict({"Key": "k", "Source_Text": base["Source_Text"], "Source_Locale": "en-GB", "Role": "message", "Channel": "web", "Concept_ID": "", "Condition": "", "Source_Revision": "2"}, **c.get("string", {})), c.get("locale", "de-DE"))}
    if do == "profile":
        try:
            rows = {r["Rule"]: r["Value"] for r in ll.profile(ll.tag(c["tag"]))}
        except ValueError:
            return {"error": True}
        return {k: rows.get(k, "") for k in w}
    if do == "market":
        held = pb.get(pb.Project(first), "markets", c.get("locale", ""), market=c["market"], today=DAY)[0]
        return {"rules": {r["Rule"]: r["Value"] for r in held}}
    if do == "ready":
        try:
            row = ll.matrix({"rows": [c["row"]]})[0]
        except ValueError:
            return {"error": True}
        return {k: row[k] for k in w}
    if do == "code":
        return {"codes": sorted({f["code"] for f in ic.code([t])[0]})}
    if do == "texts":
        return {"codes": sorted({f["code"] for f in ic.texts(t / "en.json", t / "x.json")})}
    raise ValueError("no way to run " + do)


def reuse(t, tm, string, locale):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lm.run(["find", str(table(t / "tm.csv", tm)), str(table(t / "s.csv", [string])), "--project", "meadow", "--locale", locale, "--out", str(t / "r.csv")])
    with open(t / "r.csv", encoding="utf-8-sig", newline="") as f:
        return next(csv.DictReader(f))["Reuse"]


def main(argv):
    data = json.loads((HERE / "cases.json").read_text(encoding="utf-8"))
    only, count, bad = argv[argv.index("--only") + 1] if "--only" in argv else "", collections.defaultdict(collections.Counter), 0
    for c in data["cases"]:
        if not c["id"].startswith(only):
            continue
        if c["do"] == "profile" and not ll.babel and set(c["expect"]) != {"error"} and any(c["expect"].values()):
            count[c["id"][:2]]["SKIPPED"] += 1
            print("SKIPPED %s %s: needs the package babel" % (c["id"], c["what"]))
            continue
        with tempfile.TemporaryDirectory() as t:
            try:
                got = saw(c, pathlib.Path(t).resolve())
            except Exception as err:                          # a case that cannot run has failed
                got = {"stopped": "%s: %s" % (type(err).__name__, err)}
        want = {k: v for k, v in c["expect"].items()} if c["do"] != "conflicts" else {k: v for k, v in c["expect"].items() if v}
        good = {k: sorted(v) if isinstance(v, list) and k != "kept" else v for k, v in got.items()} == {k: sorted(v) if isinstance(v, list) and k != "kept" else v for k, v in want.items()}
        bad += not good
        count[c["id"][:2]]["PASS" if good else "FAIL"] += 1
        print("%s %s %s%s" % ("PASS" if good else "FAIL", c["id"], c["what"], "" if good else ": expected %s, came %s" % (want, got)))
    for a, n in count.items():
        print("%s %-42s %s" % (a, data["areas"][a], ", ".join("%s %d" % x for x in sorted(n.items()))))
    done = sum(sum(n.values()) for n in count.values())
    print("%d tests: %s" % (done, "ALL PASSED" if not bad and not any(n["SKIPPED"] for n in count.values()) else "%d FAILURES, %d SKIPPED" % (bad, sum(n["SKIPPED"] for n in count.values()))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
