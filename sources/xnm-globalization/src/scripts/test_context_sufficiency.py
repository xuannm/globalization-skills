#!/usr/bin/env python3
"""Tests of context_sufficiency.py with invented texts: nothing waits without need, and nothing is let through in silence."""
import contextlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import context_check as cc
import context_sufficiency as cs

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:600])


def R(key="a", text="Save your changes", **k):
    return dict({"Key": key, "Source_Text": text, "Source_Locale": "en", "Role": "button", "Risk": "3", "Context_Status": "READY", "Question": "", "Notes": ""}, **k)


gap = lambda rows, g: next((x for x in rows if x["Missing"] == g), {})
out = lambda r, **k: cs.look([r], ["vi-VN"], **k)
case("no design and no specification hold nothing by themselves", {x["Outcome"] for x in out(R())} == {"SUFFICIENT"}, out(R()))
off = R("b", "Off", Role="", Context_Status="HOLD", Question="button or state?")
case("one word with two uses is compared", gap(out(off), "place")["Outcome"] == "COMPARE", out(off))
T = lambda **k: dict({"Term_Source": "Off", "Term_Target": "Tắt", "Term_Status": "APPROVED", "Locale": "vi-VN", "Role": ""}, **k)
case("an approved term for the whole text settles the place", gap(out(off, terms=[T()]), "place")["Outcome"] == "SUFFICIENT")
case("a term nobody approved does not", gap(out(off, terms=[T(Term_Status="DRAFT")]), "place")["Outcome"] == "COMPARE")
case("nor a term for one role when the role is unknown", gap(out(off, terms=[T(Role="button")]), "place")["Outcome"] == "COMPARE")
case("nor two different terms", gap(out(off, terms=[T(), T(Term_Target="Đang tắt")]), "place")["Outcome"] == "COMPARE")
case("nor a term of another language", gap(out(off, terms=[T(Locale="de-DE")]), "place")["Outcome"] == "COMPARE")
seen = out(off, approved=[{"Key": "b", "Locale": "de-DE", "Target": "Aus", "Target_Status": "APPROVED"}, {"Key": "b", "Locale": "fr-FR", "Target": "Éteint", "Target_Status": "DRAFT"}])
case("an approved text in another language is shown as evidence, a draft is not", "Aus" in gap(seen, "place")["Known"] and "Éteint" not in gap(seen, "place")["Known"], seen)
risky = R("c", "You will be charged {amount} today.", Risk="1", Role="message")
case("risk 1 is looked at and not held", {x["Outcome"] for x in out(risky)} == {"COMPARE"}, out(risky))
case("missing room never holds words", gap(out(R(Max_Chars="")), "room")["Outcome"] == "SUFFICIENT")
case("a source without known signs is read", {x["Outcome"] for x in out(R(text="Änderungen speichern", Source_Locale="de-DE"))} == {"COMPARE"})
case("out of scope stays out", out(R(Context_Status="OUT_OF_SCOPE")) == [])


def fill(rows, **k):
    return [dict(x, **(k if x["Outcome"] == "COMPARE" else {})) for x in rows]


