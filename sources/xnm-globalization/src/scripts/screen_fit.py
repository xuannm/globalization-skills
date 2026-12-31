#!/usr/bin/env python3
"""Draw exported design data with a translation on this computer and measure whether each text has room. No design is changed and none is opened.

  python screen_fit.py measure design.json translations.csv --locale de-DE --out fit [--screens "Name|Name"] [--pictures] [--scale 1.3]
  python screen_fit.py page    design.json translations.csv --locale de-DE --out page.html      the page alone, to open in a browser

design.json: as for figma_context.py. translations.csv: Key, Locale, Target, and Node_ID, or --context context.csv that ties keys to places.
measure needs the package playwright with a browser; without it nothing is measured and nothing is called checked.

fit/visual.csv: one row for each text: Verdict PASS, FAIL or LOOK, what was measured, what to try first, Evidence. The evidence is always
RENDERED_FROM_EXPORT: drawn here from data of the design, with a font of this computer. It is neither the design tool nor the product. Where the font
of the design is not on this computer, the verdict is LOOK at best: widths of another font prove nothing.
"""
import csv, html, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figma_context as fc

RTL = ("ar", "he", "fa", "ur")
HEADS = ["Key", "Node_ID", "Screen", "Role", "Locale", "Source", "Target", "Verdict", "Finding", "Room_px", "Needs_px", "Lines", "Lines_allowed", "Try_first", "Picture", "Evidence"]
STEPS = "1 let the part grow; 2 change the layout; if the room is fixed: 3 another natural wording that says the same{about}; 4 a short form the project approved; 5 an abbreviation it approved; else 6 give it to design. Never a smaller font or a lost condition"
MEASURE = r"""(root) => {
  const c = document.createElement('canvas').getContext('2d', {willReadFrequently: true});
  const has = f => ['monospace', 'serif'].some(b => { c.font = '40px ' + b; const w = c.measureText('mmmwwwiiilll').width; c.font = `40px "${f}", ` + b; return Math.abs(c.measureText('mmmwwwiiilll').width - w) > .5; });
  const draw = ch => { c.canvas.width = 48; c.canvas.height = 48; c.font = '32px "Noto Sans", sans-serif'; c.fillText(ch, 6, 36); return c.canvas.toDataURL(); };
  const none = draw('\u{10FFFE}'), known = {}, seen = {};
  const fonts = {};
  return [...(root || document).querySelectorAll('[data-text]')].map(e => {
    const s = getComputedStyle(e), box = e.getBoundingClientRect(), pa = e.closest('[data-part]') || e.parentElement, p = pa.getBoundingClientRect(), scr = e.closest('[data-screen]').getBoundingClientRect();
    const r = document.createRange(); r.selectNodeContents(e); const ink = r.getBoundingClientRect(), lines = new Set([...r.getClientRects()].map(x => Math.round(x.top / 4))).size;
    const lh = parseFloat(s.lineHeight), f = e.dataset.font; if (!(f in fonts)) fonts[f] = has(f);
    const clone = e.cloneNode(true); clone.style.cssText += ';position:absolute;visibility:hidden;white-space:pre;width:auto;max-width:none;height:auto'; e.parentElement.appendChild(clone); const need = clone.getBoundingClientRect().width;
    const long = [...e.textContent.split(/[\s\u200b]+/)].reduce((m, w) => { clone.textContent = w; return Math.max(m, clone.getBoundingClientRect().width); }, 0); clone.remove();
    c.font = `${s.fontWeight} ${s.fontSize} ${s.fontFamily}`; const m = c.measureText(e.textContent);
    const lost = [...new Set(e.textContent)].filter(ch => ch.trim() && !/[\u0300-\u036f\u200b-\u200f\u2060-\u2069\ufe0f]/.test(ch)).filter(ch => { if (!(ch in known)) known[ch] = draw(ch) === none; return known[ch]; });
    const others = [...e.closest('[data-screen]').querySelectorAll('[data-text]')].filter(o => o !== e).some(o => { const a = o.getBoundingClientRect(); return Math.min(a.right, ink.right) - Math.max(a.left, ink.left) > 2 && Math.min(a.bottom, ink.bottom) - Math.max(a.top, ink.top) > 3; });
    return {id: e.dataset.text, frame: e.closest('[data-screen]').dataset.screen, room: Math.round(box.width), need: Math.ceil(need), word: Math.ceil(long), lines: Math.max(1, Math.round(ink.height / lh)), tall: m.actualBoundingBoxAscent + m.actualBoundingBoxDescent > lh + 1, lost: lost.join(' '),
      font: fonts[f], out: ink.right > p.right + 1 || ink.left < p.left - 1 || ink.bottom > p.bottom + 1 || ink.top < p.top - 1, off: ink.right > scr.right + 1 || ink.left < scr.left - 1 || ink.bottom > scr.bottom + 1, over: others, own: e.dataset.fixed ? ink.height > box.height + 1 : false, spaced: s.letterSpacing !== 'normal' && s.letterSpacing !== '0px'};
  });
}"""


