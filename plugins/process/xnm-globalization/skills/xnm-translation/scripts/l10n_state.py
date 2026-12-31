#!/usr/bin/env python3
"""What each translation was made from and what has been checked; after a change, exactly what has to be looked at again. Standard library only.

  python l10n_state.py record state.db strings.csv translations.csv [--project P]            what was used, first time or after work was done
  python l10n_state.py checked state.db results.csv [--strings strings.csv --project P]       results of checks: Key, Locale, Dimension, Verdict, Evidence, Target
  python l10n_state.py impact state.db strings.csv [--project P] [--out impact.csv] [--report Impact.xlsx] [--apply]
  python l10n_state.py todo state.db [--dimension "Visual QA"] [--out todo.csv]               what is not valid now
  python l10n_state.py release state.db --locale de-DE [--out ready.csv]                      what may go out, and what stands in the way of the rest

Eight things are kept apart for each translation: Translation, Semantic QA, Terminology QA, Linguistic QA, Technical QA, Visual QA, Domain QA, Release approval.
States: VALID, STALE (made from something that is gone), RECHECK_REQUIRED (may still hold, has to be looked at), BLOCKED, SUPERSEDED, NOT_VERIFIED.
A wider button asks for another look at the picture, not for another translation. A word that is new in the glossary is searched in all texts, since no
earlier record can name it. What was never recorded counts as not verified. `impact` changes nothing without --apply. state.db belongs to one project.
"""
import collections, csv, datetime, hashlib, json, pathlib, re, sqlite3, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import project_book as pb
import qa_check as qa

DIMS = ("Translation", "Semantic QA", "Terminology QA", "Linguistic QA", "Technical QA", "Visual QA", "Domain QA", "Release approval")
VALID, STALE, RECHECK, BLOCKED, SUPERSEDED, UNSEEN = "VALID", "STALE", "RECHECK_REQUIRED", "BLOCKED", "SUPERSEDED", "NOT_VERIFIED"
ORDER = {VALID: 0, UNSEEN: 1, RECHECK: 2, STALE: 3, BLOCKED: 4, SUPERSEDED: 5}
# parts of a text's record that have a fingerprint of their own
PARTS = {"source": ("Source_Text", "Source", "EN"), "meaning": ("Meaning", "Actor", "Action", "Object", "Trigger", "Polarity", "Modality", "Exception", "Consequence"),
         "context": ("Screen", "Role", "Component", "State", "Condition", "Beside", "Leads_To", "Context"), "requirement": ("Requirement_ID", "Requirement", "Requirement_Version"),
         "size": ("Width", "Height", "Max_Lines", "Max_Chars", "Layout_Slot"), "font": ("Font", "Font_Size"), "picture": ("Picture", "Node_Revision"), "signal": ("Domain", "Signal", "Domain_Rule")}
ALL = {d: RECHECK for d in DIMS}
# what a change reaches: dimension -> state. Release approval follows by itself from the others.
REACH = {"source": {"Translation": STALE, "Semantic QA": STALE, "Terminology QA": RECHECK, "Linguistic QA": STALE, "Technical QA": STALE, "Visual QA": RECHECK, "Domain QA": RECHECK},
         "meaning": {"Translation": RECHECK, "Semantic QA": STALE, "Domain QA": RECHECK}, "context": {"Translation": RECHECK, "Semantic QA": RECHECK, "Linguistic QA": RECHECK}, "requirement": {"Translation": RECHECK, "Semantic QA": RECHECK, "Domain QA": STALE},
         "size": {"Visual QA": STALE}, "font": {"Visual QA": STALE}, "picture": {"Visual QA": STALE}, "signal": {"Domain QA": STALE, "Semantic QA": RECHECK},
         "terms": {"Translation": RECHECK, "Terminology QA": STALE}, "restricted": {"Terminology QA": STALE, "Linguistic QA": RECHECK}, "voice": {"Linguistic QA": STALE}, "tone": {"Linguistic QA": STALE}, "guidelines": {"Linguistic QA": STALE}, "locales": {"Linguistic QA": STALE},
         "format": {"Technical QA": STALE, "Linguistic QA": RECHECK}, "markets": {"Linguistic QA": RECHECK, "Technical QA": RECHECK}, "constraints": {"Visual QA": STALE, "Technical QA": RECHECK}, "domain": {"Domain QA": STALE, "Semantic QA": RECHECK}, "content": {"Translation": RECHECK, "Linguistic QA": RECHECK},
         "policy": {"Translation": RECHECK, "Terminology QA": RECHECK, "Technical QA": STALE}, "qa": {"Technical QA": STALE}, "validator": {"Technical QA": STALE}, "relations": {"Linguistic QA": RECHECK}}
