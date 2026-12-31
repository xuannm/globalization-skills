#!/usr/bin/env python3
"""What a test with readers does to the status of a text: which texts may not go out, why, who has them now, and what lifts it. Standard library only.

  python l10n_readers.py gate reader_test.csv translations.csv --context context.csv --out gate

Writes into the new folder: translations.csv (Target_Status set, nothing else decided), blockers.csv, review_queue.csv, checks.csv (for l10n_state.py checked).
The rules: references/reader-test.md, "From the result to the status". A status is only ever lowered here. A block that no longer holds is reported;
the status then comes back through the checks and, for APPROVED, through a person. Exit code 1 as long as a text is stopped or waits.
"""
import collections, csv, hashlib, pathlib, re, sys

RESULTS = ("RIGHT", "PARTLY", "WRONG", "NOT_FOUND", "NOT_ASKED")
# kind of fault: who has it now, which skill it returns to, which check of l10n_state.py it breaks
GOES_TO = {"translation": ("translator of the language", "xnm-translation", "Semantic QA"), "source": ("owner of the source text", "xnm-context-builder", "Semantic QA"), "term": ("owner of the term", "xnm-terminology-manager", "Terminology QA"),
           "layout": ("designer of the screen", "xnm-visual-qa", "Visual QA"), "market": ("owner of the product in this market", "xnm-market-culture", "Domain QA"), "none": ("to be named: the cause is not decided", "xnm-translation-qa", "Semantic QA")}
IN_PLACE = ("layout", "market")                                          # the words may be right: the place or the product was changed instead
BLOCKERS = ["Key", "Locale", "Channel", "Severity", "Reason", "Owner", "Return_To", "Target_Revision", "Kind", "Lifted_By"]
QUEUE = ["Key", "Locale", "Risk", "Source_Text", "Target", "Back_EN", "Issue", "Options", "Owner", "Return_To"]
CHECKS = ["Key", "Locale", "Dimension", "Verdict", "Evidence", "Target"]
KEEPS = ("BLOCKED", "OUT_OF_SCOPE", "STALE", "DRAFT")                    # what waits already is not raised to "waits for a person"


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def put(path, rows, heads):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=heads, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def highest(risk):
    """No risk named counts as the highest: when unsure, the higher level."""
    return (risk or "1").strip().upper() in ("0", "1", "HIGH", "CRITICAL")


def tests_of(rows):
    """The table, read strictly: a word nobody knows must not look like a passed test."""
    out = []
    for n, r in enumerate(rows, 2):
        x = dict(r, Result=r.get("Result", "").upper(), Kind=r.get("Kind", "").lower() or "none")
        if not x.get("Key") or not x.get("Locale"):
            raise ValueError("reader_test, line %d: Key and Locale are needed" % n)
        if x["Result"] not in RESULTS:
            raise ValueError("reader_test, line %d: the result \"%s\" is none of %s" % (n, r.get("Result", ""), ", ".join(RESULTS)))
        if x["Kind"] not in GOES_TO and x["Kind"] != "reader":
            raise ValueError("reader_test, line %d: the kind \"%s\" is none of %s, reader" % (n, x["Kind"], ", ".join(GOES_TO)))
        if (x.get("Round") or "1").isdigit() is False:
            raise ValueError("reader_test, line %d: Round is no number" % n)
        x["Round"] = int(x.get("Round") or 1)
        x["Who"] = (x.get("Session", ""), x.get("Reader", "") or "line %d" % n)
        # a reader who did not fit is left out only with a name and a reason; otherwise "tired" would be the way around the rule
        x["Out"] = x["Kind"] == "reader" and bool(x.get("Excluded_By")) and bool(x.get("Why_Excluded"))
        out.append(x)
    return out


def same_words(test, text):
    """Was this test about the words that stand there now? True, False, or None when the table does not show it."""
    said = test.get("Version", "")
    sha = hashlib.sha256(text.get("Target", "").encode("utf-8")).hexdigest()[:16]
    if said and said in (text.get("Target_Revision"), sha):
        return True
    return False if said and (text.get("Target_Revision") or re.fullmatch(r"[0-9a-f]{16}", said)) else None


def read_now(tests, text):
    """Was this text read by a reader in the words that stand there now? A result that does not show which words were read is no proof for them."""
    return any(t["Result"] in ("RIGHT", "PARTLY", "WRONG") and not t["Out"] and same_words(t, text) for t in tests)


