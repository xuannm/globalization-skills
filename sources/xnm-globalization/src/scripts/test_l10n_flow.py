#!/usr/bin/env python3
"""Tests of l10n_flow.py: relations and where they come from, what is a contradiction, and what is a variation with a reason."""
import contextlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_flow as lf

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:700])


s = lambda k, text, role="button", **m: dict(Key=k, Source_Text=text, Role=role, **m)
t = lambda loc="de-DE", **m: [dict(Key=k.replace("_", "."), Locale=loc, Target=v) for k, v in m.items()]
PUMP = [s("pump.start", "Start pump", Feature="Pump", Step="1"), s("pump.running", "Pump is running", "status", Feature="Pump", Step="2"), s("pump.pause", "Pause pump", Feature="Pump", Step="3"), s("pump.resume", "Resume pump", Feature="Pump", Step="4"),
        s("pump.stop", "Stop pump", Feature="Pump", Step="5"), s("pump.stopped", "Pump stopped", "message", Feature="Pump", Step="6")]
GOOD = t(pump_start="Pumpe starten", pump_running="Pumpe läuft", pump_pause="Pumpe anhalten", pump_resume="Pumpe weiterlaufen lassen", pump_stop="Pumpe ausschalten", pump_stopped="Pumpe ausgeschaltet")


def look(strings, done, given=(), terms=(), exc=()):
    return lf.review(strings, done, lf.relate(strings, given), terms, exc)


R = lambda k, a, b, **m: dict(Relation=k, From_ID=a, To_ID=b, _at="Relations!2", **m)
T = lambda src, target, **m: dict(Source=src, Target=target, Locale="de-DE", _at="Terms!2", **m)

# ---- relations
r = lf.relate(PUMP)
case("the order of a flow is known from feature and step", [(x["From_ID"], x["To_ID"]) for x in r if x["Relation"] == "sequence"][:2] == [("pump.start", "pump.running"), ("pump.running", "pump.pause")], r)
plain = [{k: v for k, v in x.items() if k not in ("Step", "Feature")} for x in PUMP]
r = {(x["Relation"], x["From_ID"], x["To_ID"]): x for x in lf.relate(plain)}
case("start and stop, pause and resume are guessed from words, and marked so", ("opposite", "pump.start", "pump.stop") in r and ("opposite", "pump.pause", "pump.resume") in r and all(x["Certain"] == "no" for x in r.values()), list(r))
case("stop and stopped: action and result", ("action-result", "pump.stop", "pump.stopped") in r, list(r))
case("Leads_To of the design makes a sure relation", lf.relate([s("a", "Send", Leads_To="b"), s("b", "On its way", "message")])[0]["Certain"] == "yes")
case("a relation of the project goes before a guess", [x["Relation"] for x in lf.relate(plain, [R("sequence", "pump.start", "pump.stop")]) if {x["From_ID"], x["To_ID"]} == {"pump.start", "pump.stop"}] == ["sequence"])
case("codes that do not exist make no relation", not lf.relate([s("a", "Send")], [R("sequence", "a", "zz")]))
case("on and off need the same object", not lf.relate([s("x.a", "Lamp on"), s("x.b", "Fan off")]))
case("one concept", lf.relate([s("a", "Loan", Concept_ID="C1"), s("b", "Your loan", Concept_ID="C1")])[0]["Relation"] == "same-concept")
case("texts of other screens and codes are not paired", not lf.relate([s("x.save", "Save", Screen="A"), s("y.saved", "Saved", "message", Screen="B")]))
case("short and long form", lf.relate([s("a", "Belt", Short_For="b"), s("b", "Fasten the belt")])[0]["Relation"] == "short-long")