DO = {"source": "translate again, then every check", "meaning": "read the context, then compare the meaning", "context": "does the translation still fit this place", "requirement": "compare with the new requirement", "size": "measure again, no new translation", "font": "draw again, look for missing letters", "picture": "look at the picture again", "signal": "check with somebody who knows the function",
      "terms": "put the new word in, then check terms", "restricted": "replace the word that is not allowed", "voice": "read again for the voice", "tone": "read again for the tone", "guidelines": "read again for the rule", "locales": "read again for the rule of the language", "format": "check numbers and forms by script", "markets": "check content for this market",
      "constraints": "measure again", "domain": "check the meaning of the function", "content": "compare with the approved text", "policy": "is it still to be translated", "qa": "run the checks again", "validator": "run the script again", "relations": "read the texts together", "new": "translate and check", "gone": "take out of the delivery", "renamed": "carry over under the new code, look once", "unrecorded": "nothing is known about how it was made: check it all"}
FORMATS = re.compile(r"decimal|group|number|date|time|unit|currency|plural|quote|space|digit|calendar", re.I)
NAMED = {"terms": ("Source", "Context", "Locale", "Domain"), "restricted": ("Forbidden", "Locale"), "voice": ("Attribute", "Locale"), "tone": ("Situation", "Locale"), "guidelines": ("Rule", "Locale"), "locales": ("Locale", "Rule"), "markets": ("Market", "Rule", "Locale"), "constraints": ("Rule", "Screen", "Component", "Locale"),
         "domain": ("Name", "Context"), "content": ("String_ID", "Locale"), "policy": ("String_ID", "Source", "Context", "Locale"), "relations": ("Relation", "From_ID", "To_ID")}
SAYS = ("Target", "Alternatives", "Forbidden", "Do_Not_Translate", "Definition", "Binding", "Locked", "Value", "Formality", "Direction", "Do", "Dont", "Max_Chars", "Text", "Policy", "Protected", "Allowed", "Enabled")
OUT = ["Key", "Locale", "Screen", "Feature", "Cause", "Changed", "Before", "After", "Dimension", "State_Before", "State_Now", "Action", "Present_Text", "Approval"]


def sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def key(row):
    return row.get("Key") or row.get("String_ID", "")


def source(row):
    return next((row[h] for h in PARTS["source"] if row.get(h)), "")


def prints(row):
    return {p: sha([row.get(h, "").strip() for h in heads]) if p != "source" else sha(source(row).strip()) for p, heads in PARTS.items()}


def knowledge(project):
    """{id: {kind, locale, sha, says, row}} of everything the project says that is valid today."""
    out, faults = {}, []
    if project:
        rows, faults, _ = pb.Project(project).load("")
        today = datetime.date.today().isoformat()
        for r in rows:
            k = r["_kind"]
            if k not in NAMED or pb.in_force(r, today) or pb.status(r) == "PROPOSED":
                continue
            kind = "format" if k in ("locales", "markets") and FORMATS.search(r.get("Rule", "")) else k
            name = " / ".join([k] + [pb.plain(r.get(f, "")) if f != "Locale" else r.get(f, "") for f in NAMED[k]] + [r["_scope"]])
            says = {f: r[f] for f in SAYS if r.get(f)}
            if name in out and out[name]["sha"] != sha(says):              # two entries of one name: both count
                name += " / " + r["_at"]
            out[name] = {"kind": kind, "locale": r.get("Locale", ""), "sha": sha(says), "says": " | ".join(says.values()), "row": {f: r.get(f, "") for f in set(NAMED[k]) | set(SAYS) if r.get(f)}}
        facts = {r_: v for r_, v in ((n, pb.Project(project).fact(n)) for n in ("Least check", "Assurance", "Always check", "QA policy")) if v}
        if facts:
            out["qa / project"] = {"kind": "qa", "locale": "", "sha": sha(facts), "says": " | ".join("%s: %s" % x for x in facts.items()), "row": {}}
    code = b"".join((pathlib.Path(__file__).resolve().parent / f).read_bytes() for f in ("qa_check.py", "l10n_signs.py") if (pathlib.Path(__file__).resolve().parent / f).is_file())
    out["validator"] = {"kind": "validator", "locale": "", "sha": hashlib.sha256(code).hexdigest()[:16], "says": "", "row": {}}
    return out, faults