def passed_again(stop, tests, text):
    """A later round on the words of today, all right, with no fewer readers than the round that stopped the text. (yes, what is missing)"""
    asked = lambda r: {t["Who"] for t in tests if t["Round"] == r and not t["Out"] and t["Result"] != "NOT_ASKED"}
    later = [t for t in tests if t["Round"] > stop["Round"] and not t["Out"] and t["Result"] != "NOT_ASKED" and same_words(t, text)]
    if stop["Kind"] in IN_PLACE and same_words(stop, text) is not False:
        later = [t for t in later if t.get("Place_Version") and t["Place_Version"] != stop.get("Place_Version", "")]
    need, have = len(asked(stop["Round"])), len({t["Who"] for t in later})
    if any(t["Result"] != "RIGHT" for t in later):
        return False, "the later round was not all right"
    return have >= need, "%d of %d readers in a later round" % (have, need)


def judge(tests, text, risk):
    """(state, the test that decides, why, what lifts it) for one text in one language. State: BLOCKED, PENDING_REVIEW or empty."""
    top, worst = highest(risk), ("", None, "", "")
    for t in tests:
        if t["Out"] or t["Result"] not in ("WRONG", "PARTLY") or not top:
            continue
        now = same_words(t, text)
        ok, missing = passed_again(t, tests, text)
        if ok and (now is False or t["Kind"] in IN_PLACE):
            continue
        said = "%s, reader %s, round %d, version %s" % (t["Result"], t.get("Reader") or "?", t["Round"], t.get("Version") or "not stated")
        read = " read as: %s" % t["Read_As"] if t.get("Read_As") else ""
        if now is False:
            new = ("PENDING_REVIEW", t, "the words were changed after a reader test and not passed by readers since (%s): %s" % (missing, said), "a later round on the present words, all RIGHT, with as many readers")
        else:
            lift = "the place or the product changed (Place_Version)" if t["Kind"] in IN_PLACE else "a repaired source text and new words" if t["Kind"] == "source" else "new words"
            why = "reader test: %s%s" % (said, read) + ("" if now else ". Which words were read is not shown: the misreading holds for the present ones until Version says otherwise")
            new = ("BLOCKED" if t["Result"] == "WRONG" else "PENDING_REVIEW", t, why, lift + ", then a later round, all RIGHT, with as many readers")
        if not worst[0] or new[0] == "BLOCKED" != worst[0]:
            worst = new
    if not top:
        alike = [t for t in tests if t["Result"] == "WRONG" and not t["Out"] and same_words(t, text) is not False]
        if len({t["Who"] for t in alike}) > 1:
            ok, _ = passed_again(max(alike, key=lambda t: t["Round"]), tests, text)
            if not ok or alike[0]["Kind"] not in IN_PLACE:
                return "PENDING_REVIEW", alike[0], "%d readers read it wrongly: %s. The same misreading is a pattern" % (len({t["Who"] for t in alike}), " / ".join(t.get("Read_As") or "?" for t in alike)), "a decision whether they are alike; if so, a repair and a later round"
    return worst


