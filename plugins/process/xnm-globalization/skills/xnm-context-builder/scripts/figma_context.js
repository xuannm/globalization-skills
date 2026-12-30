// Reads texts of a Figma file with what stands around them, and changes nothing. Run it with the tool that runs plugin code in a file.
// Put the IDs of frames, sections or pages into ROOTS. Save what comes back as design.json for figma_context.py.
// Frames that hold translations already do not belong into ROOTS: a translator must not see them.
// One answer of such a tool holds about 64 000 bytes. If `next` is not null, run it again with START = next and the same ROOTS, save that answer
// in a second file and join them: python figma_context.py join design.json part-1.json part-2.json
const ROOTS = ["0:1"];
const START = 0;
const BYTES = 45000;
let count = 0, used = 0, next = null;
const components = {}, componentSets = {};
const keep = v => v === undefined || typeof v === "symbol" ? undefined : v;
const one = v => Math.round(v * 10) / 10;
const size = r => { let b = 1; for (const c of JSON.stringify(r)) b += c.charCodeAt(0) < 128 ? 1 : c.length > 1 ? 4 : 3; return b; };
// Lines, pictures and shapes say nothing about a text, except in automatic layout, where they take room from it.
const wanted = n => n.type === "TEXT" || "children" in n || (n.reactions || []).length > 0 || n.parent.layoutMode && n.parent.layoutMode !== "NONE";
async function facts(n) {
  const r = { id: n.id, name: n.name, type: n.type === "PAGE" ? "CANVAS" : n.type };
  if (n.visible === false) r.visible = false;
  if (n.layoutPositioning === "ABSOLUTE") r.layoutPositioning = "ABSOLUTE";
  const b = n.absoluteBoundingBox;
  if (b) r.absoluteBoundingBox = { x: one(b.x), y: one(b.y), width: one(b.width), height: one(b.height) };
  if (n.layoutMode && n.layoutMode !== "NONE") for (const k of ["layoutMode", "paddingLeft", "paddingRight", "paddingTop", "paddingBottom", "itemSpacing", "primaryAxisSizingMode", "counterAxisSizingMode"]) if (n[k]) r[k] = n[k];
  // The uppermost colour, so that a drawing of the frame looks like the design. A picture is named, never exported.
  const fill = Array.isArray(n.fills) ? n.fills.filter(f => f.visible !== false).pop() : null;
  if (fill) r.fills = [fill.type === "SOLID" ? { type: "SOLID", color: { r: +fill.color.r.toFixed(3), g: +fill.color.g.toFixed(3), b: +fill.color.b.toFixed(3) }, opacity: fill.opacity } : { type: fill.type }];
  if (typeof n.cornerRadius === "number" && n.cornerRadius) r.cornerRadius = n.cornerRadius;
  if (n.annotations && n.annotations.length) r.annotations = n.annotations.map(a => ({ label: a.label || a.labelMarkdown || "" }));
  if (n.type === "TEXT") {
    // A text with several styles answers "mixed": its longest part stands for it.
    const parts = n.characters ? n.getStyledTextSegments(["fontName", "fontSize"]) : [], main = parts.sort((a, b) => b.characters.length - a.characters.length)[0];
    r.characters = n.characters;
    r.style = { fontFamily: main ? main.fontName.family : keep(n.fontName) && n.fontName.family, fontSize: main ? main.fontSize : keep(n.fontSize), textAutoResize: n.textAutoResize, maxLines: n.maxLines || undefined,
      lineHeightPx: keep(n.lineHeight) && n.lineHeight.unit === "PIXELS" ? n.lineHeight.value : undefined, letterSpacing: keep(n.letterSpacing) && n.letterSpacing.unit === "PIXELS" && n.letterSpacing.value ? n.letterSpacing.value : undefined };
    if (n.boundVariables && n.boundVariables.characters) r.boundVariables = { characters: { id: n.boundVariables.characters.id } };
  }
  if (n.type === "INSTANCE") {
    const main = await n.getMainComponentAsync();
    if (main) {
      const set = main.parent && main.parent.type === "COMPONENT_SET" ? main.parent : null;
      r.componentId = main.id;
      components[main.id] = { name: main.name, componentSetId: set ? set.id : undefined };
      if (set) componentSets[set.id] = { name: set.name };
    }
    const p = Object.entries(n.componentProperties).map(([k, v]) => [k, { value: v.value, type: v.type }]);
    if (p.length) r.componentProperties = Object.fromEntries(p);
  }
  const to = (n.reactions || []).map(x => ({ actions: (x.actions || [x.action]).filter(a => a && a.type === "NODE").map(a => ({ destinationId: a.destinationId })) })).filter(x => x.actions.length);
  if (to.length) r.interactions = to;
  return r;
}
// Layers are counted in the order of the file. What was given before START comes again only where it holds something new.
async function visit(n) {
  const i = count++;
  let r = null;
  if (i >= START && next === null) {
    r = await facts(n);
    used += size(r);
    if (used > BYTES && i > START) { next = i; r = null; }
  }
  if (n.visible === false && r) return r;                    // a hidden part is named, not read
  const kids = [];
  if (n.children && n.visible !== false && next === null) for (const c of n.children) if (wanted(c)) { const x = await visit(c); if (x) kids.push(x); if (next !== null) break; }
  if (!r && kids.length) r = await facts(n);
  if (r && kids.length) r.children = kids;
  return r;
}
const pages = {};
for (const id of ROOTS) {
  const root = await figma.getNodeByIdAsync(id);
  if (!root) return { error: "no node " + id };
  let page = root;
  while (page.type !== "PAGE") page = page.parent;
  if (figma.currentPage.id !== page.id) await figma.setCurrentPageAsync(page);
  if (next !== null) break;
  const seen = await visit(root);
  pages[page.id] = pages[page.id] || { id: page.id, name: page.name, type: "CANVAS", children: [] };
  if (seen) pages[page.id].children.push(...(root.type === "PAGE" ? seen.children || [] : [seen]));
}
return { document: { id: "0:0", name: "Document", type: "DOCUMENT", children: Object.values(pages) }, components, componentSets, start: START, next };
