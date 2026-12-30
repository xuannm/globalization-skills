#!/usr/bin/env python3
"""Check files that go from one team or library to another, and turn them into the tables of a translation project and back. Standard library only.

  python l10n_contract.py check request.json                       form and meaning of a file; its field "contract" says which one it is
  python l10n_contract.py strings request.json [--out strings.csv]    request -> table Strings, all known columns
  python l10n_contract.py request context.csv --id <project> --source en-US --targets vi-VN,fr-FR [--out request.json]
  python l10n_contract.py result request.json translations.csv [--out result.json]
  python l10n_contract.py compare request.json result.json          is every string there in every language, and were variables kept?
  python l10n_contract.py nested de.json [--out strings.csv]         nested resource file -> keys such as "settings.title", and
  python l10n_contract.py nested translations.csv --locale de-DE --like en.json [--out de.json]   back into the same nesting

The contracts are the files references/contracts/*.schema.json. A number after the slash changes only when readers would break. A field that is
not known is kept and passed on, never dropped in silence. Nobody needs the library that sent a file.
"""
import csv
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_check as qa  # noqa: E402
import l10n_project as lp  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
KINDS = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool}
# field of a string in the request: column of the table Strings
COLUMNS = {"string_id": "Key", "source_text": "Source_Text", "source_locale": "Source_Locale", "source_revision": "Source_Revision", "risk": "Risk", "character_limit": "Max_Chars",
           "evidence": "Evidence"}
CONTEXT = {"screen": "Screen", "component": "Component", "role": "Role", "channel": "Channel", "variant": "Variant", "concept_id": "Concept_ID", "condition": "Condition",
           "consequence": "Consequence", "user_intent": "Action", "interaction_context": "Trigger", "spec_reference": "Spec_Ref", "figma_node": "Figma_Node",
           "screenshot_reference": "Screenshot"}
LISTS = {"placeholders": "Variables", "protected_terms": "Protected_Terms"}
KEPT = "Handoff_JSON"                                                   # what has no column of its own


def schema(name):
    if not re.fullmatch(r"[a-z-]+/\d+", name or ""):
        raise lp.Wrong("the field contract is missing or unreadable: %r" % name)
    kind, number = name.split("/")
    for folder in (HERE.parent / "references" / "contracts", HERE.parents[3] / "contracts"):
        path = folder / (kind + ".schema.json")
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if data["title"] != name:
                raise lp.Wrong("%s is not the version this library reads (%s). Ask the sender for that one, or update" % (name, data["title"]))
            return data
    raise lp.Wrong("the contract %s is not known here" % name)


def faults(value, rule, at="$"):
    """What does not fit a schema. It knows the few words that the contracts use."""
    out = []
    if "const" in rule and value != rule["const"]:
        return ["%s: must be %r" % (at, rule["const"])]
    if "enum" in rule and value not in rule["enum"]:
        return ["%s: %r is not one of %s" % (at, value, ", ".join(map(repr, rule["enum"])))]
    kind = rule.get("type")
    if kind and (not isinstance(value, KINDS[kind]) or isinstance(value, bool) and kind != "boolean"):
        return ["%s: is no %s" % (at, kind)]
    if isinstance(value, str):
        if len(value.strip()) < rule.get("minLength", 0):
            out.append("%s: is empty" % at)
        if "pattern" in rule and not re.search(rule["pattern"], value):
            out.append("%s: %r has not the form asked for" % (at, value))
    if kind in ("integer", "number") and value < rule.get("minimum", value):
        out.append("%s: is below %s" % (at, rule["minimum"]))
    if isinstance(value, dict):
        out += ["%s: %s is missing" % (at, k) for k in rule.get("required", []) if k not in value]
        for k, v in value.items():
            if k in rule.get("properties", {}):
                out += faults(v, rule["properties"][k], "%s.%s" % (at, k))
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            out.append("%s: is empty" % at)
        if rule.get("uniqueItems") and len({json.dumps(v, sort_keys=True) for v in value}) != len(value):
            out.append("%s: holds something twice" % at)
        for n, v in enumerate(value):
            out += faults(v, rule.get("items", {}), "%s[%d]" % (at, n))
    return out


