// Puts translations into COPIES of frames and says what does not fit. The originals are not touched. It writes into the file: run it only when the
// owner of the file has agreed, and in a working copy or on a page of its own. Not yet run in a real file.
// TEXTS: node ID of the original text -> translation. ROOTS: frames to copy. Run again with REMOVE = IDs that came back, to take the copies away.
const LOCALE = "de-DE", ROOTS = [], TEXTS = {}, REMOVE = [];
for (const id of REMOVE) {
  const n = await figma.getNodeByIdAsync(id);
  if (n && n.getSharedPluginData("l10n_check", "copy") === "yes") n.remove();      // only what this script made
}
const made = [], found = [];
const pairs = (a, b, out) => { out.push([a, b]); const x = a.children || [], y = b.children || []; for (let i = 0; i < Math.min(x.length, y.length); i++) pairs(x[i], y[i], out); return out; };
for (const id of ROOTS) {
  const from = await figma.getNodeByIdAsync(id);
  if (!from || !("clone" in from)) { found.push({ id, problem: "no frame with this ID" }); continue; }
  let page = from; while (page.type !== "PAGE") page = page.parent;
  if (figma.currentPage.id !== page.id) await figma.setCurrentPageAsync(page);
  const copy = from.clone();
  copy.setSharedPluginData("l10n_check", "copy", "yes");
  copy.name = from.name + " [" + LOCALE + ", check]";
  page.appendChild(copy);
  copy.x = Math.max(...page.children.filter(c => c.id !== copy.id).map(c => c.x + c.width)) + 200;
  copy.y = from.y || 0;
  made.push(copy.id);
  const list = pairs(from, copy, []);
  for (const [a, b] of list) {
    if (b.type !== "TEXT" || !(a.id in TEXTS)) continue;
    const parts = b.getStyledTextSegments(["fontName"]);
    if (b.hasMissingFont) { found.push({ id: a.id, copy: b.id, verdict: "NOT_CHECKED", problem: "the font is missing here" }); continue; }
    for (const p of parts) await figma.loadFontAsync(p.fontName);
    b.characters = TEXTS[a.id];
    if (parts.length > 1) found.push({ id: a.id, copy: b.id, verdict: "LOOK", problem: "the original had several styles in one text: bold words must be set again" });
  }
  for (const [a, b] of list) {
    if (b.type !== "TEXT" || !(a.id in TEXTS)) continue;
    const r = b.absoluteRenderBounds, why = [];
    for (let p = b.parent; r && p && p.type !== "PAGE"; p = p.parent) {
      const q = p.absoluteBoundingBox;
      if (q && (r.x < q.x - 1 || r.y < q.y - 1 || r.x + r.width > q.x + q.width + 1 || r.y + r.height > q.y + q.height + 1)) { why.push("runs out of " + p.name); break; }
    }
    if (b.textTruncation === "ENDING") why.push("is cut with an ellipsis if it is too long: compare the text");
    if (b.height > a.height + 1) why.push("higher than the original: " + Math.round(a.height) + " to " + Math.round(b.height));
    found.push({ id: a.id, copy: b.id, verdict: why.some(w => w.startsWith("runs")) ? "FAIL" : why.length ? "LOOK" : "PASS", problem: why.join("; "), width: Math.round(b.width), height: Math.round(b.height) });
  }
}
return { locale: LOCALE, evidence: "RENDERED_IN_DESIGN_TOOL", createdNodeIds: made, texts: found };
