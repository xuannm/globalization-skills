#!/usr/bin/env python3
"""Tests of l10n_quality.py with invented models and findings: what a project can set, what it cannot, and how the points come about."""
import contextlib, copy, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_quality as lq
import l10n_rounds as lr

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


def M(**more):
    return dict({"model": "quality-model/1", "name": "Shop", "version": "1", "unit": "texts", "per": 100, "limit": 10, "pass_mark": 90, "least": 0, "points": {"Critical": 25, "Major": 5, "Minor": 1}}, **more)


def texts(count=100, loc="de-DE", **more):
    return [dict({"Key": "t%d" % i, "Locale": loc, "Source_Text": "Save your changes", "Source_Locale": "en-US", "Risk": "3", "Role": "label"}, **more) for i in range(count)]


def F(key="t0", sev="Minor", cat="fluency/grammar", loc="de-DE", **more):
    return dict({"Key": key, "Locale": loc, "Severity": sev, "Category": cat, "Evidence_Target": "x " + key, "Answer": "accepted"}, **more)


def one(model, found, read=None, every=()):
    return lq.score(model, read or texts(), found, every)[0][0]


def stops(f, *a):
    try:
        f(*a)
    except ValueError as err:
        return str(err)
    return ""


has = lambda model, words: any(words in b for b in lq.faults(model))

# ---- the model
case("every model that ships can be used", all(not lq.faults({"model": "quality-model/1", "name": "x", "version": "1", **{k: v for k, v in m.items()}}) for m in lq.shipped().values()))
case("the kinds are the ones of the rounds", {g: " ".join(k) for g, k in lq.KINDS.items()} == lr.CATEGORIES)
case("a field nobody knows is refused", has(M(limits=5), "not known") and has(M(categories={"style": {"wieght": 2}}), "not known"))
case("a group nobody knows is refused", has(M(categories={"beauty": {"weight": 2}}), "not known"))
case("severities keep their order", has(M(points={"Critical": 5, "Major": 5, "Minor": 1}), "weigh more") and has(M(scopes=[{"name": "a", "where": {"Risk": ["3"]}, "points": {"Minor": 6}}]), "weigh more"))
case("a preference cannot get points", has(M(points={"Critical": 25, "Major": 5, "Minor": 1, "Preference": 1}), "counts as nothing"))
case("a Critical cannot be allowed", has(M(caps={"Critical": 1}), "always fails"))
case("meaning cannot be switched off, style can", has(M(categories={"accuracy": {"weight": 0}}), "above 0") and not lq.faults(M(categories={"style": {"weight": 0}})))
case("faults of the source cannot be laid on the translation", has(M(categories={"source": {"weight": 1}}), "owner"))
case("a kind of the project says what it means", has(M(categories={"style": {"kinds": {"too-stiff": {"weight": 2}}}}), "means") and not lq.faults(M(categories={"style": {"kinds": {"too-stiff": {"weight": 2, "means": "sounds like an office"}}}})))
case("a rule can only raise", has(M(rules=[{"name": "r", "category": "style", "at_most": "Minor"}]), "not known") and has(M(rules=[{"name": "r", "category": "style"}]), "never lower"))
case("a scope that is never reached is found", has(M(scopes=[{"name": "a", "where": {"Risk": ["1", "2"]}}, {"name": "b", "where": {"Risk": ["1"], "Role": ["button"]}}]), "never reached"))
case("the narrower scope first is fine", not lq.faults(M(scopes=[{"name": "b", "where": {"Risk": ["1"], "Role": ["button"]}}, {"name": "a", "where": {"Risk": ["1", "2"]}}])))
case("the fingerprint follows the numbers and not the name of who decided", lq.sha(M()) == lq.sha(M(decided_by="Invented Person")) != lq.sha(M(limit=11)))

# ---- categories
case("words of the review table find their group", [lq.place(c, {})[0] for c in ("meaning", "role", "urgency", "format", "grammar", "Accuracy: negation", "fit")] == ["accuracy", "interface", "domain", "technical", "fluency", "accuracy", "interface"])
case("\"sounds translated\" is a matter of fluency", lq.place("sounds translated", {}) == ("fluency", "unnatural"))
case("a word that could be two things is not guessed", lq.place("state", {})[0] is None)
x = one(M(categories={"style": {"weight": 3}}), [F(cat="nonsense")])
case("an unknown kind counts like the heaviest group", x["Points"] == "3", x)

