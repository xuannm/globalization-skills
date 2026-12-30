#!/usr/bin/env python3
"""Read what a design says about each text: place, part, neighbours, way on, room. Standard library only, no network; it reads a file that was taken
from the design before, and changes no design.

  python figma_context.py read design.json --out context.csv [--strings strings.csv] [--requirements rules.csv] [--locale-frames de,ja]
  python figma_context.py join design.json part-1.json part-2.json     several answers of figma_context.js as one
  python figma_context.py groups context.csv          the same words in several places: keep apart, or one resource with two meanings

design.json: the answer of the file endpoint of Figma (document, components, componentSets), or what figma_context.js of this skill returns when it
is run in the file with a tool that runs plugin code. strings.csv: Key, Source_Text, and Node_ID or Resource where known. rules.csv: Key or Screen or
Word, and Rule.

One row for each place where a text stands, not for each text. A layer name is written down apart and never used as a meaning: people name layers by
accident. Where name, part, words beside it and requirement do not fit together, the row gets a Question. What the design does not show (what happens
after pressing, what a state means) is not invented: Consequence stays empty unless a link or a rule says it.
Evidence: FIGMA_NODES (read from the design), REQUIREMENT (a rule), TABLE_ONLY (no place found). None of it shows the running product.
"""
import collections, csv, json, pathlib, re, sys

HEADS = ("Key", "Source_Text", "Source_Locale", "Resource", "Node_ID", "Page", "Screen", "Screen_Title", "Component", "Variant", "Parent", "Role", "State", "Beside", "Before", "After", "Leads_To", "Comes_From", "Condition", "Consequence", "Width", "Height",
         "Font", "Font_Size", "Resizes", "Max_Lines", "Max_Chars", "Notes", "Layer_Name", "Evidence", "Risk", "Source_Revision", "Question", "Context_Status")
ROLES = (("column heading", r"\b(table header|column)\b"), ("step", r"\bstep\b"), ("voice prompt", r"\bvoice\b"), ("button", r"\b(button|btn|cta|fab|toggle|switch)\b"), ("tab", r"\btab\b"), ("menu item", r"\b(menu|nav|list ?item)\b"), ("badge", r"\b(badge|tag|chip|pill)\b"), ("field label", r"\b(input|field|select|form)\b"), ("warning", r"\b(alert|warning|telltale)\b"),
         ("message", r"\b(toast|snackbar|dialog|banner|message|notification|body)\b"), ("title", r"\b(title|header|heading|h1)\b"), ("state", r"\b(status|state|indicator)\b"), ("label", r"\b(label|caption|cell|row|value)\b"))
PRESSED = {"button", "tab", "menu item"}


def words(text):
    return re.sub(r"[_\-/.]+", " ", re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text or "")).lower()


def role_of(name):
    return next((r for r, p in ROLES if re.search(p, words(name))), "")


def walk(node, way=()):
    yield node, way
    for c in node.get("children", []):
        if c.get("visible", True) is not False:
            yield from walk(c, way + (node,))


def box(n):
    b = n.get("absoluteBoundingBox") or {}
    return b.get("x", 0), b.get("y", 0), b.get("width", 0), b.get("height", 0)


def room_of(way, screen, n):
    """(px, already too wide): the room between the paddings of the nearest part with automatic layout, less what stands in the same row; else up to the
    right edge of the frame around the text. The width of a text that grows is no room: it can run out of its card."""
    x, y, w, h = box(n)
    line = list(way) + [n]
    for i in range(len(line) - 2, -1, -1):
        p, inner = line[i], line[i + 1]
        if p is screen or p["type"] in ("CANVAS", "SECTION", "DOCUMENT"):
            break
        if p.get("layoutMode"):
            room = box(p)[2] - p.get("paddingLeft", 0) - p.get("paddingRight", 0)
            if p["layoutMode"] == "HORIZONTAL":
                room -= sum(box(c)[2] + p.get("itemSpacing", 0) for c in p.get("children", []) if c is not inner and c.get("visible") is not False and c.get("layoutPositioning") != "ABSOLUTE")
            return max(0, room), w > room + 1
    around = next((p for p in reversed(way) if box(p)[2]), None)
    left = box(around)[0] + box(around)[2] - x if around else w
    return (max(0, left), True) if w > left + 1 else (w, False)