def rtl(locale):
    return locale.split("-")[0].lower() in RTL


def longest(text):
    """A text with plural or gender branches as a reader would see it: the longest branch, # as a number."""
    m = re.search(r"\{\s*\w+\s*,\s*(?:plural|select|selectordinal|gender)\s*,", text)
    if not m:
        return text
    depth, start, branches, i = 1, None, [], m.end()
    while i < len(text) and depth:
        if text[i] == "{":
            depth += 1
            start = i + 1 if depth == 2 else start
        elif text[i] == "}":
            depth -= 1
            if depth == 1:
                branches.append(text[start:i])
        i += 1
    if depth or not branches:
        return text                                                      # broken: shown as it is, the text check names it
    return longest(text[:m.start()] + max((longest(b) for b in branches), key=len).replace("#", "12") + text[i:])


def colour(fills):
    """(css, seen): the uppermost visible fill. A picture or a gradient is a grey area, on which dark and light letters can both be read."""
    for f in reversed([f for f in fills or [] if isinstance(f, dict) and f.get("visible") is not False]):
        c = f.get("color")
        if f.get("type") == "SOLID" and isinstance(c, dict):
            return "rgba(%d,%d,%d,%.2f)" % tuple([round(255 * float(c.get(k, 0))) for k in "rgb"] + [float(f.get("opacity", 1)) * float(c.get("a", 1))]), True
        return "#8a8f98", True
    return "", False


