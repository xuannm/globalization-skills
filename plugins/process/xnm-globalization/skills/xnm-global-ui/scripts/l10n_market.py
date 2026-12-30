#!/usr/bin/env python3
"""Markets of a project: any country, any group, any market of your own. Standard library only, no network.

  python l10n_market.py list [words]                                            countries and groups that are known; words narrow it down
  python l10n_market.py start "Southeast Asia, DE, Saudi Arabia" --out Markets.csv      a table with these markets, .csv or .xlsx, to be filled by the project
  python l10n_market.py add Markets.csv "India, Quebec=CA" --out Markets-new.csv        the same table with more markets; what is there stays as it is
  python l10n_market.py show DE [--mine Markets.csv] [--locale de-DE] [--json]          what holds there, and where each line comes from
  python l10n_market.py compare [DE SA IN] [--mine Markets.csv] [--out compare.csv]     markets side by side: only what differs. Without names: those of the table
  python l10n_market.py check Markets.csv                                       names nobody knows, contradictions, lines without a source
  python l10n_market.py ready Markets.csv [--out ready.csv]                     what is left before each market can open

--mine and the table: a CSV, Excel or JSON file, or the workbook of the project with a sheet Markets. Columns: Market, Locale, Enabled, Rule, Value,
Status, Evidence, Note, and if wanted Reviewer, Locked, Expires. The table holds only what the project adds or changes. Everything else comes from
references/markets.json, which a newer version of this skill may replace: the table is never touched by that.

Market: a code (DE), an English name, a group (European Union), * for all, or a word of your own. For a word of your own say what it stands for:
Rule "Includes", Value "SE, NO, DK" makes a group, also a shipped one anew; Rule "Based on", Value "CA" makes a market of its own, such as Quebec.
A market is in use with Enabled = yes on one of its lines, a group the same; Enabled = no leaves a country out of its group. In a table that says
nothing under Enabled every country it names is in use. The nearer line wins: all, group, country, market of your own,
each with a language before the same without. A line that is PROPOSED or without a value does not hold.
Topics of `ready`: Rule "Topic: payment", Value done, in work, open, blocked or not needed. A topic of your own is one more line.
Exit code: 0 good, 1 something needs a decision or is left, 2 wrong call or unreadable file.
"""
import argparse, csv, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import project_book as pb

HEADS = ["Market", "Locale", "Enabled", "Rule", "Value", "Status", "Reviewer", "Evidence", "Note"]
SAME = {"language": "languages", "official languages": "languages", "money": "currency", "units": "measures", "measurement": "measures", "first day": "week", "first day of the week": "week", "digits": "arabic digits", "time": "clock", "hours": "clock",
        "ngon ngu": "languages", "tien te": "currency", "don vi": "measures", "don vi do": "measures"}
SAID = {"clock": {"h": "12 hours", "H": "24 hours"}, "arabic digits": {"arab": "\u0660\u0661\u0662\u0663 (arab)", "latn": "0123 (latn)"}, "measures": {"US": "US units", "UK": "metric, with miles and other UK units"}}
STATES = {"done": "done", "xong": "done", "in work": "in work", "open": "open", "": "open", "not started": "open", "blocked": "blocked", "not needed": "not needed", "n a": "not needed"}
PERSON = {"names", "content", "privacy", "access", "field"}                       # a session of an assistant cannot settle these
AI = re.compile(r"\b(?:ai|assistant|claude|chatgpt|gpt|codex|gemini|llm)\b", re.I)


def store():
    for p in (HERE.parent / "references/markets.json", HERE.parent / "refs/markets.json"):
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    raise OSError("markets.json is not beside this script")


def split(text):
    return [x.strip() for x in re.split(r"[,;|\n]", text) if x.strip()]