def text_of(n):
    return n.get("characters", "").strip()


def links(n):
    out = [n["transitionNodeID"]] if n.get("transitionNodeID") else []
    for i in n.get("interactions", []) or []:
        out += [a["destinationId"] for a in i.get("actions", []) or [] if a and a.get("destinationId")]
    return list(dict.fromkeys(out))


def properties(n):
    return {k.split("#")[0]: v.get("value") for k, v in (n.get("componentProperties") or {}).items()}


def read(data, strings=(), rules=(), skip=()):
    """Rows for all visible texts of a design. strings give the stable keys; rules what no design shows."""
    doc = data.get("document", data)
    parts, sets = data.get("components", {}), data.get("componentSets", {})
    screens, coming = {}, collections.defaultdict(list)
    for n, way in walk(doc):
        if n["type"] in ("FRAME", "COMPONENT") and way and way[-1]["type"] in ("CANVAS", "SECTION"):
            screens[n["id"]] = (n, next((w["name"] for w in way if w["type"] == "CANVAS"), ""))
    home = {c["id"]: s for s, (n, _) in screens.items() for c, _ in walk(n)}
    for s, (n, _) in screens.items():
        for c, _ in walk(n):
            for to in links(c):
                if to in home:
                    coming[home[to]].append((s, " ".join(text_of(x) for x, _ in walk(c) if x["type"] == "TEXT")[:40]))
    by_node = {r["Node_ID"]: r for r in strings if r.get("Node_ID")}
    by_text = collections.defaultdict(list)
    drawn = {n["id"] for n, _ in walk(doc)}
    for r in strings:
        if r.get("Node_ID") in drawn:
            continue                                                 # this key has its place: equal words elsewhere are another text
        by_text[" ".join(r.get("Source_Text", "").split())].append(r)
    out = []
    for s, (screen, page) in screens.items():
        if any(re.search(r"(^|[^a-z])%s([^a-z]|$)" % re.escape(x.lower()), screen["name"].lower()) for x in skip):
            continue                                                 # frames that hold translations already: never shown to a translator
        texts = [(n, way) for n, way in walk(screen) if n["type"] == "TEXT" and text_of(n)]
        order = sorted(texts, key=lambda x: (round(box(x[0])[1] / 8), box(x[0])[0]))
        title = max(texts, key=lambda x: ((x[0].get("style") or {}).get("fontSize", 0), -box(x[0])[1]))[0] if texts else None
        for i, (n, way) in enumerate(order):
            part = next((w for w in reversed(way) if w["type"] == "INSTANCE"), None)
            about = parts.get(part.get("componentId", ""), {}) if part else {}
            family = sets.get(about.get("componentSetId", ""), {}).get("name", "")
            name, props = family or about.get("name", "") or (part["name"] if part else ""), properties(part) if part else {}
            holder = part or (way[-1] if way else screen)
            role = role_of(name) or ("button" if part and links(part) else "") or ("title" if n is title and len(texts) > 1 else "")
            around = way[way.index(part) - 1] if part else way[-1]
            near = [text_of(m) for m, w in order if m is not n and any(a is around for a in w)]
            style = n.get("style") or {}
            tie = by_node.get(n["id"]) or {}
            resource = (n.get("boundVariables") or {}).get("characters", {}).get("id", "") or n.get("resource", "")
            src = " ".join(text_of(n).split())
            if not tie and resource:
                tie = next((r for r in strings if r.get("Resource") == resource), {})
            ask = []
            if not tie:
                same = by_text.get(src, [])
                if len(same) == 1:
                    tie = same[0]
                    ask.append("tied to the key by equal words only")
                elif len(same) > 1:
                    ask.append("the words stand under %d keys (%s): which one belongs here" % (len(same), ", ".join(r["Key"] for r in same[:4])))
            if tie and " ".join(tie.get("Source_Text", "").split()) not in ("", src):
                ask.append("the table says \"%s\", the design \"%s\"" % (tie["Source_Text"], src))
            layer = n["name"] if " ".join(n["name"].split()) != src else ""
            told = role_of(layer)
            if told and role and told != role and {told, role} & PRESSED:
                ask.append("the layer is called \"%s\", the part is a %s: the name is not used" % (layer, role))
            x, y, w, h = box(n)
            room, over = room_of(way, screen, n)
            if over:
                ask.append("the text of the design is wider than its room (%d px, room %d): a question for design, before the translation" % (round(w), round(room)))
            note = [a.get("label", "") for p in way[-3:] + (n,) for a in p.get("annotations", []) or []]
            go = [screens[home[t]][0]["name"] for t in links(holder) + links(n) if t in home]
            state = props.get("State") or props.get("Status") or (re.search(r"(?i)state=([^,]+)", about.get("name", "")) or [None, ""])[1] or n.get("stateNote", "")
            rule = [r["Rule"] for r in rules if r.get("Rule") and (r.get("Key") and r["Key"] == tie.get("Key") or r.get("Node_ID") == n["id"] or r.get("Screen") and r["Screen"] == screen["name"] and (not r.get("Word") or r["Word"].lower() in src.lower()))]
            out.append({"Key": tie.get("Key") or "node.%s" % n["id"].replace(":", "."), "Source_Text": text_of(n), "Source_Locale": tie.get("Source_Locale", ""), "Resource": resource, "Node_ID": n["id"], "Page": page, "Screen": screen["name"], "Screen_Title": text_of(title) if title is not None and title is not n else "",
                        "Component": name, "Variant": ", ".join("%s=%s" % p for p in props.items() if isinstance(p[1], (str, bool)) and p[0] not in ("Label", "Text")), "Parent": way[-1]["name"] if way and way[-1] is not part else (way[-2]["name"] if len(way) > 1 else ""), "Role": role, "State": state,
                        "Beside": " | ".join(near[:6]), "Before": text_of(order[i - 1][0]) if i else "", "After": text_of(order[i + 1][0]) if i + 1 < len(order) else "", "Leads_To": " | ".join(dict.fromkeys(go)), "Comes_From": " | ".join(dict.fromkeys("%s by \"%s\"" % (screens[a][0]["name"], b) for a, b in coming.get(s, []))),
                        "Condition": " | ".join(rule), "Consequence": "", "Width": round(room), "Height": round(h), "Font": style.get("fontFamily", ""), "Font_Size": style.get("fontSize", ""), "Resizes": style.get("textAutoResize", "NONE"), "Max_Lines": style.get("maxLines", "") or ("1" if role in PRESSED | {"badge"} else ""), "Max_Chars": tie.get("Max_Chars", ""),
                        "Notes": " | ".join(filter(None, note)), "Layer_Name": layer, "Evidence": "FIGMA_NODES" + (", REQUIREMENT" if rule else ""), "Risk": tie.get("Risk", ""), "Source_Revision": tie.get("Source_Revision", ""), "Question": "; ".join(ask), "Context_Status": "HOLD" if any("which one" in a or "the table says" in a for a in ask) else "READY"})
    found = {r["Key"] for r in out}
    for r in strings:
        if r.get("Key") and r["Key"] not in found:
            rule = [q["Rule"] for q in rules if q.get("Key") == r["Key"]]
            if any("which one" in x["Question"] and r["Key"] in x["Question"] for x in out):
                r = dict(r, Question="stands in the design, but its words belong to several keys: say which place is its own", Context_Status="HOLD")
            out.append(dict({h: r.get(h, "") for h in HEADS}, Evidence="TABLE_ONLY" + (", REQUIREMENT" if rule else ""), Condition=" | ".join(rule) or r.get("Condition", ""), Question=r.get("Question", ""), Context_Status=r.get("Context_Status") or "READY"))
    return out