def check(data):
    """(faults, remarks). Faults of form first; meaning is looked at when the form is right."""
    if not isinstance(data, dict):
        return ["the file holds no object"], []
    out = faults(data, schema(data.get("contract")))
    if out:
        return out, []
    said, name = [], data["contract"].split("/")[0]
    tags = [data.get("source_locale")] + list(data.get("target_locales", []))
    for t in filter(None, tags):
        try:
            lp.split(t)
        except lp.Wrong as why:
            out.append(str(why))
    if not out and name == "localization-request":
        same = [lp.same_text(t) for t in data["target_locales"]]
        out += ["%s stands twice among the targets, written in two ways" % t for t in sorted({s for s in same if same.count(s) > 1})]
        if lp.same_text(data["source_locale"]) in same:
            out.append("the source language is also a target")
        ids = [s["string_id"] for s in data["strings"]]
        out += ["the string_id %s stands twice" % i for i in sorted({i for i in ids if ids.count(i) > 1})]
        for s in data["strings"]:
            have = set(qa.PLACEHOLDER.findall(s["source_text"]))
            gone = [p for p in s.get("placeholders", []) if p not in s["source_text"]]
            if gone:
                out.append("%s: the text does not hold %s" % (s["string_id"], ", ".join(gone)))
            if have - set(s.get("placeholders", [])) and "placeholders" in s:
                said.append("%s: %s is in the text and not declared" % (s["string_id"], ", ".join(sorted(have - set(s["placeholders"])))))
            if not s.get("risk"):
                said.append("%s: no risk given; it has to be set before translation" % s["string_id"])
            if s.get("domain_context") and not data.get("domain"):
                said.append("%s: facts of a field, but no field is named" % s["string_id"])
        if not data.get("domain"):
            said.append("no field is named: a specialist still has to say which rules hold")
    if not out and name == "localization-result":
        pairs = [(r["string_id"], r["locale"]) for r in data["results"]]
        out += ["%s stands twice for %s" % p for p in sorted({p for p in pairs if pairs.count(p) > 1})]
        for r in data["results"]:
            if r["outcome"] in ("translated", "kept") and not (r.get("target_text") or "").strip():
                out.append("%s, %s: %s, but without a text" % (r["string_id"], r["locale"], r["outcome"]))
            if r["outcome"] in ("blocked", "excluded") and not (r.get("reason") or "").strip():
                out.append("%s, %s: %s without a reason" % (r["string_id"], r["locale"], r["outcome"]))
        if data["count"] != counted(data["results"]):
            out.append("the field count is not what the results add up to")
    if not out and name == "translation-qa-report":
        out += ["%s, %s: the check did not run and is called %s" % (c["name"], c["locale"], c["state"]) for c in data["checks"] if c["method"] == "not run" and c["state"] != "not run"]
        ran = {c["locale"] for c in data["checks"] if c["state"] != "not run"}
        out += ["a finding for %s, but no check ran there" % x for x in sorted({f["locale"] for f in data["findings"]} - ran)]
        ids = [f["finding_id"] for f in data["findings"] if f.get("finding_id")]
        out += ["the finding_id %s stands twice" % i for i in sorted({i for i in ids if ids.count(i) > 1})]
        for f in data["findings"]:
            if f.get("confirmation") == "rejected" and not ((f.get("decided_by") or "").strip() and (f.get("decision_reason") or "").strip()):
                out.append("%s, %s: rejected without the name of a person and a reason" % (f["string_id"], f["locale"]))
        roots = {}
        for f in data["findings"]:
            if f.get("defect_id") and f.get("confirmation") != "rejected":
                roots.setdefault(f["defect_id"], set()).add(f["category"] == "source")
        out += ["the defect %s is laid on the source in one finding and not in another" % d for d in sorted(roots) if len(roots[d]) > 1]
    if not out and name == "localization-release":
        for x in data["locales"]:
            if x["translated"] + x["missing"] != x["strings"] or x["approved"] + x["ai_checked"] > x["translated"]:
                out.append("%s: the numbers do not add up" % x["locale"])
    said += ["%s: not known here, kept as it is" % k for k in data if k not in schema(data["contract"])["properties"]]
    return out, said


def counted(results):
    out = {}
    for r in results:
        out.setdefault(r["locale"], {}).setdefault(r["outcome"], 0)
        out[r["locale"]][r["outcome"]] += 1
    return out


def to_strings(req):
    """(columns, rows) of the table Strings. Everything without a column goes into one column as JSON, so that the way back loses nothing."""
    rows = []
    for s in req["strings"]:
        row = {"Project": req["project_id"], "Context_Status": "READY", "Source_Locale": req["source_locale"], "Source_Revision": req.get("source_revision", "")}
        row.update({c: str(s[f]) for f, c in COLUMNS.items() if f in s})
        row.update({c: s["context"][f] for f, c in CONTEXT.items() if f in s.get("context", {})})
        row.update({c: " | ".join(s[f]) for f, c in LISTS.items() if f in s})
        rest = {k: v for k, v in s.items() if k not in COLUMNS and k not in LISTS and k != "context"}
        more = {k: v for k, v in s.get("context", {}).items() if k not in CONTEXT}
        if more:
            rest["context"] = more
        if rest:
            row[KEPT] = json.dumps(rest, ensure_ascii=False, sort_keys=True)
        rows.append(row)
    first = ["Key", "Project", "Source_Locale", "Source_Revision", "Source_Text", "Role", "Channel", "Risk", "Max_Chars", "Variables", "Context_Status"]
    return first + sorted({c for r in rows for c in r} - set(first)), rows


