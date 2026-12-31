#!/usr/bin/env python3
"""Keep the best checked translation: the newest one is not taken for the best. Standard library only; it calls no model.

  python l10n_guard.py compare "source" "before" "after" --locale de-DE [--source en] [--terms terms.csv]     what a change won and lost, as far as a script sees it
  python l10n_guard.py check candidates.json                              is a history complete and does it hold together
  python l10n_guard.py restore candidates.json --key K [--strings strings.csv] [--project Project-Config.xlsx]     the last checked version that still holds
  python l10n_guard.py show candidates.json [--key K]                     every version of a text, why it was made and why it was kept or dropped

In Python: choose(before, after, ...) decides between two versions, pick(versions) among several. l10n_rounds.py uses both.

Order of decision. First hard faults, in this order: critical, meaning and technical (numbers, variables, signs, locked terms, conditions), then language,
then room. A better style never makes up for a harder fault. Without a hard fault the new version wins only if somebody who did not know which one was
new found it better, and it lost nothing; otherwise the earlier one stays. A matter of taste changes nothing.
"""
import collections, csv, hashlib, json, pathlib, re, sys, unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import qa_check as qa

FORMAT = "l10n-candidates/1"
# What a project may set. The hard faults are not among them: they cannot be switched off.
POLICY = {"on_tie": "earlier", "need_comparison": True, "rounds": 2}
LINGUISTIC = ("fluency", "style", "naturalness", "grammar", "voice", "tone", "clarity", "register", "readability", "ambiguity", "terminology preference", "word", "phrasing", "idiom", "translationese")
FIELDS = ("Candidate_ID", "String_ID", "Concept_ID", "Parent_ID", "Source_Locale", "Locale", "Source_Text", "Target", "Stage", "Reason", "Source_Sha", "Context_Sha", "Terms_Sha", "Voice_Sha", "Memory_Ref", "Checks", "Issues", "Made_By", "Model", "Session", "Meaning", "Language", "Fit", "Disposition", "Why")
DISPOSITIONS = ("SELECTED", "SUPERSEDED", "ROLLED_BACK", "REPEATED", "REJECTED", "HELD")
STATES = ("PASS", "FAIL", "UNSURE", "NOT_RUN")


def norm(text):
    """The same wording for a reader. A no-break space in place of a space is a change: some languages ask for it. Doubled spaces, form of the letters and a full stop at the end make no new version."""
    return re.sub(r"[.\u3002\u0964\s]+$", "", re.sub(r"[ \t\r\n]+", " ", unicodedata.normalize("NFC", text or "")).strip()).casefold()


def sha(value):
    return hashlib.sha256((value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)).encode("utf-8")).hexdigest()[:16]


def kind(issue):
    """'critical', 'meaning', 'language', 'room' or 'small' for one issue: {"role", "severity", "category", "text"}."""
    role, sev, cat = issue.get("role", ""), issue.get("severity", "").title(), issue.get("category", "").lower()
    if role == "script":
        return "room" if cat in ("fit", "length", "width") else "meaning"
    if sev == "Critical":
        return "critical"
    if sev in ("Minor", "Preference"):
        return "small"
    if role == "fluency" or role != "semantics" and any(w in cat for w in LINGUISTIC) and "accuracy" not in cat:
        return "language"
    return "room" if role == "place" and "overflow" in cat else "meaning"


def weight(issues):
    n = collections.Counter(kind(i) for i in issues if i.get("severity", "").title() != "Preference")
    return n["critical"], n["meaning"], n["language"], n["room"]


def small(issues):
    return sum(i.get("severity", "").title() == "Minor" for i in issues)


def by_script(source, target, glossary=(), locale="", source_locale="en", row=None):
    """Hard faults a script sees, as issues."""
    found = qa.check_row(dict(row or {}, Source_Text=source), target, list(glossary), locale=locale, source_locale=source_locale)
    return [{"role": "script", "severity": "Major", "category": k, "text": w} for level, k, w in found if level == "FAIL"]


def names(issues):
    return {(i.get("role", ""), (i.get("category") or "").split(":")[0].strip().lower()) for i in issues}


def differ(before, after):
    """What was won, lost and left between two lists of issues."""
    a, b = names(before), names(after)
    say = lambda issues, keys: ["%s %s: %s" % (i.get("role", ""), i.get("category", ""), i.get("text", "")) for i in issues if (i.get("role", ""), (i.get("category") or "").split(":")[0].strip().lower()) in keys]
    return {"resolved": say(before, a - b), "new": say(after, b - a), "unchanged": say(after, a & b)}


