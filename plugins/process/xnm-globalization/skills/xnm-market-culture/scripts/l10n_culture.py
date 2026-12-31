#!/usr/bin/env python3
"""Statements about the culture of a market, and the decisions made from them: form and rules. Standard library only, no network.

  python l10n_culture.py check culture.csv [--design market-design.csv] [--today 2027-05-01]
  python l10n_culture.py plan culture.csv --out market-design.csv          a first table: the highest decision each statement allows, the rest left open

Columns: Culture and MarketDesign in references/schemas.md. The rules stand in references/culture-decisions.md.
STOP: a rule is broken, a statement goes further than it may, or something that may harm is still open. LOOK: read it, it may be right.
The script sees form, not truth. It cannot tell whether a statement holds or is unfair; the signs of a stereotype are read in English and
Vietnamese only, and many are missed.
Exit code: 0 no STOP, 1 at least one STOP, 2 wrong call or unreadable file.
"""
import argparse, csv, datetime, pathlib, re, sys

KINDS = ("FACT", "CONVENTION", "ASSUMPTION", "STEREOTYPE")
BASES = ("MEASURED", "OBSERVED", "SOURCE", "TOLD", "HYPOTHESIS")
IGNORED = ("HARM", "LOSS", "FRICTION", "NONE")
AREAS = ("UX", "UI", "CONTENT", "BEHAVIOUR")
FITS = ("FITS", "RUBS", "BREAKS", "HARMS", "UNKNOWN")
DECISIONS = ("SAME", "VARY", "TEST", "ASK")
STATES = ("PROPOSED", "DECIDED")
MAY_REST_ON = {"FACT": ("MEASURED", "SOURCE"), "CONVENTION": ("OBSERVED", "SOURCE", "MEASURED")}
DESIGN = ["ID", "Area", "Part", "Market", "Fit", "Decision", "Step", "Reason", "Change", "Evidence", "Basis", "Source", "Owner", "Test", "Accept", "Status", "Decided_By", "Review_By", "Group"]
OLD_YEARS = 3
WHOLE = {"", "all", "everybody", "everyone", "people", "users", "customers", "*", "tất cả", "mọi người", "người dùng"}
MODEL = re.compile(r"\b(?:hofstede|globe (?:study|project|scores?|dimensions?|index)|long[- ]term orientation|(?:mono|poly)chronic\w*|khoảng cách quyền lực|né tránh bất định|chủ nghĩa (?:cá nhân|tập thể)|(?:ngữ cảnh|bối cảnh) (?:cao|thấp)|power distance|uncertainty avoidance|individualis[mt]\w*|collectivis[mt]\w*|(?:high|low)[- ]context)\b", re.I)
WHO = r"(?:[Pp]eople|[Uu]sers|[Cc]ustomers|[Bb]uyers|[Mm]en|[Ww]omen|[A-Z][a-z]+(?:ans|ese|ish|is)|Arabs|Turks|Dutch|French)"
TRAIT = re.compile(r"^(?:[Aa]ll |[Mm]ost |[Tt]he )?(?:[A-Z][a-z]+ )?" + WHO + r"(?: (?:in|from|of) (?:the )?[A-Z][\w ]*?)? (?:are|is|like|love|prefer|hate|dislike|value|distrust|(?:do not|don't) (?:like|trust)|tend to be)\b"
                   r"|^(?:[Tt]ất cả |[Hh]ầu hết )?(?:[Nn]gười|[Kk]hách|[Dd]ân)(?: dùng| hàng)?(?: ở)? [A-ZĐÀ-Ỹ][\wà-ỹ]*(?: [A-ZĐÀ-Ỹ][\wà-ỹ]*)* (?:rất |luôn |hay |thường |không )?(?:thích|ghét|là|tin|chuộng|coi trọng|cẩn thận|kỹ tính)(?!\w)")             # with capitals: names of peoples and places
MACHINE = re.compile(r"\b(?:ai|assistant|claude|chatgpt|gpt|codex|gemini|llm)\b", re.I)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        table = csv.DictReader(f)
        if not table.fieldnames:
            raise ValueError("%s is empty" % path)
        return [{k.strip(): (v or "").strip() for k, v in r.items() if k and not isinstance(v, list)} for r in table], [h.strip() for h in table.fieldnames if h]


def kind(r):
    """Nobody sorted it: it counts as an assumption."""
    return r.get("Kind", "").upper() or "ASSUMPTION"


def ids(text):
    return [x for x in re.split(r"[,;|\s]+", text) if x]


