#!/usr/bin/env python3
"""Audit the Context table before translation. Standard library only.

In Python:
    import context_check as cc
    findings = cc.check(rows)          # rows: list of dicts read from context.csv
    cc.write(findings, "context_audit.csv")
Command line:  python context_check.py context.csv [risk_terms.txt]   -> writes context_audit.csv
risk_terms.txt is optional: one extra risk word or regex fragment per line, as an industry pack may supply
(cc.check(rows, risk_terms=cc.read_terms(path)) in Python).

FAIL: the table cannot be used for translation yet (missing column, duplicate Key, value outside its list).
REVIEW: a sign that a role or risk level may be wrong; a person or a separate session should look again.
At the end it prints "Not checked": the checks that could not run, and why.
A REVIEW about role or evidence is left out for a row whose Sufficiency is SUFFICIENT (context_sufficiency.py): what is missing was shown not to change the words.
The script only looks for signs in an English source. It does not replace checking against the spec.
"""
import csv
import re
import sys
from collections import defaultdict

REQUIRED = ["Key", "Source_Text", "Role", "Risk", "Context_Status"]      # EN is accepted for Source_Text: the older name, English by definition
ROLES = {"button", "state", "title", "label", "message", "warning", "voice_prompt", "voice_response"}
STATUSES = {"READY", "HOLD", "OUT_OF_SCOPE"}
PLACEHOLDER = re.compile(
    r"\{\{[^{}]+\}\}|\$\{[^{}]+\}|\{[^{}]*\}|%(?:\d+\$)?(?:\.\d+)?[sdif@]|\[[A-Z][A-Z0-9_]+\]")
# single words that are both a command and a state in English
AMBIGUOUS = {"on", "off", "open", "close", "closed", "lock", "locked", "unlock", "unlocked", "active",
             "enabled", "disabled", "connected", "disconnected", "mute", "muted", "start", "stop",
             "auto", "manual", "clear", "empty", "set", "reset", "update", "charge", "park"}
IMPERATIVE = {"turn", "lock", "unlock", "enable", "disable", "start", "stop", "save", "delete", "cancel",
              "open", "close", "set", "reset", "add", "remove", "confirm", "retry", "connect", "pair",
              "select", "choose", "press", "tap", "hold", "continue", "skip", "install", "download"}
STATE_END = re.compile(r"\b(\w+ed|on|off|open|closed|active|inactive|available|unavailable|ready|"
                       r"complete|paused|charging|connected)\s*$", re.I)
# words that suggest a string deserves more than Risk 3, in any industry
RISK_TERMS = [r"emergency", r"do not", r"don't", r"never", r"warning", r"danger", r"caution", r"hazard",
              r"immediately", r"fire", r"overheat\w*", r"high voltage", r"unlock\w*", r"lock\w*", r"delet\w*",
              r"eras\w*", r"permanent\w*", r"cannot be undone", r"irreversible", r"pay\w*", r"transfer\w*",
              r"charg\w*", r"refund\w*", r"password", r"dos(?:e|age)\w*", r"allerg\w*"]


def risk_pattern(extra=()):
    """Regex for risk words: the general list plus the terms an industry pack supplies."""
    terms = RISK_TERMS + [t.strip() for t in extra if t.strip() and not t.lstrip().startswith("#")]
    return re.compile(r"\b(" + "|".join(terms) + r")\b", re.I)


def read_terms(path):
    with open(path, encoding="utf-8-sig") as f:
        return [line.strip() for line in f]


def lacking(row):
    return [c for c in REQUIRED if c not in row and not (c == "Source_Text" and "EN" in row)]


def english(row):
    """Words are looked for in English only. A source in another language gets the checks of the table, not those of the words."""
    return (row.get("Source_Locale") or ("en" if "EN" in row else "")).lower().startswith("en")


