#!/usr/bin/env python3
"""Tests of l10n_readers.py with invented readers: what stops a text, for which words, and what does not lift it."""
import contextlib, hashlib, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_readers as rd

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


def T(result="WRONG", reader="R1", version="r1", kind="translation", rnd="1", loc="de-DE", key="wipe", **more):
    return dict(Session="S" + rnd, Locale=loc, Reader=reader, Key=key, Version=version, Result=result, Kind=kind, Round=rnd, Read_As="photos stay", **more)


def X(rev="r1", status="APPROVED", loc="de-DE", key="wipe", target="Alles entfernen"):
    return dict(Key=key, Locale=loc, Target=target, Target_Revision=rev, Target_Status=status)


CTX = [dict(Key="wipe", Risk="1", Channel="app", Source_Text="Erase everything"), dict(Key="menu", Risk="3", Channel="app", Source_Text="Menu")]
right = lambda k, version="r2", rnd="2", **more: [T("RIGHT", "R%d" % i, version, "none", rnd, **more) for i in range(1, k + 1)]


def go(tests, texts=None, ctx=CTX):
    out, blockers, queue, checks, said = rd.gate(tests, texts or [X()], ctx)
    return {"status": out[0]["Target_Status"], "all": [x["Target_Status"] for x in out], "why": out[0].get("Review_Reason", ""), "blockers": blockers, "queue": queue, "checks": checks, "said": " ".join(said)}


def stops(f, *a):
    try:
        f(*a)
    except ValueError as err:
        return str(err)
    return ""


r = go([T(), T("RIGHT", "R2", kind="none"), T("RIGHT", "R3", kind="none")])
case("one reader of three who reads a text of risk 1 wrongly blocks it, also when it was approved", r["status"] == "BLOCKED" and "Was APPROVED" in r["why"], r)
b = r["blockers"][0]
case("the blocker names version, severity, owner, way back and what lifts it", (b["Target_Revision"], b["Severity"], b["Return_To"], b["Channel"]) == ("r1", "Critical", "xnm-translation", "app") and b["Owner"] and "later round" in b["Lifted_By"], b)
case("the state book gets a failed check for exactly these words", r["checks"][0]["Dimension"] == "Semantic QA" and r["checks"][0]["Verdict"] == "FAIL" and r["checks"][0]["Target"] == "Alles entfernen", r["checks"])
for kind, back in (("source", "xnm-context-builder"), ("term", "xnm-terminology-manager"), ("layout", "xnm-visual-qa"), ("market", "xnm-market-culture"), ("none", "xnm-translation-qa"), ("", "xnm-translation-qa")):
    r = go([T(kind=kind)])
    case("kind %s goes back to %s" % (kind or "not stated", back), r["status"] == "BLOCKED" and r["blockers"][0]["Return_To"] == back, r)
