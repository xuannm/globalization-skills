#!/usr/bin/env python3
"""Tests of l10n_culture.py with invented statements: what may decide, what may not, and what it does not claim."""
import contextlib, csv, datetime, io, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_culture as lc

TMP, bad, n = pathlib.Path(tempfile.mkdtemp()), 0, 0
TODAY = datetime.date(2027, 6, 1)


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:500])


def S(**more):
    return dict(dict(ID="C1", Market="BR", Group="first buyers, 25 to 45", Topic="Trust", Statement="4 of 5 shops show a chat on the payment page", Kind="CONVENTION", Basis="OBSERVED", Source="five shops, list in the project",
                     Date="2027-03-09", Counter="the largest one hides it", If_Ignored="FRICTION", Would_Change="", Test="", Becomes=""), **more)


def D(**more):
    return dict(dict(ID="D1", Area="UX", Part="payment page", Market="BR", Fit="RUBS", Decision="TEST", Step="4", Reason="4", Change="chat beside the total", Evidence="C1", Owner="Ana", Test="5 buyers; 3 look for it: build", Accept="", Status="PROPOSED",
                     Decided_By=""), **more)


KEEP = D(ID="D9", Part="total", Decision="SAME", Reason="", Evidence="", Fit="", Test="")


def st(level, *rows):
    return [w for l, _, w in lc.statements(list(rows), TODAY) if l == level]


def de(level, design, *culture):
    return [w for l, _, w in lc.decisions([design, KEEP], list(culture) or [S()]) if l == level]


def has(found, words):
    return any(words in w for w in found)


FACT = dict(Kind="FACT", Basis="MEASURED", Statement="61 of 200 questions before a purchase ask whether the shop is real", Source="own support")
OPEN = dict(Kind="ASSUMPTION", Basis="HYPOTHESIS", Source="", Date="")

# statements
case("a convention that was seen, with source, date and counter, is quiet", not lc.statements([S()], TODAY), lc.statements([S()], TODAY))
case("a fact nobody checked is stopped", has(st("STOP", S(Kind="FACT", Basis="HYPOTHESIS")), "cannot rest on"))
case("what one person told is no fact and no convention", all(has(st("STOP", S(Kind=k, Basis="TOLD")), "cannot rest on") for k in ("FACT", "CONVENTION")))
case("what was seen in shops is a convention, no fact", has(st("STOP", S(Kind="FACT", Basis="OBSERVED")), "cannot rest on"))
case("what one person told may be an assumption", not st("STOP", S(Kind="ASSUMPTION", Basis="TOLD")))
case("a source and a date are needed", has(st("STOP", S(Source="")), "without a source") and has(st("STOP", S(Date="last spring")), "without a date"))
case("an assumption without source and date is quiet", not st("STOP", S(**OPEN)), st("STOP", S(**OPEN)))
case("an assumption that would change something needs a test", has(st("STOP", S(Would_Change="chat", **OPEN)), "needs a test"))
case("a number of a cultural model stays a hypothesis", has(st("STOP", S(Statement="Uncertainty avoidance is 76", Basis="SOURCE")), "cultural model"))
for text in ("GLOBE study: performance orientation is high", "Long-term orientation is 88", "Khoảng cách quyền lực là 70"):
    case("so does: " + text, has(st("STOP", S(Statement=text, Basis="SOURCE")), "cultural model"))
case("a globe that is no model is left alone", not st("STOP", S(Statement="4 of 5 shops show a globe for the choice of language")))
case("old figures are looked at, young ones not", has(st("LOOK", S(Date="2013")), "older than") and not has(st("LOOK", S(Date="2025")), "older than"))
case("a whole country as the group is looked at", has(st("LOOK", S(Group="BR")), "whole country") and has(st("LOOK", S(Group="")), "whole country"))
case("no counter is looked at", has(st("LOOK", S(Counter="")), "Counter"))
for text in ("Germans are careful", "People in Japan like dense pages", "Japanese users love detail", "Người Nhật rất cẩn thận", "Khách hàng ở Đức thích huy hiệu"):
    case("reads like a trait: " + text, has(st("LOOK", S(Statement=text)), "trait"))
for text in ("4 of 5 buyers in Osaka looked for a telephone number", "Prices are shown with tax", "First buyers look for the company before they pay", "Người mua lần đầu tìm số điện thoại trước khi trả tiền"):
    case("no trait: " + text, not has(st("LOOK", S(Statement=text)), "trait"))
case("a stereotype has to become something or go", has(st("LOOK", S(Kind="STEREOTYPE", Basis="SOURCE")), "decides nothing"))
case("it can become another row, not a missing one and not itself", not st("STOP", S(Kind="STEREOTYPE", Becomes="C2"), S(ID="C2")) and has(st("STOP", S(Kind="STEREOTYPE", Becomes="C7")), "no other row") and has(st("STOP", S(Kind="STEREOTYPE", Becomes="C1")), "no other row"))
old = {k: v for k, v in S().items() if k not in ("ID", "Kind", "If_Ignored", "Becomes")}
case("a table of the earlier form still works", not st("STOP", old) and has(st("LOOK", old), "not sorted"), lc.statements([old], TODAY))
case("unknown words and IDs that stand twice are stopped", has(st("STOP", S(Kind="TRUTH")), "Kind") and has(st("STOP", S(Basis="KNOWN")), "Basis") and has(st("STOP", S(), S()), "twice"))