def groups(rows):
    """Texts with the same words: one meaning or several. Never joined here; the answer is what to look at."""
    out, by = [], collections.defaultdict(list)
    for r in rows:
        by[" ".join(r["Source_Text"].split()).casefold()].append(r)
    for g in by.values():
        if len(g) < 2:
            continue
        roles, keys = {(r.get("Role", ""), r.get("State", "")) for r in g}, collections.defaultdict(set)
        for r in g:
            keys[r["Key"]].add((r.get("Role", ""), r.get("Screen", "")))
        shared = [k for k, places in keys.items() if len({p[0] for p in places}) > 1]
        screens = {r.get("Screen", "") for r in g}
        verdict = "ONE KEY, SEVERAL ROLES: split the key or confirm one translation" if shared else "KEEP APART: other role or state" if len(roles) > 1 else "SAME SCREEN" if len(screens) == 1 else "LOOK: same role on several screens, the meaning may differ"
        out.append({"text": g[0]["Source_Text"], "verdict": verdict, "keys": sorted(keys), "places": [{"key": r["Key"], "screen": r.get("Screen", ""), "role": r.get("Role", ""), "beside": r.get("Beside", "")} for r in g]})
    return out


def join(parts):
    """One design from several answers of figma_context.js: the same layer in two answers is one layer, its children stand in the order of the answers."""
    def add(old, new):
        kids = {c["id"]: c for c in old.get("children", [])}
        for c in new.get("children", []):
            if c["id"] in kids:
                add(kids[c["id"]], c)
            else:
                old.setdefault("children", []).append(c)
    parts = sorted(parts, key=lambda p: p.get("start", 0))
    for a, b in zip(parts, parts[1:]):
        if a.get("next") != b.get("start"):
            raise ValueError("the part that starts at %s is missing" % a.get("next"))
    if parts[0].get("start", 0):
        raise ValueError("the first part is missing: START = 0")
    if parts[-1].get("next") is not None:
        raise ValueError("not complete: run figma_context.js again with START = %s" % parts[-1]["next"])
    out = parts[0]
    for p in parts[1:]:
        add(out["document"], p["document"])
        for k in ("components", "componentSets"):
            out.setdefault(k, {}).update(p.get(k, {}))
    return dict(out, next=None)