def day(text):
    """The last day a date can mean: a year alone is its 31 December. None when it is no date."""
    m = re.fullmatch(r"(\d{4})(?:-(\d{1,2}))?(?:-(\d{1,2}))?", text)
    try:
        return datetime.date(int(m[1]), int(m[2] or 12), int(m[3] or (31 if not m[2] else 28))) if m else None
    except ValueError:
        return None


def statements(rows, today):
    """[(STOP or LOOK, place, words)] for culture.csv."""
    out, seen, known = [], set(), {r.get("ID", "") for r in rows} - {""}
    for n, r in enumerate(rows, 2):
        at = r.get("ID") or "line %d" % n
        def stop(words): out.append(("STOP", at, words))
        def look(words): out.append(("LOOK", at, words))
        k, basis, text = kind(r), r.get("Basis", "").upper(), r.get("Statement", "")
        if r.get("ID") and r["ID"] in seen:
            stop("this ID stands twice")
        seen.add(r.get("ID", ""))
        if not text:
            stop("no statement")
        if not r.get("Market"):
            stop("no market")
        if k not in KINDS:
            stop("Kind '%s' is not known: %s" % (r["Kind"], ", ".join(KINDS)))
            continue
        if basis not in BASES:
            stop("Basis '%s' is not known: %s" % (r.get("Basis", ""), ", ".join(BASES)))
            continue
        if r.get("If_Ignored", "").upper() not in IGNORED + ("",):
            stop("If_Ignored '%s' is not known: %s" % (r["If_Ignored"], ", ".join(IGNORED)))
        if not r.get("Kind"):
            look("not sorted yet, counts as an assumption")
        if k == "STEREOTYPE":
            if not r.get("Becomes"):
                look("a stereotype decides nothing: write it anew as something that can be wrong and name that row in Becomes, or drop it")
            elif r["Becomes"] not in known or r["Becomes"] == r.get("ID"):
                stop("Becomes names %s, which is no other row" % r["Becomes"])
            continue
        if k in MAY_REST_ON and basis not in MAY_REST_ON[k]:
            stop("a %s cannot rest on %s: %s, or call it an assumption" % (k, basis, " or ".join(MAY_REST_ON[k])))
        if basis != "HYPOTHESIS" and not r.get("Source"):
            stop("%s without a source: who, where, how many" % basis)
        date = day(r.get("Date", ""))
        if basis != "HYPOTHESIS" and not date:
            stop("%s without a date that can be read (2027-03-12, 2027-03 or 2027)" % basis)
        elif date and basis != "HYPOTHESIS" and (today - date).days > OLD_YEARS * 366:
            look("from %s, older than %d years: does it still hold?" % (r["Date"], OLD_YEARS))
        if MODEL.search(text + " " + r.get("Source", "")) and basis != "HYPOTHESIS":
            stop("rests on a cultural model: that is a HYPOTHESIS with a test, whatever number the model gives")
        if TRAIT.search(text):
            look("reads like a trait of a people. Who, in which situation, doing what? Otherwise it is a STEREOTYPE")
        if r.get("Group", "").lower() in WHOLE | {r.get("Market", "").lower()}:
            look("the group is a whole country: age, region, field or habit may separate people more")
        if not r.get("Counter"):
            look("nothing under Counter: was anything looked for that speaks against it?")
        if k == "ASSUMPTION" and r.get("Would_Change") and not r.get("Test"):
            stop("an assumption that would change something needs a test")
    return out


def whole(group, market):
    return group.lower() in WHOLE | {market.lower()}


def people(group):
    """(words without order, (from, to) of the first range of numbers or None)"""
    m = re.search(r"(\d{1,3})\s*(?:-|–|to|đến|tới)\s*(\d{1,3})(?!\d)", group.lower())
    rest = group.lower() if not m else group.lower()[:m.start()] + " " + group.lower()[m.end():]
    return frozenset(re.findall(r"\w+", rest)), (int(m[1]), int(m[2])) if m else None


def other_people(asked, meant, named):
    """The group the evidence speaks of against the group of the decision: '' the same or inside, 'LOOK' the words differ, 'STOP' surely others.
    named: the groups that have statements of their own in this market."""
    (a, x), (b, y) = people(asked), people(meant)
    if a == b and (x == y or x and y and x[0] <= y[0] and y[1] <= x[1]):
        return ""
    if a == b and x and y and (y[0] > x[1] or y[1] < x[0]):
        return "STOP"
    return "STOP" if (b, y) in named and not (a < b and x in (None, y)) else "LOOK"