class Words:
    """Which texts hold a word, without reading every text for every word."""

    def __init__(self, strings):
        self.text, self.index = {k: source(s) for k, s in strings.items()}, collections.defaultdict(set)
        for k, t in self.text.items():
            for w in set(re.findall(r"\w+", t.casefold())):
                self.index[w[:4]].add(k)
        self.tight = any(re.search("[\u0e00-\u0eff\u3040-\u30ff\u3400-\u9fff]", t) for t in self.text.values())

    def holding(self, term):
        first = re.findall(r"\w+", term.casefold())
        if not first:
            return set()
        near = set(self.text) if self.tight else self.index.get(first[0][:4], set()) if len(first[0]) >= 4 else set().union(*[ks for w, ks in self.index.items() if w.startswith(first[0][:4])] or [set()])
        return {k for k in near if qa._term_in(term, self.text[k])}


def about(entry, strings, words):
    """Keys an entry speaks about, by looking, not by the old record."""
    r, kind = entry["row"], entry["kind"]
    if kind == "terms":
        return words.holding(r.get("Source", ""))
    if kind == "domain":
        return words.holding(r.get("Name", ""))
    if kind == "policy":
        return {r["String_ID"]} & set(strings) if r.get("String_ID") else words.holding(r["Source"]) if r.get("Source") else set(strings)
    if kind == "content":
        return {r.get("String_ID", "")} & set(strings)
    if kind == "relations":
        return {r.get("From_ID", ""), r.get("To_ID", "")} & set(strings)
    if kind == "tone":
        want = set(pb.plain(r.get("Situation", "")).split())
        return {k for k, s in strings.items() if want & set(pb.plain(" ".join(s.get(h, "") for h in ("Role", "State", "Condition", "Content_Type"))).split())}
    if kind == "constraints":
        return {k for k, s in strings.items() if (not r.get("Screen") or pb.plain(r["Screen"]) == pb.plain(s.get("Screen", ""))) and (not r.get("Component") or pb.plain(r["Component"]) in (pb.plain(s.get("Component", "")), pb.plain(s.get("Role", ""))))}
    if kind == "format":
        return {k for k, s in strings.items() if re.search(r"\d|\{|%", words.text[k])}
    return set(strings)


def here(entry, locale):
    a, b = entry["locale"], locale
    return not a or a.casefold() == b.casefold() or "-" not in a and a.casefold() == b.split("-")[0].casefold()


