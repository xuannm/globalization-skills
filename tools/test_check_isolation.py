#!/usr/bin/env python3
"""Tests of tools/check_isolation.py: each planted fault is found, and ordinary text is left alone. The keys below are put together here and open nothing."""
import importlib.util, pathlib, sys

spec = importlib.util.spec_from_file_location("check_isolation", pathlib.Path(__file__).with_name("check_isolation.py"))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
NAMES = {"xnm-globalization", "xnm-translation"}
SKILL, SCRIPT = "plugins/process/xnm-globalization/skills/a/SKILL.md", "plugins/process/xnm-globalization/skills/a/scripts/a.py"
bad = 0


def check(name, found, wanted):
    global bad
    ok = bool(found) == wanted
    bad += not ok
    print("PASS" if ok else "FAIL", name, "" if ok else found)


TESTS = [
    ("names another library", c.alone(SKILL, "See product-" + "design-skills.", NAMES), True),
    ("names a skill of another library", c.alone(SKILL, "Use `xnm-writing-review`.", NAMES), True),
    ("names its own skill", c.alone(SKILL, "Use `xnm-translation`.", NAMES), False),
    ("names a pack by its pattern", c.alone(SKILL, "Load `xnm-health-pack`, file `xnm-ux-writing.md`.", NAMES), False),
    ("a script that opens the network", c.alone(SCRIPT, "from urllib.request import urlopen\n", NAMES), True),
    ("a script that starts a program", c.alone(SCRIPT, "import subprocess\n", NAMES), True),
    ("a test that starts a program", c.alone(SCRIPT.replace("a.py", "test_a.py"), "import subprocess\n", NAMES), False),
    ("an ordinary script", c.alone(SCRIPT, "import csv, json\n", NAMES), False),
    ("a token", c.sensitive("a.md", "ghp" + "_" + "a1" * 18), True),
    ("a private key", c.sensitive("a.md", "-----BEGIN RSA " + "PRIVATE KEY-----"), True),
    ("a password with a value", c.sensitive("a.json", '"pass' + 'word": "' + "hunter2hunter2" + '"'), True),
    ("the word password in a text", c.sensitive("a.csv", "k1,en,Password must have 8 characters"), False),
    ("a link to a design", c.sensitive("a.md", "https://www.figma" + ".com/design/" + "AbCdEf1234567890/x"), True),
    ("a private address", c.sensitive("a.md", "http://192" + ".168.1.20/"), True),
    ("a mail address", c.sensitive("a.md", "Write to jane" + "@" + "acme-customer.com"), True),
    ("an example address", c.sensitive("a.md", "Write to jane@example.com"), False),
    ("a project file", c.sensitive("l10n-project.json", "{}"), True),
    ("a memory", c.sensitive("docs/tm.csv", "a"), True),
    ("the spreadsheet of the evaluation", c.sensitive("evals/check-spreadsheet/files/strings.csv", "a"), False),
    ("a contract", c.sensitive("contracts/localization-request.schema.json", "{}"), False),
]
for t in TESTS:
    check(*t)
print("%d tests: %s" % (len(TESTS), "ALL PASSED" if not bad else "%d FAILURES" % bad))
sys.exit(1 if bad else 0)