# decisions
case("a test of something usual is quiet", not de("STOP", D()), de("STOP", D()))
V = dict(Decision="VARY", Accept="seen without a tap", Test="")
case("something measured may change the product", not de("STOP", D(Reason="3", **V), S(**FACT)), de("STOP", D(Reason="3", **V), S(**FACT)))
case("something usual is no measurement", has(de("STOP", D(Reason="3", **V)), "not carried"))
case("something usual may be offered in addition, with a note", not de("STOP", D(Reason="4", **V)) and has(de("LOOK", D(Reason="4", **V)), "in addition"))
case("an assumption changes nothing, whatever reason is written", all(has(de("STOP", D(Reason=x, **V), S(**OPEN)), "not carried") for x in "1234") and has(de("STOP", D(Reason="5", **V), S(**OPEN)), "reason 1 to 4"))
case("a row nobody sorted counts as an assumption", has(de("STOP", D(Reason="4", **V), S(Kind="")), "not carried"))
case("three assumptions are no fact", has(de("STOP", D(Reason="3", Evidence="C1, C2, C3", **V), *[S(ID=i, **OPEN) for i in ("C1", "C2", "C3")]), "not carried"))
case("law needs a published source, not a count", has(de("STOP", D(Reason="1", **V), S(**FACT)), "not carried") and not de("STOP", D(Reason="1", **V), S(**dict(FACT, Basis="SOURCE"))))
case("a stereotype carries nothing, also beside a fact", has(de("STOP", D(Reason="3", Evidence="C1 C2", **V), S(**FACT), S(ID="C2", Kind="STEREOTYPE")), "a stereotype"))
case("no evidence, no change", has(de("STOP", D(Reason="3", Evidence="", **V)), "none named") and has(de("STOP", D(Evidence="C8")), "no row"))
case("a change says from what to what, and how it is seen to be right", has(de("STOP", D(Reason="4", **dict(V, Accept=""))), "Accept") and has(de("STOP", D(Reason="4", Change="", **V)), "Change"))
case("a test and an owner are named", has(de("STOP", D(Test="")), "without a test") and has(de("STOP", D(Decision="ASK", Owner="")), "owner"))
case("what was said of another market is looked at", has(de("LOOK", D(Market="PT")), "said of BR"))
hurt = S(If_Ignored="HARM", **OPEN)
case("something that may harm holds the part back, also on an assumption", has(de("STOP", D(Decision="ASK", Reason="5"), hurt), "does not go out") and has(de("STOP", D(Fit="HARMS")), "does not go out"))
done = D(Decision="SAME", Reason="", Test="", Status="DECIDED", Decided_By="Ana Souza")
case("it is free when a person has decided", not de("STOP", done, hurt), de("STOP", done, hurt))
out_ = dict(done, Decision="VARY", Reason="5", Change="from the hand sign to a picture without people", Accept="sign is on no screen")
case("a person may take out what could harm without waiting for proof, with a note", not de("STOP", out_, hurt) and has(de("LOOK", out_, hurt), "only take something out"), de("STOP", out_, hurt))
case("the same row without harm needs a reason", has(de("STOP", out_, S(**OPEN)), "reason 1 to 4"))
M = dict(V, Reason="3", Group="first buyers, 25 to 45")
case("a finding about some people is not spread over the market in silence", has(de("LOOK", D(Reason="3", **V), S(**FACT)), "changes it for all of BR") and not has(de("LOOK", D(**M), S(**FACT)), "changes it for all") and not has(de("LOOK", D(Reason="3", **V), S(Group="BR", **FACT)), "changes it for all"))
def grp(asked, meant, *more, **k):
    d, c = dict(D(**M), Group=meant, **k), [S(Group=asked, **FACT)] + list(more)
    return "STOP" if has(de("STOP", d, *c), "evidence speaks of") else "LOOK" if has(de("LOOK", d, *c), "evidence speaks of") or has(de("LOOK", d, *c), "changes it for all") else ""


