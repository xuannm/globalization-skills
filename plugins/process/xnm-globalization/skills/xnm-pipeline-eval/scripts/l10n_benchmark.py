#!/usr/bin/env python3
"""Compare translations of different origin without names, for example a former agency and ways of using an assistant. Standard library only.

  python l10n_benchmark.py template Vendor-Benchmark.xlsx [--example]      a workbook to fill in, or to compare your own file with
  python l10n_benchmark.py import Vendor-Benchmark.xlsx --out items.csv [--add ai_excel=run-b/translations.csv --add ai_design=...]
  python l10n_benchmark.py plan items.csv --arms vendor,ai_text,ai_figma,ai_checked --reference vendor --margin 2.0 --out bench [--memory tm.csv]
  python l10n_benchmark.py leaks bench folder ...     does a folder that translators saw hold an answer
  python l10n_benchmark.py score bench judgements-1.csv judgements-2.csv ... [--report Vendor-Comparison.xlsx] [--costs costs.csv] [--all]

items.csv: Key, Locale, Source_Text, Risk, Type, Screen, Set (development or held-out), and one column for each arm.
`plan` fixes margin and main measure BEFORE any judgement, draws sides by lot, and puts the key into bench/sealed/. Reviewers get
bench/review.csv only. judgements: Item, Label, Severity (Critical, Major, Minor, Preference or empty), Category, Reason; a row for each
finding; and for each Item one row with Label = best and Choice = a label, equal or none. reviewers.json: {"judgements-1.csv": {"kind":
"PERSON" or "AI", "qualified": true, "name": "..."}}.

Main measure: weighted errors for each 100 texts (Critical 25, Major 5, Minor 1; a choice of this script, change it in plan.json before
judging). Differences are paired by text; texts of one screen are drawn together. The result is about these texts and reviewers only.
"""
import collections, csv, hashlib, json, math, pathlib, random, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb

WEIGHT = {"Critical": 25, "Major": 5, "Minor": 1}
# A category can weigh more or less than its severity alone; 1 where nothing is said. Part of the plan, fixed before judging.
BY_CATEGORY = {"style": 0.5, "punctuation": 0.5, "accuracy": 1, "domain": 2}
GROUPS = ("accuracy", "terminology", "context", "naturalness", "grammar", "voice", "format", "placeholder", "fit", "consistency", "domain", "style", "punctuation")
BOOK = {"Instructions": [["Compare earlier translations of an agency with others, without names"], ["1. Source Strings: one row for each text. Screen or Feature says which texts belong together; they are counted together."], ["2. Historical Vendor: the delivered translations. One column for each language, or one row for each text and language. Your own headings are fine."],
                         ["3. Approved Reference: only if a person approved texts later. It is not the right answer; it helps to find what the translators may have seen."], ["4. Evaluation Policy: fill margin and rules before anybody judges. After the plan is made they do not change."], ["5. Keep this file in the folder of your project. It is read here and sent nowhere."], ["Costs and times are compared only if you enter your own."]],
        "Source Strings": [["String_ID", "Source", "Screen", "Component", "Risk", "Set"], ["loan.start", "Borrow now", "Tool", "button", "3", "held-out"], ["loan.late", "Bring it back today", "Late loan", "message", "2", "held-out"]],
        "Historical Vendor": [["String_ID", "de-DE", "vi-VN"], ["loan.start", "Jetzt ausleihen", "Mượn ngay"], ["loan.late", "Bitte heute zurückbringen", "Trả lại trong hôm nay"]],
        "Approved Reference": [["String_ID", "Locale", "Target", "Reviewer"], ["loan.start", "de-DE", "Jetzt ausleihen", "Invented Person"]],
        "Context": [["String_ID", "Context", "Rule"], ["loan.late", "Shown on the day the loan ends", ""]],
        "Terminology": [["Source", "Locale", "Target", "Forbidden", "Status"], ["Loan", "de-DE", "Ausleihe", "Kredit", "APPROVED"]],
        "Locale Configuration": [["Locale", "Enabled", "Formality"], ["de-DE", "yes", "du"], ["vi-VN", "yes", ""]],
        "Evaluation Policy": [["Rule", "Value", "Note"], ["Margin", "5", "weighted errors for each 100 texts that the new way may be worse and still be fine"], ["Weight Critical", "25", ""], ["Weight Major", "5", ""], ["Weight Minor", "1", ""], ["Least texts for a claim", "100", "for each language, unseen"], ["Vendor cost per word", "", "your own figure, or empty"], ["Vendor days", "", "your own figure, or empty"], ["Own hours", "", "your own figure, or empty"]]}


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def words(text):
    return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())