class State:
    def __init__(self, path, project=""):
        self.db = sqlite3.connect(str(path))
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("CREATE TABLE IF NOT EXISTS facts(name TEXT PRIMARY KEY, value TEXT); CREATE TABLE IF NOT EXISTS texts(key TEXT PRIMARY KEY, prints TEXT, row TEXT); CREATE TABLE IF NOT EXISTS says(id TEXT PRIMARY KEY, kind TEXT, locale TEXT, sha TEXT, says TEXT, row TEXT);"
                              "CREATE TABLE IF NOT EXISTS done(key TEXT, locale TEXT, target TEXT, sha TEXT, states TEXT, evidence TEXT, PRIMARY KEY(key, locale)); CREATE TABLE IF NOT EXISTS history(at TEXT, what TEXT, detail TEXT);")
        mine = ""
        if project:
            p = pb.Project(project)
            mine = p.fact("Project ID") or str(pathlib.Path(project).resolve())
        held = self.fact("project")
        if held and mine and held != mine:
            raise ValueError("this record belongs to another project (%s): records are never shared" % held)
        if mine and not held:
            self.set_fact("project", mine)

    def fact(self, name):
        r = self.db.execute("SELECT value FROM facts WHERE name=?", (name,)).fetchone()
        return r[0] if r else ""

    def set_fact(self, name, value):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO facts VALUES(?,?)", (name, value))

    def log(self, what, detail):
        self.db.execute("INSERT INTO history VALUES(?,?,?)", (datetime.datetime.now().isoformat(timespec="seconds"), what, json.dumps(detail, ensure_ascii=False)))

    def snapshot(self, strings, says):
        self.db.execute("DELETE FROM texts")
        self.db.executemany("INSERT INTO texts VALUES(?,?,?)", ((k, json.dumps(prints(s)), json.dumps({h: s.get(h, "") for h in ("Screen", "Feature") if s.get(h)}, ensure_ascii=False)) for k, s in strings.items()))
        self.db.execute("DELETE FROM says")
        self.db.executemany("INSERT INTO says VALUES(?,?,?,?,?,?)", ((i, e["kind"], e["locale"], e["sha"], e["says"], json.dumps(e["row"], ensure_ascii=False)) for i, e in says.items()))

    def record(self, strings, done, project=""):
        """New translations and changed ones; what stands there unchanged keeps its states. Doing it twice changes nothing."""
        strings = {key(s): s for s in strings}
        says, _ = knowledge(project)
        old = {(k, l): (h, st, e) for k, l, h, st, e in self.db.execute("SELECT key, locale, sha, states, evidence FROM done")}
        known = {r[0] for r in self.db.execute("SELECT key FROM texts")}
        if known:
            waiting = [i for i in self.impact(list(strings.values()), project) if i["Cause"] not in ("new", "gone", "unrecorded")]
            if waiting:
                raise ValueError("%d effects of changes are not worked in yet: run impact with --apply first, otherwise they would be forgotten" % len(waiting))
        new = 0
        with self.db:
            for t in done:
                k, target = (t["Key"], t["Locale"]), t.get("Target", "").strip()
                if k[0] not in strings or not target:
                    continue
                h = sha(target)
                if k in old and old[k][0] == h:
                    continue
                new += 1
                states = {d: UNSEEN for d in DIMS}
                states["Translation"] = VALID
                self.db.execute("INSERT OR REPLACE INTO done VALUES(?,?,?,?,?,?)", (*k, target, h, json.dumps(states), "{}"))
            if new or not known or set(strings) != known:
                self.snapshot(strings, says)
                self.log("record", {"new or changed": new, "texts": len(strings)})
        return new

    def checked(self, results):
        """Results of checks. A result for other words than the present ones does not count, and a PASS has to say in Target which words it is about. Release approval needs the rest valid and a name."""
        taken, refused = 0, []
        with self.db:
            for r in results:
                row = self.db.execute("SELECT target, sha, states, evidence FROM done WHERE key=? AND locale=?", (r["Key"], r["Locale"])).fetchone()
                d = next((x for x in DIMS if pb.plain(x) == pb.plain(r.get("Dimension", ""))), None)
                verdict = r.get("Verdict", "").strip().upper()
                if not row or not d or verdict not in ("PASS", "FAIL", "NOT_RUN"):
                    refused.append((r["Key"], r["Locale"], r.get("Dimension", ""), "unknown text, dimension or verdict"))
                    continue
                if r.get("Target") and sha(r["Target"].strip()) != row[1]:
                    refused.append((r["Key"], r["Locale"], d, "checked other words than the present ones"))
                    continue
                if verdict == "PASS" and not r.get("Target", "").strip():
                    refused.append((r["Key"], r["Locale"], d, "a PASS without Target does not show which words were checked"))
                    continue
                states, ev = json.loads(row[2]), json.loads(row[3])
                if d == "Release approval" and verdict == "PASS":
                    open_ = [x for x in DIMS[:-1] if states[x] not in (VALID, UNSEEN) or states[x] == UNSEEN and x in ("Translation", "Semantic QA", "Technical QA")]
                    if open_ or not r.get("Approved_By", "").strip():
                        refused.append((r["Key"], r["Locale"], d, "not yet valid: " + ", ".join(open_) if open_ else "without the name of the person"))
                        continue
                states[d] = {"PASS": VALID, "FAIL": BLOCKED, "NOT_RUN": UNSEEN}[verdict]
                ev[d] = " ".join(x for x in (r.get("Evidence", ""), r.get("Approved_By", "")) if x)[:300]
                if states[d] != VALID and states["Release approval"] == VALID:
                    states["Release approval"] = RECHECK
                self.db.execute("UPDATE done SET states=?, evidence=? WHERE key=? AND locale=?", (json.dumps(states), json.dumps(ev, ensure_ascii=False), r["Key"], r["Locale"]))
                taken += 1
            self.log("checked", {"taken": taken, "refused": len(refused)})
        return taken, refused

    def impact(self, strings, project=""):
        strings = {key(s): s for s in strings}
        says, _ = knowledge(project)
        was = {k: (json.loads(p), json.loads(r)) for k, p, r in self.db.execute("SELECT key, prints, row FROM texts")}
        said = {i: {"kind": k, "locale": l, "sha": h, "says": s, "row": json.loads(r)} for i, k, l, h, s, r in self.db.execute("SELECT id, kind, locale, sha, says, row FROM says")}
        done = collections.defaultdict(list)
        for k, l, t, st in self.db.execute("SELECT key, locale, target, states FROM done"):
            done[k].append((l, t, json.loads(st)))
        out, words = [], None
        now = {k: prints(s) for k, s in strings.items()}

        def add(k, cause, what, before="", after="", reach=None, only=None, fix=""):
            for loc, target, states in done.get(k, ()):
                if only is not None and not only(loc):
                    continue
                r = reach(loc, target) if callable(reach) else reach or REACH[cause]
                if not r:
                    continue
                note = "was approved: the approval was for the state before" if states["Release approval"] == VALID else ""
                for d, s in list(r.items()) + ([("Release approval", STALE if STALE in (r.get("Translation"), r.get("Semantic QA")) else RECHECK)] if states["Release approval"] == VALID and "Release approval" not in r else []):
                    if states[d] == UNSEEN and s != SUPERSEDED:           # what was never checked is not checked less now
                        s = UNSEEN if d != "Translation" else s
                        if d != "Translation":
                            continue
                    if ORDER[s] < ORDER[states[d]]:
                        continue
                    info = strings.get(k) or was.get(k, ({}, {}))[1]
                    out.append({"Key": k, "Locale": loc, "Screen": info.get("Screen", ""), "Feature": info.get("Feature", ""), "Cause": cause, "Changed": what, "Before": before[:120], "After": after[:120], "Dimension": d, "State_Before": states[d], "State_Now": s, "Action": fix or DO[cause], "Present_Text": target, "Approval": note if d == "Release approval" else ""})

        # texts
        gone, new = [k for k in was if k not in strings], [k for k in strings if k not in was]
        same = collections.defaultdict(list)
        for k in new:
            same[now[k]["source"], now[k]["context"]].append(k)
        for k in gone:
            twin = same.get((was[k][0].get("source"), was[k][0].get("context")), [])
            if len(twin) == 1:
                add(k, "renamed", "%s -> %s" % (k, twin[0]), k, twin[0], {"Release approval": RECHECK})
            else:
                add(k, "gone", k, reach={d: SUPERSEDED for d in DIMS})
        for k in strings:
            if k in was:
                for p in PARTS:
                    if p not in was[k][0]:
                        add(k, "unrecorded", p, reach=dict(ALL))
                    elif was[k][0][p] != now[k][p]:
                        add(k, p, k, "", source(strings[k]) if p == "source" else " | ".join(strings[k].get(h, "") for h in PARTS[p] if strings[k].get(h)))
        # what the project says
        moved = [(i, said.get(i), says.get(i)) for i in dict.fromkeys(list(said) + list(says)) if (said.get(i) or {}).get("sha") != (says.get(i) or {}).get("sha")] if was else []
        if moved:
            words = Words({k: s for k, s in strings.items() if k in was})
        for i, a, b in moved:
            e = b or a
            keys = about(e, words.text and {k: strings[k] for k in words.text}, words)
            if a and b and a["row"].get("Source") != b["row"].get("Source"):
                keys |= about(a, {k: strings[k] for k in words.text}, words)
            what = i.split(" / ", 1)[-1].strip(" /") or e["kind"]
            for k in keys:
                reach = None
                if e["kind"] == "terms":
                    def reach(loc, target, a=a, b=b):
                        want, had = (b or {"row": {}})["row"], (a or {"row": {}})["row"]
                        bad = [w.strip() for w in want.get("Forbidden", "").split("|") if w.strip()]
                        good = [want[h] for h in ("Target",) if want.get(h)] + [w.strip() for w in want.get("Alternatives", "").split("|") if w.strip()]
                        if any(qa._term_in(w, target, loc) for w in bad) or pb.yes(want.get("Do_Not_Translate", "")) and want.get("Source", "") not in target:
                            return {"Translation": STALE, "Terminology QA": STALE}
                        if want.get("Target") == had.get("Target") and want.get("Definition") == had.get("Definition"):
                            return {"Terminology QA": RECHECK}
                        if want.get("Definition") != had.get("Definition") and a and b:
                            return {"Translation": RECHECK, "Terminology QA": STALE, "Semantic QA": RECHECK}
                        if good and any(qa._term_in(w, target, loc) for w in good):
                            return {"Terminology QA": RECHECK}            # the new word stands there already
                        return {"Translation": RECHECK, "Terminology QA": STALE, "Linguistic QA": RECHECK}
                elif e["kind"] == "policy" and b:
                    def reach(loc, target, b=b, k=k):
                        keep = re.sub(r"[\s-]+", "_", pb.plain(b["row"].get("Policy", ""))).upper() in ("DO_NOT_TRANSLATE", "LOCKED", "BRAND_NAME", "PRODUCT_NAME", "TECHNICAL_IDENTIFIER")
                        lost = keep and (b["row"].get("Source") or source(strings[k])) not in target
                        return {"Translation": STALE, "Technical QA": STALE, "Terminology QA": RECHECK} if lost else {"Technical QA": RECHECK} if keep else dict(REACH["policy"])
                elif e["kind"] == "restricted":
                    def reach(loc, target, e=e):
                        return REACH["restricted"] if qa._term_in(e["row"].get("Forbidden", ""), target, loc) else None
                add(k, e["kind"], what, (a or {}).get("says", ""), (b or {}).get("says", "") or "taken out", reach, lambda loc, e=e: here(e, loc))
        # what is not in the record at all
        if not was and done:
            for k in done:
                add(k, "unrecorded", "no record", reach=dict(ALL))
        return self.join(out)

    @staticmethod
    def join(out):
        """The strongest effect on each dimension of each translation, with every cause."""
        best = {}
        for x in out:
            i = (x["Key"], x["Locale"], x["Dimension"])
            if i not in best:
                best[i] = dict(x)
            else:
                b = best[i]
                if x["Changed"] not in b["Changed"].split("; "):
                    b["Changed"], b["Cause"] = b["Changed"] + "; " + x["Changed"], b["Cause"] if x["Cause"] in b["Cause"].split(", ") else b["Cause"] + ", " + x["Cause"]
                if ORDER[x["State_Now"]] > ORDER[b["State_Now"]]:
                    b["State_Now"], b["Action"], b["Before"], b["After"] = x["State_Now"], x["Action"], x["Before"], x["After"]
        return sorted(best.values(), key=lambda x: (-ORDER[x["State_Now"]], x["Key"], x["Locale"], DIMS.index(x["Dimension"])))

    def apply(self, effects, strings, project=""):
        """Work the effects in, and take the present state of texts and knowledge as the new base. Translations stay as they are."""
        by, rename = collections.defaultdict(dict), {}
        for x in effects:
            by[x["Key"], x["Locale"]][x["Dimension"]] = x["State_Now"]
            if "renamed" in x["Cause"]:
                rename[x["Key"]] = x["After"]
        with self.db:
            for (k, l), change_ in by.items():
                st = json.loads(self.db.execute("SELECT states FROM done WHERE key=? AND locale=?", (k, l)).fetchone()[0])
                st.update(change_)
                self.db.execute("UPDATE done SET states=? WHERE key=? AND locale=?", (json.dumps(st), k, l))
            for a, b in rename.items():
                self.db.execute("UPDATE OR IGNORE done SET key=? WHERE key=?", (b, a))
            self.snapshot({key(s): s for s in strings}, knowledge(project)[0])
            self.log("impact", {"translations": len(by), "effects": len(effects), "renamed": rename})
        return len(by)

    def rows(self, locale="", want=None):
        for k, l, t, st, ev in self.db.execute("SELECT key, locale, target, states, evidence FROM done ORDER BY locale, key"):
            if not locale or l == locale:
                yield {"Key": k, "Locale": l, "Target": t, **json.loads(st), "Evidence": ev}

    def release(self, locale):
        """(ready, held with the reason). Ready: nothing stale, blocked or to recheck, meaning and technique checked, approved."""
        ready, held = [], []
        for r in self.rows(locale):
            why = ["%s: %s" % (d, r[d]) for d in DIMS if r[d] not in (VALID, UNSEEN) or r[d] == UNSEEN and d in ("Translation", "Semantic QA", "Technical QA", "Release approval")]
            (held if why else ready).append(dict(r, Why="; ".join(why), Not_Checked=", ".join(d for d in DIMS if r[d] == UNSEEN)))
        return ready, held


