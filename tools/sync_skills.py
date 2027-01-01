#!/usr/bin/env python3
"""Write the text that the general skills share, from one place.  Run: python tools/sync_skills.py   (--check to verify only)

The `## Industry` section, which tells a general skill how to find and apply an industry or topic pack, is generated into each
SKILL.md, so that a rule about packs is changed here once and never by hand in dozens of files. The `## The answer` section, how a result
is told, follows it. The `## Level conversion` section
of the review skills that merge or publish findings, and the `## Every problem is a finding` section wherever a skill has it,
are generated the same way. So is the skill index, `references/skill-index.md` of the entry skill.
The skills of xnm-ux-writing are built by sources/xnm-ux-writing/build.py and are not touched here. Pack skills have no such section.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
import json as _json
_market = _json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))["name"]
LIBRARY = " ".join(w.upper() if len(w) <= 3 else w.capitalize() for w in _market.split("-"))

INDUSTRY = (
    "Written for any industry. One is named or shown (`--fintech`, `Industry: health`, the product itself): apply on top each pack that is "
    "there, `xnm-<industry>-pack` or a file the user attached: its `references/{skill}.md`, else its `references/domain-brief.md`. The "
    "stricter rule wins, a problem is reported once, No pack: go on, and say in plain words what a specialist should check; the reader never hears of packs. Ask "
    "only if the industry is unclear and changes the result, once.")
# How a result is told: for its reader, as long as the job needs.
ANSWER = (
    "- **Conclusion first**, then evidence, what is to be decided and by whom, next step; in the user's language and form. Who decides gets verdict, risk and choice; who designs what, where and why; who builds values, states and criteria. The reader changes order, length and words, never a finding or its level.\n"
    "- **The user picks the depth,** in any words. Nothing said and the job is more than 20 texts, a file or a screen: before the work one question with one answer to click (`AskUserQuestion`; no such tool: A, B, C), then wait. Quick: L10N-01, 02, 04 and 09, naming what was not run. Standard: every check below. Deep: every row in every language. Say what each leaves out and mark the one you advise: deep before a release or handover, for a first release in a language, pages for customers or a store listing, or where texts carry safety, health, rights, privacy, consent, law or money; else standard. How: `depth.md` of `xnm-glob`. No question for a few harmless texts (quick), a depth already chosen or handed over, \"you choose\", or nobody there to answer: take what you would advise. A risk is looked at closely at every depth.\n"
    "- **No longer than needed,** and nothing nobody asked for. The template is for a report that is asked for or shared, without empty parts or the work done.\n"
    "- **Always in:** evidence, a risk to safety, privacy or money, a contradiction, what could not be judged or was not checked. Nothing wrong: say so plainly; an optional check holds up no yes.\n"
    "- Close with one next step, one line the user can send back, without a skill name; none for a bare result.")
# One conversion between the three ways a level is written, so that findings from different skills can be merged.
LEVELS = (
    "Skills write levels in three ways. They are one scale:\n\n"
    "| Published level | Checklist skills and packs | Heuristic scale | Meaning |\n"
    "|---|---|---|---|\n"
    "| Critical | C | 4 | The user is harmed or misled, loses money, data or access, or cannot finish a main task |\n"
    "| Major | M | 3 | A main task is slowed or often goes wrong, or a group of users is excluded |\n"
    "| Minor | m | 2 and 1 | Friction or polish outside the main tasks |\n"
    "| Not reported | – | 0 | Judged not to be a problem |\n\n"
    "Convert every finding to the published level before merging or publishing. When two skills or a pack rate the same problem "
    "differently, keep the higher published level and cite every code. If they judged different conditions (another state, market or group "
    "of users), keep each level with its condition instead. \"To verify\" is a verification state of a finding, not a level.")
LEVEL_SKILLS = {"xnm-review-orchestrator", "xnm-review-publisher", "xnm-heuristic-evaluation"}

# Where a problem goes in a report. The rule stands in docs/conventions.md; this is its text for the skills.
FINDINGS = (
    "- Every problem seen in the material is a row of the findings table. A note, a remark below the table or a list \"worth improving\" is "
    "no place for a problem.\n"
    "- One fault, one row. A second consequence of the same fault goes into the same row: a field without a label has no name for a screen "
    "reader and no larger area to click, which is one row with two consequences. Two faults of one element are two rows.\n"
    "- Leave out an observation when no user can be named for whom the fix changes anything.\n"
    "- A problem that breaks no requirement and no criterion of the standard gets the level **Best practice**. It is counted apart and never "
    "called a failure of the standard.\n"
    "- Order of the table: failures of the standard first, by level, and Best practice last, so that a reader can stop there. An order that "
    "the user prescribes comes first; the rows of one item then follow this order.\n"
    "- \"None found\" stands for an item only when nothing about that item appears anywhere else in the report.\n"
    "- **To verify** is for material that is missing or cannot be read. When the material is there and the required element is not in it, "
    "report the gap with its level.\n"
    "- When the user prescribes a table, every finding goes into that table; a level or verification that has no column goes into the text of "
    "the row.")

INDUSTRY_EXTRA = {
    "xnm-design-benchmark-research": " A pack can also add a platform.",
    "xnm-review-orchestrator": " The pack's file for this skill lists the industry's channels and its own audit and topic skills; pass the "
                           "industry to every skill you run.",
}


FOOTER = "\n---\n\n© 2026 xuannm."

# Skills that draw diagrams share one style guide, copied from docs/diagram-style.md into each skill's references folder.
DIAGRAM_SKILLS = ["xnm-business-process-model", "xnm-use-case-model", "xnm-domain-model", "xnm-state-machine-model", "xnm-sequence-model"]


def skill_index():
    """(path, text) of the catalogue for choosing a skill: one line per skill, from the descriptions. It stands with the entry skill
    of the library. It names the skills of this library only."""
    host = [h for n in ("xnm",) for h in sorted(ROOT.glob("plugins/*/*/skills/" + n))]
    if not host:
        return []
    lines = ["# Skill index", "",
             "This file is generated from the descriptions of the skills by `tools/sync_skills.py`. It lists what the library holds, not what is "
             "installed. Read it when the descriptions are not visible or cut short, or to find the plugin that holds a missing skill. "
             "\"Not\" names the neighbours that a request may belong to instead."]
    for plugin in sorted(p for p in ROOT.glob("plugins/*/*") if (p / "skills").is_dir()):
        lines += ["", "## %s" % plugin.name, ""]
        for f in sorted(plugin.glob("skills/*/SKILL.md")):
            name = f.parent.name
            desc = re.search(r'^description:\s*"?(.*?)"?\s*$', f.read_text(encoding="utf-8"), re.M).group(1)
            head, _, rest = desc.partition(" Not ")
            what = re.split(r"(?<=[.])\s", re.sub(r"\s\([^)]*\)", "", head))[0].rstrip(".")
            what = what if len(what.split()) <= 24 else " ".join(what.split()[:24]).rstrip(",;:") + " …"
            near = [n for n in dict.fromkeys(re.findall(r"(?<![\w-])xnm(?:-[a-z0-9]+)*", rest)) if n != name]
            lines.append("- `%s`: %s%s" % (name, what, ". Not: %s" % ", ".join("`%s`" % n for n in near) if near else ""))
    credit = "© 2026 xuannm. %s. License CC BY-ND 4.0. Origin ID: udt-d82cbdd0c0c5" % LIBRARY
    return [(host[0] / "references" / "skill-index.md", "\n".join(lines) + "\n\n---\n\n" + credit + "\n")]


def shared_files():
    """(path, text) of every generated reference file."""
    if not (ROOT / "docs" / "diagram-style.md").exists():
        return skill_index()
    text = (ROOT / "docs" / "diagram-style.md").read_text(encoding="utf-8")
    text = text.replace("This file is the single source: `tools/sync_skills.py` copies it into the `references/` folder of each skill that "
                        "draws diagrams. Edit it here, never in a skill.",
                        "This file is generated from `docs/diagram-style.md` of the library; it is the same in every skill that draws diagrams.")
    out = []
    for skill in DIAGRAM_SKILLS:
        found = list((ROOT / "plugins").glob("*/*/skills/%s" % skill))
        if found:
            out.append((found[0] / "references" / "diagram-style.md", text))
    return out + skill_index()


# The opening sentence of every pack, kept here so that it cannot fall behind when a process plugin is added.
PACK_INTRO = "The general skills in every process plugin are written for any industry."


def render(path):
    text = path.read_text(encoding="utf-8")
    plugin, name = path.parts[-4], path.parts[-2]
    if name.endswith("-pack"):
        return re.sub(r"(?m)^The general skills in [^\n]*? are written for any industry\.", PACK_INTRO, text, count=1)
    if plugin == "xnm-ux-writing":
        return text
    if name in LEVEL_SKILLS and "\n## Level conversion\n" in text:
        text = re.sub(r"(\n## Level conversion\n).*?(?=\n## |\n---\n)", lambda m: m.group(1) + LEVELS + "\n", text, count=1, flags=re.S)
    if "\n## Every problem is a finding\n" in text:
        text = re.sub(r"(\n## Every problem is a finding\n).*?(?=\n## |\n---\n)", lambda m: m.group(1) + FINDINGS + "\n", text, count=1, flags=re.S)
    # Skills carry no credit line: a section left in a skill is removed.
    text = re.sub(r"\n+## Credit line\n.*?(?=\n---\n)", "\n", text, count=1, flags=re.S)
    if "\n## Industry\n" in text:
        section = INDUSTRY.replace("{skill}", name) + INDUSTRY_EXTRA.get(name, "")
        text = re.sub(r"(\n## Industry\n).*?(?=\n## |\n---\n)", lambda m: m.group(1) + section + "\n", text, count=1, flags=re.S)
        text = re.sub(r"\n## The answer\n.*?(?=\n## |\n---\n)", "", text, count=1, flags=re.S)
        if name != "xnm":      # it has these rules under "Run and answer"
            text = re.sub(r"(\n## Industry\n.*?)(?=\n## |\n---\n)", lambda m: m.group(1) + "\n## The answer\n" + ANSWER + "\n", text, count=1, flags=re.S)
    return text


def main():
    check = "--check" in sys.argv
    stale = []
    for path in sorted((ROOT / "plugins").glob("*/*/skills/*/SKILL.md")):
        new = render(path)
        if new != path.read_text(encoding="utf-8"):
            stale.append(path.relative_to(ROOT).as_posix())
            if not check:
                path.write_text(new, encoding="utf-8")
    for path, text in shared_files():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(path.relative_to(ROOT).as_posix())
            if not check:
                path.parent.mkdir(exist_ok=True)
                path.write_text(text, encoding="utf-8")
    if check:
        for p in stale:
            print("out of date: %s (run tools/sync_skills.py)" % p)
        return 1 if stale else 0
    print("Synchronised %d skill files" % len(stale))
    return 0


if __name__ == "__main__":
    sys.exit(main())