def check(rows, risk_terms=()):
    """risk_terms: extra words or regex fragments, for example from an industry pack's risk terms file."""
    SAFETY = risk_pattern(risk_terms)
    out = []
    add = lambda key, sev, code, msg: out.append({"Key": key, "Severity": sev, "Code": code, "Detail": msg})
    if not rows:
        add("", "FAIL", "empty", "Table is empty")
        return out
    missing = lacking(rows[0])
    if missing:
        add("", "FAIL", "columns", "Missing columns: %s" % ", ".join(missing))
        return out
    seen, by_en = set(), defaultdict(list)
    for r in rows:
        key, en = (r.get("Key") or "").strip(), (r.get("Source_Text") or r.get("EN") or "")
        role, risk = (r.get("Role") or "").strip().lower(), (r.get("Risk") or "").strip()
        status = (r.get("Context_Status") or "").strip().upper()
        if not key:
            add(key, "FAIL", "key", "Key is empty")
        elif key in seen:
            add(key, "FAIL", "key", "Duplicate Key")
        seen.add(key)
        if status not in STATUSES:
            add(key, "FAIL", "status", "Context_Status '%s' is not an allowed value" % status)
        if status == "HOLD" and not (r.get("Question") or "").strip():
            add(key, "FAIL", "hold", "HOLD without a Question")
        if status != "READY":
            continue
        if not en.strip():
            add(key, "FAIL", "source", "READY but the source text is empty")
        if role not in ROLES:
            add(key, "FAIL", "role", "Role '%s' is not an allowed value" % role)
        if risk not in ("1", "2", "3"):
            add(key, "FAIL", "risk", "Risk '%s' must be 1, 2 or 3" % risk)
        mx = (r.get("Max_Chars") or "").strip()
        if mx and not mx.isdigit():
            add(key, "FAIL", "max_chars", "Max_Chars '%s' is not a number" % mx)
        elif mx.isdigit() and len(en) > int(mx):
            add(key, "REVIEW", "max_chars", "The source is already %d long, over Max_Chars %s" % (len(en), mx))
        found = sorted(set(PLACEHOLDER.findall(en)))
        declared = (r.get("Variables") or "")
        if "Variables" in r and found and any(v not in declared for v in found):
            add(key, "REVIEW", "variables", "Variables in the source not declared in Variables: %s" % ", ".join(found))
        if not english(r):
            if role == "warning" and risk == "3":
                add(key, "REVIEW", "risk", "Role is warning but Risk is 3")
            by_en[en.strip().casefold()].append((key, role, (r.get("String_ID") or "").strip()))
            continue
        enough = (r.get("Sufficiency") or "").strip().upper() == "SUFFICIENT" and (r.get("Sufficiency_Why") or "").strip()
        words = re.findall(r"[A-Za-z']+", PLACEHOLDER.sub(" ", en))
        first = words[0].lower() if words else ""
        if len(words) == 1 and first in AMBIGUOUS and role in ("button", "state", "label") and not enough:
            add(key, "REVIEW", "role", "'%s' can be a command or a state; confirm Role '%s' from its position in the UI" % (en.strip(), role))
        elif role == "state" and first in IMPERATIVE and not STATE_END.search(en.strip()):
            add(key, "REVIEW", "role", "Role is state but the string starts with the command verb '%s'" % first)
        elif role == "button" and len(words) > 1 and STATE_END.search(en.strip()) and first not in IMPERATIVE:
            add(key, "REVIEW", "role", "Role is button but the string reads like a state")
        if role == "warning" and risk == "3":
            add(key, "REVIEW", "risk", "Role is warning but Risk is 3")
        elif risk == "3" and SAFETY.search(en):
            add(key, "REVIEW", "risk", "Risk 3 but the string contains a safety or command word: '%s'" % SAFETY.search(en).group(0))
        if risk == "1" and not enough and not ((r.get("Condition") or "").strip() or (r.get("Spec_Ref") or "").strip()
                                or (r.get("Evidence") or "").strip()):
            add(key, "REVIEW", "evidence", "Risk 1 without Condition, Spec_Ref or Evidence")
        by_en[en.strip().casefold()].append((key, role, (r.get("String_ID") or "").strip()))
    for en, items in by_en.items():
        roles = {x[1] for x in items}
        ids = {x[2] for x in items if x[2]}
        if len(roles) > 1 and len(ids) == 1:
            for key, role, sid in items:
                add(key, "REVIEW", "split_id", "The same String_ID %s is used for several Roles (%s): the ID may need splitting" % (sid, ", ".join(sorted(roles))))
    return out


def write(findings, path="context_audit.csv"):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["Key", "Severity", "Code", "Detail"])
        w.writeheader()
        w.writerows(findings)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    res = check(rows, read_terms(argv[2]) if len(argv) > 2 else ())
    write(res)
    fails = sum(r["Severity"] == "FAIL" for r in res)
    print("Audited %d rows: %d FAIL, %d REVIEW. See context_audit.csv" % (len(rows), fails, len(res) - fails))
    skipped = []
    if not rows or lacking(rows[0]):
        skipped.append("every row: the table is empty or a required column is missing")
    else:
        other = sum((r.get("Context_Status") or "").strip().upper() != "READY" for r in rows)
        if other:
            skipped.append("role, risk, length and variables of %d rows that are not READY" % other)
        if "Max_Chars" not in rows[0]:
            skipped.append("length: there is no Max_Chars column")
        if "Variables" not in rows[0]:
            skipped.append("declared variables: there is no Variables column")
        if "String_ID" not in rows[0]:
            skipped.append("one String_ID used for several roles: there is no String_ID column")
    foreign = sum(not english(r) for r in rows)
    if foreign:
        skipped.append("role and risk words of %d rows whose source is not marked as English: a person reads them" % foreign)
    if len(argv) < 3:
        skipped.append("risk words of the industry: no risk terms file was given, only the general list was used")
    if skipped:
        print("\nNot checked:")
        for what in skipped:
            print("- not checked: " + what)
    return 1 if fails else 0


if __name__ == "__main__":
    if {"-h", "--help"} & set(sys.argv[1:]):
        print(__doc__)
        sys.exit(0)
    try:
        sys.exit(main(sys.argv))
    except (OSError, UnicodeDecodeError) as why:
        print("The file cannot be read: %s" % why)
        sys.exit(2)
