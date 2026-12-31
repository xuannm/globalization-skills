#!/usr/bin/env python3
"""Tests of l10n_project.py, l10n_memory.py, l10n_contract.py and of the rules a project declares.  Run: python test_l10n.py  -> ALL PASSED.
All material is invented. No assistant is asked, so nothing here says how good a translation is."""
import contextlib
import copy
import io
import json
import os
import pathlib
import sys
import tempfile
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import context_check as cc  # noqa: E402
import export_xlsx  # noqa: E402
import l10n_contract as lc  # noqa: E402
import l10n_memory as lm  # noqa: E402
import l10n_project as lp  # noqa: E402
import qa_check as qa  # noqa: E402

bad = count = 0


def case(name, ok, seen=""):
    global bad, count
    count, bad = count + 1, bad + (not ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok else "  <- %s" % (str(seen)[:400],)))


def wrong(name, call, words):
    try:
        got = call()
    except (lp.Wrong, ValueError) as why:
        case(name, words in str(why), why)
    else:
        case(name, False, got)


def quiet(call, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = call(*a)
    return code, out.getvalue()


# ---- names and tags
for said, want in (("Polish", "pl"), ("Canadian French", "fr-CA"), ("Brazilian Portuguese", "pt-BR"), ("Traditional Chinese", "zh-Hant"), ("tiếng Việt", "vi"), ("tiếng Nhật", "ja"),
                   ("French (Canada)", "fr-CA"), ("tiếng Ả Rập cho thị trường Saudi Arabia", "ar-SA"), ("zh_hant_tw", "zh-Hant-TW"), ("EN-us", "en-US"), ("iw-IL", "he-IL"), ("es-419", "es-419"),
                   ("sr-Latn-RS", "sr-Latn-RS"), ("de-CH-1901", "de-CH-1901"), ("yo-NG", "yo-NG")):
    case("%s is %s" % (said, want), lp.resolve(said)[0] == want, lp.resolve(said))
case("a language without a region says so", "no region" in lp.resolve("German")[1])
case("a language that is not known here is said to be so", "not known here" in lp.resolve("yo-NG")[1])
wrong("a name nobody knows", lambda: lp.resolve("Klingonese tongue"), "neither")
wrong("a region that does not fit is not guessed", lambda: lp.resolve("French Atlantis"), "atlantis")
wrong("a malformed tag", lambda: lp.normal("e-US-toolongsubtag"), "well-formed")

# ---- the life of a project, as in docs/adding-a-language.md
STRINGS = [{"Key": k, "Source_Text": t, "Source_Locale": "en-US", "Source_Revision": "r1", "Role": r, "Risk": n, "Context_Status": "READY"} for k, t, r, n in (
    ("a", "Save", "button", "3"), ("b", "Delete {count} files?", "message", "2"), ("c", "Offline", "state", "3"))]


def done(locales, revision="r1", status="AI_CHECKED"):
    return [{"Key": s["Key"], "Locale": loc, "Target": "%s-%s" % (loc, s["Key"]), "Target_Status": status, "Source_Revision": revision} for loc in locales for s in STRINGS]


p = lp.new("garden", "en-US", ["vi-VN", "fr-FR", "de-DE"])
first = done(["vi-VN", "fr-FR", "de-DE"])
kept = copy.deepcopy(first)
lp.add(p, ["Polish", "Turkish"])
rows, n, _ = lp.work(p, STRINGS, first)
case("new languages miss everything, the old ones nothing", n["pl"] == {"missing": 3} and n["tr"] == {"missing": 3} and n["vi-VN"] == {"checked by AI": 3}, n)
case("earlier translations are untouched", first == kept)
rows, n, _ = lp.work(p, STRINGS, first, only=["Polish"])
case("only the languages asked for", n["pl"] == {"missing": 3} and n["tr"] == {"left out of this run": 3}, n)
lp.change(p, ["German"], "disabled")
rows, n, _ = lp.work(p, STRINGS, first)
case("a language that is switched off is counted as excluded", n["de-DE"] == {"excluded: disabled": 3}, n)
case("every string is counted once for each language", all(sum(c.values()) == 3 for c in n.values()) and len(rows) == 15)
lp.add(p, ["de-DE"])
rows, n, _ = lp.work(p, STRINGS, first)
case("switched on again, its translations are there", n["de-DE"] == {"checked by AI": 3}, n)
case("no language stands twice", len(p["locales"]) == 5 and "is there already" in lp.add(p, ["pl"])[0])
case("a second region stays apart", "stays apart" in lp.add(p, ["fr-CA"])[0])
case("the region of a language can be chosen", lp.change(p, ["fr-CA"], "removed") and len(p["locales"]) == 6)
wrong("a language that two entries share has to be named", lambda: lp.change(p, ["French"], "disabled"), "name one")
wrong("a language that is not in the project", lambda: lp.change(p, ["Thai"], "disabled"), "not in this project")
wrong("the source cannot be a target", lambda: lp.add(p, ["en-US"]), "source")
lp.add(p, ["zh-TW"])
case("one written language under two tags", "means the same" in lp.add(p, ["zh-Hant-TW"])[0], p["locales"][-1])
case("Simplified and Traditional are two", "added" in lp.add(p, ["zh-Hans"])[0])
rows, n, extra = lp.work(p, STRINGS, first + [{"Key": "old", "Locale": "vi-VN", "Target": "x", "Target_Status": "APPROVED"}])
case("a translation without a source is named and not counted", extra == [("old", "vi-VN")] and sum(n["vi-VN"].values()) == 3)
wrong("the same key twice", lambda: lp.work(p, STRINGS + STRINGS[:1], []), "same one")
wrong("a translation twice", lambda: lp.work(p, STRINGS, first + first[:1]), "translated twice")
rows, n, _ = lp.work(p, [dict(STRINGS[0], Source_Revision="r2")] + STRINGS[1:], first)
case("a changed source opens its string again", n["vi-VN"] == {"check again: the source changed": 1, "checked by AI": 2}, n["vi-VN"])
rows, n, _ = lp.work(p, [dict(STRINGS[0], Context_Status="HOLD"), dict(STRINGS[1], Context_Status="OUT_OF_SCOPE"), STRINGS[2]], first)
case("strings on hold and out of scope", n["vi-VN"] == {"blocked: the source is on hold": 1, "excluded: out of scope": 1, "checked by AI": 1}, n["vi-VN"])
q = lp.new("garden", "en-US", ["vi-VN", "fr-FR"])
lp.change_source(q, "Vietnamese")
case("the source can change; the new one is no target any more", q["source_locale"] == "vi" and any("source language" in h["what"] for h in q["history"]))
q = lp.new("garden", "en-US", ["vi-VN", "fr-FR"])
lp.change_source(q, "vi-VN")
rows, n, _ = lp.work(q, STRINGS, done(["fr-FR"]))
case("translations of the earlier source are checked again and kept", n == {"fr-FR": {"check again: made from en-US": 3}}, n)
rows, n, _ = lp.work(q, STRINGS, [dict(t, Source_Locale="vi-VN") for t in done(["fr-FR"])])
case("those made from the new source count", n == {"fr-FR": {"checked by AI": 3}}, n)

# ---- rules of a locale
r = lp.new("garden", "en-US", ["fr", "fr-FR", "fr-CA", "ar-SA", "yo", "az-Arab-IR"])
lp.entry(r, "fr")["rules"] = {"avoid": ["mail"]}
lp.entry(r, "fr-FR")["rules"] = {"avoid": ["courriel"]}
get = lambda tag: {f: (v, w) for f, v, w in lp.effective(r, tag)}
case("a rule of the language holds in a region", get("fr-CA")["avoid"] == (["mail"], "project, fr"), get("fr-CA"))
case("a rule of one region does not cross to another", get("fr-FR")["avoid"][0] == ["courriel"])
lp.entry(r, "fr-CA")["parent"] = "fr-FR"
case("unless somebody declares it", get("fr-CA")["avoid"][0] == ["courriel"])
lp.entry(r, "fr-FR")["parent"] = "fr-CA"
wrong("parents in a circle", lambda: lp.effective(r, "fr-FR"), "circle")
case("a file with a circle is refused", any("circle" in f for f in lp.faults(r)))
del lp.entry(r, "fr-FR")["parent"]
case("direction of Arabic, and of a Turkic language in Arabic script", get("ar-SA")["direction"][0] == "rtl" and get("az-Arab-IR")["direction"][0] == "rtl")
case("an unknown language gets no invented rule", get("yo")["decimal"][0] == "not known" and get("yo")["plural"][0] == "not known")
m = lp.maturity(r, "yo")
case("a new entry raises no quality claim", m["measured"] == "no" and m["guidance"] == "none" and m["confirmed by a native speaker"] == "no")
case("a file with a rule that does not exist is refused", any("no rule" in f for f in lp.faults(dict(r, locales=[{"locale": "pl", "state": "active", "rules": {"run": "x"}}]))))
case("two tags for one language in a file", any("same language" in f for f in lp.faults(dict(r, locales=[{"locale": "zh-TW", "state": "active"}, {"locale": "zh-Hant-TW", "state": "active"}]))))

# ---- the checker with declared rules, without a locale, and with another source language
codes = lambda *a, **k: sorted({c for _, c, _ in qa.check_row(*a, **k)})
S = lambda text, loc="en-US", **k: dict({"Source_Text": text, "Source_Locale": loc}, **k)
case("without a locale no rule of French is applied", codes(S("Delete profile?"), "Usunąć profil?") == [])
case("but variables are still checked", "placeholder" in codes(S("Delete {n} files"), "Usuń pliki"))
case("Vietnamese is not measured by French spacing", codes(S("Delete profile?"), "Xóa hồ sơ?", locale="vi-VN") == [])
case("a number that reads both ways is no fault without a locale", {s for s, c, _ in qa.check_row(S("1,000 points"), "1.000 punktów") if c == "number"} <= {"WARN"})
case("a language outside the tables: plural forms are not known", "plural" in codes(S("{n, plural, one {#} other {#}}"), "{n, plural, other {#}}", locale="yo"))
qa.set_rules({"yo": {"plural": [], "decimal": "point", "avoid": ["wahala"]}, "th": {"script": "THAI"}, "el": {"no_space_before": ";", "forbidden_characters": "?"}})
case("declared, they are", codes(S("{n, plural, one {#} other {#}}"), "{n, plural, other {#}}", locale="yo") == [])
case("a word the project avoids", "locale" in codes(S("Problem"), "Wahala wa", locale="yo-NG"))
case("text in the wrong writing system", "script" in codes(S("Open settings"), "Poet kan tang kha", locale="th-TH") and "script" not in codes(S("Open settings"), "เปิดการตั้งค่า", locale="th-TH"))
case("a mark is taken literally", "character" in codes(S("Delete?"), "Διαγραφή?", locale="el") and codes(S("Delete?"), "Διαγραφή;", locale="el") == ["punct"], codes(S("Delete?"), "Διαγραφή;", locale="el"))
wrong("a rule that does not exist", lambda: qa.set_rules({"pl": {"exec": "rm"}}), "no rule")
qa.set_rules({})
case("a German source writes a decimal comma", codes(S("Noch 2,5 km", "de-DE"), "2.5 km left", locale="en-US") == [], qa.check_row(S("Noch 2,5 km", "de-DE"), "2.5 km left", (), "en-US"))
case("a Vietnamese source, English target", "untranslated" in codes(S("Lưu tệp", "vi-VN"), "Lưu tệp", locale="en-US"))
case("English for another market may stay the same", codes(S("Cancel order"), "Cancel order", locale="en-GB") == [])
case("the older column EN is still English", codes({"EN": "Pressure 2.5 bar"}, "Pression 2,5\u202fbar", locale="fr-FR") == [])
case("a term of the terms file under its new name", "glossary" in codes(S("Open basket"), "Mở đơn", [{"Term_Source": "basket", "Term_Target": "giỏ hàng"}], "vi-VN"))
base = {"Key": "a", "Role": "warning", "Risk": "3", "Context_Status": "READY"}
case("the context table takes both names of the source column", not [f for f in cc.check([dict(base, EN="Low battery", Risk="2")]) if f["Severity"] == "FAIL"]
     and not [f for f in cc.check([dict(base, Source_Text="Pin yếu", Source_Locale="vi-VN", Risk="2")]) if f["Severity"] == "FAIL"])
case("English words are not looked for in another language", [f["Code"] for f in cc.check([dict(base, Source_Text="Open", Source_Locale="nl-NL", Role="state")])] == [])

# ---- memory
E = lambda **k: dict({"Project": "garden", "Concept_ID": "SAVE", "Role": "button", "Channel": "web", "Locale": "fr-FR", "Source_Locale": "en-US", "Source_Revision": "r1", "Source_Text": "Save",
                      "Target": "Enregistrer", "Condition": "", "Approval_Level": "HUMAN_APPROVED", "Approved_By": "Lea"}, **k)
want = {"Key": "a", "Source_Text": "Save", "Source_Locale": "en-US", "Source_Revision": "r1", "Role": "button", "Channel": "web", "Concept_ID": "SAVE", "Condition": ""}
see = lambda entries, locale="fr-FR", s=want, terms=(): lm.find(entries, [s], "garden", locale, terms)[0][0]["Reuse"]
case("approved, same context", see([E()]) == "use")
case("checked by AI only", see([E(Approval_Level="AI_CHECKED")]) == "check again")
case("another source revision", see([E(Source_Revision="r0")]) == "check again")
case("same word, other role", see([E(Role="title")]) == "candidate")
case("France is no approval for Canada", see([E()], "fr-CA") == "candidate")
case("Simplified Chinese is nothing for Traditional", see([E(Locale="zh-Hans", Target="保存")], "zh-Hant") == "none")
case("another project is never read", lm.find([E(Project="harbour"), E(Project="")], [want], "garden", "fr-FR") == ([dict(Key="a", Locale="fr-FR", Reuse="none", Target="", Why="", From_Locale="", Approval_Level="", Similarity="")], 2))
case("another source language is not used", see([E(Source_Locale="de-DE")]) == "none")
case("a similar text is only a help", see([E(Source_Text="Save as")], s=dict(want, Source_Text="Save as…")) == "similar")
case("a rejected entry", see([E(Status="REJECTED")]) == "none")
case("an approved entry against a ban", see([E()], terms=[{"Term_Source": "Save", "Forbidden_Target": "enregistrer", "Term_Target": "sauvegarder"}]) == "conflict")
case("a ban that nobody approved is no conflict", see([E()], terms=[{"Term_Source": "Save", "Forbidden_Target": "enregistrer", "Term_Target": "sauvegarder", "Term_Status": "DRAFT"}]) == "use")
case("two approved entries that differ", see([E(), E(Target="Sauvegarder")]) == "conflict")
hits = lm.affected([E(), E(Source_Text="Cancel", Target="Annuler")], [{"Term_Source": "save", "Term_Target": "enregistrer"}], [{"Term_Source": "save", "Term_Target": "sauvegarder"}])
case("a changed term names the entries to check again", [e["Source_Text"] for e, _ in hits] == ["Save"])
hits = lm.affected([E()], [{"Term_Source": "save", "Term_Target": "enregistrer", "Definition": "keep on this device"}], [{"Term_Source": "save", "Term_Target": "enregistrer", "Definition": "keep in the account"}])
case("a term with another meaning touches texts whose word stays", len(hits) == 1)

# ---- contracts
REQ = {"contract": "localization-request/1", "project_id": "garden", "source_locale": "en-US", "source_revision": "r1", "target_locales": ["vi-VN", "de-DE"], "domain": "home",
       "strings": [{"string_id": "a", "source_text": "Save", "risk": "3", "context": {"role": "button", "screen": "Edit"}, "character_limit": 12},
                   {"string_id": "b", "source_text": "Delete {count} plants from Greenly?", "risk": "2", "placeholders": ["{count}"], "protected_terms": ["Greenly"],
                    "context": {"role": "message", "condition": "at least one is chosen"}, "domain_context": {"season": "winter"}, "extensions": {"team": "beds"}}]}
case("a request in order", lc.check(REQ) == ([], []), lc.check(REQ))
broken = lambda change: lc.check((lambda d: (change(d), d)[1])(copy.deepcopy(REQ)))[0]
for name, change, words in (("a missing field", lambda d: d.pop("source_locale"), "source_locale is missing"), ("a string twice", lambda d: d["strings"].append(dict(d["strings"][0])), "stands twice"),
                            ("no language", lambda d: d.update(target_locales=[]), "is empty"), ("a language in two ways", lambda d: d.update(target_locales=["zh-TW", "zh-Hant-TW"]), "two ways"),
                            ("the source as a target", lambda d: d["target_locales"].append("en-US"), "also a target"), ("a risk that does not exist", lambda d: d["strings"][0].update(risk="9"), "not one of"),
                            ("a declared variable that is not in the text", lambda d: d["strings"][0].update(placeholders=["{x}"]), "does not hold"),
                            ("a limit that is no number", lambda d: d["strings"][0].update(character_limit="12"), "no integer")):
    case("found: " + name, any(words in b for b in broken(change)), broken(change))
wrong("a contract of a later version", lambda: lc.check(dict(REQ, contract="localization-request/2")), "not the version")
wrong("no contract", lambda: lc.check({"strings": []}), "contract")
case("a field nobody knows is kept and named", lc.check(dict(REQ, budget=3)) == ([], ["budget: not known here, kept as it is"]))
case("facts of a field without its name", any("no field is named" in s for s in lc.check({k: v for k, v in REQ.items() if k != "domain"})[1]))
columns, table = lc.to_strings(REQ)
back = lc.to_request(table, "garden", "en-US", ["vi-VN", "de-DE"], domain="home")
case("request to table and back loses nothing", back == REQ, back)
DONE = [{"Key": "a", "Locale": "vi-VN", "Target": "Lưu", "Target_Status": "AI_CHECKED"}, {"Key": "b", "Locale": "vi-VN", "Target": "Xóa {count} cây khỏi Greenly?", "Target_Status": "AI_CHECKED"},
        {"Key": "a", "Locale": "de-DE", "Target": "Speichern", "Target_Status": "AI_CHECKED"}, {"Key": "b", "Locale": "de-DE", "Target": "", "Target_Status": "BLOCKED", "Review_Reason": "meaning open"}]
res = lc.to_result(REQ, DONE)
case("a result in order, counted for each language", lc.check(res)[0] == [] and res["count"] == {"vi-VN": {"translated": 2}, "de-DE": {"translated": 1, "blocked": 1}}, (lc.check(res), res["count"]))
case("a language check does not decide for the field", [r["domain_validation"] for r in res["results"]][:2] == ["not known", "required"])
case("request and result agree", lc.compare(REQ, res) == [])
case("a string that got lost", any("not in the result" in x for x in lc.compare(REQ, dict(res, results=res["results"][1:]))))
hurt = copy.deepcopy(res)
hurt["results"][1]["target_text"] = "Xóa cây khỏi Vườn?"
case("a lost variable and a lost name", sum(w in " ".join(lc.compare(REQ, hurt)) for w in ("Variables do not match", "protected term Greenly")) == 2, lc.compare(REQ, hurt))
case("a count that is not true", any("add up" in x for x in lc.check(dict(res, count={"vi-VN": {"translated": 9}}))[0]))
case("another project's result", "the project is another one" in lc.compare(REQ, dict(res, project_id="x")))
REPORT = {"contract": "translation-qa-report/1", "project_id": "garden", "checks": [{"name": "review", "locale": "vi-VN", "method": "not run", "state": "not run", "strings": 0}], "findings": []}
case("a check that did not run is not passed", any("did not run" in x for x in lc.check(dict(REPORT, checks=[dict(REPORT["checks"][0], state="passed")]))[0]) and lc.check(REPORT)[0] == [])
case("a finding where nobody looked", any("no check ran" in x for x in lc.check(dict(REPORT, findings=[{"string_id": "a", "locale": "vi-VN", "severity": "Minor", "category": "style", "evidence": "x"}]))[0]))
ran = dict(REPORT, checks=[dict(REPORT["checks"][0], method="person", state="passed", strings=1)])
found = lambda **more: dict({"string_id": "a", "locale": "vi-VN", "severity": "Minor", "category": "style", "evidence": "x"}, **more)
said = lambda *fs: " ".join(lc.check(dict(ran, findings=list(fs)))[0])
case("a report without the new fields of a finding is still read", said(found()) == "")
case("a finding can be a confirmed defect", said(found(finding_id="F1", confirmation="confirmed", decided_by="Invented Person", defect_id="D1"), found(finding_id="F2", defect_id="D1")) == "")
case("rejected needs a name and a reason", "without the name" in said(found(confirmation="rejected")) and "without the name" in said(found(confirmation="rejected", decided_by="Invented Person")))
case("one code for one finding, one cause for one defect", "stands twice" in said(found(finding_id="F1"), found(finding_id="F1")) and "laid on the source" in said(found(defect_id="D1"), found(defect_id="D1", category="source")))
case("numbers of a release that do not add up", lc.check({"contract": "localization-release/1", "project_id": "g", "locales": [{"locale": "vi", "strings": 3, "translated": 3, "missing": 1, "ai_checked": 0, "approved": 0, "open_critical": 0, "open_major": 0}]})[0] != [])

NEST = {"settings": {"title": "Settings", "v1.0": {"note": "New"}}, "tabs": ["Home", "More"], "max": 3}
flat = dict((k, v) for k, v in lc.flat(NEST))
case("nested keys", list(flat) == ["settings.title", "settings.v1\\.0.note", "tabs.[0]", "tabs.[1]", "max"], list(flat))
again, lost = lc.like(NEST, {k: v for k, v in flat.items() if isinstance(v, str)})
case("back into the same nesting", again == NEST and not lost)
again, lost = lc.like(NEST, {"settings.title": "Cài đặt"})
case("texts without a translation are left out of an object and named", again["settings"] == {"title": "Cài đặt", "v1.0": {}} and "tabs.[0]" in lost and again["max"] == 3, (again, lost))

# ---- the programs, with files
with tempfile.TemporaryDirectory() as tmp:
    here = os.getcwd()
    os.chdir(tmp)
    try:
        case("a project is made", quiet(lp.run, ["init", "p.json", "--id", "garden", "--source", "en-US", "--targets", "vi-VN,de-DE"])[0] == 0 and lp.load("p.json")["source_locale"] == "en-US")
        wrong("a second time it is not overwritten", lambda: lp.run(["init", "p.json", "--id", "x", "--source", "en"]), "exists already")
        wrong("no source language is taken for granted", lambda: lp.run(["init", "q.json", "--id", "x"]), "no language is taken for granted")
        pathlib.Path("rules.json").write_text('{"avoid": ["Sülze"]}', encoding="utf-8")
        case("rules from a file", quiet(lp.run, ["rules", "p.json", "German (Germany)", "rules.json"])[0] == 0 and lp.entry(lp.load("p.json"), "de-DE")["rules"] == {"avoid": ["Sülze"]})
        pathlib.Path("rules.json").write_text('{"call": "x"}', encoding="utf-8")
        wrong("a bad rule is not saved", lambda: lp.run(["rules", "p.json", "de-DE", "rules.json"]), "no rule")
        case("and the file is as before", lp.entry(lp.load("p.json"), "de-DE")["rules"] == {"avoid": ["Sülze"]})
        lc.write_table("strings.csv", *lc.to_strings(REQ))
        lc.write_table("t.csv", ["Key", "Locale", "Target", "Target_Status"], [{k: v for k, v in t.items() if k != "Review_Reason"} for t in DONE] + [{"Key": "a", "Locale": "", "Target": "Speichern", "Target_Status": ""}])
        code, text = quiet(qa.main, ["qa_check.py", "strings.csv", "t.csv", "--project", "p.json"])
        case("rows without a locale are named as not checked", "names a locale (1 of 5 rows)" in text, text)
        case("nothing is said about French", "fr-FR" not in open("qa_report.csv", encoding="utf-8-sig").read())
        lc.write_table("legacy.csv", ["Key", "FR"], [{"Key": "a", "FR": "Enregistrer"}])
        code, text = quiet(qa.main, ["qa_check.py", "strings.csv", "legacy.csv"])
        case("the older file with a column FR is still French", code == 0 and "fr-FR" in open("qa_report.csv", encoding="utf-8-sig").read())
        pathlib.Path("req.json").write_text(json.dumps(REQ), encoding="utf-8")
        case("check, table, result and comparison as programs", [quiet(lc.run, a)[0] for a in (["check", "req.json"], ["strings", "req.json", "--out", "s2.csv"], ["result", "req.json", "t2.csv", "--out", "res.json"], ["compare", "req.json", "res.json"])] == [0, 0, 0, 0]
             if lc.write_table("t2.csv", sorted({k for t in DONE for k in t}), DONE) is None else False)
        lc.write_table("f.csv", ["Key", "Target"], [{"Key": "001", "Target": "=HYPERLINK(1)"}])
        export_xlsx.build("f.xlsx", [("T", "f.csv")])
        sheet = zipfile.ZipFile("f.xlsx").read("xl/worksheets/sheet1.xml").decode()
        case("a formula in a text is a text in the workbook", "<f>" not in sheet and "=HYPERLINK(1)</t>" in sheet and ">001<" in sheet)
        pathlib.Path("twice.json").write_text('{"a": "x", "a": "y"}', encoding="utf-8")
        wrong("a table that is not there is said in one sentence", lambda: lp.read("no-such-file.csv"), "is not there")
        wrong("a resource file with a key twice", lambda: lc.read_json("twice.json"), "stands twice")
    finally:
        os.chdir(here)

# ---- found by a run in three languages
def told(source, target, locale, terms=()):
    return qa.fmt(qa.check_row({"Source_Text": source}, target, list(terms), locale=locale, source_locale="en"))


TB = [{"Term_Source": "Table", "Term_Target": "\u30c6\u30fc\u30d6\u30eb", "Forbidden_Target": "\u30ed\u30fc\u30f3"}]
case("a term is found in a language without spaces", told("Move to another table", "\u5225\u306e\u30c6\u30fc\u30d6\u30eb\u3078\u79fb\u52d5", "ja-JP", TB) == "")
case("a forbidden word inside of a longer katakana word is another word", "forbidden" not in told("Table clone", "\u30c6\u30fc\u30d6\u30eb\u306e\u30af\u30ed\u30fc\u30f3", "ja-JP", TB) and "forbidden" in told("Table loan", "\u30c6\u30fc\u30d6\u30eb\u306e\u30ed\u30fc\u30f3", "ja-JP", TB))
case("an inflected term is a question, a missing one a fault", told("With drivers", "Mit Treibern", "de-DE", [{"Term_Source": "drivers", "Term_Target": "Treiber"}]).startswith("WARN") and told("With drivers", "Mit Fahrern", "de-DE", [{"Term_Source": "drivers", "Term_Target": "Treiber"}]).startswith("FAIL"))
case("a number in words may become digits", told("Twice in 24 hours", "2 l\u1ea7n trong 24 gi\u1edd", "vi-VN").startswith("WARN") and told("Every 24 hours", "Alle 42 Stunden", "de-DE").startswith("FAIL"))
case("a sign may become words that say the same, and may not vanish", "relation" not in told("&lt; 5 km away", "Weniger als 5 km entfernt", "de-DE") and "FAIL:relation" in told("&lt; 5 km away", "5 km entfernt", "de-DE") and "FAIL:relation" in told("&lt; 5 km away", "Mehr als 5 km entfernt", "de-DE"))
case("midnight and a year may become digits, a wrong digit not", told("Closed at midnight", "0:00 Uhr geschlossen", "de-DE").startswith("WARN") and told("After a year", "Nach 1 Jahr", "de-DE").startswith("WARN") and told("After a year", "Nach 2 Jahren", "de-DE").startswith("FAIL"))
case("a date may be written in another way, another day not", told("03/04 is the last day", "Der 3. April ist der letzte Tag", "de-DE").startswith("WARN") and told("03/04 is the last day", "Der 5. April ist der letzte Tag", "de-DE").startswith("FAIL"))

case("a clock time in the form of the language, another hour not", all(not told("Open until 18:00", x, l).startswith("FAIL") and "FAIL" not in told("Open until 18:00", x, l) for x, l in (("Avoinna klo 18.00 asti", "fi"), ("Odprto do 18.00", "sl"), ("Ouvert jusqu\u2019\u00e0 18\u00a0h", "fr-CA"))) and "FAIL" in told("Open until 18:00", "Avoinna klo 19.00 asti", "fi") and "FAIL" in told("Open until 18:30", "Avoinna klo 18 asti", "fi"))

print("\n%d tests: %s" % (count, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