def to_request(rows, project, source, targets, **more):
    strings = []
    for r in rows:
        if (r.get("Context_Status") or "READY").strip().upper() == "OUT_OF_SCOPE":
            continue
        text, src = qa.source_of(r)
        s = {"string_id": r["Key"], "source_text": text}
        for f, c in COLUMNS.items():
            if f not in s and (r.get(c) or "").strip():
                s[f] = int(r[c]) if f == "character_limit" and r[c].strip().isdigit() else r[c]
        if s.get("source_locale") == source:
            del s["source_locale"]
        ctx = {f: r[c] for f, c in CONTEXT.items() if (r.get(c) or "").strip()}
        for f, c in LISTS.items():
            if (r.get(c) or "").strip():
                s[f] = [x.strip() for x in re.split(r"\s*\|\s*", r[c]) if x.strip()]
        rest = json.loads(r[KEPT]) if (r.get(KEPT) or "").strip() else {}
        ctx.update(rest.pop("context", {}))
        if ctx:
            s["context"] = ctx
        s.update(rest)
        strings.append(s)
    revisions = {s.pop("source_revision") for s in strings if "source_revision" in s} if len({s.get("source_revision") for s in strings}) == 1 else set()
    out = {"contract": "localization-request/1", "project_id": project, "source_locale": source, "target_locales": targets, "strings": strings}
    if revisions:
        out["source_revision"] = revisions.pop()
    out.update(more)
    return out


def to_result(req, translations):
    have = {(t["Key"], lp.same_text(t["Locale"])): t for t in translations}
    results = []
    for locale in req["target_locales"]:
        for s in req["strings"]:
            t = have.get((s["string_id"], lp.same_text(locale)))
            status = ((t or {}).get("Target_Status") or "").strip().upper()
            r = {"string_id": s["string_id"], "locale": locale, "outcome": "missing"}
            if t and status == "BLOCKED":
                r.update(outcome="blocked", reason=(t.get("Review_Reason") or t.get("QA_Issues") or "").strip() or "no reason was written down")
            elif t and (t.get("Target") or "").strip():
                r.update(outcome="translated")
            if t:
                r.update({f: t[c] for f, c in (("target_text", "Target"), ("back_translation", "Back_EN"), ("reason", "Change_Reason")) if (t.get(c) or "").strip() and f not in r}, status=status)
            r["domain_validation"] = "required" if s.get("domain_context") else "not known"
            results.append(r)
    return {"contract": "localization-result/1", "project_id": req["project_id"], "source_locale": req["source_locale"], "source_revision": req.get("source_revision", ""),
            "results": results, "count": counted(results)}


def compare(req, res):
    """What does not agree between a request and its result."""
    out = ["the project is another one"] if req["project_id"] != res["project_id"] else []
    asked = {(s["string_id"], lp.same_text(t)) for s in req["strings"] for t in req["target_locales"]}
    got = {(r["string_id"], lp.same_text(r["locale"])) for r in res["results"]}
    out += ["%s, %s: asked for and not in the result" % p for p in sorted(asked - got)] + ["%s, %s: in the result and never asked for" % p for p in sorted(got - asked)]
    if req.get("source_revision", "") != res.get("source_revision", ""):
        out.append("made for source revision %r, asked for %r" % (res.get("source_revision", ""), req.get("source_revision", "")))
    source = {s["string_id"]: s for s in req["strings"]}
    for r in res["results"]:
        s = source.get(r["string_id"])
        if s and r["outcome"] in ("translated", "kept"):
            row = {"Source_Text": s["source_text"], "Source_Locale": s.get("source_locale", req["source_locale"]), "Max_Chars": str(s.get("character_limit", ""))}
            out += ["%s, %s: %s" % (r["string_id"], r["locale"], msg) for sev, code, msg in qa.check_row(row, r["target_text"], (), r["locale"]) if sev == "FAIL"]
            out += ["%s, %s: the protected term %s is gone" % (r["string_id"], r["locale"], p) for p in s.get("protected_terms", []) if p in s["source_text"] and p not in r["target_text"]]
    return out


def flat(data, at=()):
    """[(key, text)] of a nested resource file. A dot inside a name is written as \\., so that the way back is certain."""
    out = []
    for k, v in (data.items() if isinstance(data, dict) else enumerate(data)):
        here = at + ("[%d]" % k if isinstance(k, int) else k.replace("\\", "\\\\").replace(".", "\\."),)
        if isinstance(v, (dict, list)):
            out += flat(v, here)
        else:
            out.append((".".join(here), v))
    return out