def reach(cited):
    """(reasons these statements can carry, words about why not more)."""
    may = {"5"}
    for r in cited:
        k, basis = kind(r), r.get("Basis", "").upper()
        if k in MAY_REST_ON and basis in MAY_REST_ON[k]:
            may.add("4")
            if k == "FACT":
                may.add("2")
                if basis == "SOURCE":
                    may.add("1")
            if basis == "MEASURED":
                may.add("3")
    return may


def decisions(rows, culture):
    """The same for market-design.csv, against the statements."""
    out, by_id, used, seen = [], {r["ID"]: r for r in culture if r.get("ID")}, set(), set()
    for n, r in enumerate(rows, 2):
        at = r.get("ID") or "line %d" % n
        def stop(words): out.append(("STOP", at, words))
        def look(words): out.append(("LOOK", at, words))
        what, why = r.get("Decision", "").upper(), r.get("Reason", "")[:1]
        if r.get("ID") and r["ID"] in seen:
            stop("this ID stands twice")
        seen.add(r.get("ID", ""))
        if what not in DECISIONS:
            stop("Decision '%s' is not known: %s" % (r.get("Decision", ""), ", ".join(DECISIONS)))
            continue
        for column, words in (("Area", AREAS), ("Fit", FITS), ("Status", STATES)):
            if r.get(column) and r[column].upper() not in words:
                stop("%s '%s' is not known: %s" % (column, r[column], ", ".join(words)))
        if not r.get("Part"):
            stop("no part of the product named")
        if not r.get("Area"):
            look("no area: UX, UI, CONTENT or BEHAVIOUR")
        cited = []
        for i in ids(r.get("Evidence", "")):
            used.add(i)
            if i not in by_id:
                stop("evidence %s is no row of the statements" % i)
            elif kind(by_id[i]) == "STEREOTYPE":
                stop("rests on %s, a stereotype" % i)
            else:
                if by_id[i].get("Market") != r.get("Market") and r.get("Market") != "*":
                    look("%s was said of %s, this row is for %s" % (i, by_id[i].get("Market") or "no market", r.get("Market") or "no market"))
                cited.append(by_id[i])
        if len(cited) > 1 and len({c.get("Source", "").lower() for c in cited}) == 1 and cited[0].get("Source"):
            look("all its evidence comes from one source: it counts once")
        harm = r.get("Fit", "").upper() == "HARMS" or any(c.get("If_Ignored", "").upper() == "HARM" for c in cited)
        if what == "VARY":
            if harm and why not in ("1", "2", "3", "4"):
                look("without reason 1 to 4 this may only take something out that could harm, not put anything in")
            elif why not in ("1", "2", "3", "4"):
                stop("VARY needs reason 1 to 4; without one it stays the same or is tested")
            if not r.get("Change"):
                stop("VARY without Change: from what to what?")
            if not r.get("Accept"):
                stop("VARY without Accept: how does one see that it is right?")
            if r.get("Market") == "*":
                look("goes to everybody: seen in another market that nothing gets worse there?")
            carry = [c for c in cited if why in reach([c])] if why in ("3", "4") and r.get("Market") != "*" else []
            narrow = sorted({c["Group"] for c in carry}) if not any(whole(c.get("Group", ""), c.get("Market", "")) for c in carry) else []
            if narrow and not whole(r.get("Group", ""), r.get("Market", "")):
                named = {people(c["Group"]) for c in culture if c.get("Group") and c.get("Market") == r.get("Market") and kind(c) != "STEREOTYPE"}
                apart = [other_people(g, r["Group"], named) for g in narrow]
                if all(apart):
                    (stop if all(x == "STOP" for x in apart) else look)("is for %s, its evidence speaks of %s: %s" % (r["Group"], "; ".join(narrow), "other people. Cite a statement about them, or test it with them" if all(x == "STOP" for x in apart) else "the same people? Then use the same words; otherwise test it with them"))
            elif narrow:
                look("speaks of %s and changes it for all of %s: name the Group, or say why it holds for all" % ("; ".join(narrow), r.get("Market") or "the market"))
            step = r.get("Step", "")[:1]
            if step == "5" and why == "4":
                stop("another flow (step 5) needs reason 1, 2 or 3")
            if step in ("4", "5") and why == "3" and not r.get("Test"):
                look("the measurement shows the need, not that this part answers it: tried with people of the market?")
            if why == "4":
                look("only usual there: offer it in addition, do not take anything away")
        if why in ("1", "2", "3", "4") and what in ("VARY", "TEST") and why not in reach(cited):
            stop("reason %s is not carried by its evidence (%s)" % (why, ", ".join("%s %s/%s" % (c["ID"], kind(c), c.get("Basis", "")) for c in cited) or "none named"))
        if what == "TEST" and not r.get("Test"):
            stop("TEST without a test: question, with whom, what is done for each outcome")
        if what in ("VARY", "ASK") and not r.get("Owner"):
            stop("%s without an owner" % what)
        if r.get("Fit", "").upper() == "FITS" and not cited:
            look("FITS without a statement behind it: looked at, or UNKNOWN?")
        done = r.get("Status", "").upper() == "DECIDED"
        if done and (not r.get("Decided_By") or MACHINE.search(r["Decided_By"])):
            stop("DECIDED needs the name of a person")
        if harm and (what in ("ASK", "TEST") or not done):
            stop("may harm somebody and is still open: this part does not go out")
    for r in culture:
        if r.get("Would_Change") and kind(r) != "STEREOTYPE" and r.get("ID") not in used:
            out.append(("LOOK", r.get("ID") or "a statement without ID", "would change something, and no decision takes it up"))
    for m in sorted({r.get("Market", "") for r in rows} - {"*"}):
        if not any(r.get("Decision", "").upper() == "SAME" for r in rows if r.get("Market", "") == m):
            out.append(("LOOK", m or "no market", "nothing stays the same: name what is kept"))
    return out


