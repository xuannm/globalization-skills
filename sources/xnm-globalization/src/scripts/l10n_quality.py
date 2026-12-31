#!/usr/bin/env python3
"""The quality model of a project: which faults count how much, in which texts, and how many are too many. Standard library only, no network.

  python l10n_quality.py start --like interface --name "Shop" --out quality-model.json     a model to change; `models` lists what there is
  python l10n_quality.py check quality-model.json [--context context.csv --locales de-DE,vi-VN]    can it be used, and which texts fall under what
  python l10n_quality.py show quality-model.json                       the model as tables, for the people who decide it
  python l10n_quality.py sample quality-model.json context.csv --locales de-DE,vi-VN --out sample.csv [--seed 7]    which texts to read
  python l10n_quality.py score quality-model.json findings.csv --read sample.csv --context context.csv --out quality.csv [--decisions decided.csv]
  python l10n_quality.py score quality-model.json --run run-de [run-vi ...] --out quality.csv       closed runs of l10n_rounds.py
  python l10n_quality.py calibrate quality-model.json past.csv         where the limit lies on deliveries that people have already judged

What the fields mean, how to choose numbers and what a score does not say: references/quality-model.md. A score never opens a gate: an open Critical or
Major stops a text whatever its language scored, also when nobody has confirmed it yet. Only confirmed findings (defects) take points. Severity stays what the reviewer said; what the rules of the model make of
it stands beside it as Counted_Severity. A rule names a kind of fault, never a place: how much a place risks is for release_decision.py. `score` writes one line for each language and scope, and beside it <name>-findings.csv with the points
of every finding, its Finding_ID and whether it is SUSPECTED, CONFIRMED or REJECTED; the decided file goes back in with --decisions; and <name>-read.csv
with the texts that were read. Keep the three of each version: l10n_quality_report.py explains and compares them. Exit code 1 when a line did not pass or could not be judged.
"""
import collections, csv, hashlib, json, pathlib, random, re, sys

HERE = pathlib.Path(__file__).resolve().parent
LEVELS = ("Critical", "Major", "Minor", "Preference")
UNITS = ("texts", "words", "characters")
# the groups and kinds of references/quality.md
KINDS = {"accuracy": "mistranslation omission addition untranslated overtranslation undertranslation negation condition action consequence", "fluency": "grammar spelling punctuation word-order unnatural literal register",
         "terminology": "domain inconsistent forbidden abbreviation protected", "style": "voice tone verbose inconsistent unclear", "locale": "number date currency measure convention plural culture",
         "interface": "component action state misleading overflow abbreviation cross-screen", "technical": "placeholder variable markup escape plural resource", "domain": "technical state urgency responsibility direction capability", "source": "source"}
KINDS = {g: tuple(k.split()) for g, k in KINDS.items()}
# words of the tables Review and Findings, and of translation-qa-report/1
ALSO = {"meaning": "accuracy", "role": "interface", "urgency": "domain/urgency", "format": "technical", "culture": "locale/culture", "fit": "interface/overflow", "naturalness": "fluency/unnatural", "consistency": "style/inconsistent", "sounds-translated": "fluency/unnatural"}
NO_SPACES = ("zh", "ja", "th", "lo", "km", "my", "bo")
TOP = {"model", "name", "version", "like", "for", "decided_by", "decided_on", "unit", "per", "limit", "pass_mark", "least", "read", "points", "caps", "categories", "rules", "scopes", "repeats", "needs"}
SCOPE = {"name", "where", "why", "unit", "per", "limit", "pass_mark", "least", "read", "points", "caps", "categories", "needs"}
STATES = ("", "open", "corrected", "resolved")
DECIDES = ("State", "Answer", "Answer_Reason", "Decision", "Decided_By", "Decision_Reason", "Repaired_In", "Defect_ID")
READ = ["Key", "Locale", "Scope", "Source_Text", "Checks"]                 # which texts a result is about; Checks: who looked, when it is known
HEADS = ["Locale", "Scope", "Result", "Score", "Pass_Mark", "Points_Per", "Limit", "Per", "Gate", "Open_Critical_Major", "Texts_Read", "Texts_In_Scope", "Units_Read", "Critical", "Major", "Minor", "Preference", "Source_Faults", "Points", "Defects", "Suspected", "Contested", "Score_If_All_Confirmed", "Result_If_All_Confirmed", "Why", "Heaviest", "Model", "Model_Sha", "Decided_By"]


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def shipped():
    for p in (HERE.parent / "references" / "quality-models.json", HERE.parent / "refs" / "quality-models.json"):
        if p.is_file():
            have = json.loads(p.read_text(encoding="utf-8"))
            return {k: dict(m, rules=have["rules"] + m.get("rules", [])) for k, m in have["models"].items()}       # the same rules in all, or one fault would weigh differently by kind of text
    raise ValueError("quality-models.json is not there")


def number(x, least=0.0, over=False):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and (x > least if over else x >= least)


# ---- the model