def like(shape, texts, at=()):
    """The nested file again, with other texts. Whatever is no text stays; a text without a translation is left out and listed."""
    lost = []

    def walk(node, here):
        if isinstance(node, dict):
            return {k: w for k, v in node.items() for w in [walk(v, here + (k.replace("\\", "\\\\").replace(".", "\\."),))] if w is not None}
        if isinstance(node, list):
            return [w if (w := walk(v, here + ("[%d]" % n,))) is not None else v for n, v in enumerate(node)]
        name = ".".join(here)
        if not isinstance(node, str):
            return node
        if name in texts:
            return texts[name]
        lost.append(name)
        return None
    return walk(shape, at), lost


def read_json(path):
    def once(pairs):
        names = [k for k, _ in pairs]
        if len(set(names)) != len(names):
            raise lp.Wrong("%s: the name %s stands twice in one object" % (path, next(n for n in names if names.count(n) > 1)))
        return dict(pairs)
    try:
        with open(path, encoding="utf-8-sig") as f:
            return json.load(f, object_pairs_hook=once)
    except (OSError, ValueError) as why:
        raise lp.Wrong("%s cannot be read: %s" % (path, why))


def write_table(path, columns, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, columns)
        w.writeheader()
        w.writerows(rows)


def write_json(path, data):
    if os.path.exists(path):
        raise lp.Wrong("%s exists already; name another file with --out" % path)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def sound(path):
    data = read_json(path)
    bad, _ = check(data)
    if bad:
        raise lp.Wrong("%s: %s" % (path, "; ".join(bad[:5])))
    return data


def run(argv):
    options = {}
    for name in ("--out", "--id", "--source", "--targets", "--locale", "--like"):
        argv, options[name[2:]] = lp.option(argv, name)
    do, rest = (argv[0] if argv else ""), argv[1:]
    if do == "check" and rest:
        code = 0
        for path in rest:
            bad, said = check(read_json(path))
            print("%s: %s" % (path, "%d faults" % len(bad) if bad else "in order"))
            for x in bad:
                print("  FAIL " + x)
            for x in said:
                print("  note " + x)
            code = code or bool(bad)
        return int(code)
    if do == "strings" and len(rest) == 1:
        columns, rows = to_strings(sound(rest[0]))
        write_table(options["out"] or "strings.csv", columns, rows)
        print("%d strings written to %s" % (len(rows), options["out"] or "strings.csv"))
        return 0
    if do == "request" and len(rest) == 1:
        if not (options["id"] and options["source"] and options["targets"]):
            raise lp.Wrong("request needs --id, --source and --targets")
        data = to_request(lp.read(rest[0]), options["id"], lp.resolve(options["source"])[0], [lp.resolve(t)[0] for t in options["targets"].split(",") if t.strip()])
        bad, said = check(data)
        if bad:
            raise lp.Wrong("; ".join(bad[:5]))
        write_json(options["out"] or "request.json", data)
        print("\n".join(["%d strings written to %s" % (len(data["strings"]), options["out"] or "request.json")] + ["note " + s for s in said[:10]]))
        return 0
    if do == "result" and len(rest) == 2:
        data = to_result(sound(rest[0]), lp.read(rest[1]))
        write_json(options["out"] or "result.json", data)
        for tag, c in data["count"].items():
            print("%s: %s" % (tag, ", ".join("%d %s" % (n, k) for k, n in sorted(c.items()))))
        return 0
    if do == "compare" and len(rest) == 2:
        bad = compare(sound(rest[0]), sound(rest[1]))
        print("\n".join(["FAIL " + b for b in bad] + ["%d disagreements" % len(bad) if bad else "request and result agree"]))
        return 1 if bad else 0
    if do == "nested" and len(rest) == 1:
        if rest[0].endswith(".json"):
            rows = [{"Key": k, "Source_Text": v} for k, v in flat(read_json(rest[0])) if isinstance(v, str)]
            write_table(options["out"] or "strings.csv", ["Key", "Source_Text"], rows)
            print("%d texts written to %s" % (len(rows), options["out"] or "strings.csv"))
            return 0
        if not (options["locale"] and options["like"]):
            raise lp.Wrong("the way back needs --locale and --like <file with the nesting>")
        tag = lp.same_text(lp.resolve(options["locale"])[0])
        texts = {t["Key"]: t["Target"] for t in lp.read(rest[0]) if lp.same_text(t["Locale"]) == tag and (t.get("Target") or "").strip() and (t.get("Target_Status") or "").upper() != "BLOCKED"}
        data, lost = like(read_json(options["like"]), texts)
        write_json(options["out"] or options["locale"] + ".json", data)
        print("%d texts written%s" % (len(texts), "; without a usable translation and left out: %d, first %s" % (len(lost), ", ".join(lost[:5])) if lost else ""))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1:]))
    except lp.Wrong as why:
        print("Not done: %s" % why)
        sys.exit(2)