class Markets:
    """What is shipped, with the table of the project over it."""
    def __init__(self, table=""):
        self.data, self.rows, self.faults, self.own, self.base = store(), [], [], {}, {}
        self.names = {pb.plain(v["name"]): c for c, v in self.data["countries"].items()}
        self.names.update({c.lower(): c for c in self.data["countries"]})
        self.names.update({"uk": "GB", "usa": "US", "uae": "AE", "ksa": "SA", "vietnam": "VN", "viet nam": "VN", "turkey": "TR"})
        self.groups = {pb.plain(n): n for n in self.data["groups"]}
        self.groups.update({"eu": "European Union", "asean": "Southeast Asia"})
        self.members = {n: set(v) for n, v in self.data["groups"].items()}
        if not table:
            return
        project = pb.Project(table)
        if project.single and len(pb.read_file(table)[0]) == 1:                    # one table, whatever its file is called
            project.sources[0]["Kind"] = "Markets"
        rows, faults, _ = project.load("markets")
        self.faults += ["%s: %s" % (f, t) for k, f, t in faults if k != "note"]
        if not rows:
            self.faults.append("%s: no lines about markets were found" % table)
        for r in rows:
            r["rule"] = self.rule(r.get("Rule", ""))
        for r in rows:                                                            # first the words of the project, since other lines use them
            if r["rule"] == "includes" and r.get("Value") and pb.status(r) not in ("REJECTED", "DEPRECATED"):
                name = self.groups.get(pb.plain(r["Market"]), r["Market"].strip())
                if self.country(name):
                    self.faults.append("%s: %s is a country and cannot be made a group" % (r["_at"], name))
                    continue
                self.groups[pb.plain(name)], self.members[name] = name, set()
        for r in rows:
            name = r.get("Market", "").strip()
            if r["rule"] == "based on" and r.get("Value"):
                to = self.country(r["Value"])
                if not to or self.country(name) or pb.plain(name) in self.groups:
                    self.faults.append("%s: \"%s\" based on \"%s\": the first has to be a word of your own, the second a country" % (r["_at"], name, r["Value"]))
                    continue
                self.own[pb.plain(name)], self.base[name] = name, to
        for r in rows:
            if r["rule"] == "includes" and r.get("Value") and pb.plain(r["Market"]) in self.groups and pb.status(r) not in ("REJECTED", "DEPRECATED"):
                into = self.members[self.groups[pb.plain(r["Market"])]]
                for x in split(r["Value"]):
                    m = self.market(x)
                    if m:
                        into.add(m)
                    elif pb.plain(x) in self.groups:
                        into |= self.members[self.groups[pb.plain(x)]]
                    else:
                        self.faults.append("%s: nobody knows the market %s" % (r["_at"], x))
        self.rows = rows
        for r in rows:
            name = r.get("Market", "").strip()
            if name and not self.place(name):
                self.faults.append("%s: nobody knows the market \"%s\". For a word of your own add a line with the rule Based on or Includes" % (r["_at"], name))

    @staticmethod
    def rule(text):
        t = pb.plain(text)
        if re.match(r"\s*topic\b", text, re.I):
            return "topic: " + re.sub(r"^topic ", "", t)
        return SAME.get(t, t)

    def country(self, text):
        return self.names.get(pb.plain(text), "")

    def market(self, text):
        """A country or a market of the project, by any of its names."""
        return self.own.get(pb.plain(text), "") or self.country(text)

    def place(self, text):
        return "*" if text.strip() in ("*", "all") else self.market(text) or self.groups.get(pb.plain(text), "")

    def expand(self, text):
        m = self.place(text)
        if not m or m == "*":
            raise ValueError("nobody knows the market \"%s\". `list` shows the names; a word of your own needs a line in the table, or Name=CODE" % text)
        return sorted(self.members[m]) if m in self.members else [m]

    def used(self):
        """Markets the project is in."""
        out, off, marked = set(), set(), any(r.get("Enabled", "").strip() for r in self.rows)
        for r in self.rows:
            m, said = self.place(r.get("Market", "")), r.get("Enabled", "").strip()
            if not m or m == "*" or pb.status(r) in ("REJECTED", "DEPRECATED"):
                continue
            if m in self.members:
                out |= self.members[m] if said and pb.yes(said) else set()
            elif said and not pb.yes(said):
                off.add(m)
            elif said or not marked:
                out.add(m)
        return sorted(out - off)

    def distance(self, row, market, locale):
        """How near a line of the project was meant for this market, or None."""
        m, base = self.place(row.get("Market", "")), self.base.get(market, "")
        near = 0 if m == "*" else 6 if m == market and base else 4 if m in (market, base) and m else 2 if m in self.members and {market, base} & self.members[m] else None
        lang = row.get("Locale", "")
        if near is None or not lang:
            return near
        if not locale or not (pb.plain(lang) == pb.plain(locale) or "-" not in lang and pb.plain(lang) == pb.plain(locale).split()[0]):
            return None
        return near + 1

    def shipped(self, market):
        """[(rule, value, where from)] of the standard, and notes with their source."""
        c = self.base.get(market, market)
        x = self.data["countries"][c]
        said = "CLDR " + self.data["cldr"]
        fixed = {f["rule"]: "%s, read %s, instead of %s in %s" % (f["source"], f["read"], f["standard"], said) for f in self.data.get("corrections", []) if f["market"] == c}
        out = [(k, SAID.get(k, {}).get(v, v) if isinstance(v, str) else ", ".join(v), fixed.get(k, said)) for k, v in x.items() if k != "name"]
        notes = [n for n in self.data["notes"] if n["market"] == c or c in self.members.get(n["market"], ())]
        return out, notes

    def holds(self, market, locale=""):
        """({rule: line}, decisions, proposals, notes). A line: value, from, over, evidence, note, reviewer."""
        base, notes = self.shipped(market)
        held = {k: {"value": v, "from": s, "over": "", "evidence": s, "note": "", "reviewer": ""} for k, v, s in base}
        found, ask, offered = {}, [], []
        for r in self.rows:
            d = self.distance(r, market, locale)
            if d is None or not r["rule"] or r["rule"] in ("includes", "based on") or pb.in_force(r, pb.datetime.date.today().isoformat()):
                continue
            if pb.status(r) == "PROPOSED":
                offered += ["%s: %s (%s)" % (r["rule"], r["Value"], r["_at"])] if r.get("Value") else []
                continue
            if r.get("Value", "").strip():
                found.setdefault(r["rule"], []).append((d, r))
        for rule, rows in found.items():
            top = max(d for d, _ in rows)
            best = [r for d, r in rows if d == top]
            locked = [r for d, r in rows if d < top and pb.yes(r.get("Locked", "") or r.get("_extra", {}).get("Locked", ""))]
            say = lambda r: "%s (%s, %s)" % (r["Value"], r["Market"], r["_at"])
            if len({pb.plain(r["Value"]) or r["Value"] for r in best}) > 1:
                ask.append("%s: %s" % (rule, " or ".join(say(r) for r in best)))
                held[rule] = {"value": "", "from": "needs a decision", "over": held.get(rule, {}).get("value", ""), "evidence": "", "note": "", "reviewer": ""}
                continue
            if any(r["Value"] != best[0]["Value"] for r in locked):
                ask.append("%s: %s is locked, %s is nearer" % (rule, say(locked[0]), say(best[0])))
                best = locked
            r = best[0]
            held[rule] = {"value": r["Value"], "from": "project, %s, %s" % (r["Market"], r["_at"]), "over": held.get(rule, {}).get("value", ""), "evidence": r.get("Evidence", ""), "note": r.get("Note", ""),
                          "reviewer": r.get("Reviewer", "") or r.get("_extra", {}).get("Reviewer", "")}
        return held, ask, offered, notes

    def title(self, market):
        c = self.base.get(market, "")
        return "%s (based on %s)" % (market, self.data["countries"][c]["name"]) if c else "%s, %s" % (market, self.data["countries"][market]["name"])

    def ready(self, market):
        """One row for each topic: what is asked, its state, and why it is not taken as done."""
        held, ask, _, notes = self.holds(market)
        topics = dict(self.data["topics"])
        for r in held:
            if r.startswith("topic: "):
                topics.setdefault(r[7:], "Topic of the project")
        out = []
        for t, what in topics.items():
            line = held.get("topic: " + t, {})
            state, why = STATES.get(pb.plain(line.get("value", ""))), ""
            if state is None:
                state, why = "open", "\"%s\" is no state" % line["value"]
            if line.get("from") == "needs a decision":
                why = "two lines disagree"
            if state == "done" and not line["evidence"]:
                state, why = "not shown", "called done, without evidence"
            elif state == "done" and t in PERSON and (not line["reviewer"] or AI.search(line["reviewer"])):
                state, why = "in work", "a person has to have looked: Reviewer"
            elif state == "not needed" and not (line["note"] or line["evidence"]):
                state, why = "open", "not needed, without a reason in Note"
            out.append({"Market": market, "Name": self.title(market), "Topic": t, "Asks": what, "State": state, "Why": why or line.get("note", ""), "Evidence": line.get("evidence", ""), "Reviewer": line.get("reviewer", ""),
                        "To_Ask": " / ".join("%s [%s%s]" % (n["text"], n["source"], ", read " + n["read"] if n["read"] else "") for n in notes if n["topic"] == t and state not in ("done", "not needed"))})
        return out, ask