def merged(model, scope):
    """The model as it holds in one scope: what the scope says, and the rest from the model."""
    out = {k: model.get(k) for k in ("unit", "per", "limit", "pass_mark", "least", "read", "needs")}
    out.update({k: scope[k] for k in out if k in scope})
    out["read"] = "all" if out["read"] is None else out["read"]
    out["points"] = {**model.get("points", {}), **scope.get("points", {})}
    out["caps"] = {**model.get("caps", {}), **scope.get("caps", {}), "Critical": 0}
    out["categories"] = {g: dict(v) for g, v in model.get("categories", {}).items()}
    for g, v in scope.get("categories", {}).items():
        old = out["categories"].get(g, {})
        out["categories"][g] = {**old, **v, "kinds": {**old.get("kinds", {}), **v.get("kinds", {})}, "points": {**old.get("points", {}), **v.get("points", {})}}
    out["rules"], out["name"] = model.get("rules", []), scope.get("name", "everything else")
    return out


def faults(model):
    """What keeps a model from being used. A field nobody knows is a fault: a wish that was not understood must not look granted."""
    bad = []
    if not isinstance(model, dict) or model.get("model") != "quality-model/1":
        return ["the field model must be \"quality-model/1\""]

    def part(x, at, known):
        bad.extend("%s: the field \"%s\" is not known" % (at, k) for k in x if k not in known)
        if x.get("unit") not in UNITS:
            bad.append("%s: unit is one of %s" % (at, ", ".join(UNITS)))
        bad.extend("%s: %s must be a number above 0" % (at, k) for k in ("per", "limit") if not number(x.get(k), 0, True))
        if not number(x.get("pass_mark"), 0, True) or x["pass_mark"] >= 100:
            bad.append("%s: pass_mark lies between 0 and 100" % at)
        if not number(x.get("least", 0)):
            bad.append("%s: least is a number of units" % at)
        r = x.get("read", "all")
        if r != "all" and not (number(r, 0, True) and r <= 1):
            bad.append("%s: read is \"all\" or a share such as 0.2" % at)
        for n in x.get("needs") or ():
            if n not in ("Evidence_Target", "Consequence", "Fix", "Reason"):
                bad.append("%s: needs can name Evidence_Target, Consequence, Fix, Reason" % at)

    def points(p, at, whole):
        bad.extend("%s: points for \"%s\": only Critical, Major and Minor have points. A Preference counts as nothing" % (at, k) for k in p if k not in LEVELS[:3])
        have = [p.get(s) for s in LEVELS[:3]]
        if any(v is not None and not number(v, 0, True) for v in have) or whole and None in have:
            bad.append("%s: Critical, Major and Minor need points above 0" % at)
        elif None not in have and not have[0] > have[1] > have[2]:
            bad.append("%s: a Critical has to weigh more than a Major, and that more than a Minor" % at)

    def categories(c, at, base):
        for g, v in c.items():
            if g not in KINDS:
                bad.append("%s: the group \"%s\" is not known. Groups: %s. A kind of your own goes into one of them, under kinds" % (at, g, ", ".join(KINDS)))
                continue
            here = "%s, %s" % (at, g)
            if g == "source":
                bad.append("%s: a fault of the source belongs to its owner. It is listed and never counted against a translation" % here)
            bad.extend("%s: the field \"%s\" is not known" % (here, k) for k in v if k not in ("weight", "points", "kinds"))
            if not number(v.get("weight", 1), 0, g == "accuracy"):
                bad.append("%s: the weight must be a number%s" % (here, " above 0: meaning always counts" if g == "accuracy" else ", 0 to leave the group out of the score"))
            points({**base, **v.get("points", {})}, here, True)
            for k, w in v.get("kinds", {}).items():
                bad.extend("%s/%s: the field \"%s\" is not known" % (here, k, f) for f in w if f not in ("weight", "means", "example"))
                if k not in KINDS[g] and not str(w.get("means", "")).strip():
                    bad.append("%s/%s: a kind of your own needs \"means\", or two reviewers will read it in two ways" % (here, k))
                if not number(w.get("weight", 1), 0, g == "accuracy"):
                    bad.append("%s/%s: the weight must be a number" % (here, k))

    base = model.get("points", {})
    part(model, "model", TOP)
    points(base, "model", True)
    categories(model.get("categories", {}), "model", base)
    for at, x in [("model", model)] + [("scope %s" % s.get("name"), s) for s in model.get("scopes", [])]:
        for k, v in (x.get("caps") or {}).items():
            if k not in ("Major", "Minor") or not number(v):
                bad.append("%s: caps can name Major and Minor with a number. One Critical always fails" % at)
    if not str(model.get("name", "")).strip() or not str(model.get("version", "")).strip():
        bad.append("model: name and version are needed; every result carries them")
    if model.get("repeats", "each") not in ("each", "once"):
        bad.append("model: repeats is each or once")
    for n, r in enumerate(model.get("rules", []), 1):
        at = "rule %s" % (r.get("name") or n)
        bad.extend("%s: the field \"%s\" is not known" % (at, k) for k in r if k not in ("name", "category", "where", "at_least", "why"))
        if "where" in r:
            bad.append("%s: a rule can no longer name texts (where: %s). A fault is as severe in one place as in another. Take where out, and the rule holds for every text; or be stricter there with a scope: the same where, with caps, points, weights or a limit. What the place risks belongs into the release decision" % (at, json.dumps(r["where"], ensure_ascii=False)))
        if r.get("at_least") not in ("Critical", "Major", "Minor"):
            bad.append("%s: at_least is Critical, Major or Minor. A rule can raise a severity, never lower it" % at)
        if not r.get("category"):
            bad.append("%s: category is missing. A rule says for which kind of fault it holds" % at)
        if r.get("category") and place(r["category"], model)[0] is None:
            bad.append("%s: the category \"%s\" is not known" % (at, r["category"]))
    seen = []
    for s in model.get("scopes", []):
        at = "scope %s" % s.get("name")
        if not s.get("name") or not s.get("where"):
            bad.append("%s: needs a name and where" % at)
            continue
        if s["name"] in [x["name"] for x in seen] or s["name"] == "everything else":
            bad.append("%s: the name is taken" % at)
        twin = next((x["name"] for x in seen if all(k in s["where"] and set(map(str, listed(s["where"][k]))) <= set(map(str, listed(v))) for k, v in x["where"].items())), None)
        if twin:
            bad.append("%s: never reached, scope %s before it takes all its texts. The narrower one stands first" % (at, twin))
        seen.append(s)
        bad.extend("%s: the field \"%s\" is not known" % (at, k) for k in s if k not in SCOPE)
        whole = merged(model, s)
        whole.pop("rules"), whole.pop("caps"), whole.pop("name")
        part(whole, at, SCOPE)
        points(whole["points"], at, True)
        categories(whole["categories"], at, whole["points"])
    return list(dict.fromkeys(bad))