def summary(effects, texts, translations):
    touched = {(x["Key"], x["Locale"]) for x in effects}
    again = {(x["Key"], x["Locale"]) for x in effects if x["Dimension"] == "Translation"}
    return {"translations in the project": translations, "source texts": texts, "translations touched": len(touched), "to translate or look at the words again": len(again), "single checks to repeat": len(effects), "checks if everything were repeated": translations * len(DIMS),
            "by cause": dict(collections.Counter(x["Cause"] for x in effects).most_common()), "by dimension": dict(collections.Counter(x["Dimension"] for x in effects).most_common()), "by language": dict(collections.Counter(l for _, l in touched).most_common())}


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows({k: pb.safe(str(v)) for k, v in r.items()} for r in rows)


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if len(argv) < 2 or argv[0] not in ("record", "checked", "impact", "todo", "release"):
            print(__doc__)
            return 2
        project = option(argv, "--project")
        if argv[0] != "record" and not pathlib.Path(argv[1]).is_file():
            raise ValueError("%s does not exist: record first" % argv[1])
        st = State(argv[1], project)
        if argv[0] == "record":
            n = st.record(rows_of(argv[2]), rows_of(argv[3]), project)
            print("%d translations new or with other words; the others keep what they had" % n)
        elif argv[0] == "checked":
            n, no = st.checked(rows_of(argv[2]))
            print("%d results taken, %d refused" % (n, len(no)))
            for x in no[:20]:
                print("refused %s %s %s: %s" % x)
            return 1 if no else 0
        elif argv[0] == "impact":
            strings = rows_of(argv[2])
            effects = st.impact(strings, project)
            total = st.db.execute("SELECT COUNT(*) FROM done").fetchone()[0]
            s = summary(effects, len(strings), total)
            for k, v in s.items():
                print("%s: %s" % (k, ", ".join("%s %d" % y for y in v.items()) if isinstance(v, dict) else v))
            if option(argv, "--out"):
                put(option(argv, "--out"), effects, OUT)
            if option(argv, "--report"):
                pb.write_book(option(argv, "--report"), [{"name": "Summary", "head": 1, "rows": [["What", "Number"]] + [[k, ", ".join("%s %d" % y for y in v.items()) if isinstance(v, dict) else str(v)] for k, v in s.items()] + [["left open", "a script sees words and fingerprints: whether a changed definition alters a meaning, a person or a session has to read"]]}, {"name": "Affected", "head": 1, "rows": [OUT] + [[pb.safe(str(x[h])) for h in OUT] for x in effects]}])
            if "--apply" in argv:
                print("worked in: %d translations. Their words stay as they are" % st.apply(effects, strings, project))
        elif argv[0] == "todo":
            d_ = option(argv, "--dimension")
            rows = [dict(Key=r["Key"], Locale=r["Locale"], Dimension=d, State=r[d], Target=r["Target"]) for r in st.rows() for d in DIMS if r[d] != VALID and r[d] != SUPERSEDED and (not d_ or pb.plain(d) == pb.plain(d_))]
            if option(argv, "--out"):
                put(option(argv, "--out"), rows, ["Key", "Locale", "Dimension", "State", "Target"])
            print("; ".join("%s %s %d" % (*k, n) for k, n in sorted(collections.Counter((r["Dimension"], r["State"]) for r in rows).items())) or "nothing open")
        else:
            ready, held = st.release((pb.locales_of(option(argv, "--locale")) or [""])[0])
            if option(argv, "--out"):
                put(option(argv, "--out"), [dict(r, Ready="yes") for r in ready] + [dict(r, Ready="no") for r in held], ["Key", "Locale", "Target", "Ready", "Why", "Not_Checked"])
            print("%d ready, %d held back" % (len(ready), len(held)))
            return 1 if held else 0
        return 0
    except (OSError, ValueError, KeyError, IndexError, sqlite3.DatabaseError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