# ---- points
x = one(M(), [F("t0", "Major"), F("t1")])
case("points, for 100 texts, against the limit", (x["Points"], x["Points_Per"], x["Score"], x["Result"]) == ("6", "6.0", "94.0", "PASS"), x)
case("at the limit it passes, above it does not", one(M(), [F("t0", "Major"), F("t1", "Major")])["Result"] == "PASS" and one(M(), [F("t0", "Major"), F("t1", "Major"), F("t2")])["Result"] == "FAIL")
case("the score at the limit is the mark that is needed", one(M(), [F("t0", "Major"), F("t1", "Major")])["Score"] == "90.0")
paper = M(limit=20, pass_mark=85, least=0)
case("the worked example of the published model comes out: 15.6 points, limit 20, mark 85, score 88.3", one(dict(paper, points={"Critical": 25, "Major": 5, "Minor": 1.56}), [F("t%d" % i) for i in range(10)])["Score"] == "88.3")
weights = M(categories={"terminology": {"weight": 2, "kinds": {"inconsistent": {"weight": 1.5}}, "points": {"Minor": 2}}})
case("group, kind and points of a group multiply", one(weights, [F(cat="terminology/inconsistent")])["Points"] == "6" and one(weights, [F(cat="terminology/forbidden")])["Points"] == "4")
case("one Critical fails, however long the text", one(M(limit=100), [F(sev="Critical", cat="accuracy")], texts(5000))["Result"] == "FAIL")
case("a light group does not make a Critical lighter", one(M(categories={"style": {"weight": 0}}), [F(sev="Critical", cat="style")])["Points"] == "25")
case("a cap on Major holds beside the points", "allowed 0" in one(M(caps={"Major": 0}), [F(sev="Major")])["Why"])
case("a Suggestion counts as nothing", (lambda x: (x["Points"], x["Preference"], x["Gate"]))(one(M(), [F(sev="Suggestion")])) == ("0", 1, "CLEAR"))
x = one(M(), [F(sev="Major", cat="source")])
case("a fault of the source is listed, not counted, and still closes the gate", (x["Points"], x["Source_Faults"], x["Result"], x["Gate"]) == ("0", 1, "PASS", "OPEN"), x)

# ---- the gate
x = one(M(limit=50), [F(sev="Major")])
case("a good score does not open the gate", (x["Result"], x["Gate"]) == ("PASS", "OPEN"), x)
case("nor does a weight of nothing", one(M(categories={"style": {"weight": 0}}), [F(sev="Major", cat="style")])["Gate"] == "OPEN")
x = one(M(limit=2), [F(sev="Major", State="resolved")])
case("a repaired fault clears the gate and still counts for the delivery", (x["Result"], x["Gate"]) == ("FAIL", "CLEAR"), x)
case("corrected and not checked again is open", one(M(), [F(sev="Major", State="corrected, not checked again")])["Gate"] == "OPEN")