same = dict(Reading_A="button", Target_A="Lưu", Reading_B="menu", Target_B="lưu ", Compared_By="session 2")
other = dict(Reading_A="button", Target_A="Tắt", Reading_B="state", Target_B="Đang tắt", Compared_By="session 2")
go = lambda r, rows: cs.apply([r], rows)
done, rows, faults = go(off, fill(out(off), **same))
case("the same words lift the hold and keep the question as a note", done[0]["Context_Status"] == "READY" and "button or state?" in done[0]["Notes"] and not done[0]["Question"] and not faults, done)
done, rows, faults = go(off, fill(out(off), **dict(other, Question="PWR-2: button (Tắt) or state (Đang tắt)?")))
case("other words keep it, with one question", done[0]["Context_Status"] == "HOLD" and done[0]["Question"].count("PWR-2") == 1 and done[0]["Sufficiency"] == "INSUFFICIENT", done)
case("a hold without a question is a fault", len(go(off, fill(out(off), **other))[2]) >= 1)
known = out(off, approved=[{"Key": "b", "Locale": "de-DE", "Target": "Ist aus", "Target_Status": "APPROVED"}])
case("a reading ruled out by an approved text is enough", go(off, fill(known, **dict(other, Ruled_Out_By="REFERENCE de-DE says it is off")))[0][0]["Context_Status"] == "READY")
case("an approved text that is not there proves nothing", go(off, fill(out(off), **dict(other, Ruled_Out_By="REFERENCE de-DE says it is off")))[0][0]["Context_Status"] == "HOLD")
case("probably is no proof", go(off, fill(out(off), **dict(other, Ruled_Out_By="probably a state")))[2] != [])
case("nobody named, nothing decided", go(off, fill(out(off), **dict(same, Compared_By="")))[0][0]["Context_Status"] == "HOLD")
done = go(risky, fill(out(risky), Target_A="Hôm nay bạn sẽ bị trừ {amount}.", Reading_A="payment", Reading_B="none", Compared_By="session 2"))[0]
case("risk 1 goes on after a second reading was looked for, and stays risk 1", done[0]["Sufficiency"] == "SUFFICIENT" and done[0]["Risk"] == "1", done)
case("what was not compared is not called enough", go(risky, out(risky))[0][0]["Sufficiency"] == "NOT_COMPARED")
case("a text on hold is not freed by its silence", go(off, out(off))[0][0]["Context_Status"] == "HOLD")
two = fill(cs.look([off], ["vi-VN", "de-DE"]), **dict(other, Question="which?"))
two = [dict(x, **same) if x["Locale"] == "de-DE" and x["Outcome"] == "COMPARE" else x for x in two]
case("one language in which the words differ is enough to ask", go(off, two)[0][0]["Context_Status"] == "HOLD")
audit = lambda **k: {x["Code"] for x in cc.check([dict(risky, **k)])}
case("the audit no longer asks for evidence that changes nothing", "evidence" in audit() and "evidence" not in audit(Sufficiency="SUFFICIENT", Sufficiency_Why="place: no second reading"))
case("a bare word does not silence the audit", "evidence" in audit(Sufficiency="SUFFICIENT"))


def run(*args):
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = cs.main([str(x) for x in args])
    return code, said.getvalue()


cs.put(TMP / "c.csv", [R(), off], list(R()))
code, said = run("look", TMP / "c.csv", "--locales", "vi-VN", "--out", TMP / "s.csv")
case("look says what is left to compare", code == 1 and "in 1 texts" in said, said)
case("look needs a language", run("look", TMP / "c.csv", "--out", TMP / "x.csv")[0] == 2)
cs.put(TMP / "s.csv", fill(cs.rows_of(TMP / "s.csv"), **same), cs.HEAD)
code, said = run("apply", TMP / "c.csv", TMP / "s.csv", "--out", TMP / "d.csv")
case("apply counts before and now", code == 0 and "1 before, 0 now" in said, said)
gaps = R("e", "Open", Role="", Screen="", Condition="", Max_Chars="")
cs.put(TMP / "round1.csv", [gaps], list(gaps))
run("look", TMP / "round1.csv", "--locales", "vi-VN", "--out", TMP / "s1.csv")
run("apply", TMP / "round1.csv", TMP / "s1.csv", "--out", TMP / "round2.csv")
found = lambda name: [x["Missing"] for x in cs.look(cs.rows_of(TMP / name), ["vi-VN"])]
case("what is missing in the first round is still missing in the second", found("round2.csv") == cs.missing(gaps) == ["place", "behaviour", "room"], found("round2.csv"))
case("an empty cell is written empty", "'" not in (TMP / "round2.csv").read_text(encoding="utf-8-sig"))
(TMP / "old.csv").write_text("Key,Source_Text,Source_Locale,Role,Screen,Condition,Max_Chars\ne,Open,en,','," + "','\n", encoding="utf-8")
case("a lone apostrophe in a file from before is an empty cell", found("old.csv") == ["place", "behaviour", "room"], found("old.csv"))
cs.put(TMP / "f.csv", [R("f", "=1+1")], list(R()))
case("a text is still never a formula", cs.rows_of(TMP / "f.csv")[0]["Source_Text"] == "'=1+1")
shutil.rmtree(TMP)
print("\n%s: %d of %d" % ("ALL PASSED" if not bad else "%d FAILED" % bad, n - bad, n))
sys.exit(1 if bad else 0)