case("another test round on the same words does not lift it", go([T()] + right(5, "r1"))["status"] == "BLOCKED")
r = go([T()], [X("r2", "AI_CHECKED")])
case("new words without a new test wait and are not blocked", r["status"] == "PENDING_REVIEW" and not r["blockers"] and len(r["queue"]) == 1, r)
first = [T(), T("RIGHT", "R2", kind="none"), T("RIGHT", "R3", kind="none")]
case("new words with fewer readers than before still wait", go(first + right(2), [X("r2", "AI_CHECKED")])["status"] == "PENDING_REVIEW")
case("new words that as many readers read rightly pass, and the status stays as it was", go(first + right(3), [X("r2", "AI_CHECKED")])["status"] == "AI_CHECKED")
case("a status is never raised", (lambda r: r["status"] == "BLOCKED" and "no longer stand in the way" in r["said"])(go(first + right(3), [X("r2", "BLOCKED")])))
case("a new misreading in the later round blocks the new words", go(first + right(3) + [T("WRONG", "R4", "r2", rnd="2")], [X("r2", "AI_CHECKED")])["status"] == "BLOCKED")
r = go([T(version="")])
case("a misreading without a version still stops, and says so", r["status"] == "BLOCKED" and "not shown" in r["why"], r)
nobody = lambda r: "1 texts of Risk 1 were read by no reader in their present words" in r["said"] and "wipe de-DE" in r["said"] and r["status"] == "APPROVED"
case("a RIGHT without a version is no proof for the present words", nobody(go(right(5, ""))), go(right(5, "")))
case("nor is a RIGHT on an earlier version", nobody(go(right(5, "r0"))), go(right(5, "r0")))
case("a RIGHT on the present words is", go(right(1, "r1"))["said"] == "", go(right(1, "r1")))
case("a later round without a version lifts nothing", go([T()] + right(5, ""), [X("r2", "AI_CHECKED")])["status"] == "PENDING_REVIEW")
case("a text nobody found was not read", "read by no reader" in go([T("NOT_FOUND")])["said"])
sha = hashlib.sha256("Alles entfernen".encode()).hexdigest()[:16]
case("words are also known by their fingerprint", go([T(version=sha)], [X("")])["status"] == "BLOCKED" and "not shown" not in go([T(version=sha)], [X("")])["why"])
case("the fingerprint of other words is known as another version", go([T(version="0" * 16)], [X("")])["status"] == "PENDING_REVIEW" and go([T(version="0" * 16)] + right(1, sha), [X("", "AI_CHECKED")])["status"] == "AI_CHECKED")
case("a screen that was changed lifts a fault of layout with the same words", go([T(kind="layout", Place_Version="s1")] + right(1, "r1", Place_Version="s2"))["status"] == "APPROVED")
case("the same screen does not", go([T(kind="layout", Place_Version="s1")] + right(1, "r1", Place_Version="s1"))["status"] == "BLOCKED")
r = go([T(kind="reader")])
case("a reader is not left out without a name and a reason", r["status"] == "BLOCKED" and "Excluded_By" in r["said"], r)
case("with both the reader is left out", go([T(kind="reader", Excluded_By="Invented Person", Why_Excluded="does not read German")])["status"] == "APPROVED")
r = go([T(kind="source")], [X(), X(loc="vi-VN"), X(loc="ja-JP", status="DRAFT")])
case("an unclear source makes the other languages wait", r["all"] == ["BLOCKED", "PENDING_REVIEW", "DRAFT"], r["all"])
case("a test says nothing about another language otherwise", go([T()], [X(), X(loc="de-AT")])["all"] == ["BLOCKED", "APPROVED"])
r = go([T("PARTLY")])
case("half understood on risk 1 waits for a person", r["status"] == "PENDING_REVIEW" and not r["blockers"], r)
case("a stop outweighs a half", go([T("PARTLY", "R2"), T()])["status"] == "BLOCKED" and go([T(), T("PARTLY", "R2")])["status"] == "BLOCKED")
r = go([T("NOT_FOUND")])
case("not found goes to design and changes no status", r["status"] == "APPROVED" and r["queue"][0]["Return_To"] == "xnm-visual-qa", r)
low = lambda *t: go(list(t), [X(key="menu")])
case("risk 3: one reader is a note", low(T(key="menu"))["status"] == "APPROVED")
case("risk 3: two readers wait for a decision", low(T(key="menu"), T(key="menu", reader="R2"))["status"] == "PENDING_REVIEW")
case("no risk named counts as the highest", go([T()], ctx=())["status"] == "BLOCKED")
case("an unknown result stops", "none of" in stops(go, [T("OK")]))
case("a tested text that is not there stops", "not in the translations" in stops(go, [T(key="gone")]))
case("texts of risk 1 nobody read are counted", "read by no reader" in go([T(key="menu")], [X(), X(key="menu")])["said"])

rd.put(TMP / "t.csv", [T()], list(T()))
rd.put(TMP / "x.csv", [X()], list(X()))
rd.put(TMP / "c.csv", CTX, list(CTX[0]))
out = io.StringIO()
with contextlib.redirect_stdout(out):
    code = rd.main(["gate", str(TMP / "t.csv"), str(TMP / "x.csv"), "--context", str(TMP / "c.csv"), "--out", str(TMP / "g")])
    again = rd.main(["gate", str(TMP / "t.csv"), str(TMP / "x.csv"), "--out", str(TMP / "g")])
case("four files, exit code 1, the original untouched", code == 1 and rd.rows_of(TMP / "g/translations.csv")[0]["Target_Status"] == "BLOCKED" and rd.rows_of(TMP / "x.csv")[0]["Target_Status"] == "APPROVED" and all((TMP / "g" / f).is_file() for f in ("blockers.csv", "review_queue.csv", "checks.csv")), out.getvalue())
case("a folder is not replaced", again == 2)
import l10n_state as ls
import l10n_files as lf
case("a blocked text is not among those that are delivered", "BLOCKED" not in lf.READY)
case("the check it breaks is known to the state book", all(g[2] in ls.DIMS for g in rd.GOES_TO.values()))

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