def rows_of(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(f)]


def option(argv, name, default=""):
    return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else default


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        if argv[:1] == ["join"] and len(argv) > 2:
            whole = join([json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in argv[2:]])
            pathlib.Path(argv[1]).write_text(json.dumps(whole, ensure_ascii=False), encoding="utf-8")
            print("%d parts joined in %s" % (len(argv) - 2, argv[1]))
            return 0
        if argv[:1] == ["read"] and len(argv) > 1 and option(argv, "--out"):
            design = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
            if design.get("next") is not None or design.get("cut"):
                raise ValueError("this is a part of the design, texts would be missing without a word. Read the rest and use join")
            rows = read(design, rows_of(option(argv, "--strings")) if option(argv, "--strings") else [], rows_of(option(argv, "--requirements")) if option(argv, "--requirements") else [], [x for x in option(argv, "--locale-frames").split(",") if x])
            if not rows:
                raise ValueError("no visible text found in a frame of this file")
            with open(option(argv, "--out"), "w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=HEADS, extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            n = collections.Counter(r["Evidence"].split(",")[0] for r in rows)
            print("%d places, %d keys. From the design %d, only in the table %d. Questions: %d, held back: %d" % (len(rows), len({r["Key"] for r in rows}), n["FIGMA_NODES"], n["TABLE_ONLY"], sum(bool(r["Question"]) for r in rows), sum(r["Context_Status"] == "HOLD" for r in rows)))
            return 0
        if argv[:1] == ["groups"] and len(argv) > 1:
            found = groups(rows_of(argv[1]))
            for g in found:
                print("%s  \"%s\": %s" % (g["verdict"], g["text"], "; ".join("%s (%s, %s)" % (p["key"], p["screen"], p["role"] or "role unknown") for p in g["places"])))
            print("%d texts stand in several places. Nothing was joined" % len(found))
            return 0
        print(__doc__)
        return 2
    except BrokenPipeError:
        return 0
    except (OSError, ValueError, KeyError, TypeError) as err:
        print("stopped: %s: %s" % (type(err).__name__, err))
        return 2


if __name__ == "__main__":
    sys.exit(main())
