#!/usr/bin/env python3
"""Check that this library stands alone, holds nothing of a project, and that its generated plugin is what the sources build.

  python tools/check_isolation.py            all three; exit code 1 on any problem
  python tools/check_isolation.py --no-build the first two only

Stands alone: no skill, script, contract or package names another library or a skill that is not here, no script opens the network or starts another
program. Pages for people (README.md, AGENTS.md, CONTRIBUTING.md, CHANGELOG.md, docs/, evals/, .github/) may mention other libraries.
Nothing of a project: no key, token, design link, private address, mail address or file with the name of a project file, in every file that Git would take.
It finds known shapes. That an invented-looking text is not a real one, only a person can say.
"""
import ast, json, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PRODUCT = ("sources/", "plugins/", "bundles/", "contracts/", "SKILLS.md", ".claude-plugin/")      # what people install
LIBRARIES = re.compile(r"\b[a-z]+[- ]design[- ]skills\b", re.I)
FIELD_FILES = {"xnm-ux-writing.md", "xnm-translation-check.md"}                                      # files a pack may hold, named after the task
NETWORK = {"urllib", "http", "socket", "ftplib", "smtplib", "requests", "httpx", "aiohttp", "webbrowser", "xmlrpc", "telnetlib", "poplib", "imaplib"}
SECRET = [("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")), ("a GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
          ("an API key", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abprs]-[0-9A-Za-z-]{10,}|figd_[A-Za-z0-9_-]{20,})")),
          ("a password or token with a value", re.compile(r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s<>{}$]{8,}[\"']")),
          ("a link to a design file", re.compile(r"figma\.com/(?:file|design|proto|board|make|slides)/[A-Za-z0-9]{10,}")),
          ("a private address", re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b|https?://[\w.-]+\.(?:internal|corp|intranet|local|lan)\b")),
          ("a mail address", re.compile(r"\b[\w.+-]+@(?!(?:[\w-]+\.)*example\.(?:com|org|net)\b)[A-Za-z][\w-]*(?:\.[\w-]+)*\.[a-z]{2,}\b"))]
PROJECT_FILE = re.compile(r"^(?:l10n-project|request[\w-]*|result[\w-]*)\.json$|^(?:tm|strings|context|terms|translations|work|exceptions|review_queue|candidates)[\w-]*\.(?:csv|xlsx|tsv)$|\.(?:xlsx|xliff|xlf|tmx|tbx)$", re.I)
ICONS = ("sources/xnm-globalization/src/icon.png", "plugins/process/xnm-globalization/.claude-plugin/icon.png")     # the one picture: Claude's directory asks for it
ALLOWED_FILES = ("evals/check-spreadsheet/files/", "evals/ask/")


def own_names(root):
    names = {p.name for p in root.glob("plugins/*/*") if p.is_dir()} | {p.parent.name for p in root.glob("plugins/*/*/skills/*/SKILL.md")}
    return names | {p.stem for p in root.glob("plugins/*/*/commands/*.md")}


def earlier_names(root):
    """Former names of plugins, kept in the marketplace file so that installed copies find the new one. Allowed there and nowhere else."""
    f = root / ".claude-plugin/marketplace.json"
    return set(json.loads(f.read_text(encoding="utf-8")).get("renames", {})) if f.is_file() else set()


def taken(root):
    """The files that Git holds or would take."""
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True)
    if r.returncode:
        return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and ".git" not in p.parts)
    return sorted(f for f in set(r.stdout.split("\n")) if f and (root / f).is_file())


def imports(text):
    out = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            out |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            out.add(node.module.split(".")[0])
    return out


def alone(name, text, names):
    """What in one file of the product points outside. [sentence]"""
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        if LIBRARIES.search(line):
            out.append("%s line %d names another library" % (name, n))
        for m in re.finditer(r"(?<![\w/-])xnm-[a-z0-9-]*[a-z0-9](?:\.md)?(?!%)\b", line):
            word = m.group(0)
            if word in FIELD_FILES or word.endswith("-pack") or word in names or word.removesuffix(".md") in names:
                continue
            out.append("%s line %d names %s, which is not in this library" % (name, n, word))
    if name.endswith(".py") and "/scripts/" in name:
        used = imports(text)
        out += ["%s uses %s: a skill opens no connection" % (name, m) for m in sorted(used & NETWORK)]
        if "subprocess" in used and not pathlib.PurePath(name).name.startswith("test_"):
            out.append("%s starts another program" % name)
    return out


def sensitive(name, text):
    out = ["%s line %d holds %s" % (name, text.count("\n", 0, m.start()) + 1, what) for what, shape in SECRET for m in shape.finditer(text)]
    if PROJECT_FILE.search(pathlib.PurePath(name).name) and not name.startswith(ALLOWED_FILES):
        out.append("%s has the name of a project file" % name)
    return out


def built(root):
    """The generated files must be what the sources give now."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = pathlib.Path(tmp) / "library"
        shutil.copytree(root, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", "dist"))
        for script in ("sources/xnm-globalization/build.py", "tools/build_universal.py"):
            r = subprocess.run([sys.executable, "-B", script], cwd=copy, capture_output=True, text=True)
            if r.returncode:
                return ["%s fails: %s" % (script, (r.stderr or r.stdout).strip().split("\n")[-1])]
        out = []
        for part in ("plugins", "bundles", "SKILLS.md"):
            read = lambda base: {p.relative_to(base).as_posix(): p.read_bytes() for p in ([base / part] if (base / part).is_file() else (base / part).rglob("*")) if p.is_file() and "__pycache__" not in p.parts}
            old, new = read(root), read(copy)
            out += ["%s is not what the sources build" % f for f in sorted(set(old) | set(new)) if old.get(f) != new.get(f)]
        return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    names, files, faults = own_names(ROOT), taken(ROOT), []
    for f in files:
        try:
            if f in ICONS and (ROOT / f).read_bytes()[:8] == b"\x89PNG\r\n\x1a\n":
                continue
            text = (ROOT / f).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            faults.append("%s is not a text file; this library holds text only" % f)
            continue
        if f.startswith(PRODUCT):
            faults += alone(f, text, names | earlier_names(ROOT) if f == ".claude-plugin/marketplace.json" else names)
        faults += sensitive(f, text)
    if "--no-build" not in argv:
        faults += built(ROOT)
    for f in faults:
        print("FAIL", f)
    print("%d files: %s" % (len(files), "stands alone, nothing of a project found, generated files up to date: ALL PASSED" if not faults else "%d FAILURES" % len(faults)))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