# ---- rules and scopes
neg = M(rules=[{"name": "neg", "category": "accuracy/negation", "at_least": "Critical", "why": "people do it"}])
x, f = lq.score(neg, texts(Risk="1"), [F(cat="accuracy/negation")])
case("a rule raises what is counted, and Severity stays what the reviewer said", x[0]["Critical"] == 1 and (f[0]["Severity"], f[0]["Counted_Severity"]) == ("Minor", "Critical") and "people do it" in f[0]["Note"], f)
case("what the rule raised closes the gate", x[0]["Gate"] == "OPEN")
case("the same fault is as severe at every risk, place and language", {(r["Severity"], r["Counted_Severity"]) for t in (texts(Risk="1"), texts(Risk="3"), texts(Role="warning"), texts(loc="ja-JP")) for r in lq.score(neg, t, [F(cat="accuracy/negation", loc=t[0]["Locale"])])[1]} == {("Minor", "Critical")})
case("it holds only for its kind", one(neg, [F(cat="accuracy/omission")])["Critical"] == 0)
again = lq.score(neg, texts(), f)[1][0]
case("counting a counted table again changes nothing", (again["Severity"], again["Counted_Severity"], again["Points"]) == ("Minor", "Critical", f[0]["Points"]), again)
old = [F(sev="Critical", cat="style/tone", Said_Severity="Minor")]
case("a table of an earlier version gives back what the reviewer said, each time it is read", [(r["Severity"], r["Counted_Severity"]) for _ in "ab" for r in lq.score(neg, texts(), old)[1]] == [("Minor", "Minor")] * 2)
by_place = M(rules=[{"name": "r", "category": "accuracy/negation", "where": {"Risk": ["1"]}, "at_least": "Critical"}])
case("a rule for a place, a risk or a language is refused, with the way out", has(by_place, "scope") and has(by_place, "Take where out"), lq.faults(by_place))
case("a rule without a kind is refused", has(M(rules=[{"name": "r", "at_least": "Minor"}]), "category is missing"))
ship = lq.shipped()
case("every model that ships has the same rules", len({json.dumps(m["rules"]) for m in ship.values()}) == 1 and len(ship["even"]["rules"]) == 4)
taste = M(rules=[{"name": "t", "category": "fluency/unnatural", "at_least": "Minor"}])
case("a rule for a kind can make a fault of a remark, and of no other remark", one(taste, [F(sev="Suggestion", cat="sounds translated")])["Minor"] == 1 and one(taste, [F(sev="Suggestion")])["Minor"] == 0)
sc = M(scopes=[{"name": "Japanese voice", "where": {"Locale": ["ja"], "Channel": ["voice"]}, "limit": 2, "categories": {"fluency": {"weight": 3}}}, {"name": "Risk 1", "where": {"Risk": ["1"]}, "caps": {"Major": 0}}])
mix = texts(50, "ja-JP", Channel="voice") + [dict(t, Key="a" + t["Key"]) for t in texts(50, "ja-JP", Channel="app")] + texts(50, "de-DE", Channel="voice")
rows, _ = lq.score(sc, mix, [F("t1", loc="ja-JP"), F("at1", loc="ja-JP"), F("t1")])
got = {(r["Locale"], r["Scope"]): (r["Points"], r["Result"], r["Limit"]) for r in rows}
case("each language and scope is counted by itself, with its own weights and limit", got == {("ja-JP", "Japanese voice"): ("3", "FAIL", 2), ("ja-JP", "everything else"): ("1", "PASS", 10), ("de-DE", "everything else"): ("1", "PASS", 10)}, got)

# ---- how much was read
few = M(least=100)
case("too few texts give no score", (lambda x: (x["Result"], x["Score"]))(one(few, [], texts(20))) == ("TOO_SMALL", ""))
case("unless they are all there are", one(few, [], texts(20), texts(20))["Result"] == "PASS")
case("a Critical in a small sample still fails", one(few, [F(sev="Critical")], texts(20))["Result"] == "FAIL")
case("a scope to be read whole does not pass half read", one(M(read="all"), [], texts(60), texts(100))["Result"] == "INCOMPLETE")
case("a finding in a text nobody read stops", "not among those" in stops(one, M(), [F("other")]))
case("words are counted in the source, without variables", lq.units("words", {"Source_Text": "You have {count} new %1$s messages"}) == 4)
case("no words are counted where none are written apart", "no spaces" in stops(lq.units, "words", {"Source_Text": "保存", "Source_Locale": "ja-JP"}) and lq.units("characters", {"Source_Text": "保存", "Source_Locale": "ja-JP"}) == 2)