def sections(design, targets, locale, screens=(), scale=1.0):
    """One dict for each frame: id, name, width, height, html. Containers with a layout flow as in the design; other things keep their place.
    Colours are taken where the data has them; the measurement does not depend on them."""
    doc, out = design.get("document", design), []
    def node(n, origin, flow, mirrored, painted):
        if n.get("visible") is False:
            return ""
        x, y, w, h = fc.box(n)
        st = n.get("style") or {}
        kids, layout = n.get("children") or [], n.get("layoutMode")
        css = ["width:%.1fpx" % w] if w else []
        paint, seen = colour(n.get("fills"))
        if paint and (n["type"] != "TEXT" or painted):                   # letters keep a dark colour where the ground is not known
            css.append(("color:" if n["type"] == "TEXT" else "background:") + paint)
        if n["type"] != "TEXT" and isinstance(n.get("cornerRadius"), (int, float)):
            css.append("border-radius:%.0fpx" % n["cornerRadius"])
        painted = painted or seen
        if not flow:
            css += ["position:absolute", "top:%.1fpx" % (y - origin[1]), ("right" if mirrored else "left") + ":%.1fpx" % (x - origin[0])]
        if n["type"] == "TEXT":
            size = (st.get("fontSize") or 14) * scale
            mode, fixed = st.get("textAutoResize") or "NONE", ""
            css += ["font:%s %.1fpx/%.1fpx %s" % (st.get("fontWeight") or 400, size, size * ((st.get("lineHeightPx") or (st.get("fontSize") or 14) * 1.4) / (st.get("fontSize") or 14)), "'%s','Noto Sans',sans-serif" % (st.get("fontFamily") or "Noto Sans").replace("'", "")), "white-space:pre-wrap", "overflow-wrap:normal"]
            if st.get("letterSpacing"):
                css.append("letter-spacing:%spx" % st["letterSpacing"])
            if mode == "NONE":
                css.append("height:%.1fpx" % h)
                fixed = ' data-fixed="1"'
            if mode == "WIDTH_AND_HEIGHT":
                css = [c for c in css if not c.startswith("width")] + ["white-space:pre"]
            return '<div data-text="%s" data-font="%s"%s dir="%s" style="%s">%s</div>' % (n["id"], html.escape(st.get("fontFamily") or ""), fixed, "auto" if mirrored else "ltr", html.escape(";".join(css)), html.escape(longest(targets.get(n["id"], fc.text_of(n)))))
        inner = "".join(node(c, (x, y), bool(layout), mirrored, painted) for c in kids)
        part = n["type"] == "INSTANCE"
        if layout:
            sizes = [fc.box(c) for c in kids if c.get("visible") is not False]
            gap = n.get("itemSpacing") or (max(0, min(b[1] - (a[1] + a[3]) if layout == "VERTICAL" else b[0] - (a[0] + a[2]) for a, b in zip(sizes, sizes[1:]))) if len(sizes) > 1 else 0)
            css += ["display:flex", "flex-direction:" + ("column" if layout == "VERTICAL" else "row"), "gap:%.1fpx" % gap, "box-sizing:border-box", "padding:%spx %spx %spx %spx" % tuple(n.get(k, 0) for k in ("paddingTop", "paddingRight", "paddingBottom", "paddingLeft")), "align-items:" + ("center" if layout == "HORIZONTAL" else "flex-start")]
        css.append(("min-height" if layout and n.get("primaryAxisSizingMode" if layout == "VERTICAL" else "counterAxisSizingMode") != "FIXED" else "height") + ":%.1fpx" % h)
        if part:
            css.append("outline:1px solid #9aa")
        return '<div%s style="%s">%s</div>' % (' data-part="%s"' % n["id"] if part else "", html.escape(";".join(css + ([] if not flow or layout else ["position:relative"]))), inner)
    for n, way in fc.walk(doc):
        if n["type"] in ("FRAME", "COMPONENT") and way and way[-1]["type"] in ("CANVAS", "SECTION") and (not screens or n["name"] in screens):
            x, y, w, h = fc.box(n)
            layout = dict(n, children=n.get("children"))
            ground, seen = colour(n.get("fills"))
            out.append({"id": n["id"], "name": n["name"], "width": w, "height": h, "html": '<section data-screen="%s" data-name="%s" dir="%s" style="position:relative;width:%.0fpx;height:%.0fpx;background:%s">%s</section>' % (
                n["id"], html.escape(n["name"]), "rtl" if rtl(locale) else "ltr", w, h, ground or "#fff", "".join(node(c, (x, y), False, rtl(locale), seen) for c in layout["children"] or []))})
    return out


def page(design, targets, locale, screens=(), scale=1.0):
    """One HTML page with the frames beside each other."""
    out = [s["html"].replace('style="position:relative;', 'style="margin:12px;float:left;position:relative;', 1) for s in sections(design, targets, locale, screens, scale)]
    return '<!doctype html><html lang="%s"><meta charset="utf-8"><title>Drawn from exported data, %s</title><body style="background:#ddd;color:#111">%s</body></html>' % (locale, locale, "".join(out))


def judge(m, row, target, locale):
    """(verdict, findings, what to try) from one measurement."""
    allowed = int(row.get("Max_Lines") or 0)
    bad, look = [], []
    if m["lost"]:
        bad.append("no letter for: " + m["lost"])
    if m["word"] > m["room"] + 1 and not re.search("[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff]", target):      # these write without spaces and break anywhere
        bad.append("a single word is wider than its room" if " " in target.strip() else "wider than its room")
    if allowed and m["lines"] > allowed:
        bad.append("%d lines, room for %d" % (m["lines"], allowed))
    if m["own"]:
        bad.append("higher than its box: cut off")
    if m["out"]:
        bad.append("runs out of its part")
    if m["off"]:
        bad.append("runs off the screen")
    if m["over"]:
        bad.append("lies on another text")
    if m["tall"]:
        bad.append("marks above or below the letters are higher than the line")
    if locale.split("-")[0] in ("ar", "fa", "ur") and m["spaced"]:
        bad.append("letter spacing tears joined letters apart")
    if rtl(locale) and re.search(r"[A-Za-z0-9{]", target):
        look.append("mixed direction: look at the order of numbers, names and signs")
    if not m["font"]:
        look.append("the font of the design is not on this computer")
    limit = (m["room"] or 1) * max(1, allowed)
    tip = "" if not bad else STEPS.replace("{about}", " in about %d characters" % max(1, int(len(target) * limit / m["need"])) if m["need"] > limit else "")
    return "FAIL" if bad else "LOOK" if look else "PASS", bad + look, tip