def choose(before, after, ranks=None, policy=None):
    """Decide between two versions {"id", "target", "issues", "stale"}. ranks: {id: number} from somebody who did not know which one is new, 1 is best.
    Returns {"keep": "before" or "after", "outcome", "reason", "resolved", "new", "unchanged", "open"}."""
    policy = {**POLICY, **(policy or {})}
    out = differ(before["issues"], after["issues"])
    a, b = weight(before["issues"]), weight(after["issues"])
    def end(keep, outcome, reason):
        kept = before if keep == "before" else after
        return dict(out, keep=keep, outcome=outcome, reason=reason, open=["%s %s: %s" % (i.get("role", ""), i.get("category", ""), i.get("text", "")) for i in kept["issues"] if kind(i) != "small"])
    if norm(before["target"]) == norm(after["target"]):
        return end("before", "REPEATED", "the new version is the earlier one again")
    if after.get("stale"):
        return end("before", "ROLLED_BACK", "the new version was made for another source, context or terms: " + after["stale"])
    if before.get("stale"):
        return end("after", "SELECTED", "the earlier version no longer holds: " + before["stale"])
    if b > a:
        what = ("a critical fault", "a fault of meaning or technique", "a fault of language", "a lack of room")[next(i for i in range(4) if b[i] > a[i])]
        return end("before", "ROLLED_BACK", "the change brought %s%s" % (what, ": " + "; ".join(out["new"][:2]) if out["new"] else ""))
    if a > b:
        return end("after", "SELECTED", "the change took away: " + ("; ".join(out["resolved"][:2]) or "the harder fault"))
    better = None if not ranks or before["id"] not in ranks or after["id"] not in ranks else ranks[before["id"]] - ranks[after["id"]]
    if better is None:
        if policy["need_comparison"]:
            return end("before", "ROLLED_BACK", "nobody compared the two: without that the earlier checked version stays")
        better = small(before["issues"]) - small(after["issues"])
    if better > 0 and small(after["issues"]) <= small(before["issues"]) + (1 if better > 1 else 0):
        return end("after", "SELECTED", "found better by somebody who did not know which one is new, and nothing was lost")
    if better > 0:
        return end("before", "ROLLED_BACK", "preferred, but with more small faults than before")
    if better == 0 and policy["on_tie"] == "later" and small(after["issues"]) < small(before["issues"]):
        return end("after", "SELECTED", "as good, with fewer small faults")
    return end("before", "ROLLED_BACK", "not better than the version before: %s" % ("the two are equal, the earlier one stays" if better == 0 else "the earlier one was preferred"))


def pick(versions, ranks=None, policy=None):
    """The version to keep among several in the order they were made, and what happened at each step: (index, [choice])."""
    keep, steps = 0, []
    for n in range(1, len(versions)):
        c = choose(versions[keep], versions[n], ranks, policy)
        steps.append(dict(c, earlier=versions[keep]["id"], later=versions[n]["id"]))
        if c["keep"] == "after":
            keep = n
    return keep, steps


def loop(targets, issues=()):
    """Why another round makes no sense, or "". targets: all wordings in their order; issues: the lists of issues of the same versions."""
    t = [norm(x) for x in targets]
    if len(t) > 1 and t[-1] in t[:-1]:
        return "OSCILLATION: back to an earlier wording" if len(t) > 2 and t[-1] != t[-2] else "REPEATED: the same wording again"
    if len(issues) > 1:
        a, b = ({n for n in names([i for i in x if kind(i) != "small"])} for x in issues[-2:])
        if b and b >= a and a:
            return "NO_IMPROVEMENT: the same kind of fault after a correction"
    return ""


# ---- the history of a text

