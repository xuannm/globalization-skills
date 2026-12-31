#!/usr/bin/env python3
"""Find earlier translations that may be used again, and say what each still needs. Standard library only, no network.

  python l10n_memory.py find tm.csv strings.csv --project <id> --locale vi-VN [--terms terms.csv] [--out reuse.csv]
  python l10n_memory.py affected tm.csv terms_old.csv terms_new.csv [--locale vi-VN]     entries that a changed term touches

The memory is the table TM of references/schemas.md with the columns Project and Source_Locale at the end, or a workbook that project_book.py reads
(its configuration names the project). An entry without a project, or of
another project, is never used. Same words are not enough: role, channel, concept, condition and source language have to agree as well.

Reuse:
  use                 same text and same context, approved by a person, for this very locale
  check again         the same, but only checked by AI, or approved for another source revision
  candidate           same text, other context, or another region of the same language and script: a proposal that goes through all steps
  similar             a similar text (0.75 or more): help for the translator, never a translation
  conflict            the entry uses a word that the terms forbid now, or two approved entries differ. A person decides
  none
Order when rules disagree: ban of the project, ban of the field, approved term, approved memory, preference of the locale, proposal of the AI.
"""
import csv
import difflib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qa_check as qa  # noqa: E402
import l10n_project as lp  # noqa: E402

OUT = ["Key", "Locale", "Reuse", "Target", "Why", "From_Locale", "Approval_Level", "Similarity"]
ORDER = ("conflict", "use", "check again", "candidate", "similar", "none")
CONTEXT = ("Role", "Channel", "Concept_ID", "Condition")


def low(row, name):
    return (row.get(name) or "").strip().casefold()


def book(path):
    """Entries of a workbook the team keeps, in the columns of TM. The project comes from its configuration or from a column Project."""
    import project_book as pb
    p = pb.Project(path)
    owner, out = p.fact("Project ID", "Project"), []
    for r in p.load("memory")[0]:
        more = {pb.plain(k): v for k, v in (r.get("_extra") or {}).items()}
        out.append({"Source_Text": r.get("Source", ""), "Target": r.get("Target", ""), "Locale": r.get("Locale", ""), "Source_Locale": r.get("Source_Locale", "") or p.fact("Source locale"), "Source_Revision": r.get("Source_Revision", ""), "Status": pb.status(r),
                    "Approval_Level": "APPROVED" if pb.status(r) == "APPROVED" else r.get("QA_Status", ""), "Approved_By": r.get("Reviewer", ""), "Project": more.get("project", "") or owner, "Role": more.get("role", "") or r.get("Component", "") or r.get("Context", ""), "Channel": more.get("channel", ""), "Concept_ID": r.get("Concept_ID", ""), "Condition": more.get("condition", "")})
    return out


def kin(a, b):
    """'same', 'region' (same language and script, other region) or ''. Simplified and Traditional Chinese are no kin."""
    a, b = lp.split(lp.same_text(a)), lp.split(lp.same_text(b))
    if a.group(0) == b.group(0):
        return "same"
    return "region" if a["lang"] == b["lang"] and (a["script"] or "") == (b["script"] or "") else ""