# ---- contradictions
f = look(PUMP, GOOD)
case("a flow that holds together is quiet", not f, f)
f = look(PUMP, [dict(x, Target="Pumpe ausschalten") if x["Key"] == "pump.stopped" else x for x in GOOD])
case("command and result say the same", f and f[0]["Severity"] == "Major" and "told apart" in f[0]["Expected"] or f and "steps differ" in f[0]["Expected"], f)
f = look(plain, [dict(x, Target="Pumpe schalten") if x["Key"] in ("pump.start", "pump.stop") else x for x in GOOD])
case("opposite actions with one translation are critical", f and f[0]["Severity"] == "Critical" and f[0]["Relation"] == "opposite", f)
two = [s("a.save", "Save", Screen="A"), s("b.save", "Save", Screen="B"), s("c.save", "Save", Screen="C")]
f = look(two, t(a_save="Speichern", b_save="Speichern", c_save="Sichern"))
case("one button, two translations, the usual one is proposed", f[0]["Verdict"] == "INCONSISTENT" and "Speichern" in f[0]["Proposal"], f)
f = look([s("a", "Open"), s("b", "Open", "status")], t(a="Öffnen", b="Geöffnet"))
case("button and state of one word are a variation with its reason", f[0]["Verdict"] == "VARIATION" and "another part" in f[0]["Justification"], f)
f = look([s("a", "Charge", Concept_ID="C1"), s("b", "Charge", Concept_ID="C2")], t(a="Laden", b="Gebühr"))
case("two concepts behind one word", f[0]["Verdict"] == "VARIATION" and f[0]["Justification"] == "two concepts", f)
f = look([s("a", "Fee", "label", Concept_ID="C1"), s("b", "Load", "label", Concept_ID="C2")], t(a="Laden", b="Laden"))
case("one translation for two concepts", f and f[0]["Severity"] == "Major" and "C1 and C2" in f[0]["Difference"], f)
f = look([s("a", "Tyre pressure low", "alert", Display="cluster"), s("b", "Tyre pressure low", "alert", Display="voice")], t(a="Reifendruck niedrig", b="Der Reifendruck ist zu niedrig"))
case("the same message on a display and by voice may differ", f[0]["Verdict"] == "LOOK" or f[0]["Verdict"] == "VARIATION", f)
f = look([s("a", "Stop in 300 m", "alert", Display="cluster", Short_For="b"), s("b", "Please stop in 300 m, the pressure is low", "alert", Display="centre")], t(a="Halt in 300 m", b="Bitte in 200 m anhalten, der Druck ist niedrig"))
case("other values on two displays are critical", f and f[0]["Severity"] == "Critical" and "300" in f[0]["Difference"], f)
f = look([s("a", "Stop in 300 m", "alert", Display="cluster", Short_For="b"), s("b", "Please stop in 300 m, the pressure is low", "alert", Display="centre")], t(a="Halt in 300 m", b="Bitte in 300 m anhalten, der Druck ist niedrig"))
case("short and long with the same values are quiet", not f, f)
loan = [s("a", "New loan"), s("b", "Your loan ends today", "message"), s("c", "Loan is over", "message")]
f = look(loan, t(a="Neue Ausleihe", b="Deine Ausleihe endet heute", c="Der Kredit ist vorbei"), terms=[T("loan", "Ausleihe", Concept_ID="C7", Locked="yes")])
case("another word for a term of the project", f and f[0]["Severity"] == "Major" and f[0]["Related_Strings"] == "c" and f[0]["Concept"] == "C7", f)
case("an accepted second word is fine", not look(loan, t(a="Neue Ausleihe", b="Deine Ausleihe endet heute", c="Die Leihe ist vorbei"), terms=[T("loan", "Ausleihe", Alternatives="Leihe")]))
case("a term for another context does not count", not look(loan, t(a="Neue Ausleihe", b="Deine Ausleihe endet heute", c="Der Kredit ist vorbei"), terms=[T("loan", "Ausleihe", Context="bank")]))
f = look([s("a", "Check your data", "message"), s("b", "Is your bag packed?", "message"), s("c", "Your turn", "message")], t(a="Bitte prüfen Sie Ihre Daten", b="Ist deine Tasche gepackt?", c="Du bist dran"))
case("the form of address changes between screens", f and f[0]["Relation"] == "form of address" and f[0]["Related_Strings"] == "a", f)
f = look([s("a", "Save changes"), s("b", "Delete file"), s("c", "Copy link")], [dict(Key=k, Locale="es-ES", Target=v) for k, v in dict(a="Guardar cambios", b="Eliminar archivo", c="Copiar Enlace").items()])
case("capitals of one button differ", f and f[0]["Relation"] == "capitals" and f[0]["Related_Strings"] == "c", f)
f = look([s("a", "Save"), s("b", "Delete")], t(a="Speichern", b="Löschen."))
case("a full stop on one button", f and f[0]["Relation"] == "full stop", f)
case("a full stop in a message is fine", not look([s("a", "Saved", "message"), s("b", "Delete")], t(a="Gespeichert.", b="Löschen")))
f = look(two[:2], t(a_save="Speichern", b_save="Sichern"), exc=[dict(String_ID="b.save", Locale="de-DE", Reason="fixed by the old device", _at="Relations!9")])
case("a noted exception is named and counts as none", f[0]["Verdict"] == "VARIATION" and "old device" in f[0]["Justification"], f)
f = look(two[:2], t("de-DE", a_save="Speichern", b_save="Speichern") + t("de-CH", a_save="Speichern", b_save="Sichern"))
case("languages are not compared with each other", {x["Locale"] for x in f} == {"de-CH"}, f)
case("a text without translation is no contradiction", not look(PUMP, GOOD[:2]))
f = look([s("a", "Charging", "status"), s("b", "Charge")], [dict(Key="a", Locale="ja-JP", Target="充電"), dict(Key="b", Locale="ja-JP", Target="充電")], [R("command-state", "b", "a")])
case("the same in a language without capitals", f and f[0]["Relation"] == "command-state", f)
f = look([s("a", "Try again"), s("b", "No connection", "error")], t(a="Erneut versuchen", b="Keine Verbindung"), [R("error-recovery", "b", "a")])
case("an error with its way on is quiet", not f, f)