def plan(culture):
    """One open row for each statement that would change something. It proposes how far, never what."""
    out = []
    for r in culture:
        if not r.get("Would_Change") or kind(r) == "STEREOTYPE":
            continue
        may = reach([r])
        harm = r.get("If_Ignored", "").upper() == "HARM"
        what, why = ("ASK", "") if harm or "2" in may and "3" not in may else ("VARY", "3") if "3" in may else ("TEST", "4") if "4" in may else ("TEST", "5")
        out.append(dict(dict.fromkeys(DESIGN, ""), ID="D%d" % (len(out) + 1), Market=r.get("Market", ""), Group=r.get("Group", ""), Fit="HARMS" if harm else "", Decision=what, Reason=why, Change=r["Would_Change"], Evidence=r.get("ID", ""),
                        Basis=r.get("Basis", ""), Source=r.get("Source", ""), Test=r.get("Test", ""), Status="PROPOSED"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    c = sub.add_parser("check")
    c.add_argument("culture")
    c.add_argument("--design")
    c.add_argument("--today", default="")
    p = sub.add_parser("plan")
    p.add_argument("culture")
    p.add_argument("--out", required=True)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    try:
        culture, heads = read(a.culture)
        if "Statement" not in heads or "Basis" not in heads:
            raise ValueError("%s has no columns Statement and Basis" % a.culture)
        if not culture:
            raise ValueError("%s has no statements, so nothing was checked" % a.culture)
        if a.do == "plan":
            missing = [r for r in culture if r.get("Would_Change") and not r.get("ID")]
            if missing:
                raise ValueError("%d statements have no ID; give each one, the decisions point to it" % len(missing))
            if pathlib.Path(a.out).exists():
                raise ValueError("%s is there already and is not written over" % a.out)
            rows = plan(culture)
            with open(a.out, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, DESIGN)
                w.writeheader()
                w.writerows(rows)
            print("%s: %d open rows. Area, Part, Step, Change in full, Owner and Accept are to be written; nothing is decided." % (a.out, len(rows)))
            return 0
        today = datetime.date.fromisoformat(a.today) if a.today else datetime.date.today()
        found, design = statements(culture, today), []
        if a.design:
            design, heads = read(a.design)
            if "Decision" not in heads or "Part" not in heads:
                raise ValueError("%s has no columns Decision and Part" % a.design)
            if not design:
                raise ValueError("%s has no decisions, so none was checked" % a.design)
            found += decisions(design, culture)
    except (OSError, ValueError, csv.Error, UnicodeDecodeError) as e:
        print("Cannot go on: %s" % e, file=sys.stderr)
        return 2
    for level in ("STOP", "LOOK"):
        for l, at, words in found:
            if l == level:
                print("%s  %s: %s" % (l, at, words))
    print("Statements: " + ", ".join("%d %s" % (sum(kind(r) == k for r in culture), k) for k in KINDS))
    if design:
        print("Parts: " + ", ".join("%d %s" % (sum((r.get("Fit", "").upper() or "UNKNOWN") == f for r in design), f) for f in FITS) + ". No total score: the worst part counts.")
    print("%d STOP, %d LOOK. Form and rules only; whether a statement is true or unfair was not checked." % tuple(sum(f[0] == l for f in found) for l in ("STOP", "LOOK")))
    return 1 if any(f[0] == "STOP" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main())
