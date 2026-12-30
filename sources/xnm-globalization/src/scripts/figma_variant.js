// Puts translations into COPIES of frames and says what does not fit. The originals are not touched. It writes into the file: run it only when the
// owner of the file has agreed, and in a working copy or on a page of its own.
// TEXTS: node ID of the original text -> translation. ROOTS: frames to copy. Run again with REMOVE = IDs that came back, to take the copies away.
// Sizes come from the boxes of the texts and from a measuring copy that grows freely, never from the drawn area: Figma gives the drawn area of a
// text as already cut by the frame above it, so a cut text would look as if it fitted.
const LOCALE = "de-DE", ROOTS = [], TEXTS = {}, REMOVE = [];
const taken = [];
for (const id of REMOVE) {
  const n = await figma.getNodeByIdAsync(id);
  if (n && n.getSharedPluginData("l10n_check", "copy") === "yes") { n.remove(); taken.push(id); }      // only what this script made
}
const made = [], found = [];
const pairs = (a, b, out) => { out.push([a, b]); const x = a.children || [], y = b.children || []; for (let i = 0; i < Math.min(x.length, y.length); i++) pairs(x[i], y[i], out); return out; };
const shown = (n, root) => { for (let p = n; p; p = p.parent) { if (p.visible === false) return false; if (p.id === root.id) return true; } return true; };
const fonts = async t => { for (const p of t.getStyledTextSegments(["fontName"])) await figma.loadFontAsync(p.fontName); };
const over = (a, b) => Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x) > 1 && Math.min(a.y + a.height, b.y + b.height) - Math.max(a.y, b.y) > 1;
const px = v => Math.round(v) + " px";
// The room a text needs at the width it has, and its widest word. Languages written without spaces have no widest word.
function need(t) {
  const c = t.clone(), out = {};
  try {
    c.textTruncation = "DISABLED";
    if (t.textAutoResize !== "WIDTH_AND_HEIGHT") {
      c.textAutoResize = "HEIGHT";
      c.resize(t.width, c.height);
      out.height = c.height;
      const word = t.characters.split(/\s+|(?<=[-\u2010\u00ad\/])/).filter(w => !/[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/.test(w)).sort((a, b) => b.length - a.length).slice(0, 3);
      for (const w of word) {
        c.textAutoResize = "WIDTH_AND_HEIGHT";
        c.characters = w;
        if (c.width > t.width + 1 && c.width > (out.word || 0)) { out.word = c.width; out.which = w; }
      }
    }
  } finally { c.remove(); }
  return out;
}
// kind -> what is wrong. The same is asked of the original, so that old faults and new ones stay apart.
function judge(t, root) {
  const out = {}, box = t.absoluteBoundingBox;
  if (!box) return out;
  const n = need(t);
  if (n.height > t.height + 1) out[t.textTruncation === "ENDING" ? "shortened" : "spills"] = t.textTruncation === "ENDING" ? "is shortened with an ellipsis: needs " + px(n.height) + " of height, has " + px(t.height) : "runs out of its own box: needs " + px(n.height) + " of height, has " + px(t.height);
  if (n.word) out.word = "the word \"" + n.which + "\" is broken: needs " + px(n.word) + ", has " + px(t.width);
  const real = { x: box.x, y: box.y, width: box.width, height: Math.max(box.height, out.spills ? n.height : 0) };
  for (let p = t.parent; p && p.type !== "PAGE" && p.type !== "SECTION"; p = p.parent) {
    const q = p.absoluteBoundingBox, way = p.overflowDirection || "NONE";
    if (q && p.type !== "GROUP") {
      const x = way === "HORIZONTAL" || way === "BOTH" ? 0 : Math.max(q.x - real.x, real.x + real.width - q.x - q.width), y = way === "VERTICAL" || way === "BOTH" ? 0 : Math.max(q.y - real.y, real.y + real.height - q.y - q.height);
      if (Math.max(x, y) > 1) { out.outside = "runs " + px(Math.max(x, y)) + " out of " + p.name + (p.clipsContent ? ", which cuts it" : ""); break; }
    }
    if (p.id === root.id || way !== "NONE") break;
  }
  const h = t.parent;
  if (!out.outside && h.layoutMode && h.layoutMode !== "NONE" && t.layoutPositioning !== "ABSOLUTE" && t.width > h.width - h.paddingLeft - h.paddingRight + 1) out.padding = "stands in the padding of " + h.name;
  for (let p = t; p.id !== root.id && p.parent; p = p.parent) {
    for (const c of p.parent.children) if (c.id !== p.id && c.visible && c.absoluteBoundingBox && over(real, c.absoluteBoundingBox)) out["on " + p.parent.children.indexOf(c)] = "lies on " + c.name;
  }
  return out;
}
const lowest = f => Math.max(0, ...f.children.filter(c => c.visible && c.layoutPositioning !== "ABSOLUTE" && c.absoluteBoundingBox).map(c => c.absoluteBoundingBox.y + c.absoluteBoundingBox.height)) - f.absoluteBoundingBox.y - f.height;
for (const id of ROOTS) {
  const from = await figma.getNodeByIdAsync(id);
  if (!from || !("clone" in from) || !("children" in from)) { found.push({ id, verdict: "NOT_CHECKED", problem: "no frame with this ID" }); continue; }
  let page = from; while (page.type !== "PAGE") page = page.parent;
  if (figma.currentPage.id !== page.id) await figma.setCurrentPageAsync(page);
  const copy = from.clone();
  copy.setSharedPluginData("l10n_check", "copy", "yes");
  copy.name = from.name + " [" + LOCALE + ", check]";
  page.appendChild(copy);
  copy.x = Math.max(...page.children.filter(c => c.id !== copy.id).map(c => c.x + c.width)) + 200;
  copy.y = from.absoluteBoundingBox ? from.absoluteBoundingBox.y : 0;
  made.push(copy.id);
  const list = pairs(from, copy, []).filter(([a, b]) => b.type === "TEXT" && a.id in TEXTS), styled = new Set(), left = new Set();
  for (const [a, b] of list) {
    if (b.hasMissingFont) { found.push({ id: a.id, copy: b.id, verdict: "NOT_CHECKED", problem: "the font is missing here" }); left.add(b.id); continue; }
    if (!shown(a, from)) { found.push({ id: a.id, copy: b.id, verdict: "NOT_CHECKED", problem: "hidden in this state" }); left.add(b.id); }
    if (b.getStyledTextSegments(["fontName", "fontSize", "fills"]).length > 1) styled.add(b.id);
    await fonts(b);
    b.characters = TEXTS[a.id];
  }
  for (const [a, b] of list) {
    if (left.has(b.id)) continue;
    const before = judge(a, from), now = judge(b, copy);
    const fresh = Object.keys(now).filter(k => !(k in before)), old = Object.keys(now).filter(k => k in before);
    const why = fresh.map(k => now[k]).concat(old.map(k => now[k] + " (the original does this too)"));
    if (styled.has(b.id)) why.push("the original had several styles in one text: set the bold words again");
    if (b.height > a.height + 1) why.push("higher than the original: " + Math.round(a.height) + " to " + Math.round(b.height));
    found.push({ id: a.id, copy: b.id, verdict: fresh.some(k => k !== "padding") ? "FAIL" : why.length ? "LOOK" : "PASS", problem: why.join("; "), width: Math.round(b.width), height: Math.round(b.height) });
  }
  if ((copy.overflowDirection || "NONE") === "NONE" && lowest(copy) > 1 && lowest(copy) > lowest(from) + 1) found.push({ id, copy: copy.id, verdict: "FAIL", problem: "the longer texts push the content " + px(lowest(copy)) + " below the edge of the screen" + (lowest(from) > 1 ? " (" + px(lowest(from)) + " in the original)" : "") });
}
const missed = Object.keys(TEXTS).filter(id => !found.some(f => f.id === id));
for (const id of missed) found.push({ id, verdict: "NOT_CHECKED", problem: "no text with this ID in these frames" });
return { locale: LOCALE, evidence: "RENDERED_IN_DESIGN_TOOL", createdNodeIds: made, removedNodeIds: taken, texts: found };