def look(string, entries, locale, terms=()):
    """The best entry for one string: a dict with the columns of OUT without Key and Locale."""
    text, src = qa.source_of(string)
    found = []
    for e in entries:
        near = kin(e.get("Locale") or "und", locale)
        old, old_src = qa.source_of(e)
        if not near or not (e.get("Target") or "").strip() or (e.get("Status") or "").strip().upper() in ("REJECTED", "SUPERSEDED", "DEPRECATED"):
            continue
        if src and old_src and src.split("-")[0].lower() != old_src.split("-")[0].lower():
            continue
        level = (e.get("Approval_Level") or e.get("Status") or "").strip().upper()
        level = "HUMAN_APPROVED" if level == "APPROVED" else level
        if old.strip() == text.strip():
            differ = [c for c in CONTEXT if low(e, c) != low(string, c)]
            if near == "region":
                word, why = "candidate", "approved or checked for %s only" % e["Locale"]
            elif differ:
                word, why = "candidate", "the same words with another " + ", ".join(differ)
            elif level == "HUMAN_APPROVED" and low(e, "Source_Revision") == low(string, "Source_Revision"):
                word, why = "use", "same text and context, approved by %s" % (e.get("Approved_By") or "a person who is not named")
            elif level == "HUMAN_APPROVED":
                word, why = "check again", "approved for source revision %s" % (e.get("Source_Revision") or "unknown")
            else:
                word, why = "check again", "checked by AI only" if level == "AI_CHECKED" else "nobody approved it"
            share = 1.0
        else:
            share = difflib.SequenceMatcher(None, old.casefold(), text.casefold()).ratio()
            if share < 0.75 or near != "same":
                continue
            word, why = "similar", "source then: %s" % old
        bad = [b.strip() for t in terms if qa._applies(t, string, locale.lower()) and qa.decided(t, string) and qa._term_in(qa._source_term(t), text, src) for b in (t.get("Forbidden_Target") or "").split("|")
               if b.strip() and qa._term_in(b, e["Target"], locale)]
        if bad and word in ("use", "check again"):
            word, why = "conflict", "the entry says '%s', which the terms forbid" % bad[0]
        found.append({"Reuse": word, "Target": e["Target"], "Why": why, "From_Locale": e["Locale"], "Approval_Level": level, "Similarity": "%.2f" % share})
    approved = {f["Target"] for f in found if f["Reuse"] == "use"}
    if len(approved) > 1:
        return {"Reuse": "conflict", "Target": " | ".join(sorted(approved)), "Why": "approved entries differ", "From_Locale": locale, "Approval_Level": "HUMAN_APPROVED", "Similarity": "1.00"}
    return min(found, key=lambda f: (ORDER.index(f["Reuse"]), -float(f["Similarity"])), default={"Reuse": "none", "Target": "", "Why": "", "From_Locale": "", "Approval_Level": "", "Similarity": ""})


def find(tm, strings, project, locale, terms=()):
    """(rows, entries left out because they belong to another project or to none)."""
    mine = [e for e in tm if (e.get("Project") or "").strip() == project]
    return [dict({"Key": s.get("Key", ""), "Locale": locale}, **look(s, mine, locale, terms)) for s in strings], len(tm) - len(mine)


def affected(tm, old, new, locale=""):
    """Entries whose source holds a term that is new, gone, translated or meant in another way."""
    pick = lambda t: (qa._source_term(t).casefold(), low(t, "Locale"), low(t, "Role"), low(t, "Channel"), low(t, "Concept_ID"))
    value = lambda t: (t.get("Term_Target") or "", t.get("Forbidden_Target") or "", low(t, "Definition"), low(t, "Do_Not_Translate"))
    a, b = {pick(t): value(t) for t in old}, {pick(t): value(t) for t in new}
    changed = [t for t in list(old) + list(new) if a.get(pick(t)) != b.get(pick(t))]
    out = []
    for e in tm:
        text, src = qa.source_of(e)
        if locale and kin(e.get("Locale") or "und", locale) != "same":
            continue
        hit = sorted({qa._source_term(t) for t in changed if qa._applies(t, e, (e.get("Locale") or "").lower()) and qa._term_in(qa._source_term(t), text, src)})
        if hit:
            out.append((e, hit))
    return out


def write(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, OUT)
        w.writeheader()
        w.writerows(rows)


def run(argv):
    argv, project = lp.option(argv, "--project")
    argv, locale = lp.option(argv, "--locale", "")
    argv, terms = lp.option(argv, "--terms")
    argv, out = lp.option(argv, "--out", "reuse.csv")
    if len(argv) == 3 and argv[0] == "find":
        if not project or not locale:
            raise lp.Wrong("find needs --project and --locale: a memory is never used across projects")
        locale = lp.resolve(locale)[0]
        rows, left = find(book(argv[1]) if argv[1].lower().endswith((".xlsx", ".xlsm")) else lp.read(argv[1]), lp.read(argv[2]), project, locale, lp.read(terms) if terms else [])
        write(out, rows)
        print("%d strings for %s: %s" % (len(rows), locale, ", ".join("%d %s" % (sum(r["Reuse"] == w for r in rows), w) for w in ORDER if any(r["Reuse"] == w for r in rows))))
        if left:
            print("%d entries belong to another project or name none, and were not read" % left)
        print("written: %s" % out)
        return 0
    if len(argv) == 4 and argv[0] == "affected":
        hits = affected(lp.read(argv[1]), lp.read(argv[2]), lp.read(argv[3]), locale)
        for e, terms_hit in hits:
            print("%s | %s | %s" % (e.get("Locale"), qa.source_of(e)[0], ", ".join(terms_hit)))
        print("%d entries to check again" % len(hits))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(run(sys.argv[1:]))
    except lp.Wrong as why:
        print("Not done: %s" % why)
        sys.exit(2)
