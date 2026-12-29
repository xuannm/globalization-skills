#!/usr/bin/env python3
"""One small project through the scripts of the skills, from an incoming request to the result, as a user would run them. No model takes part:
the translations below stand in for those of an assistant, so this shows that the steps fit together and nothing about the quality of a translation."""
import csv, json, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
S = next(ROOT.glob("plugins/*/*/skills/xnm-localization-project/scripts"))
bad = done = 0


def check(name, ok, seen=""):
    global bad, done
    done += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else str(seen)[:600])


def run(tmp, script, *args):
    r = subprocess.run([sys.executable, "-B", str(S / script)] + [str(a) for a in args], cwd=tmp, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def table(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


TEXT = {"vi-VN": {"pump.off": "Đã tắt máy bơm", "tank.low": "Còn {percent}% nước trong bể"},
        "de-DE": {"pump.off": "Pumpe aus", "tank.low": "Noch {percent} % Wasser im Tank"},
        "pl-PL": {"pump.off": "Pompa wyłączona", "tank.low": "W zbiorniku zostało {percent}% wody"}}

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    request = {"contract": "localization-request/1", "project_id": "garden", "source_locale": "en-US", "target_locales": ["vi-VN", "de-DE"], "domain": "home", "sender_note": "kept",
               "strings": [{"string_id": "pump.off", "source_text": "Pump off", "risk": "3", "context": {"role": "state", "screen": "Watering"}},
                           {"string_id": "tank.low", "source_text": "{percent}% water left in the tank", "risk": "2", "context": {"role": "message", "screen": "Tank"}, "domain_context": {"reported_by": "sensor"}}]}
    (t / "request.json").write_text(json.dumps(request), encoding="utf-8")
    code, out = run(t, "l10n_contract.py", "check", "request.json")
    check("the request is valid", code == 0, out)
    code, out = run(t, "l10n_contract.py", "strings", "request.json", "--out", "strings.csv")
    check("the request becomes a table", code == 0 and len(table(t / "strings.csv")) == 2, out)
    code, out = run(t, "l10n_project.py", "init", "l10n-project.json", "--id", "garden", "--source", "en-US", "--targets", "vi-VN, de-DE")
    check("a project with two languages", code == 0, out)
    code, out = run(t, "l10n_project.py", "work", "l10n-project.json", "strings.csv", "--out", "work.csv")
    work = table(t / "work.csv") if (t / "work.csv").exists() else []
    check("everything is missing at first", len(work) == 4 and {w["Work"] for w in work} == {"missing"}, out + str(work))
    source = {r["Key"]: r for r in table(t / "strings.csv")}
    rows = [dict({"Key": k, "Locale": loc, "Role": source[k].get("Role", ""), "Risk": source[k].get("Risk", ""), "Source_Revision": source[k].get("Source_Revision", ""),
                  "Source_Text": source[k]["Source_Text"], "Source_Locale": "en-US", "Target": v, "Target_Status": "AI_CHECKED"}) for loc in ("vi-VN", "de-DE") for k, v in TEXT[loc].items()]
    write(t / "translations.csv", rows)
    for loc in ("vi-VN", "de-DE"):
        code, out = run(t, "qa_check.py", "strings.csv", "translations.csv", "--locale", loc)
        check("the check script finds nothing wrong in %s" % loc, code == 0 and "FAIL " not in out.replace("0 FAIL", ""), out)
    broken = [dict(r, Target=r["Target"].replace("{percent}", "{prozent}")) for r in rows]
    write(t / "broken.csv", broken)
    code, out = run(t, "qa_check.py", "strings.csv", "broken.csv", "--locale", "de-DE")
    check("a changed variable is found", code != 0 or "FAIL" in out, out)
    code, out = run(t, "l10n_project.py", "add", "l10n-project.json", "pl-PL")
    check("a third language joins", code == 0, out)
    code, out = run(t, "l10n_project.py", "work", "l10n-project.json", "strings.csv", "translations.csv", "--out", "work.csv")
    work = table(t / "work.csv")
    check("only the third language has work left", {w["Locale"] for w in work if w["Work"] == "missing"} == {"pl-PL"}, work)
    code, out = run(t, "l10n_contract.py", "result", "request.json", "translations.csv", "--out", "result.json")
    result = json.loads((t / "result.json").read_text(encoding="utf-8")) if (t / "result.json").exists() else {}
    check("the result goes back", code == 0 and result.get("contract") == "localization-result/1", out)
    code, out = run(t, "l10n_contract.py", "compare", "request.json", "result.json")
    check("nothing was lost between request and result", code == 0, out)
    check("a text with facts of a field still waits for its owner", "required" in json.dumps(result), result)
    check("the request was not changed", json.loads((t / "request.json").read_text(encoding="utf-8")) == request)
    # moved here with the skills: what could not be checked is said
    (t / "ctx.csv").write_text("Key,EN,Role,Risk,Context_Status\nk1,Save,button,3,READY\nk2,Open,button,3,HOLD\n", encoding="utf-8")
    (t / "tr.csv").write_text("Key,Target,Locale\nk1,Speichern,de-DE\n", encoding="utf-8")
    code, out = run(t, "qa_check.py", "ctx.csv", "tr.csv")
    for word in ("length", "terminology", "spacing"):
        check("'%s' is printed as not checked when it could not run" % word, "Not checked" in out and word in out.split("Not checked")[-1], out)
    (t / "tr.csv").write_text("Key,Target,Locale\n", encoding="utf-8")
    code, out = run(t, "qa_check.py", "ctx.csv", "tr.csv")
    check("an empty translation file is not a pass", code != 0 and "Not checked" in out, out)
    code, out = run(t, "context_check.py", "ctx.csv")
    check("rows that are not READY, missing columns and missing terms of a field are printed as not checked",
          "Not checked" in out and all(w in out.split("Not checked")[-1] for w in ("READY", "Variables", "risk")), out)
print("%d tests: %s" % (done, "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