# ---- who may take a finding away
case("a severity nobody knows stops", "Terrible" in stops(one, M(), [F(sev="Terrible")]))
case("contested without a reason stops", "Answer_Reason" in stops(one, M(), [F(Answer="contested")]))
case("withdrawn without a name stops", "Decided_By" in stops(one, M(), [F(Decision="withdrawn")]))
x = one(M(limit=4), [F(sev="Major", Answer="contested", Answer_Reason="term of the client")])
case("a contested finding takes no points, and nothing passes over it", (x["Result"], x["Contested"], x["Result_If_All_Confirmed"]) == ("UNDECIDED", 1, "FAIL"), x)
x = one(M(limit=4), [F(sev="Major", Answer="contested", Answer_Reason="term", Decision="withdrawn", Decided_By="Invented Person", Decision_Reason="it is the term")])
case("withdrawn by a named person counts as nothing", (x["Points"], x["Gate"], x["Result"]) == ("0", "CLEAR", "PASS"), x)
new = lambda *a, **k: F(*a, **dict({"Answer": ""}, **k))
x, f = lq.score(M(limit=4), texts(), [new(sev="Major")])
case("a finding nobody has confirmed takes no points and gives no pass", (x[0]["Points"], x[0]["Suspected"], x[0]["Defects"], x[0]["Result"], f[0]["Confirmation"], f[0]["Points_If_Confirmed"]) == ("0", 1, 0, "UNDECIDED", "SUSPECTED", 5.0), (x, f))
case("and it still closes the gate", x[0]["Gate"] == "OPEN")
case("a suspected Critical is never a pass", (lambda x: (x["Result"], x["Gate"]))(one(M(limit=100), [new(sev="Critical")], texts(5000))) == ("UNDECIDED", "OPEN"))
x = one(M(), [new()])
case("where the open ones change nothing, it passes and both scores are shown", (x["Result"], x["Score"], x["Score_If_All_Confirmed"]) == ("PASS", "100.0", "99.0"), x)
case("what is confirmed can fail without waiting for the rest", one(M(limit=4), [F(sev="Major"), new("t1")])["Result"] == "FAIL")
case("a decision stands above the answer", one(M(), [F(Answer="contested", Answer_Reason="x", Decision="confirmed", Decided_By="Invented Person", Decision_Reason="y")])["Points"] == "1")
x = one(M(repeats="once"), [F("t1", Defect_ID="D1", Evidence_Target="a"), F("t2", Defect_ID="D1", Evidence_Target="b"), F("t3")])
case("findings of one defect are one defect, and count once if the project says so", (x["Defects"], x["Points"]) == (2, "2") and one(M(), [F("t1", Defect_ID="D1"), F("t2", Defect_ID="D1")])["Points"] == "2", x)
x = one(M(repeats="once"), [new("t1", Defect_ID="D1"), F("t2", Defect_ID="D1")])
case("a suspicion does not take the place of a confirmed one", x["Points"] == "1", x)
case("one defect cannot be the source here and the translation there", "one cause" in stops(one, M(), [F("t1", cat="source", Defect_ID="D1"), F("t2", cat="accuracy", Defect_ID="D1")]))
two = [F("t1"), F("t1")]
ids = [r["Finding_ID"] for r in lq.name_all(two)]
case("every finding has a code of its own, the same in the next count", len(set(ids)) == 2 and ids == [r["Finding_ID"] for r in lq.name_all(two)] and "stands twice" in stops(lq.name_all, [F(Finding_ID="a"), F(Finding_ID="a")]))
raw = [new("t1", "Major"), new("t2")]
code = lq.name_all(raw)[0]["Finding_ID"]
done, gone = lq.decide(raw, [dict(Finding_ID=code, Decision="withdrawn", Decided_By="Invented Person", Decision_Reason="is the term"), dict(Finding_ID="F-old", Decision="confirmed")])
case("decisions find their finding again, and one that fits nothing is named", lq.standing(lq.read_findings(done, {(t["Key"], t["Locale"]): t for t in texts()}, M())[0]) == "REJECTED" and gone == ["F-old"], (done, gone))
case("an undecided delivery does not set the limit", "not decided" in stops(lq.calibrate, M(), [dict(Points_Per="1", Accepted="yes", Result="UNDECIDED")]))
case("the model can ask for more columns", "Consequence" in stops(one, M(needs=["Consequence"]), [F()]))
twice = [F("t1", cat="terminology/forbidden", Evidence_Target="Handy"), F("t2", cat="terminology/forbidden", Evidence_Target="handy")]
case("the same fault again counts each time, or once if the project says so", one(M(), twice)["Points"] == "2" and one(M(repeats="once"), twice)["Points"] == "1")
crit = [F("t1", "Critical", Evidence_Target="a"), F("t2", "Critical", Evidence_Target="a")]
case("a Critical is counted each time", one(M(repeats="once"), crit)["Critical"] == 2)

