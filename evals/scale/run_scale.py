#!/usr/bin/env python3
"""How long the scripts take with many texts. SIMULATED: the translator and the checks are a few lines of this file, no model is asked, so nothing here
says how long or how costly a real translation is.

  python evals/scale/run_scale.py                       1,000 texts, 3 languages: for every push
  python evals/scale/run_scale.py --texts 20000 --locales 10 --terms 3000 [--store file.json]     the large example, by hand

1. a job in batches, broken off once, one answer in fifty wrong, taken up again, everything arrives once
2. the record of 20,000 x 10 translations, then 30 changed texts, 5 changed terms and 2 narrower parts: what has to be looked at again
3. an Android file of the same size: out, translated, back, compared
"""
import json, pathlib, random, resource, shutil, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sources/xnm-globalization/src/scripts"))
import l10n_batch as lb
import l10n_files as lf
import l10n_state as ls

LOCALES = "vi de fr-CA nl ru es hi id fi hr sl uz it pt th ar".split()
NOUNS = "ladder drill saw hammer rake spade brush bucket rope lamp barrow hose ruler level clamp".split()


def option(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def texts(n, terms, rng):
    """Invented texts; every third holds one of the invented terms, so that a term reaches some texts and not all."""
    out = []
    for i in range(n):
        thing = "part%04d" % rng.randrange(terms) if i % 3 == 0 else rng.choice(NOUNS)
        form = ("Save %s", "Bring back the %s by {date}", "The %s is on shelf {n}", "Nobody has borrowed the %s yet")[i % 4]
        out.append({"Key": "k%05d" % i, "Source_Text": form % thing + (" %s" % NOUNS[i % 15] if i % 5 == 0 else ""), "Feature": "F%03d" % (i // 200), "Screen": "S%04d" % (i // 12), "Role": ("button", "message", "status", "message")[i % 4], "Width": "160"})
    return out


def book(path, terms, words):
    if path.exists():
        path.unlink()
    lb.pb.write_book(path, [{"name": "Project", "head": 1, "rows": [["Field", "Value"], ["Project ID", "scale"], ["Source locale", "en"]]}, {"name": "Terms", "head": 1, "rows": [["Source", "Locale", "Target", "Status"]] + [["part%04d" % i, "de", words.get(i, "Teil%04d" % i), "Approved"] for i in range(terms)]}])
    return str(path)


def main():
    n, many, terms, size = option("--texts", 1000), option("--locales", 3), option("--terms", 150), option("--size", 100)
    rng, tmp, seen, bad = random.Random(5), pathlib.Path(tempfile.mkdtemp()), {}, []
    locales, rows = LOCALES[:many], texts(n, terms, rng)
    say = lambda ok, what: (print("PASS" if ok else "FAIL", what), bad.append(what) if not ok else None)
    clock = [time.time()]

    def took(name):
        seen[name] = round(time.time() - clock[0], 2)
        clock[0] = time.time()

    try:
        # 1. batches
        job = lb.Job(tmp / "job.db", True)
        job.plan(rows, locales, size=size)
        took("plan the job, s")
        done, asked, stopped = 0, 0, False
        while True:
            made = job.next(tmp / "work", 20)
            if not made:
                break
            asked += job.db.execute("SELECT COUNT(*) FROM items WHERE state='RUNNING'").fetchone()[0]
            for b in made:
                if not stopped and done * 2 > n * many / size:              # the machine goes off in the middle
                    stopped = True
                    job.db.close()
                    job = lb.Job(tmp / "job.db")
                    job.resume(rows)
                    break
                folder = pathlib.Path(job.db.execute("SELECT folder FROM batches WHERE id=?", (b,)).fetchone()[0])
                given = lb.rows_of(folder / "context.csv")
                job.take(folder, [{"Key": r["Key"], "Locale": "", "Target": "~" + (r["Source_Text"].replace("{", "").replace("}", "") if rng.random() < 0.02 else r["Source_Text"]), "Target_Status": "AI_CHECKED", "Note": ""} for r in given])
                done += 1
        good, open_ = job.export()
        failed = len(open_)                                                 # wrong three times in a row, by chance: named, and once more on request
        say(len(good) + failed == n * many, "%d done and %d named as failed: together all %d" % (len(good), failed, n * many))
        while failed and open_:
            job.again()
            for b in job.next(tmp / "work", 100000):
                folder = pathlib.Path(job.db.execute("SELECT folder FROM batches WHERE id=?", (b,)).fetchone()[0])
                job.take(folder, [{"Key": r["Key"], "Locale": "", "Target": "~" + r["Source_Text"], "Target_Status": "AI_CHECKED", "Note": ""} for r in lb.rows_of(folder / "context.csv")])
            good, open_ = job.export()
        took("all batches with the simulated translator, s")
        st = job.status()
        say(stopped and len(good) == n * many and not open_, "%d translations arrive once each, after a stop and %d second tries" % (len(good), st["retries"]))
        say(asked <= n * many + st["retries"] + 20 * size, "%d texts were given out for %d translations: more only for wrong answers and for the batches at work when it stopped" % (asked, n * many))
        seen.update({"translations": n * many, "batches": sum(st["batches"].values()), "second tries": st["retries"], "failed three times": failed, "given out twice": asked - n * many})
        # 2. what a change reaches
        p1 = book(tmp / "P1.xlsx", terms, {})
        state = ls.State(tmp / "state.db", p1)
        clock[0] = time.time()
        target = lambda r, l: r["Source_Text"].replace("part", "Teil") if l == "de" else "~" + r["Source_Text"]
        state.record(rows, [{"Key": r["Key"], "Locale": l, "Target": target(r, l)} for r in rows for l in locales], p1)
        with state.db:
            state.db.execute("UPDATE done SET states=?", (json.dumps({d: ls.VALID for d in ls.DIMS}),))
        took("record %d translations, s" % (n * many))
        new = [dict(r) for r in rows]
        for i in rng.sample(range(n), 30):
            new[i]["Source_Text"] += " today"
        for i in rng.sample(range(n), 2):
            new[i]["Width"] = "90"
        some = rng.sample(sorted({int(w[4:8]) for r in rows for w in r["Source_Text"].split() if w.startswith("part")}), 5)
        p2 = book(tmp / "P2.xlsx", terms, {i: "Stück%04d" % i for i in some})
        clock[0] = time.time()
        effects = state.impact(new, p2)
        took("find what the change reaches, s")
        s = ls.summary(effects, n, n * many)
        use = [r["Key"] for r in rows if any("part%04d" % i in r["Source_Text"].split() for i in some)]
        wide, words = {r["Key"] for a, r in zip(rows, new) if a["Width"] != r["Width"]}, {r["Key"] for a, r in zip(rows, new) if a["Source_Text"] != r["Source_Text"]}
        want = {(k, l) for k in wide | words for l in locales} | {(k, "de") for k in use if "de" in locales}
        say({(x["Key"], x["Locale"]) for x in effects} == want, "exactly the %d translations are named that were made from what changed, of %d" % (len(want), n * many))
        say(all(x["Dimension"] in ("Visual QA", "Release approval") for x in effects if x["Key"] in wide - words - set(use)), "the narrower parts ask for a picture and an approval, for no translation")
        seen.update({"touched": s["translations touched"], "words to look at": s["to translate or look at the words again"], "single checks": s["single checks to repeat"], "single checks if everything were repeated": s["checks if everything were repeated"]})
        clock[0] = time.time()
        state.apply(effects, new, p2)
        say(not state.impact(new, p2), "worked in, nothing is left to report")
        took("work the change in, s")
        # 3. a resource file
        esc = lambda t: t.replace("{date}", "%1$s").replace("{n}", "%1$d")
        f = tmp / "values" / "strings.xml"
        f.parent.mkdir()
        f.write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + "".join('    <string name="%s">%s</string>\n' % (r["Key"], esc(r["Source_Text"])) for r in rows) + "</resources>\n", encoding="utf-8")
        clock[0] = time.time()
        _, back, _ = lf.ask(f, "de")
        took("read an Android file with %d texts, s" % n)
        kind, out, again, wrote, report, _ = lf.put_back(f, [{"Key": r["Key"], "Locale": "de", "Target": "~" + r["Source_Text"], "Target_Status": "APPROVED"} for r in back], "de")
        took("write and compare it, s")
        say(len(wrote) == n and not report, "%d texts written into the file and read again" % len(wrote))
    finally:
        shutil.rmtree(tmp)
    seen["peak memory, MB"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    seen["kind"] = "SIMULATED: no model was asked, no cost is known"
    for k, v in seen.items():
        print("%s: %s" % (k, v))
    if option("--store", ""):
        pathlib.Path(option("--store", "")).write_text(json.dumps(dict(texts=n, locales=many, terms=terms, size=size, **seen), indent=1) + "\n", encoding="utf-8")
    print("scale: %s" % ("ALL PASSED" if not bad else "%d FAILED" % len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