def near(a, b):
    """1.0 for the same words, by pairs of neighbours; short texts by words."""
    a, b = words(a), words(b)
    g = lambda w: set(zip(w, w[1:])) if len(w) > 3 else set(w)
    x, y = g(a), g(b)
    return len(x & y) / len(x | y) if x | y else 1.0


def template(path, example=False):
    if pathlib.Path(path).exists():
        raise ValueError("%s exists and is not replaced" % path)
    pb.write_book(path, [{"name": n, "rows": rows if n in ("Instructions", "Evaluation Policy") or example else rows[:1], "head": 0 if n == "Instructions" else 1} for n, rows in BOOK.items()])


def policy(sheets):
    s = next((s for s in sheets if pb.plain(s.name) in ("evaluation policy", "policy")), None)
    return {pb.plain(r[1]): r.get(2, "") for r in (s.rows().values() if s else []) if r.get(1)}


def take_in(book, add):
    """(rows for plan, arms, notes) from a workbook of the project and tables of translations. Texts are joined by their code, never by their place."""
    sheets, notes = pb.read_file(book)
    find = lambda *names: next((s for s in sheets if pb.plain(s.name) in names), None)
    src, old = find("source strings", "source", "strings"), find("historical vendor", "vendor", "agency")
    if not src or not old:
        raise ValueError("the workbook needs the sheets Source Strings and Historical Vendor; it has: " + ", ".join(s.name for s in sheets))
    def table(sheet, kind):
        said = {pb.locale_of(h) for h in sheet.headers().values() if pb.locale_of(h)} if kind == "strings" else set()
        m = pb.map_columns(sheet, kind, explicit={"ID": "String_ID"} if not any("String_ID" in pb.LOOKUP.get(pb.plain(h), ()) for h in sheet.headers().values()) else None, source_locale=said.pop() if len(said) == 1 else "")          # one language beside the codes: the source
        if m["unclear"] and not (kind == "memory" and all("source" in u for u in m["unclear"])):
            raise ValueError("%s: %s" % (sheet.name, "; ".join(m["unclear"])))
        return pb.records(sheet, m)
    texts = {r["String_ID"]: r for r in table(src, "strings") if r.get("String_ID")}
    note = {r.get("String_ID", ""): r.get("Context", "") for r in (table(find("context"), "strings") if find("context") else [])}
    vendor = {}
    heads = {pb.plain(h): c for c, h in old.headers().items()}
    tags = {c: pb.locale_of(h) for c, h in old.headers().items() if pb.locale_of(h)}
    code = next((heads[h] for h in heads if "String_ID" in pb.LOOKUP.get(h, ())), None)
    if code is None:
        raise ValueError("Historical Vendor: no column with the code of the text")
    rows = old.rows()
    if tags:
        for n in sorted(rows):
            for c, loc in tags.items():
                if n > old.head and rows[n].get(code) and rows[n].get(c, "").strip():
                    vendor[rows[n][code].strip(), loc] = rows[n][c].strip()
    else:
        vendor = {(r["String_ID"], r["Locale"]): r["Target"] for r in table(old, "memory") if r.get("String_ID") and r.get("Target")}
    arms, others = ["vendor"], {}
    for name, path in add:
        arms.append(name)
        for r in rows_of(path):
            others[name, r["Key"], pb.locale_of(r["Locale"]) or r["Locale"]] = r["Target"]
    out, lost = [], [k for k, _ in vendor if k not in texts]
    for (k, loc), text in vendor.items():
        s = texts.get(k)
        if s:
            extra = {pb.plain(a): b for a, b in (s.get("_extra") or {}).items()}
            out.append(dict({"Key": k, "Locale": loc, "Source_Text": s["Source"], "Risk": extra.get("risk", ""), "Type": s.get("Component", ""), "Screen": s.get("Screen", ""), "Set": extra.get("set", ""), "Context": note.get(k, ""), "vendor": text}, **{a: others.get((a, k, loc), "") for a in arms[1:]}))
    if lost:
        notes.append("%d vendor texts have a code that Source Strings does not know: %s" % (len(set(lost)), ", ".join(sorted(set(lost))[:5])))
    return out, arms, notes, policy(sheets)