def starting(m, names):
    """Lines for new markets: one for each, with its languages as a hint and no value, since an empty line changes nothing."""
    out = []
    for text in split(names):
        own, _, base = (x.strip() for x in text.partition("="))
        if base:
            if not m.country(base) or m.place(own):
                raise ValueError("%s: write a word of your own, = and a country, such as Quebec=CA" % text)
            out += [dict(Market=own, Enabled="yes", Rule="Based on", Value=m.country(base), Note="A market of your own; what is not said here comes from %s" % m.data["countries"][m.country(base)]["name"])]
            c, name = m.country(base), own
        elif m.place(own) in m.members:
            g = m.place(own)
            out.append(dict(Market=g, Enabled="yes", Rule="", Value="", Note="The group stands for %s. Leave a country out: a line with its code and Enabled = no" % ", ".join(sorted(m.members[g]))))
            continue
        else:
            c = name = m.expand(own)[0]
        out.append(dict(Market=name, Enabled="yes", Rule="Languages", Value="", Note="%s. Official there: %s. Write the languages you offer" % (m.data["countries"][m.base.get(c, c)]["name"], ", ".join(m.data["countries"][m.base.get(c, c)].get("languages", [])) or "not known")))
    return out


def write(path, rows, heads):
    p = pathlib.Path(path)
    if p.exists():
        raise ValueError("%s exists and is not overwritten" % path)
    if p.suffix.lower() == ".xlsx":
        pb.write_book(p, [{"name": "Markets", "rows": [heads] + [[pb.safe(r.get(h, "")) for h in heads] for r in rows], "head": 1, "need": {"Market"}, "lists": {"Enabled": "yes,no"}}])
        return
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(heads)
        w.writerows([pb.safe(r.get(h, "")) for h in heads] for r in rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="job", required=True)
    a = sub.add_parser("list"); a.add_argument("words", nargs="*")
    a = sub.add_parser("start"); a.add_argument("names"); a.add_argument("--out", required=True)
    a = sub.add_parser("add"); a.add_argument("table"); a.add_argument("names"); a.add_argument("--out", required=True)
    a = sub.add_parser("show"); a.add_argument("market"); a.add_argument("--mine", default=""); a.add_argument("--locale", default=""); a.add_argument("--json", action="store_true")
    a = sub.add_parser("compare"); a.add_argument("markets", nargs="*"); a.add_argument("--mine", default=""); a.add_argument("--out", default="")
    a = sub.add_parser("check"); a.add_argument("table")
    a = sub.add_parser("ready"); a.add_argument("table"); a.add_argument("--out", default="")
    try:
        o = p.parse_args(argv)
    except SystemExit as stop:
        return 0 if stop.code == 0 else 2
    try:
        m = Markets(getattr(o, "table", "") or getattr(o, "mine", ""))
        if o.job == "list":
            want = [pb.plain(w) for w in o.words]
            hit = lambda *t: all(any(w in pb.plain(x) for x in t) for w in want)
            for g, v in m.members.items():
                if hit(g):
                    print("group   %s: %s" % (g, " ".join(sorted(v))))
            for c, v in m.data["countries"].items():
                if hit(c, v["name"]):
                    print("%s      %s: %s" % (c, v["name"], ", ".join(v.get("languages", []))))
            return 0
        if o.job == "start":
            rows = starting(m, o.names)
            write(o.out, rows, HEADS)
            print("%s written, %d markets or groups. Only what you fill in changes anything" % (o.out, len({r["Market"] for r in rows})))
            return 0
        if o.job == "add":
            old = [{h: r.get(h, "") or r["_extra"].get(h, "") for h in HEADS + ["Locked", "Expires", "Effective"] + list(r["_extra"])} for r in m.rows]
            here = {m.place(r["Market"]) for r in m.rows}
            new = [r for r in starting(m, o.names) if m.place(r["Market"]) not in here or not m.place(r["Market"])]
            heads = HEADS + [h for h in dict.fromkeys(k for r in old for k in r) if h not in HEADS and any(r.get(h) for r in old)]
            write(o.out, old + new, heads)
            print("%s written: %d lines as they were, %d new" % (o.out, len(old), len(new)))
            return 0
        if o.job == "show":
            found = m.expand(o.market)
            if o.json:
                print(json.dumps({c: dict(zip(("holds", "needs a decision", "proposed", "ask"), m.holds(c, o.locale))) for c in found}, ensure_ascii=False, indent=1))
                return 0
            left = 0
            for c in found:
                held, ask, offered, notes = m.holds(c, o.locale)
                print("\n" + m.title(c))
                for k, v in held.items():
                    print("  %-16s %s   <- %s%s" % (k, v["value"], v["from"], "; before: " + v["over"] if v["over"] else ""))
                for x in offered:
                    print("  proposed, does not hold yet: " + x)
                for n in notes:
                    print("  to ask (%s): %s [%s%s]" % (n["topic"], n["text"], n["source"], ", read " + n["read"] if n["read"] else ""))
                for x in ask:
                    print("  NEEDS A DECISION: " + x)
                left += len(ask)
            for f in m.faults:
                print("not used: " + f)
            return 1 if left or m.faults else 0
        if o.job == "compare":
            found = list(dict.fromkeys(c for x in o.markets for c in m.expand(x))) or m.used()
            if len(found) < 2:
                raise ValueError("two markets are needed")
            held = {c: m.holds(c)[0] for c in found}
            rules = [r for r in dict.fromkeys(k for h in held.values() for k in h) if len({h.get(r, {}).get("value", "") for h in held.values()}) > 1]
            rows = [dict({"Rule": r}, **{c: held[c].get(r, {}).get("value", "") for c in found}) for r in rules]
            if o.out:
                write(o.out, rows, ["Rule"] + found)
            for r in rows:
                print("%-16s %s" % (r["Rule"], " | ".join("%s: %s" % (c, r[c] or "not said") for c in found)))
            print("%d markets, %d rules differ" % (len(found), len(rows)))
            return 0
        used, bad = m.used(), list(m.faults)
        if not m.rows:
            raise ValueError("no lines about markets were found in %s" % o.table)
        if o.job == "check":
            bare = [r for r in m.rows if r.get("Value", "").strip() and r["rule"] not in ("includes", "based on", "languages") and not r["rule"].startswith("topic: ") and not r.get("Evidence", "").strip()]
            seen = {}
            for c in used:
                for x in m.holds(c)[1]:
                    seen.setdefault(x, []).append(c)
            for f in bad:
                print("fault     " + f)
            for x, c in seen.items():
                print("decide    %s: %s" % (", ".join(c), x))
            for r in bare:
                print("no source %s: %s, %s = %s" % (r["_at"], r["Market"], r["Rule"], r["Value"]))
            print("%d markets in use: %s. %d faults, %d decisions, %d lines without a source" % (len(used), " ".join(used) or "none", len(bad), len(seen), len(bare)))
            return 1 if bad or seen else 0
        if not used:
            raise ValueError("no market is in use: Enabled = yes on a line")
        left = 0
        for f in bad:
            print("not used: " + f)
        asked = {c: m.ready(c) for c in used}
        rows = [x for c in used for x in asked[c][0]]
        if o.out:
            write(o.out, rows, list(rows[0]))
        for c in used:
            r, ask = asked[c]
            open_ = [x for x in r if x["State"] not in ("done", "not needed")]
            left += len(open_) + len(ask)
            stop = [x["Topic"] for x in open_ if x["State"] == "blocked"]
            print("%s: %d of %d topics shown%s%s" % (m.title(c), len(r) - len(open_), len(r), "; BLOCKED: " + ", ".join(stop) if stop else "", "; left: " + ", ".join(x["Topic"] for x in open_ if x["State"] != "blocked") if len(open_) > len(stop) else "" if open_ else ". Nothing is left on this list: for the people who release to decide"))
            for x in ask:
                print("  NEEDS A DECISION: " + x)
        return 1 if left or bad else 0
    except BrokenPipeError:                                                        # `| head`
        sys.stderr.close()
        return 0
    except (OSError, ValueError, KeyError, IndexError, pb.zipfile.BadZipFile, pb.ET.ParseError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