# ---- sample and limit
ctx = [{k: v for k, v in t.items() if k != "Locale"} for t in texts(200)]
for i in range(10):
    ctx[i]["Risk"] = "1"
s = lq.sample(M(read=0.2, least=30, scopes=[{"name": "Risk 1", "where": {"Risk": ["1"]}, "read": "all"}]), ctx, ["de-DE", "vi-VN"], 7)
keys = lambda loc, name: [r["Key"] for r in s if (r["Locale"], r["Scope"]) == (loc, name)]
case("a scope is read whole, the rest is drawn, the same in every language", len(keys("de-DE", "Risk 1")) == 10 and len(keys("de-DE", "everything else")) == 38 and keys("de-DE", "everything else") == keys("vi-VN", "everything else"), len(s))
case("a share too small is filled up to the least", len(lq.sample(M(read=0.05, least=50), ctx, ["de-DE"], 7)) == 50)
past = lambda yes, no: [dict(Points_Per=str(v), Accepted="yes") for v in yes] + [dict(Points_Per=str(v), Accepted="no") for v in no]
case("the limit lies between accepted and refused", "between 7 and 15" in lq.calibrate(M(), past([2, 5, 7], [15, 20, 30]))[0][1])
case("overlap and too few are said", "do not separate" in lq.calibrate(M(), past([2, 5, 17], [15, 20, 30]))[0][1] and "too few" in lq.calibrate(M(), past([2], [15]))[0][1])
case("deliveries counted with another model are refused", "another model" in stops(lq.calibrate, M(), [dict(Points_Per="1", Accepted="yes", Model_Sha="x")]))


def cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = lq.main(list(map(str, args)))
    return code, out.getvalue()


m = TMP / "m.json"
case("a model is started, named and a draft", cli("start", "--like", "interface", "--name", "Shop", "--out", m)[0] == 0 and "Nobody has decided" in cli("check", m)[1] and cli("start", "--out", m)[0] == 2)
lq.put(TMP / "c.csv", ctx, list(ctx[0]))
case("the check counts the texts of each scope", "Risk 1: 10 texts" in cli("check", m, "--context", TMP / "c.csv")[1], cli("check", m, "--context", TMP / "c.csv"))
case("the sample is written once", cli("sample", m, TMP / "c.csv", "--locales", "de-DE", "--out", TMP / "s.csv")[0] == 0 and cli("sample", m, TMP / "c.csv", "--locales", "de-DE", "--out", TMP / "s.csv")[0] == 2)
lq.put(TMP / "f.csv", [F("t0", cat="terminology", sev="Major")], list(F()))
case("a sample nobody has read gives no score", "nothing to score" in cli("score", m, TMP / "f.csv", "--read", TMP / "s.csv", "--context", TMP / "c.csv", "--out", TMP / "q.csv")[1])
rows = [dict(r, Read="yes") for r in lq.rows_of(TMP / "s.csv")]
lq.put(TMP / "s2.csv", rows, list(rows[0]))
code, said = cli("score", m, TMP / "f.csv", "--read", TMP / "s2.csv", "--context", TMP / "c.csv", "--out", TMP / "q.csv")
got = {r["Scope"]: r for r in lq.rows_of(TMP / "q.csv")}
case("the score stands in a table with model and fingerprint, findings beside it", code == 1 and got["Risk 1"]["Result"] == "FAIL" and got["everything else"]["Result"] == "PASS" and got["Risk 1"]["Model_Sha"] == lq.sha(lq.load(m)) and lq.rows_of(TMP / "q-findings.csv")[0]["Points"] == "7.5", (said, got))
case("no score without what was read", "needed" in cli("score", m, TMP / "f.csv", "--out", TMP / "q2.csv")[1])
case("the model can be read by people", "| Risk 1 |" in cli("show", m)[1] and "Fixed for every project" in cli("show", m)[1])
(TMP / "bad.json").write_text(json.dumps(M(categories=[1])))
case("a file that is built otherwise stops with a sentence", cli("check", TMP / "bad.json")[0] == 2)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