def measure(design, rows, targets, locale, out, screens=(), pictures=False, scale=1.0):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise ValueError("the package playwright is not installed: nothing was measured. Verdict for all texts: NOT_RUN")
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "page.html").write_text(page(design, targets, locale, screens, scale), encoding="utf-8")
    by, result, shots = {r["Node_ID"]: r for r in rows}, [], {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        t = b.new_page(viewport={"width": 1600, "height": 1000})
        t.route("**/*", lambda r: r.continue_() if r.request.url.startswith(("file:", "data:")) else r.abort())
        t.goto((out / "page.html").resolve().as_uri())
        found = {m["id"]: m for m in t.evaluate(MEASURE)}
        t.set_content(page(design, {}, "en", screens, scale))
        first = {m["id"]: m for m in t.evaluate(MEASURE)}                 # the original, drawn in the same way
        t.goto((out / "page.html").resolve().as_uri())
        for node, m in found.items():
            r = by.get(node)
            if not r or node not in targets:
                continue
            v, why, tip = judge(m, r, targets[node], locale)
            if v == "FAIL" and node in first and judge(first[node], r, r["Source_Text"], "en")[0] == "FAIL":
                why.append("the original does not fit here either: a question for design first")
            result.append(dict({h: r.get(h, "") for h in ("Key", "Node_ID", "Screen", "Role")}, Locale=locale, Source=r["Source_Text"], Target=targets[node], Verdict=v, Finding="; ".join(why), Room_px=m["room"], Needs_px=m["need"], Lines=m["lines"], Lines_allowed=r.get("Max_Lines", ""), Try_first=tip, Picture="", Evidence="RENDERED_FROM_EXPORT"))
        if pictures:
            for s in t.query_selector_all("[data-screen]"):
                name, frame = s.get_attribute("data-name"), s.get_attribute("data-screen")
                if any(found[r["Node_ID"]]["frame"] == frame and r["Verdict"] != "PASS" for r in result):
                    shots[frame] = re.sub(r"[^\w-]+", "_", name + "-" + frame)[:60] + "." + locale + ".png"      # several frames can have one name
                    s.screenshot(path=str(out / shots[frame]))
        b.close()
    for r in result:
        r["Picture"] = shots.get(found[r["Node_ID"]]["frame"], "")
    with open(out / "visual.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADS)
        w.writeheader()
        w.writerows(result)
    return result


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        o = lambda n, d="": fc.option(argv, n, d)
        if len(argv) < 3 or argv[0] not in ("measure", "page") or not o("--locale") or not o("--out"):
            print(__doc__)
            return 2
        design, locale = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8")), o("--locale")
        given = [r for r in fc.rows_of(argv[2]) if r.get("Locale", locale) == locale and r.get("Target", "").strip()]
        rows = fc.rows_of(o("--context")) if o("--context") else fc.read(design, [r for r in given if r.get("Node_ID")])
        text, targets = {r["Key"]: r["Target"] for r in given}, {}
        for r in rows:
            if r.get("Node_ID") and r["Key"] in text:
                targets[r["Node_ID"]] = text[r["Key"]]                    # one key can stand in several places
        if not targets:
            raise ValueError("no translation belongs to a place of this design: give Node_ID in the table or --context")
        screens = [x for x in o("--screens").split("|") if x]
        if argv[0] == "page":
            pathlib.Path(o("--out")).write_text(page(design, targets, locale, screens), encoding="utf-8")
            print("written: %s, %d translated texts. Nothing was measured" % (o("--out"), len(targets)))
            return 0
        found = measure(design, rows, targets, locale, o("--out"), screens, "--pictures" in argv, float(o("--scale", "1")))
        n = {v: sum(r["Verdict"] == v for r in found) for v in ("PASS", "LOOK", "FAIL")}
        for r in found:
            if r["Verdict"] == "FAIL":
                print("FAIL %s (%s, %s): %s. Room %s px, needs %s px" % (r["Key"], r["Screen"], r["Role"] or "part unknown", r["Finding"], r["Room_px"], r["Needs_px"]))
        print("%s: %d texts, %d pass, %d to look at, %d fail. Drawn from exported data on this computer: not checked in the design tool nor in the product" % (locale, len(found), n["PASS"], n["LOOK"], n["FAIL"]))
        return 1 if n["FAIL"] else 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
