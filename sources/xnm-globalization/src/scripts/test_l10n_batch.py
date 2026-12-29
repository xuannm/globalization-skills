#!/usr/bin/env python3
"""Tests of l10n_batch.py: work that breaks off, answers that are wrong, commands given twice, changes in between. No model is asked."""
import contextlib, io, json, pathlib, shutil, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import l10n_batch as lb

TMP, bad, n, count = pathlib.Path(tempfile.mkdtemp()), 0, 0, 0


def case(name, ok, seen=""):
    global bad, n
    n += 1
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else repr(seen)[:700])


WORDS = "ladder drill saw hammer rake spade brush bucket rope lamp".split()
TEXTS = [dict(Key="t%02d" % i, Source_Text="Bring back the %s by {date}" % WORDS[i % 10] if i % 3 else "Save %s" % WORDS[i % 10], Feature="F%d" % (i // 10), Screen="S%d" % (i // 5)) for i in range(20)]


def job(texts=TEXTS, locales=("de", "vi"), size=8, **more):
    global count
    count += 1
    j = lb.Job(TMP / ("j%d.db" % count), True)
    return j, j.plan(texts, locales, size=size, **more), TMP / ("w%d" % count)


def answer(folder, change=None, status="AI_CHECKED"):
    """What a session would return: the words turned round, codes kept. Not a translation."""
    rows = [dict(Key=r["Key"], Locale="", Target="~" + r["Source_Text"], Target_Status=status, Note="") for r in lb.rows_of(folder / "context.csv")]
    rows = change(rows) if change else rows
    if rows is not None:
        lb.put(folder / "translations.csv", rows, ["Key", "Locale", "Target", "Target_Status", "Note"])
    return folder


def run(j, w, **m):
    got = lb.collections.Counter()
    while True:
        made = j.next(w, 3)
        if not made:
            return got
        for b in made:
            f = pathlib.Path(j.db.execute("SELECT folder FROM batches WHERE id=?", (b,)).fetchone()[0])
            got += j.take(answer(f, **m))


# ---- planning
j, p, w = job()
case("texts times languages, in batches no larger than asked", p["PENDING"] == 40 and max(x[0] for x in j.db.execute("SELECT COUNT(*) FROM items GROUP BY batch")) <= 8, p)
case("a batch holds one language", all(x[0] == 1 for x in j.db.execute("SELECT COUNT(DISTINCT locale) FROM items GROUP BY batch")))
case("a screen is not torn apart where it fits", all(x[0] == 1 for x in j.db.execute("SELECT COUNT(DISTINCT i.batch) FROM items i JOIN texts t ON t.key=i.key GROUP BY i.locale, t.screen")))
p2 = j.plan(TEXTS, ("de", "vi"), size=8)
case("the same plan twice makes nothing new", p2["kept"] == 40 and p2["batches"] == 0 and j.status()["translations wanted"] == 40, p2)
p2 = j.plan(TEXTS, ("de", "vi", "hr"), size=8)
case("one more language: only that one is new", p2["PENDING"] == 20 and p2["kept"] == 40, p2)
try:
    job([dict(Key="a", Source_Text="x"), dict(Key="a", Source_Text="y")])
    case("one code twice is refused", False)
except ValueError:
    case("one code twice is refused", True)
j, p, w = job(memory=[dict(Key="t00", Locale="de", Target="Leiter sichern", Target_Status="APPROVED"), dict(Key="t01", Locale="de", Target="x", Target_Status="DRAFT")])
case("an approved earlier translation is used, a draft is not", p["REUSED"] == 1 and p["PENDING"] == 39, p)
j, p, w = job([dict(Key="a", Source_Text="%1$s"), dict(Key="b", Source_Text=""), dict(Key="c", Source_Text="Save")], ("de",))
case("a bare variable and an empty text go to no session", p["PROTECTED"] == 2 and p["PENDING"] == 1, p)
j, p, w = job([dict(Key="k%d" % i, Source_Text="Text %d" % i, Screen="One") for i in range(20)], ("de",), 8)
case("a screen larger than a batch is divided, nothing is lost", p["batches"] == 3 and j.status()["open"] == 20, p)

# ---- the usual way
j, p, w = job()
got = run(j, w)
s = j.status()
case("all batches worked off", got["taken"] == 40 and s["open"] == 0 and s["checked %"] == 100.0, (got, s))
case("checked is not approved", s["approved %"] == 0.0)
good, open_ = j.export()
case("the export holds each translation once", len(good) == 40 and not open_ and len({(r["Key"], r["Locale"]) for r in good}) == 40)
case("only approved ones: none", len(j.export(("APPROVED",))[0]) == 0 and len(j.export(("APPROVED",))[1]) == 40)
b1 = sorted(w.iterdir())[0]
case("a folder taken twice counts once", j.take(b1) == {"already taken": 1} and j.status()["checked"] == 40)
j, p, w = job([dict(Key="a", Source_Text="Save", Screen="1"), dict(Key="b", Source_Text="Save", Screen="2")], ("de",), 1)
j.next(w)
j.take(answer(w / "B00001", lambda r: [dict(x, Target="Sichern") for x in r]))
j.next(w)
case("what one batch decided is told to the next", lb.rows_of(w / "B00002/decided.csv") == [{"Source_Text": "save", "Target": "Sichern"}], lb.rows_of(w / "B00002/decided.csv"))

# ---- things go wrong
j, p, w = job(locales=("de",))
j.next(w)
got = j.take(answer(w / "B00001", lambda r: [dict(x, Target=x["Target"].replace("{date}", "bald")) if x["Key"] == "t01" else x for x in r]))
case("one broken translation fails alone and goes back with its reason", got["back in the queue"] == 1 and got["taken"] == 4 and "date" in j.db.execute("SELECT why FROM items WHERE key='t01'").fetchone()[0], got)
got = run(j, w)
case("the second try takes it", j.status()["checked %"] == 100.0 and j.status()["retries"] == 1, j.status())
j, p, w = job(locales=("de",))
j.next(w)
got = j.take(answer(w / "B00001", lambda r: r[1:]))
case("a text without an answer is not dropped", got["back in the queue"] == 1, got)
got = j.take(answer(w / "B00001"))
case("the same batch does not come a second time", got == {"already taken": 1})
j, p, w = job(locales=("de",))
j.next(w)
got = j.take(answer(w / "B00001", lambda r: r + [dict(r[0], Key="other")]))
case("an answer for a text nobody asked for is not taken", got["unknown, not taken"] == 1 and got["taken"] == 5, got)
j, p, w = job(locales=("de",))
j.next(w)
got = j.take(answer(w / "B00001", lambda r: [dict(r[0], Target="anders")] + r))
case("two different answers for one text", got["back in the queue"] == 1, got)
j, p, w = job(locales=("de",))
j.next(w)
got = j.take(answer(w / "B00001", lambda r: [dict(x, Locale="vi_Vietnamese") for x in r]))
case("an answer in another language", got["back in the queue"] == 5, got)
j, p, w = job(locales=("de",))
for i in range(3):
    b = j.next(w)[0]
    j.take(pathlib.Path(j.db.execute("SELECT folder FROM batches WHERE id=?", (b,)).fetchone()[0]))
s = j.status()
case("no answer three times: named as failed, not tried for ever", s["failed"] == 5 and s["batches"]["FAILED"] == 1, s)
case("the rest goes on", run(j, w)["taken"] == 15)
good, open_ = j.export()
case("the failed ones stand in the list of open ones, with the reason", len(good) == 15 and len(open_) == 5 and all(x["Why"] for x in open_), open_[:1])
case("only the failed ones once more, on request", j.again() == 5 and run(j, w)["taken"] == 5 and j.status()["open"] == 0)
j, p, w = job(locales=("de",))
j.next(w)
(w / "B00001/translations.csv").write_bytes(b"\xff\xfe\x00broken\x81")
case("a damaged answer: the batch goes back", j.take(w / "B00001")["batch failed"] == 1 and j.status()["pending"] == 20)
case("the next try has a folder of its own, the older one stays", j.next(w) == ["B00001"] and (w / "B00001.2/context.csv").is_file())
try:
    j.take(answer(w / "B00001"))
    case("a late answer to an older try is not mixed in", False)
except ValueError as err:
    case("a late answer to an older try is not mixed in", "older try" in str(err))
j, p, w = job(locales=("de",))
j.next(w)
j.take(answer(w / "B00001", lambda r: [dict(x, Target_Status="APPROVED") for x in r]))
case("an approval without a name is none", j.status()["approved"] == 0 and j.status()["checked"] == 5)
j, p, w = job(locales=("de",))
j.next(w)
j.take(answer(w / "B00001", lambda r: [dict(x, Target_Status="BLOCKED", Note="no reviewer") if x["Key"] == "t00" else x for x in r]))
case("a text blocked for want of a reviewer holds up no other", j.status()["blocked"] == 1 and j.status()["checked"] == 4 and any(x["Why"] == "no reviewer" for x in j.export()[1]))

# ---- breaking off and going on
j, p, w = job(locales=("de",))
j.next(w, 2)
j.take(answer(w / "B00001"))
path = TMP / ("j%d.db" % count)
j.db.close()
j = lb.Job(path)
what, running = j.resume(TEXTS)
case("after a stop: done stays done, what was at work goes back", running == ["B00002"] and j.status()["checked"] == 5 and j.status()["pending"] == 15 and not any(what.values()), (what, running, j.status()))
case("resuming twice changes nothing", j.resume(TEXTS)[1] == [] and j.status()["pending"] == 15)
new = [dict(x, Source_Text="Save the ladder now") if x["Key"] == "t00" else x for x in TEXTS]
what, _ = j.resume(new)
case("the texts have changed: nothing goes on by itself", what["changed"] == ["t00"] and j.status()["checked"] == 5, what)
j.resume(new, accept=True)
case("accepted: only the changed text starts again", j.status()["checked"] == 4 and j.status()["pending"] == 16, j.status())
j.resume(new[:-1], accept=True)
case("a text that is gone is neither open nor delivered", j.status()["translations wanted"] == 19 and "t19" not in {r["Key"] for r in sum(j.export(), [])})
try:
    j.plan(TEXTS, ("de",))
    case("a new plan over changed texts stops", False)
except ValueError as err:
    case("a new plan over changed texts stops", "resume" in str(err))


def book(value):
    p = TMP / "P.xlsx"
    if p.exists():
        p.unlink()
    lb.pb.write_book(p, [{"name": "Project", "head": 1, "rows": [["Field", "Value"], ["Project ID", "shed"], ["Target locales", "vi_Vietnamese; hr_Croatian"]]}, {"name": "Terms", "head": 1, "rows": [["Source", "hr", "Status"], ["ladder", value, "Approved"]]}, {"name": "Translation policy", "head": 1, "rows": [["Policy", "Source text", "Status"], ["LOCKED", "Save hammer", "Approved"]]}])
    return str(p)


j, p, w = job(locales=("hr",), project=book("ljestve"))
case("a locked text of the project goes to no session", p["PROTECTED"] >= 1, p)
what, _ = j.resume(TEXTS, book("stepenice"))
case("other terms: work stops until somebody has looked", what["knowledge changed"] is True, what)

# ---- with files
heads = ["Key", "Source_Text", "Feature", "Screen"]
lb.put(TMP / "s.csv", TEXTS, heads)
with contextlib.redirect_stdout(io.StringIO()) as say:
    a = lb.main(["plan", str(TMP / "f.db"), str(TMP / "s.csv"), "--locales", "all", "--project", book("ljestve"), "--size", "50"])
    lb.main(["next", str(TMP / "f.db"), "--out", str(TMP / "fw"), "--count", "9"])
    for f in sorted((TMP / "fw").iterdir()):
        lb.main(["take", str(TMP / "f.db"), str(answer(f))])
    b = lb.main(["export", str(TMP / "f.db"), "--out", str(TMP / "out.csv")])
    c = lb.main(["status", str(TMP / "f.db"), "--report", str(TMP / "R.xlsx")])
    d = lb.main(["status", str(TMP / "none.db")])
r = lb.rows_of(TMP / "out.csv")
case("the whole way with files, languages from the project", (a, b, c, d) == (0, 0, 0, 2) and {x["Locale"] for x in r} == {"vi", "hr"} and len(r) == 40 and (TMP / "R.xlsx").is_file(), (a, b, c, d, len(r), say.getvalue()[-400:]))

shutil.rmtree(TMP)
print("%d tests: %s" % (n, "ALL PASSED" if not bad else "%d FAILED" % bad))
sys.exit(1 if bad else 0)