A = "first buyers, 25 to 45"
case("the same people in other order or spelling are the same, and so is a part of the ages", [grp(A, x) for x in (A, "25-45, First buyers", "first buyers, 30 to 40")] == [""] * 3)
case("ages that do not touch are other people", grp(A, "first buyers, 60 to 75") == "STOP")
case("ages that reach further, and other words, are for a person to look at", [grp(A, x) for x in ("first buyers, 25 to 60", "sellers", "first buyers in Recife, 25 to 45", "first buyers", "sellers, 60 to 75")] == ["LOOK"] * 5)
case("a group with a statement of its own is another one, until that is cited", grp(A, "sellers", S(ID="C2", Group="sellers", **FACT)) == "STOP" and grp(A, "sellers", S(ID="C2", Group="sellers", **FACT), Evidence="C1, C2") == "")
case("a statement about the group that cannot carry the reason does not help", grp(A, "sellers", S(ID="C2", Group="sellers"), Evidence="C1, C2") == "STOP")
case("a part of a group that has a row of its own is looked at only", grp("buyers", "first buyers", S(ID="C2", Group="first buyers", **FACT)) == "LOOK" and grp("first buyers", "buyers", S(ID="C2", Group="buyers", **FACT)) == "STOP")
case("a group of the same name in another market or a stereotype does not count", grp(A, "sellers", S(ID="C2", Group="sellers", Market="PT", **FACT)) == "LOOK" and grp(A, "sellers", S(ID="C2", Group="sellers", Kind="STEREOTYPE")) == "LOOK")
case("evidence about the whole market is quiet, and everybody written out is no group", grp("BR", "sellers") == "" and grp(A, "everyone") == "LOOK" and grp(A, "BR") == "LOOK")
case("a test with other people is allowed", not has(de("STOP", D(Group="sellers")), "evidence speaks of"))
case("a need is not yet a solution: a new part is tried first", has(de("LOOK", D(**M), S(**FACT)), "shows the need") and not has(de("LOOK", D(**dict(M, Test="5 buyers, old and new")), S(**FACT)), "shows the need") and not has(de("LOOK", D(**dict(M, Step="3")), S(**FACT)), "shows the need"))
case("another flow needs more than a habit", has(de("STOP", dict(D(Reason="4", **V), Step="5")), "step 5"))
case("a repair for everybody may rest on one market, with a note", not de("STOP", dict(D(**M), Market="*"), S(**FACT)) and has(de("LOOK", dict(D(**M), Market="*"), S(**FACT)), "goes to everybody") and not has(de("LOOK", dict(D(**M), Market="*"), S(**FACT)), "said of") and not any(at == "*" for _, at, _ in lc.decisions([dict(D(**M), Market="*")], [S(**FACT)])))
case("one source named twice counts once", has(de("LOOK", D(Evidence="C1, C2"), S(), S(ID="C2")), "counts once") and not has(de("LOOK", D(Evidence="C1, C2"), S(), S(ID="C2", Source="support")), "counts once"))
case("an assistant does not decide", has(de("STOP", dict(done, Decided_By="Claude")), "a person") and has(de("STOP", dict(done, Decided_By="")), "a person"))
case("a finding nobody takes up is named", has(de("LOOK", D(), S(), S(ID="C2", Would_Change="footer")), "no decision takes it up"))
case("nothing kept is named", any("stays the same" in w for _, _, w in lc.decisions([D()], [S()])))


def put(name, data):
    with open(TMP / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(data[0]))
        w.writeheader()
        w.writerows(data)
    return str(TMP / name)


def cli(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = lc.main(list(args))
    return code, out.getvalue()


rows = [S(Would_Change="chat"), S(ID="C2", Would_Change="footer", **FACT), S(ID="C3", Would_Change="picture", Test="show it to two people", **dict(OPEN, If_Ignored="HARM")), S(ID="C4", Would_Change="tone", Test="5 people", **OPEN),
        S(ID="C5", Would_Change="tax", **dict(FACT, Basis="SOURCE")), S(ID="C6", Kind="STEREOTYPE", Would_Change="seals"), S(ID="C7")]
c, out = put("culture.csv", rows), str(TMP / "design.csv")
code, said = cli("plan", c, "--out", out)
made = {r["Evidence"]: r for r in lc.read(out)[0]}
case("a plan has a row for each finding, none for a stereotype", code == 0 and list(made) == ["C1", "C2", "C3", "C4", "C5"], made)
case("each goes as far as it may", [made[i]["Decision"] for i in made] == ["TEST", "VARY", "ASK", "TEST", "ASK"], made)
case("a plan decides nothing and says so", all(r["Status"] == "PROPOSED" and not r["Owner"] for r in made.values()) and "nothing is decided" in said, said)
case("a plan writes over nothing", cli("plan", c, "--out", out)[0] == 2)
code, said = cli("check", c, "--design", out, "--today", "2027-06-01")
case("an unfinished plan does not pass", code == 1 and "no part" in said, said)
code, said = cli("check", put("good.csv", [S()]), "--design", put("d.csv", [D(), KEEP]), "--today", "2027-06-01")
case("two good tables pass, and the output claims no truth", code == 0 and "was not checked" in said and "No total score" in said, said)
case("a file that is not there, or another table, stops", cli("check", str(TMP / "none.csv"))[0] == 2 and cli("check", put("x.csv", [{"Key": "a"}]))[0] == 2 and cli("check")[0] == 2)

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