def check(book):
    """Faults of a history file, empty when it holds together."""
    bad = []
    if book.get("format") != FORMAT:
        return ["format is %s, not %s" % (book.get("format"), FORMAT)]
    seen, chosen = {}, collections.Counter()
    for c in book.get("candidates", []):
        name = c.get("Candidate_ID") or "?"
        bad += ["%s: %s is missing" % (name, f) for f in FIELDS if f not in c]
        if name in seen:
            bad.append("%s stands there twice" % name)
        if c.get("Parent_ID") and c["Parent_ID"] not in seen:
            bad.append("%s comes from %s, which is not there before it" % (name, c["Parent_ID"]))
        if c.get("Parent_ID") in seen and seen[c["Parent_ID"]].get("String_ID") != c.get("String_ID"):
            bad.append("%s comes from a version of another text" % name)
        if c.get("Disposition") not in DISPOSITIONS:
            bad.append("%s: Disposition \"%s\"" % (name, c.get("Disposition")))
        bad += ["%s: %s \"%s\"" % (name, f, c.get(f)) for f in ("Meaning", "Language", "Fit") if c.get(f) not in STATES]
        if c.get("Disposition") == "SELECTED":
            chosen[c.get("String_ID"), c.get("Locale")] += 1
            if c.get("Meaning") == "FAIL":
                bad.append("%s was selected with a fault of meaning" % name)
        if c.get("Parent_ID") and not c.get("Reason"):
            bad.append("%s is a correction and does not say what it was to correct" % name)
        seen[name] = c
    bad += ["%s %s: %d versions are selected" % (k + (n,)) for k, n in chosen.items() if n > 1]
    return bad


def restore(book, key, now=None):
    """(version, why) of the last checked version that still holds today. now: {"Source_Sha", "Context_Sha", "Terms_Sha", "Voice_Sha"}; what is not given is not compared, and said."""
    mine = [c for c in book["candidates"] if c["String_ID"] == key]
    if not mine:
        return None, "no version of %s is recorded" % key
    out, now = [], now or {}
    for c in reversed(mine):
        old = [f.split("_")[0].lower() for f, v in now.items() if c.get(f) and v and c[f] != v]
        if old:
            out.append("%s: made for another %s" % (c["Candidate_ID"], ", ".join(old)))
        elif c["Meaning"] != "PASS":
            out.append("%s: its meaning was %s" % (c["Candidate_ID"], "not checked" if c["Meaning"] == "NOT_RUN" else "at fault or unsure"))
        elif c["Language"] == "FAIL" or c["Disposition"] in ("REJECTED", "HELD"):
            out.append("%s: %s" % (c["Candidate_ID"], c["Why"] or "had a fault"))
        else:
            left = [f.split("_")[0].lower() for f in ("Source_Sha", "Context_Sha", "Terms_Sha", "Voice_Sha") if not now.get(f)]
            return c, "the last checked version that holds" + ("; not compared: " + ", ".join(left) if left else "")
    return None, "no earlier version holds. " + "; ".join(out)


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["compare"] and len(argv) > 3 and option(argv, "--locale"):
            terms = list(csv.DictReader(open(option(argv, "--terms"), encoding="utf-8-sig"))) if option(argv, "--terms") else []
            a, b = (by_script(argv[1], x, terms, option(argv, "--locale"), option(argv, "--source", "en")) for x in argv[2:4])
            c = choose({"id": "before", "target": argv[2], "issues": a}, {"id": "after", "target": argv[3], "issues": b})
            for name in ("resolved", "new", "unchanged"):
                print("%s: %s" % (name, "; ".join(c[name]) or "nothing"))
            print("%s: %s" % (c["outcome"], c["reason"]))
            print("A script sees numbers, signs, variables and terms. Meaning and tone need a reader")
            return 1 if c["new"] else 0
        if len(argv) < 2 or argv[0] not in ("check", "restore", "show"):
            print(__doc__)
            return 2
        book = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
        if not isinstance(book, dict):
            raise ValueError("%s holds no object" % argv[1])
        bad = check(book)
        if argv[0] == "check" or bad:
            print("\n".join(bad) or "%d versions, no fault" % len(book["candidates"]))
            return 1 if bad else 0
        if argv[0] == "restore":
            key, now = option(argv, "--key"), {}
            if option(argv, "--strings"):
                import l10n_rounds as lr
                row = next((r for r in lr.rows_of(option(argv, "--strings")) if r["Key"] == key), None)
                if not row:
                    raise ValueError("%s is not in the strings" % key)
                now = lr.stamps({"project": option(argv, "--project"), "locale": book["locale"], "source": book["source_locale"]}, row)
            c, why = restore(book, key, now)
            print("%s%s" % ("%s: %s\n" % (c["Candidate_ID"], c["Target"]) if c else "", why))
            return 0 if c else 1
        for c in book["candidates"]:
            if option(argv, "--key") in ("", c["String_ID"]):
                print("%s %s %s | %s | %s%s" % (c["String_ID"], c["Candidate_ID"], c["Disposition"], c["Target"], c["Why"] or c["Stage"], " | made because: " + c["Reason"] if c["Reason"] else ""))
        return 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