def plan(items, arms, reference, margin, out, memory="", seed=None):
    rows, out = rows_of(items), pathlib.Path(out)
    if out.exists():
        raise ValueError("%s exists: a plan is not changed after it was made" % out)
    if reference not in arms or len(arms) < 2:
        raise ValueError("--reference has to be one of at least two --arms")
    if len(set(arms)) < len(arms):
        raise ValueError("--arms names a way twice")
    if not (math.isfinite(margin) and margin >= 0):
        raise ValueError("the margin has to be a number from 0 up, not %s" % margin)
    if not rows:
        raise ValueError("%s has no rows" % items)
    lost = [c for c in ["Key", "Locale", "Source_Text"] + arms if c not in rows[0]]
    if lost:
        raise ValueError("no column " + ", ".join(lost))
    if any(not r["Key"] or not r["Locale"] or not r["Source_Text"] for r in rows):
        raise ValueError("a row without Key, Locale or Source_Text")
    ids = [(r["Key"], r["Locale"]) for r in rows]
    if len(set(ids)) < len(ids):
        raise ValueError("a Key stands twice for one language")
    notes, use = [], []
    tm = rows_of(memory) if memory else []
    for r in rows:
        empty = [a for a in arms if not r[a]]
        if empty:
            notes.append({"Key": r["Key"], "Locale": r["Locale"], "Why": "left out: no text of " + ", ".join(empty)})
            continue
        twin = next((u for u in use if u["Locale"] == r["Locale"] and (u.get("Context", ""), u.get("Screen", "")) == (r.get("Context", ""), r.get("Screen", "")) and near(u["Source_Text"], r["Source_Text"]) >= 0.8), None)
        if twin:
            notes.append({"Key": r["Key"], "Locale": r["Locale"], "Why": "left out: nearly the same words at the same place as " + twin["Key"]})
            continue
        known = next((t for t in tm if near(t.get("Source_Text") or t.get("Source") or "", r["Source_Text"]) >= 0.9), None)
        if known:
            notes.append({"Key": r["Key"], "Locale": r["Locale"], "Why": "left out: stands in the translation memory that the translators may have used"})
            continue
        use.append(r)
    if not use:
        raise ValueError("no text is left to compare")
    seed = seed if seed is not None else random.SystemRandom().randrange(10 ** 9)
    rng, review, key = random.Random(seed), [], {}
    order = use[:]
    rng.shuffle(order)
    for n, r in enumerate(order, 1):
        groups = collections.OrderedDict()
        for a in rng.sample(arms, len(arms)):
            groups.setdefault(r[a], []).append(a)
        item = "T%04d" % n
        key[item] = {"Key": r["Key"], "Locale": r["Locale"], "Risk": r.get("Risk", ""), "Type": r.get("Type", ""), "Set": r.get("Set", "") or "not stated", "Screen": r.get("Screen", "") or r["Key"], "Words": len(words(r["Source_Text"])), "labels": {}}
        for i, (text, who) in enumerate(groups.items()):
            label = "ABCDEFGH"[i]
            key[item]["labels"][label] = who
            review.append({"Item": item, "Label": label, "Locale": r["Locale"], "Source_Text": r["Source_Text"], "Context": r.get("Context", ""), "Terms": r.get("Terms", ""), "Text": text})
    (out / "sealed").mkdir(parents=True)
    put(out / "review.csv", review, ["Item", "Label", "Locale", "Source_Text", "Context", "Terms", "Text"])
    put(out / "left_out.csv", notes, ["Key", "Locale", "Why"])
    p = {"arms": arms, "reference": reference, "margin": margin, "measure": "weighted errors for each 100 texts", "weights": WEIGHT, "category_weights": BY_CATEGORY, "texts": len(use), "left_out": len(notes), "enough_for_a_claim": 100, "claim_needs": ["held-out texts only", "at least one qualified person", "at least 100 texts for each language", "upper end of the interval below the margin"],
         "input_sha256": hashlib.sha256(pathlib.Path(items).read_bytes()).hexdigest(), "seed": seed}
    (out / "sealed" / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    p.update({n + "_sha256": hashlib.sha256((out / f).read_bytes()).hexdigest() for n, f in (("key", "sealed/key.json"), ("review", "review.csv"))})
    (out / "plan.json").write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (out / "sealed" / "answers.json").write_text(json.dumps([[r[reference] for r in use]], ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "sealed" / "plan.sha256").write_text(hashlib.sha256((out / "plan.json").read_bytes()).hexdigest() + "\n")
    return p, notes


def leaks(bench, folders):
    """Texts of the reference (three words and more) that stand in what the translators were given."""
    answers = [a for a in json.loads((pathlib.Path(bench) / "sealed/answers.json").read_text(encoding="utf-8"))[0] if len(words(a)) > 2]
    found = []
    for f in folders:
        if not pathlib.Path(f).exists():
            raise ValueError("%s is not there: nothing was looked at" % f)
        for p in ([pathlib.Path(f)] if pathlib.Path(f).is_file() else pathlib.Path(f).rglob("*")):
            if p.is_file() and p.suffix.lower() in (".csv", ".json", ".md", ".txt", ".html", ".xml"):
                text = " ".join(words(p.read_text(encoding="utf-8-sig", errors="replace")))
                found += ["%s: %s" % (p, a[:70]) for a in answers if " ".join(words(a)) in text]
            elif p.is_file() and p.suffix.lower() in (".xlsx", ".xlsm"):
                cells = " | ".join(" ".join(words(str(v))) for s in pb.read_file(p)[0] for v in s.cells.values())
                found += ["%s: %s" % (p, a[:70]) for a in answers if " ".join(words(a)) in cells]
            elif p.is_file() and p.suffix.lower() in (".xls", ".pdf", ".docx", ".png", ".jpg"):
                found.append("%s: not looked into" % p)
    return found


def interval(diffs, seed, draws=4000):
    """95 % interval of the mean of paired differences; diffs: {screen: [difference]}, screens are drawn, not texts."""
    rng, groups, means = random.Random(seed), list(diffs.values()), []
    for _ in range(draws):
        pick = [x for g in rng.choices(groups, k=len(groups)) for x in g]
        means.append(sum(pick) / len(pick))
    means.sort()
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


CHOICES = ("equal", "none")
NOTHING = ("none", "no fault", "ok", "-")                                # how a reviewer may say that a translation has no fault


def names_of(files):
    """A name for each file that no other file has: judging tables are often all called the same, one in each folder."""
    paths = [pathlib.Path(f) for f in files]
    out = {}
    for f, x in zip(files, paths):
        same = [y for y in paths if y.name == x.name]
        out[str(f)] = x.name if len(same) == 1 else "/".join(x.parts[-2:])
    if len(set(out.values())) < len(paths):
        raise ValueError("one file was given twice, or two files cannot be told apart: %s" % ", ".join(sorted(out.values())))
    return out


def read_judgements(files, who, key, p):
    """{reviewer: (choices, cost, count, kinds)}, what is known of them, weights. Whatever cannot be read stops the count; nothing is taken for "no fault"."""
    judges, about, seen, W = {}, {}, {}, p["weights"]
    for f, name in names_of(files).items():
        raw = pathlib.Path(f).read_bytes()
        rows, twin = rows_of(f), seen.get(hashlib.sha256(raw).hexdigest())
        if twin:
            raise ValueError("%s and %s hold the same judgements: one reviewer does not count twice" % (twin, name))
        seen[hashlib.sha256(raw).hexdigest()] = name
        if not rows:
            raise ValueError("%s: empty. Nobody judged anything there" % name)
        lost = [c for c in ("Item", "Label", "Severity", "Choice") if c not in rows[0]]
        if lost:
            raise ValueError("%s: no column %s" % (name, ", ".join(lost)))
        say = lambda r, what: ValueError("%s: %s %s: %s" % (name, r["Item"] or "a row without Item", r["Label"], what))
        best, cost, count, kinds, had = {}, collections.defaultdict(float), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), set()
        for r in rows:
            if r["Item"] not in key:
                raise say(r, "is not in the review")
            labels = key[r["Item"]]["labels"]
            if r["Label"].lower() == "best":
                c = r["Choice"].strip()
                if r["Item"] in best:
                    raise say(r, "two choices for one text")
                if c not in labels and c.lower() not in CHOICES:
                    raise say(r, "the choice \"%s\" is none of %s, equal, none" % (c, ", ".join(labels)))
                best[r["Item"]] = c if c in labels else c.lower()
                continue
            if r["Label"] not in labels:
                raise say(r, "is not in the review")
            s, kind = r["Severity"].strip().title(), r.get("Category", "").strip().lower().split(":")[0]
            if r["Severity"].strip().lower() in NOTHING:
                continue
            if s not in ("Critical", "Major", "Minor", "Preference"):
                raise say(r, "the severity is \"%s\". Allowed: Critical, Major, Minor, Preference, or None for no fault. A finding without a known severity is not counted as harmless" % s)
            if s in ("Critical", "Major") and not r.get("Reason", "").strip():
                raise say(r, "%s without a reason" % s)
            same = (r["Item"], r["Label"], s, kind, " ".join(r.get("Reason", "").split()).casefold())
            if same in had:
                raise say(r, "the same finding stands there twice")
            had.add(same)
            cost[r["Item"], r["Label"]] += W[s] * (1 if s == "Critical" else p.get("category_weights", {}).get(kind, 1)) if s in W else 0
            count[r["Item"], r["Label"]][s] += 1
            if s in W:
                kinds[r["Item"], r["Label"]][kind or "not stated"] += 1
        found = {i for i, _ in count} - set(best)
        for loc in {key[i]["Locale"] for i in set(best) | found}:             # a reviewer may take one language, but then all of it
            miss = sorted(i for i in key if key[i]["Locale"] == loc and i not in best)
            if miss:
                raise ValueError("%s: no choice for %d texts in %s, such as %s" % (name, len(miss), loc, miss[0]))
        w = who.get(name) or who.get(pathlib.Path(f).name) or {"kind": "not said"}
        person = w.get("reviewer") or w.get("session") or name
        if person in judges:                                                 # one reviewer with a file for each language
            old = judges[person]
            if set(old[0]) & set(best):
                raise ValueError("%s: %s judged the same texts before. One reviewer does not count twice" % (name, person))
            for a, b in zip(old, (best, cost, count, kinds)):
                a.update(b)
        else:
            judges[person], about[person] = (best, cost, count, kinds), w
    return judges, about, W


def score(bench, files):
    bench = pathlib.Path(bench)
    if hashlib.sha256((bench / "plan.json").read_bytes()).hexdigest() != (bench / "sealed/plan.sha256").read_text().strip():
        raise ValueError("plan.json was changed after it was made: margin and measure are fixed before judging")
    p, key = json.loads((bench / "plan.json").read_text(encoding="utf-8")), json.loads((bench / "sealed/key.json").read_text(encoding="utf-8"))
    for name, want in (("key", "sealed/key.json"), ("review", "review.csv")):
        if p.get(name + "_sha256") and hashlib.sha256((bench / want).read_bytes()).hexdigest() != p[name + "_sha256"]:
            raise ValueError("%s was changed after the plan was made" % want)
    who = json.loads((bench / "reviewers.json").read_text(encoding="utf-8")) if (bench / "reviewers.json").is_file() else {}
    if not files:
        raise ValueError("no judgements were given: nothing was counted")
    judges, about, W = read_judgements(files, who, key, p)
    result = {"plan": p, "reviewers": about, "groups": []}
    label = {i: {a: l for l, arms in k["labels"].items() for a in arms} for i, k in key.items()}
    everybody = judges
    def group(name, items):
        judges = {n: j for n, j in everybody.items() if items[0] in j[0]}
        if not judges:
            raise ValueError("%s: nobody judged these texts. The count is incomplete" % name)
        g = {"group": name, "texts": len(items), "screens": len({key[i]["Screen"] for i in items}), "reviewers": len(judges), "arms": {}}
        for a in p["arms"]:
            per = {i: sum(j[1][i, label[i][a]] for j in judges.values()) / len(judges) for i in items}
            c = collections.Counter()
            for j in judges.values():
                for i in items:
                    c.update(j[2][i, label[i][a]])
            n = len(items) * len(judges)
            e = {"weighted_per_100": round(100 * sum(per.values()) / len(items), 1), "per_1000_words": round(1000 * sum(per.values()) / max(1, sum(key[i]["Words"] for i in items)), 1), **{s.lower(): c[s] for s in ("Critical", "Major", "Minor", "Preference")}, "texts_to_rework": sum(any(j[2][i, label[i][a]][s] for s in ("Critical", "Major", "Minor") for j in judges.values()) for i in items), "by_category": dict(sum((j[3][i, label[i][a]] for j in judges.values() for i in items), collections.Counter())), "texts_with_critical_or_major": sum(any(j[2][i, label[i][a]][s] for s in ("Critical", "Major") for j in judges.values()) for i in items)}
            if a != p["reference"]:
                ref = {i: sum(j[1][i, label[i][p["reference"]]] for j in judges.values()) / len(judges) for i in items}
                d = collections.defaultdict(list)
                for i in items:
                    d[key[i]["Screen"]].append(100 * (per[i] - ref[i]))
                lo, hi = interval(d, p["seed"]) if len(d) > 1 else (-math.inf, math.inf)
                e["difference_to_reference"] = {"mean": round(sum(per[i] - ref[i] for i in items) * 100 / len(items), 1), "from": round(lo, 1) if math.isfinite(lo) else None, "to": round(hi, 1) if math.isfinite(hi) else None}
                t = collections.Counter()
                for best, *_ in judges.values():
                    for i in items:
                        b = best[i].strip()
                        la, lr = label[i][a], label[i][p["reference"]]
                        t["both unacceptable" if b.lower() == "none" else "same text" if la == lr else "equal" if b.lower() == "equal" else "preferred" if b == la else "reference preferred" if b == lr else "another preferred"] += 1
                e["choice"] = dict(t)
                people = [f for f in judges if result["reviewers"][f].get("kind") == "PERSON" and str(result["reviewers"][f].get("qualified", "")).strip().lower() in ("true", "yes", "1")]
                missing = ([] if all(key[i]["Set"] == "held-out" for i in items) else ["texts that nobody had seen before"]) + ([] if people else ["a qualified person among the reviewers"]) + ([] if len(items) >= p["enough_for_a_claim"] else ["%d texts, there are %d" % (p["enough_for_a_claim"], len(items))]) + ([] if e["critical"] == 0 else ["no critical error, there are %d" % e["critical"]])
                inside = math.isfinite(hi) and hi < p["margin"]
                e["not_worse_than_reference"] = "shown for these texts" if inside and not missing else "NOT YET VERIFIED"
                e["missing_for_it"] = missing + ([] if inside else ["an interval that ends below the margin of %s" % p["margin"]])
            g["arms"][a] = e
        cost_of = lambda a, i: sum(j[1][i, label[i][a]] for j in judges.values()) / len(judges)
        g["pairs"] = []
        for x, one in enumerate(p["arms"]):
            for two in p["arms"][x + 1:]:
                d, t = collections.defaultdict(list), collections.Counter()
                for i in items:
                    d[key[i]["Screen"]].append(100 * (cost_of(two, i) - cost_of(one, i)))
                    said = {("both unacceptable" if j[0][i].strip().lower() == "none" else "same" if label[i][one] == label[i][two] else two if j[0][i].strip() == label[i][two] else one if j[0][i].strip() == label[i][one] else "equal or another") for j in judges.values()}
                    t[said.pop() if len(said) == 1 else "reviewers disagree"] += 1
                lo, hi = interval(d, p["seed"]) if len(d) > 1 else (-math.inf, math.inf)
                g["pairs"].append({"from": one, "to": two, "mean": round(sum(map(sum, d.values())) / len(items), 1), "low": round(lo, 1) if math.isfinite(lo) else None, "high": round(hi, 1) if math.isfinite(hi) else None, "choices": dict(t),
                                   "reads": "fewer errors with %s" % two if hi < 0 else "more errors with %s" % two if lo > 0 else "no difference shown; that is not the same as equal"})
        result["groups"].append(g)
    for loc in sorted({k["Locale"] for k in key.values()}):
        mine = [i for i, k in key.items() if k["Locale"] == loc]
        group(loc, mine)
        for field in ("Risk", "Type"):
            for v in sorted({key[i][field] for i in mine} - {""}):
                group("%s, %s %s" % (loc, field.lower(), v), [i for i in mine if key[i][field] == v])
    several = [i for i in key if sum(i in j[0] for j in judges.values()) > 1]
    if several:
        same = [i for i in several if len({tuple(key[i]["labels"].get(j[0][i], [j[0][i]])) for j in judges.values() if i in j[0]}) == 1]
        result["reviewers_agree"] = "%d of %d choices" % (len(same), len(several))
    result["evidence"] = "AI only" if not any(r.get("kind") == "PERSON" for r in result["reviewers"].values()) else "with people"
    return result


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) < 2 or argv[0] not in ("plan", "leaks", "score", "template", "import"):
            print(__doc__)
            return 2
        if argv[0] == "template":
            template(argv[1], "--example" in argv)
            print("written: %s. It belongs into the folder of your project, not into this library" % argv[1])
            return 0
        if argv[0] == "import":
            rows, arms, notes, rules = take_in(argv[1], [argv[i + 1].split("=", 1) for i, a in enumerate(argv) if a == "--add"])
            put(option(argv, "--out", "items.csv"), rows, ["Key", "Locale", "Source_Text", "Context", "Risk", "Type", "Screen", "Set"] + arms)
            print("\n".join(notes + ["%d texts in %d languages, arms: %s. Margin in the workbook: %s" % (len(rows), len({r["Locale"] for r in rows}), ", ".join(arms), rules.get("margin") or "none, decide it before the plan")]))
            return 0
        if argv[0] == "plan":
            if not all(option(argv, x) for x in ("--arms", "--reference", "--margin", "--out")):
                print("needed: --arms, --reference, --margin, --out")
                return 2
            p, notes = plan(argv[1], option(argv, "--arms").split(","), option(argv, "--reference"), float(option(argv, "--margin")), option(argv, "--out"), option(argv, "--memory"), int(option(argv, "--seed")) if option(argv, "--seed") else None)
            print("%d texts to judge, %d left out (left_out.csv). Give reviewers review.csv, and never the folder sealed" % (p["texts"], p["left_out"]))
            return 0
        if argv[0] == "leaks":
            bad = leaks(argv[1], argv[2:])
            print("\n".join(bad) or "none of the known answers stands in these files")
            return 1 if bad else 0
        r = score(argv[1], [a for i, a in enumerate(argv[2:], 2) if not a.startswith("--") and argv[i - 1] not in ("--report", "--costs")])
        (pathlib.Path(argv[1]) / "result.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for g in [g for g in r["groups"] if "," not in g["group"] or "--all" in argv]:
            print("\n%s: %d texts of %d screens" % (g["group"], g["texts"], g["screens"]))
            for a, e in g["arms"].items():
                d = e.get("difference_to_reference")
                print("  %-14s errors for 100 texts %6.1f   critical %d, major %d, minor %d%s" % (a, e["weighted_per_100"], e["critical"], e["major"], e["minor"], "" if not d else "   against %s %+.1f (%s to %s); %s%s" % (r["plan"]["reference"], d["mean"], d["from"], d["to"], e["not_worse_than_reference"], ", needs " + "; ".join(e["missing_for_it"]) if e["missing_for_it"] else "")))
        for g in r["groups"][:1] + [x for x in r["groups"][1:] if "," not in x["group"]]:
            for q in g["pairs"]:
                print("  %s, %s to %s: %+.1f (%s to %s): %s" % (g["group"], q["from"], q["to"], q["mean"], q["low"], q["high"], q["reads"]))
        if option(argv, "--report"):
            import l10n_report as rep
            rep.comparison(r, option(argv, "--report"), rows_of(option(argv, "--costs")) if option(argv, "--costs") else [])
            print("written: " + option(argv, "--report"))
        print("\nevidence: %s%s" % (r["evidence"], "; reviewers agree on " + r["reviewers_agree"] if "reviewers_agree" in r else ""))
        return 0
    except (OSError, ValueError, KeyError, IndexError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