def gate(tests, texts, context=()):
    """(texts with status, blockers, queue, checks, remarks)"""
    tests, info = tests_of(tests), {c["Key"]: c for c in context}
    by, have = collections.defaultdict(list), {(t["Key"], t["Locale"]) for t in texts}
    if len(have) < len(texts):
        raise ValueError("translations: a text stands twice for one language")
    for t in tests:
        by[t["Key"], t["Locale"]].append(t)
    lost = sorted(set(by) - have)
    if lost:
        raise ValueError("tested, but not in the translations: " + ", ".join("%s %s" % x for x in lost[:10]))
    out, blockers, queue, checks, said, source = [], [], [], [], [], {}
    risk_of = lambda x: info.get(x["Key"], {}).get("Risk") or x.get("Risk", "")

    def wait(x, issue, owner, back):
        c = info.get(x["Key"], {})
        queue.append({"Key": x["Key"], "Locale": x["Locale"], "Risk": risk_of(x), "Source_Text": c.get("Source_Text") or c.get("EN", ""), "Target": x.get("Target", ""), "Back_EN": x.get("Back_EN", ""), "Issue": issue, "Options": "", "Owner": owner, "Return_To": back})

    def lower(x, to, why):
        was = x.get("Target_Status", "")
        if to == "BLOCKED" and was != "OUT_OF_SCOPE" or was not in KEEPS:
            x["Target_Status"] = to
            x["Review_Reason"] = why + ("" if was in ("", to) else ". Was %s" % was)

    for text in texts:
        x = dict(text)
        out.append(x)
        mine = by.get((x["Key"], x["Locale"]))
        if not mine:
            continue
        for t in mine:
            if t["Kind"] == "reader" and not t["Out"] and t["Result"] in ("WRONG", "PARTLY"):
                said.append("%s %s: reader %s is not left out: Excluded_By and Why_Excluded are needed" % (x["Key"], x["Locale"], t.get("Reader") or "?"))
            if t["Result"] == "NOT_FOUND" and not t["Out"]:
                wait(x, "reader test: not found on the screen by reader %s. It says nothing about the words" % (t.get("Reader") or "?"), *GOES_TO["layout"][:2])
        state, test, why, lift = judge(mine, x, risk_of(x))
        if not state:
            if any(t["Result"] in ("WRONG", "PARTLY") and highest(risk_of(x)) for t in mine) and x.get("Target_Status") in ("BLOCKED", "PENDING_REVIEW"):
                said.append("%s %s: readers no longer stand in the way. The status stays %s until the checks are made again" % (x["Key"], x["Locale"], x["Target_Status"]))
            continue
        owner, back, dimension = GOES_TO.get(test["Kind"], GOES_TO["none"])
        lower(x, state, why)
        checks.append({"Key": x["Key"], "Locale": x["Locale"], "Dimension": dimension, "Verdict": "FAIL", "Evidence": why, "Target": x.get("Target", "")})
        if state == "BLOCKED":
            blockers.append({"Key": x["Key"], "Locale": x["Locale"], "Channel": info.get(x["Key"], {}).get("Channel", ""), "Severity": "Critical", "Reason": why, "Owner": owner, "Return_To": back, "Target_Revision": x.get("Target_Revision", ""), "Kind": test["Kind"], "Lifted_By": lift})
            if test["Kind"] == "source":
                source[x["Key"]] = x["Locale"]
        else:
            wait(x, why, owner, back)
    for x in out:                                                        # an unclear source reaches every language made from it
        if x["Key"] in source and source[x["Key"]] != x["Locale"] and x.get("Target_Status") not in KEEPS + ("PENDING_REVIEW",):
            why = "readers of %s misread the source text; its owner has to answer first" % source[x["Key"]]
            lower(x, "PENDING_REVIEW", why)
            wait(x, why, *GOES_TO["source"][:2])
    mine = lambda x: by.get((x["Key"], x["Locale"]), ())
    unproven = [x for x in out if any(t["Result"] in ("RIGHT", "PARTLY", "WRONG") and not t["Out"] for t in mine(x)) and not read_now(mine(x), x)]
    if unproven:
        said.append("%d texts were read, but not shown to be read in their present words: Version is empty or names other words. A RIGHT there is no proof: %s" % (len(unproven), ", ".join("%s %s" % (x["Key"], x["Locale"]) for x in unproven[:10])))
    never = [x for x in out if highest(risk_of(x)) and not read_now(mine(x), x)]
    if never:
        said.append("%d texts of Risk 1 were read by no reader in their present words. That stops nothing and is stated in the release report" % len(never))
    return out, blockers, queue, checks, said


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) < 3 or argv[0] != "gate" or not option(argv, "--out"):
        print(__doc__)
        return 2
    try:
        folder = pathlib.Path(option(argv, "--out"))
        if folder.exists():
            raise ValueError("%s exists and is not replaced: name another folder" % folder)
        texts = rows_of(argv[2])
        out, blockers, queue, checks, said = gate(rows_of(argv[1]), texts, rows_of(option(argv, "--context")) if option(argv, "--context") else ())
        folder.mkdir(parents=True)
        heads = list(dict.fromkeys(list(texts[0] if texts else ["Key", "Locale"]) + ["Target_Status", "Review_Reason"]))
        for name, rows, columns in (("translations", out, heads), ("blockers", blockers, BLOCKERS), ("review_queue", queue, QUEUE), ("checks", checks, CHECKS)):
            put(folder / (name + ".csv"), rows, columns)
        print("%d texts blocked by readers, %d wait for a decision" % (len(blockers), len(queue)))
        for b in blockers:
            print("  BLOCKED %s %s: %s\n    has it now: %s, back to %s\n    lifted by: %s" % (b["Key"], b["Locale"], b["Reason"], b["Owner"], b["Return_To"], b["Lifted_By"]))
        print("\n".join("note " + s for s in said))
        return 1 if blockers or queue else 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