# ---- order and files
case("a flow is put in order, a circle does not hang", lf.flows(PUMP, lf.relate(PUMP))[0] == [x["Key"] for x in PUMP] and len(lf.flows(PUMP[:2], [R("sequence", "pump.start", "pump.running"), R("sequence", "pump.running", "pump.start")])[0]) == 2)
heads = ["Key", "Source_Text", "Role", "Feature", "Step", "Screen"]
lf.put(TMP / "s.csv", PUMP, heads)
lf.put(TMP / "t.csv", [dict(x, Target="Pumpe ausschalten") if x["Key"] == "pump.stopped" else x for x in GOOD], ["Key", "Locale", "Target"])
lf.pb.write_book(TMP / "P.xlsx", [{"name": "Relations", "head": 1, "rows": [["Relation", "From ID", "To ID", "Feature", "Concept ID"], ["action-result", "pump.stop", "pump.stopped", "Pump", "C-9"]]}])
with contextlib.redirect_stdout(io.StringIO()) as say:
    a = lf.main(["relate", str(TMP / "s.csv"), "--project", str(TMP / "P.xlsx"), "--out", str(TMP / "r.csv")])
    b = lf.main(["review", str(TMP / "s.csv"), str(TMP / "t.csv"), "--project", str(TMP / "P.xlsx"), "--out", str(TMP / "c.csv")])
    c = lf.main(["pack", str(TMP / "s.csv"), str(TMP / "t.csv"), "--locale", "de-DE", "--out", str(TMP / "flow")])
rel, rep = lf.rows_of(TMP / "r.csv"), lf.rows_of(TMP / "c.csv")
case("the sheet Relations is read", any(x["Known_By"].startswith("relations Relations!2") and x["Concept_ID"] == "C-9" for x in rel), rel)
case("the report has every column of a finding, the run says there is one", (a, b, c) == (0, 1, 0) and set(rep[0]) == set(lf.REPORT) and rep[0]["Concept"] == "C-9", (a, b, c, rep[:1]))
i = lf.rows_of(TMP / "flow/input.csv")
case("a session gets the flow in order, with its task", [x["Key"] for x in i] == [x["Key"] for x in PUMP] and "do not ask for equal wording" in (TMP / "flow/task.md").read_text() and i[5]["Relation"], i)
lf.put(TMP / "e.csv", [dict(Severity="=1+1")], ["Severity"])
case("no formula reaches a table", not (TMP / "e.csv").read_text("utf-8-sig").splitlines()[1].startswith("="))
with contextlib.redirect_stdout(io.StringIO()):
    case("a folder is not written twice", lf.main(["pack", str(TMP / "s.csv"), str(TMP / "t.csv"), "--locale", "de-DE", "--out", str(TMP / "flow")]) == 2)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
