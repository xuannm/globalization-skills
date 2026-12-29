// Reads texts of a Figma file with what stands around them, and changes nothing. Run it with the tool that runs plugin code in a file.
// Put the IDs of frames into ROOTS (not the whole file). Save what comes back as design.json for figma_context.py.
// Frames that hold translations already do not belong into ROOTS: a translator must not see them.
const ROOTS = ["0:1"];
const LIMIT = 700;
let count = 0, cut = 0;
const components = {}, componentSets = {};
const keep = v => v === undefined || typeof v === "symbol" ? undefined : v;
async function visit(n) {
  if (count >= LIMIT) { cut++; return null; }
  count++;
  const r = { id: n.id, name: n.name, type: n.type };
  if (n.visible === false) r.visible = false;
  if (n.absoluteBoundingBox) r.absoluteBoundingBox = n.absoluteBoundingBox;
  for (const k of ["layoutMode", "paddingLeft", "paddingRight", "paddingTop", "paddingBottom", "itemSpacing", "primaryAxisSizingMode", "counterAxisSizingMode"]) if (k in n && n[k] && n[k] !== "NONE") r[k] = n[k];
  if (n.annotations && n.annotations.length) r.annotations = n.annotations.map(a => ({ label: a.label || a.labelMarkdown || "" }));
  if (n.type === "TEXT") {
    r.characters = n.characters;
    r.style = { fontFamily: keep(n.fontName) && n.fontName.family, fontSize: keep(n.fontSize), textAutoResize: n.textAutoResize, maxLines: n.maxLines || undefined,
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
    r.componentProperties = Object.fromEntries(Object.entries(n.componentProperties).map(([k, v]) => [k, { value: v.value, type: v.type }]));
  }
  if (n.reactions && n.reactions.length) r.interactions = n.reactions.map(x => ({ actions: (x.actions || [x.action]).filter(a => a && a.type === "NODE").map(a => ({ destinationId: a.destinationId })) }));
  if (n.children) { r.children = []; for (const c of n.children) { const x = await visit(c); if (x) r.children.push(x); } }
  return r;
}
const pages = {};
for (const id of ROOTS) {
  const root = await figma.getNodeByIdAsync(id);
  if (!root) return { error: "no node " + id };
  let page = root;
  while (page.type !== "PAGE") page = page.parent;
  const seen = await visit(root);
  pages[page.id] = pages[page.id] || { id: page.id, name: page.name, type: "CANVAS", children: [] };
  if (root.type === "PAGE") pages[page.id].children.push(...(seen.children || [])); else pages[page.id].children.push(seen);
}
return { document: { id: "0:0", name: "Document", type: "DOCUMENT", children: Object.values(pages) }, components, componentSets, cut };