def listed(v):
    return v if isinstance(v, list) else [v]


def load(path):
    try:
        model = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
        bad = faults(model)
    except (AttributeError, TypeError) as err:
        raise ValueError("%s is not built like a model: %s" % (path, err))
    if bad:
        raise ValueError("%s cannot be used:\n  %s" % (path, "\n  ".join(bad)))
    return model


def sha(model):
    """Two results can be compared only when this is the same. Who decided it, and when, is no part of the numbers."""
    return hashlib.sha256(json.dumps({k: v for k, v in model.items() if k not in ("decided_by", "decided_on", "for", "like")}, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


def place(category, model):
    """(group, kind) of what a reviewer wrote; group None when it is unknown or could be two things."""
    said = re.sub(r"\s*[:/>]\s*", "/", (category or "").strip().lower()).replace(" ", "-").strip("/")
    said = ALSO.get(said, said)
    own = {g: set(KINDS[g]) for g in KINDS}
    for x in [model] + model.get("scopes", []):
        for g, v in x.get("categories", {}).items():
            own.setdefault(g, set()).update(v.get("kinds", {}))
    group, _, kind = said.partition("/")
    group = ALSO.get(group, group).split("/")[0]
    if group in own:
        return group, kind if kind in own[group] else ""
    homes = [g for g in own if said in own[g]]
    return (homes[0], said) if len(homes) == 1 else (None, said)


def fits(where, row):
    """Does a text fall under this? Every column has to match; Locale "de" also means de-DE."""
    for column, wanted in where.items():
        have = str(row.get(column, "")).strip().lower()
        if not any(have == str(w).strip().lower() or column == "Locale" and have.startswith(str(w).strip().lower() + "-") for w in listed(wanted)):
            return False
    return True


def scope_of(model, row):
    return next((s for s in model.get("scopes", []) if fits(s["where"], row)), {})


# ---- counting

def units(unit, row):
    text = row.get("Source_Text") or row.get("EN") or row.get("Source") or ""
    if unit == "texts":
        return 1
    if not text:
        raise ValueError("%s: no source text, so no %s can be counted. Give --context" % (row.get("Key"), unit))
    bare = re.sub(r"\{[^{}]*\}|%\d*\$?[a-z@]|<[^>]+>", " ", text)
    if unit == "characters":
        return len(re.sub(r"\s", "", bare))
    if (row.get("Source_Locale") or "").lower().split("-")[0] in NO_SPACES:
        raise ValueError("the source language %s writes no spaces between words: count characters or texts" % row["Source_Locale"])
    return len(re.findall(r"\w+(?:['’-]\w+)*", bare))


def weigh(rules, model, finding):
    """(severity it is counted with, points, group/kind, remark) of one finding."""
    sev = finding["Severity"]
    group, kind = place(finding.get("Category", ""), model)
    name, note = "/".join(filter(None, (group, kind))) if group else "not stated", ""
    if group == "source":
        return sev, 0.0, name, note
    for r in rules["rules"]:
        g, k = place(r["category"], model)
        if g == group and (not k or k == kind) and LEVELS.index(r["at_least"]) < LEVELS.index(sev):
            sev = r["at_least"]
            note = "counted as %s, the reviewer said %s: %s" % (sev, finding["Severity"], r.get("why") or r.get("name", "rule"))
    if sev == "Preference":
        return sev, 0.0, name, note
    if group:
        c = rules["categories"].get(group, {})
        base = {**rules["points"], **c.get("points", {})}[sev]
        w = c.get("weight", 1) * c.get("kinds", {}).get(kind, {}).get("weight", 1)
    else:                                                                # nobody knows what it is: it counts like the heaviest, not like nothing
        base, w = rules["points"][sev], max([1] + [c.get("weight", 1) for c in rules["categories"].values()])
        note = (note + "; " if note else "") + "category \"%s\" is not known or could be two; counted like the heaviest group" % finding.get("Category", "")
    return sev, base * (max(1, w) if sev == "Critical" else w), name, note  # a Critical never weighs less than its points


def standing(f):
    """Finding or defect? Read from what the translator answered and a named person decided; there is no third field to keep in step."""
    if f["Decision"]:
        return {"confirmed": "CONFIRMED", "withdrawn": "REJECTED"}[f["Decision"]]
    return "CONFIRMED" if f["Answer"] == "accepted" else "SUSPECTED"


def name_all(rows):
    """Every finding gets a code. The same finding gets the same one in the next count, so that a decision finds it again."""
    seen = {r["Finding_ID"] for r in rows if r.get("Finding_ID")}
    if len(seen) < sum(bool(r.get("Finding_ID")) for r in rows):
        raise ValueError("findings: a Finding_ID stands twice")
    out = []
    for r in rows:
        if not r.get("Finding_ID"):
            base = "F-" + hashlib.sha256(json.dumps([r.get(h, "").strip().lower() for h in ("Key", "Locale", "Category", "Evidence_Target", "Reason")], ensure_ascii=False).encode("utf-8")).hexdigest()[:10]
            code, n = base, 2
            while code in seen:
                code, n = "%s-%d" % (base, n), n + 1
            seen.add(code)
            r = dict(r, Finding_ID=code)
        out.append(r)
    return out


def decide(rows, decided):
    """(findings with the decisions of a table, codes that fit nothing now)"""
    rows, by = name_all(rows), {}
    for d in decided:
        if not d.get("Finding_ID") or d["Finding_ID"] in by:
            raise ValueError("decisions: every line needs a Finding_ID of its own")
        by[d["Finding_ID"]] = d
    out = [{**r, **{h: by[r["Finding_ID"]][h] for h in DECIDES if by.get(r["Finding_ID"], {}).get(h)}} for r in rows]
    return out, sorted(set(by) - {r["Finding_ID"] for r in rows})


def read_findings(rows, known, model, strict=True):
    out = []
    for n, r in enumerate(name_all(rows), 2):
        at = "findings, line %d (%s %s)" % (n, r.get("Key", "?"), r.get("Locale", "?"))
        if r.get("Verdict", "").upper() == "PASS" and not r.get("Severity") or r.get("Severity", "").lower() in ("none", "no fault"):
            continue
        r = dict(r)
        sev = (r.pop("Said_Severity", "") or r.get("Severity", "")).title()   # tables counted before had the raised one under Severity
        sev = {"Suggestion": "Preference"}.get(sev, sev)
        if sev not in LEVELS:
            raise ValueError("%s: the severity is \"%s\". Known: Critical, Major, Minor, Preference or Suggestion" % (at, r.get("Severity", "")))
        if (r.get("Key"), r.get("Locale")) not in known:
            raise ValueError("%s: this text is not among those that were read" % at)
        state, answer, decision = (r.get(h, "").lower() for h in ("State", "Answer", "Decision"))
        if state.split(",")[0] not in STATES:
            raise ValueError("%s: the state is \"%s\". Known: open, corrected (not checked again), resolved" % (at, r["State"]))
        if answer not in ("", "accepted", "contested") or decision not in ("", "confirmed", "withdrawn"):
            raise ValueError("%s: Answer is accepted or contested, Decision is confirmed or withdrawn" % at)
        if answer == "contested" and not r.get("Answer_Reason"):
            raise ValueError("%s: contested without Answer_Reason" % at)
        if decision and not (r.get("Decided_By") and r.get("Decision_Reason")):
            raise ValueError("%s: %s needs Decided_By and Decision_Reason" % (at, decision))
        rules = merged(model, scope_of(model, known[r["Key"], r["Locale"]]))
        gone = [h for h in rules["needs"] or () if strict and sev != "Preference" and not r.get(h)]
        if gone:
            raise ValueError("%s: the model asks for %s" % (at, ", ".join(gone)))
        out.append(dict(r, Severity=sev, State=state.split(",")[0] or "open", Answer=answer, Decision=decision))
    roots = collections.defaultdict(set)
    for r in out:
        if r.get("Defect_ID") and r["Decision"] != "withdrawn":
            roots[r["Defect_ID"]].add(place(r.get("Category", ""), model)[0] == "source")
    mixed = sorted(d for d, x in roots.items() if len(x) > 1)
    if mixed:                                                            # otherwise a fault of the source would still be charged to some languages
        raise ValueError("defect %s: the source is named as the fault in one finding and not in another. One defect has one cause: decide, or split it" % mixed[0])
    return out


def verdict(rules, count, norm, enough):
    over = ["%d %s, allowed %g" % (count[s], s, rules["caps"][s]) for s in ("Critical", "Major", "Minor") if s in rules["caps"] and count[s] > rules["caps"][s]]
    if over:
        return "FAIL", "; ".join(over)
    if not enough:
        return "TOO_SMALL", "fewer than %g %s were read, and not all of the scope: the findings hold, a score does not" % (rules["least"], rules["unit"])
    if norm > rules["limit"]:
        return "FAIL", "%.1f points for %g %s, allowed %g" % (norm, rules["per"], rules["unit"], rules["limit"])
    return "PASS", ""


def score(model, read, findings, everything=(), strict=True):
    """(lines, findings with points). read: the texts that were really read, with their context. everything: all texts of the scope, to know what was not read."""
    known = {(r["Key"], r["Locale"]): r for r in read}
    if len(known) < len(read):
        raise ValueError("a text stands twice for one language among those that were read")
    if not known:
        raise ValueError("no text was read, so there is nothing to score")
    whole, groups, totals = collections.Counter(), collections.defaultdict(list), collections.Counter()
    for r in read:
        groups[r["Locale"], scope_of(model, r).get("name", "everything else")].append(r)
    for r in everything:
        totals[r["Locale"], scope_of(model, r).get("name", "everything else")] += 1
    named, listed_ = {s["name"]: s for s in model.get("scopes", [])}, []
    held = collections.defaultdict(list)
    found = read_findings(findings, known, model, strict)
    for f in sorted(found, key=lambda f: standing(f) != "CONFIRMED"):     # confirmed ones first: a suspicion must not take the place of a defect
        row = known[f["Key"], f["Locale"]]
        rules = merged(model, scope_of(model, row))
        sev, pts, name, note = weigh(rules, model, f)
        x = dict(f, Counted_Severity=sev, Category=name, Points=pts, Scope=rules["name"], Note=note, Confirmation=standing(f), Points_If_Confirmed=pts)
        if f["Decision"] == "withdrawn":
            x.update(Points=0.0, Points_If_Confirmed=0.0, Note="withdrawn by %s: %s" % (f["Decided_By"], f["Decision_Reason"]))
        elif model.get("repeats") == "once" and sev in ("Major", "Minor") and (f.get("Evidence_Target") or f.get("Defect_ID")):
            same = (f["Locale"], rules["name"], f["Defect_ID"]) if f.get("Defect_ID") else (f["Locale"], rules["name"], name, f["Evidence_Target"].lower(), " ".join((row.get("Source_Text") or "").lower().split()) if name.startswith("accuracy") else "")
            if whole[same]:
                x.update(Points=0.0, Points_If_Confirmed=0.0, Note="the same fault again; counted once")
            whole[same] += 1
        if x["Confirmation"] == "SUSPECTED":
            x["Points"] = 0.0
        held[f["Locale"], rules["name"]].append(x)
        listed_.append(x)
    lines = []
    for (loc, name), texts in sorted(groups.items()):
        rules, mine = merged(model, named.get(name, {})), held[loc, name]
        n = sum(units(rules["unit"], t) for t in texts)
        total = max(totals[loc, name], len(texts))
        live = [f for f in mine if f["Decision"] != "withdrawn"]
        ours = [f for f in live if not f["Category"].startswith("source")]
        counted = [f for f in ours if "counted once" not in f["Note"]]
        sure = [f for f in counted if f["Confirmation"] == "CONFIRMED"]
        open_question = [f for f in ours if f["Confirmation"] == "SUSPECTED"]
        fought = [f for f in open_question if f["Answer"] == "contested"]
        enough = n >= (rules["least"] or 0) or bool(totals[loc, name]) and len(texts) >= total

        def judged(fs):
            c, p = collections.Counter(f["Counted_Severity"] for f in fs), sum(f["Points_If_Confirmed"] for f in fs)
            norm = p * rules["per"] / n if n else 0.0
            return c, p, norm, verdict(rules, c, norm, enough)

        count, points, norm, (result, why) = judged(sure)
        _, _, all_norm, (all_result, all_why) = judged(counted)
        if rules["read"] == "all" and totals[loc, name] and len(texts) < total and result == "PASS":
            result, why = "INCOMPLETE", "every text of this scope has to be read; %d were not" % (total - len(texts))
        if result == "PASS" and all_result != "PASS":
            result, why = "UNDECIDED", "%d findings are not decided, and with them it would be: %s" % (len(open_question), all_why)
        mark = lambda v: "%.1f" % max(0, 100 - (100 - rules["pass_mark"]) * v / rules["limit"])
        if result == "PASS" and not totals[loc, name]:
            why = "how many texts the scope has was not given"
        open_ = [f for f in live if f["Counted_Severity"] in ("Critical", "Major") and f["State"] != "resolved"]
        by = collections.Counter()
        for f in sure:
            by[f["Category"]] += f["Points"]
        lines.append({"Locale": loc, "Scope": name, "Result": result, "Score": "" if result in ("TOO_SMALL", "INCOMPLETE", "UNDECIDED") else mark(norm), "Pass_Mark": rules["pass_mark"], "Points_Per": "%.1f" % norm, "Limit": rules["limit"], "Per": "%g %s" % (rules["per"], rules["unit"]),
                      "Gate": "OPEN" if open_ else "CLEAR", "Open_Critical_Major": len(open_), "Texts_Read": len(texts), "Texts_In_Scope": total if totals[loc, name] else "not given", "Units_Read": n, **{s: count[s] for s in LEVELS}, "Source_Faults": sum(f["Confirmation"] == "CONFIRMED" for f in live if f not in ours), "Points": "%g" % round(points, 2),
                      "Defects": len({f.get("Defect_ID") or f["Finding_ID"] for f in live if f["Confirmation"] == "CONFIRMED" and f["Counted_Severity"] != "Preference"}), "Suspected": len(open_question), "Contested": len(fought),
                      "Score_If_All_Confirmed": "" if result in ("TOO_SMALL", "INCOMPLETE") else mark(all_norm), "Result_If_All_Confirmed": all_result, "Why": why, "Heaviest": "; ".join("%s %g" % (k, round(v, 2)) for k, v in by.most_common(3) if v), "Model": "%s %s" % (model["name"], model["version"]), "Model_Sha": sha(model), "Decided_By": model.get("decided_by") or "nobody yet: a draft"})
    return lines, listed_


def from_run(folders):
    """(read, findings, everything) of closed runs: what the reviewers said about the words that stand there at the end. One fault two roles saw counts once."""
    try:
        import l10n_rounds as lr
    except ImportError:
        raise ValueError("--run needs l10n_rounds.py, which stands in the scripts of xnm-translation and xnm-release-readiness")
    read, out, every = [], [], []
    for folder in folders:
        run, strings = lr.load(folder), {x["Key"]: x for x in rows_of(pathlib.Path(folder) / "strings.csv")}
        final, at = rows_of(pathlib.Path(folder) / "translations.csv"), collections.defaultdict(list)
        for x in final:
            row = dict(strings[x["Key"]], Locale=x["Locale"], Source_Locale=run["source"])
            if not row.get("Source_Text"):
                row["Source_Text"] = lr.source(strings[x["Key"]])
            every.append(row)
            if re.search(r"\breview: (?!NOT_RUN)", x.get("Evidence", "")) and x.get("Candidate"):
                read.append(dict(row, Checks="+".join(sorted(k for k, m in re.findall(r"(\w+): (\w+)", x["Evidence"]) if m != "NOT_RUN"))))
                at[x["Candidate"]].append((x["Key"], x["Locale"]))
        worst = {}
        for name in run["folders"]:
            role = name.split("/")[-1]
            if role not in ("review", "fluency", "semantics", "place"):
                continue
            for f in lr.returned(folder, run, name) or []:
                sev = f.get("Severity", "").strip().title()
                if f.get("Verdict", "").strip().upper().startswith("PASS") and not sev:
                    continue
                kind = f.get("Category") or ("accuracy" if role == "semantics" else "")
                group = place(kind, {})[0] or kind
                if role == "semantics" and place(kind, {})[0] is None:
                    kind = group = "accuracy"
                for k, loc in at.get(f.get("ID"), ()):
                    old = worst.get((k, loc, group))
                    if sev not in LEVELS:
                        sev = "Major"                                    # a fault without a severity is not taken as small
                    if not old or LEVELS.index(sev) < LEVELS.index(old["Severity"]):
                        worst[k, loc, group] = {"Key": k, "Locale": loc, "Severity": sev, "Category": kind, "Evidence_Target": f.get("Evidence", ""), "Reason": f.get("Reason", ""), "State": "open", "Found_By": role}
        out += list(worst.values())
    return read, out, every


def joined(rows, context):
    info = {c["Key"]: c for c in context}
    lost = [r["Key"] for r in rows if context and r["Key"] not in info]
    if lost:
        raise ValueError("not in the context: " + ", ".join(lost[:10]))
    return [{**info.get(r["Key"], {}), **{k: v for k, v in r.items() if v}} for r in rows]


def each(context, locales):
    return [dict(c, Locale=loc) for loc in locales for c in context if (c.get("Context_Status") or "").upper() != "OUT_OF_SCOPE"]


def sample(model, context, locales, seed):
    """The texts to read: whole scopes, or a draw. The same draw in every language, so that languages can be compared."""
    order = list(range(len(context)))
    random.Random(seed).shuffle(order)
    rank = {context[i]["Key"]: n for n, i in enumerate(order)}
    groups, out = collections.defaultdict(list), []
    for r in each(context, locales):
        groups[r["Locale"], scope_of(model, r).get("name", "everything else")].append(r)
    named = {s["name"]: s for s in model.get("scopes", [])}
    for (loc, name), texts in groups.items():
        rules = merged(model, named.get(name, {}))
        have, share = 0, rules["read"]
        for n, t in enumerate(sorted(texts, key=lambda t: rank[t["Key"]])):
            if share != "all" and n >= share * len(texts) and have >= (rules["least"] or 0):
                break
            have += units(rules["unit"], t)
            out.append({"Key": t["Key"], "Locale": loc, "Scope": name, "Risk": t.get("Risk", ""), "Drawn": "all" if share == "all" else "seed %s" % seed, "Read": "", "Reviewer": ""})
    return out


def calibrate(model, past):
    """What the project accepted and refused so far, against the points. It proposes; the limit is set by a person."""
    groups = collections.defaultdict(lambda: ([], []))
    for n, r in enumerate(past, 2):
        said = r.get("Accepted", "").lower()
        try:
            v = float(r.get("Points_Per", ""))
        except ValueError:
            raise ValueError("past, line %d: Points_Per is no number" % n)
        if r.get("Result") == "UNDECIDED":
            raise ValueError("past, line %d: its findings are not decided, so its points are not known" % n)
        if said not in ("yes", "no"):
            raise ValueError("past, line %d: Accepted is yes or no" % n)
        if r.get("Model_Sha") and r["Model_Sha"] != sha(model):
            raise ValueError("past, line %d: counted with another model. Score that delivery again with this one" % n)
        groups[r.get("Scope") or "everything else"][said == "no"].append(v)
    out = []
    for name, (yes, no) in groups.items():
        limit = merged(model, next((s for s in model.get("scopes", []) if s["name"] == name), {}))["limit"]
        if len(yes) < 3 or len(no) < 3:
            says = "too few: at least three accepted and three refused deliveries are needed (%d and %d here)" % (len(yes), len(no))
        elif max(yes) < min(no):
            says = "people drew the line between %g and %g; %g lies in the middle. The model says %g" % (max(yes), min(no), round((max(yes) + min(no)) / 2, 1), limit)
        else:
            says = "the points do not separate what people accepted (up to %g) from what they refused (from %g). Look at the weights and at these deliveries before the limit" % (max(yes), min(no))
        out.append((name, says))
    return out


def show(model):
    """The model as Markdown, in words of somebody who has to decide it."""
    out = ["# %s, version %s" % (model["name"], model["version"]), "", "Decided by: %s. Fingerprint %s." % (model.get("decided_by") or "**nobody yet, this is a draft**", sha(model)), "", "| Scope | Texts | Allowed points | Critical / Major / Minor | Most allowed | Read | Score needed |", "|---|---|---|---|---|---|---|"]
    for s in model.get("scopes", []) + [{}]:
        r = merged(model, s)
        out.append("| %s | %s | %g for %g %s | %s | %s | %s, at least %g %s | %g |" % (r["name"], "; ".join("%s: %s" % (k, ", ".join(map(str, listed(v)))) for k, v in s.get("where", {}).items()) or "all others", r["limit"], r["per"], r["unit"], " / ".join("%g" % r["points"][x] for x in LEVELS[:3]),
                                                               ", ".join("%s %g" % x for x in r["caps"].items()), "all" if r["read"] == "all" else "%g %%" % (100 * r["read"]), r["least"] or 0, r["unit"], r["pass_mark"]))
    out += ["", "| Fault | Weight | Means |", "|---|---|---|"]
    for s in [{}] + [s for s in model.get("scopes", []) if s.get("categories")]:
        cats = merged(model, s)["categories"] if s else model.get("categories", {})
        at = " (%s)" % s["name"] if s else ""
        for g in KINDS if not s else s["categories"]:
            if g == "source":
                continue
            c = cats.get(g, {})
            out.append("| %s%s | %g%s | |" % (g, at, c.get("weight", 1), "; points " + ", ".join("%s %g" % x for x in c["points"].items()) if c.get("points") else ""))
            out += ["| %s/%s%s | %g × %g | %s |" % (g, k, at, c.get("weight", 1), w.get("weight", 1), w.get("means", "")) for k, w in c.get("kinds", {}).items()]
    out += ["| source | never counted | goes to the owner of the source |"]
    if model.get("rules"):
        out += ["", "| Rule, in every text | Faults | Counted at least as | Why |", "|---|---|---|---|"] + ["| %s | %s | %s | %s |" % (r.get("name", ""), r["category"], r["at_least"], r.get("why", "")) for r in model["rules"]]
    out += ["", "The same fault again: %s. Every finding needs: %s." % ("counted once" if model.get("repeats") == "once" else "counted each time", ", ".join(model.get("needs") or ["severity and category"])), "Fixed for every project: one Critical fails, an open Critical or Major stops the text whatever the score and before anybody has confirmed it, only confirmed findings take points, a Preference counts as nothing."]
    return "\n".join(out)


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def new(path):
    if pathlib.Path(path).exists():
        raise ValueError("%s exists and is not replaced" % path)
    return pathlib.Path(path)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    do, out = argv[0] if argv else "", option(argv, "--out")
    locales = [x.strip() for x in option(argv, "--locales").split(",") if x.strip()]
    try:
        if do == "models":
            print("\n".join("%-10s %s" % (k, v["for"]) for k, v in shipped().items()))
            return 0
        if do == "start" and out:
            have, like = shipped(), option(argv, "--like", "interface")
            if like not in have:
                raise ValueError("no model \"%s\"; there are: %s" % (like, ", ".join(have)))
            m = {"model": "quality-model/1", "name": option(argv, "--name", "project"), "version": "1", "like": like, "decided_by": "", "decided_on": "", "repeats": "each", "needs": ["Evidence_Target"], "read": "all", **{k: v for k, v in have[like].items() if k != "for"}}
            new(out).write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("%s written, a draft like \"%s\". Its numbers are a start, not a measurement: `show` it to whoever decides" % (out, like))
            return 0
        if len(argv) < 2 or do not in ("check", "show", "sample", "score", "calibrate"):
            print(__doc__)
            return 2
        model = load(argv[1])
        if do == "show":
            print(show(model))
            return 0
        context = rows_of(option(argv, "--context")) if option(argv, "--context") else []
        if do == "check":
            print("%s %s can be used. Fingerprint %s%s" % (model["name"], model["version"], sha(model), "" if model.get("decided_by") else ". Nobody has decided it: results say so"))
            if context:
                rows = each(context, locales or [""])
                columns = {k for x in model.get("scopes", []) for k in x.get("where", {})} - {"Locale"}
                for k in sorted(columns - set(context[0])):
                    print("note the context has no column %s: what asks for it holds for no text" % k)
                count = collections.Counter((r["Locale"], scope_of(model, r).get("name", "everything else")) for r in rows)
                for loc in locales or [""]:
                    for s in [x["name"] for x in model.get("scopes", [])] + ["everything else"]:
                        print("  %s%s: %d texts" % (loc + " " if loc else "", s, count[loc, s]))
            return 0
        if do == "sample" and len(argv) > 2 and out and locales:
            rows = sample(model, rows_of(argv[2]), locales, option(argv, "--seed", "1"))
            put(new(out), rows, ["Key", "Locale", "Scope", "Risk", "Drawn", "Read", "Reviewer"])
            print("%d texts to read. Whoever read one writes yes under Read; only these count" % len(rows))
            return 0
        if do == "calibrate" and len(argv) > 2:
            print("\n".join("%s: %s" % x for x in calibrate(model, rows_of(argv[2]))))
            return 0
        if do == "score" and out:
            if "--run" in argv:
                runs = []
                for a in argv[argv.index("--run") + 1:]:
                    if a.startswith("--"):
                        break
                    runs.append(a)
                read, found, every = from_run(runs)
            else:
                if len(argv) < 3 or argv[2].startswith("--") or not option(argv, "--read"):
                    raise ValueError("needed: findings.csv and --read with the texts that were read. Without them nobody knows how many texts had no fault")
                rows = rows_of(option(argv, "--read"))
                rows = [r for r in rows if r.get("Read", "").lower() in ("yes", "x", "1", "true")] if rows and "Read" in rows[0] else rows
                read, found = joined(rows, context), rows_of(argv[2])
                every = each(context, sorted({r["Locale"] for r in read})) if context else []
            gone = []
            if option(argv, "--decisions"):
                found, gone = decide(found, rows_of(option(argv, "--decisions")))
            beside, texts = (pathlib.Path(out).with_name(pathlib.Path(out).stem + x) for x in ("-findings.csv", "-read.csv"))
            new(out), new(beside), new(texts)
            lines, listed_ = score(model, read, found, every, "--run" not in argv)            # sessions of a run fill other columns
            put(out, lines, HEADS)
            first = ["Finding_ID", "Defect_ID", "Key", "Locale", "Scope", "Confirmation", "Severity", "Counted_Severity", "Category", "Points", "Points_If_Confirmed", "Note"] + list(DECIDES[:-1])
            put(beside, listed_, first + [k for k in dict.fromkeys(k for r in listed_ for k in r) if k not in first])
            put(texts, [dict(r, Scope=scope_of(model, r).get("name", "everything else"), Source_Text=r.get("Source_Text") or r.get("EN") or r.get("Source") or "") for r in read], READ)
            for x in lines:
                print("%-8s %-20s %-9s %5s of 100 (needs %s)  gate %s%s%s" % (x["Locale"], x["Scope"], x["Result"], x["Score"] or "-", x["Pass_Mark"], x["Gate"], "  " + x["Why"] if x["Why"] else "", "  %d suspected; if all are confirmed %s" % (x["Suspected"], x["Result_If_All_Confirmed"]) if x["Suspected"] else ""))
            if gone:
                print("note %d decisions fit no finding of today, first %s: the words or the finding changed" % (len(gone), gone[0]))
            print("A pass is no approval and opens no gate" + ("" if model.get("decided_by") else ". Nobody has decided this model yet"))
            return 1 if any(x["Result"] != "PASS" or x["Gate"] == "OPEN" for x in lines) else 0
        print(__doc__)
        return 2
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
