#!/usr/bin/env python3
"""One HTML file in which a designer looks through the translations: each screen beside the original, language by language, with what is too long and
what is doubtful marked in its place. It opens without a server, loads nothing from anywhere, and sends nothing.

  python review_page.py make translations.csv [more.csv] --context context.csv --out review.html [--design design.json] [--pictures pictures.csv]
         [--findings visual.csv] [--findings open.csv@de-DE] [--options options.csv] [--locales de-DE,ja-JP] [--screens "Name|Name"] [--labels labels.json] [--title T]
  python review_page.py labels --out labels.json      the words of the page itself, to be put into the language of the reader

What a screen is drawn from: --design, data exported from the design tool (as for figma_context.py): drawn in the browser of the reader and measured
there. Else --pictures (Screen, Locale, File): pictures the user supplied; nothing is measured in them. Else the texts alone, in a list.
--findings: any table with Key and what was found (visual.csv, review_queue.csv, findings.csv, open.csv ...); without a column Locale, name it after @.
The page saves decisions.csv; l10n_options.py take puts it into the translations. The file holds the texts of the project: it stays with the user.
"""
import base64, collections, hashlib, html, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import figma_context as fc
import screen_fit as sf

KINDS = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg", ".webp": "webp"}
QUIET = {"PASS", "SUGGESTION", "PREFERENCE", "TASTE", "VARIANT", "N/A", "SAME", "ACCEPTABLE"}
HARD = {"FAIL", "CRITICAL", "MAJOR", "BLOCKED"}
LABELS = {
    "overview": "Overview", "original": "Original", "screen": "Screen", "back": "Previous", "next": "Next", "languages": "Languages", "show": "Show", "all": "All screens", "marked": "Only screens with marks", "undecided": "Only what is not decided",
    "real": "Actual size", "fit": "Fit to window", "print": "Print or PDF", "save": "Save decisions", "copy": "Copy decisions", "copied": "Copied", "name": "Your name", "need_name": "Write your name first: a decision needs a name.",
    "decided": "decided", "problem": "Does not fit", "doubt": "Doubtful", "choice": "Choose a version", "missing": "Not translated", "nothing": "No marks", "no_place": "Texts without a drawn place",
    "how": "Open a screen and select a numbered mark, or any text. You need not know the language: the meaning stands beside it.",
    "limit": "Drawn from exported data and measured in this browser. That is neither the design tool nor the product. No mark does not mean the text is right.",
    "drawn": "Drawn from design data, measured here", "picture": "Picture you supplied, not measured", "text_only": "Text only, not seen in place",
    "translation": "Translation", "meaning": "What it says, word for word", "meaning_same": "Written by the same session as the translation: not an independent reading.", "no_meaning": "No literal meaning was supplied.", "found": "What was found", "versions": "Versions", "recommended": "Recommended", "because": "Why", "differs": "What is different", "effect": "How it comes across", "basis": "Based on", "present": "in use now",
    "your": "Your decision", "ok": "Leave it so", "option": "Take this version", "change": "Please change", "ask": "Ask somebody who knows the language", "comment": "Comment", "clear": "Take back", "close": "Close",
    "note": "Your choice says which wording you want. It does not confirm that the language is right.", "select": "Select a text to see its meaning and decide.",
    "f_lost": "Letters are missing in the font: {}", "f_word": "A word is wider than its room ({} px, needs {} px)", "f_lines": "{} lines, room for {}", "f_own": "Higher than its box: cut off", "f_out": "Runs out of its part", "f_off": "Runs off the screen", "f_over": "Lies on another text", "f_tall": "Marks above or below the letters are higher than the line", "f_spaced": "Letter spacing tears joined letters apart",
    "f_font": "The font of the design is not on this computer: widths can differ", "f_source": "The original does not fit here either: a question for design",
}
PAGE = r"""<!doctype html><html lang="@LANG@"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'"><title>@TITLE@</title><style>
:root{--ink:#16202b;--soft:#51606f;--line:#c9d2db;--ground:#eef1f4;--card:#fff;--act:#0b57a4;--bad:#b3261e;--look:#8a5300;--pick:#5b3fa8}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,"Noto Sans",sans-serif;color:var(--ink);background:var(--ground);height:100vh;display:flex;flex-direction:column}
button,input,select,textarea{font:inherit;color:inherit}button,select,input,textarea{border:1px solid #7b8794;border-radius:6px;background:var(--card);padding:6px 12px;min-height:36px}button{cursor:pointer}button:disabled{opacity:.45;cursor:default}
:focus-visible{outline:3px solid var(--act);outline-offset:2px}button.main{background:var(--act);border-color:var(--act);color:#fff}button[aria-pressed=true]{background:var(--ink);color:#fff}
header{background:var(--card);border-bottom:1px solid var(--line);padding:10px 20px;display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center}h1{font-size:18px;margin:0 auto 0 0}header label{display:flex;gap:8px;align-items:center}
main{flex:1;min-height:0;display:flex}#stage{flex:1;min-width:0;display:flex;flex-direction:column;padding:14px 20px;overflow:auto}#bar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px}#bar h2{font-size:20px;margin:0 auto 0 0}
.row{display:flex;gap:16px;align-items:flex-start;flex:1;min-height:0}.col{flex:1 1 0;min-width:0}.col h3{font-size:16px;margin:0}.col p.how{margin:0 0 8px;color:var(--soft);font-size:14px}
.view{position:relative;overflow:auto;border:1px solid var(--line);background:#dde3e9;border-radius:4px}.zoom{transform-origin:0 0;position:relative}.zoom section{overflow:visible;color:#111}.view img{display:block;width:100%}
[data-text]{cursor:pointer}[data-text].m-problem{outline:3px solid var(--bad);outline-offset:1px}[data-text].m-doubt{outline:3px dashed var(--look);outline-offset:1px}[data-text].m-choice{outline:3px dotted var(--pick);outline-offset:1px}[data-text].m-missing{outline:2px dashed #66707a}[data-text].sel{background:#ffe58a!important;color:#111!important}
.pin{position:absolute;z-index:9;min-width:24px;height:24px;border-radius:12px;background:var(--bad);color:#fff;font:700 14px/24px system-ui,sans-serif;text-align:center;padding:0 6px;pointer-events:none}.pin.doubt{background:var(--look)}.pin.choice{background:var(--pick)}.pin.missing{background:#55606b}
ol.marks{list-style:none;margin:8px 0 0;padding:0}ol.marks button{width:100%;text-align:start;margin-bottom:6px;font-size:15px;line-height:1.4}ol.marks b.problem{color:var(--bad)}ol.marks b.doubt{color:var(--look)}ol.marks b.choice{color:var(--pick)}ol.marks b.missing{color:#55606b}ol.marks .more{display:block;font-size:14px;color:var(--soft)}ol.marks .yes{color:#1b6b34;font-weight:600}
[hidden]{display:none!important}aside{width:380px;max-width:42vw;background:var(--card);border-inline-start:1px solid var(--line);padding:16px 20px;overflow:auto}aside h2{font-size:18px;margin:0 0 4px}aside h3{font-size:14px;color:var(--soft);margin:14px 0 2px;font-weight:600}aside p{margin:0 0 4px;overflow-wrap:anywhere}.big{font-size:19px;line-height:1.4}.soft{color:var(--soft);font-size:14px}
.ver{border:1px solid var(--line);border-radius:6px;padding:10px 12px;margin:8px 0}.ver.on{border:2px solid var(--pick)}.tag{display:inline-block;background:var(--pick);color:#fff;border-radius:4px;padding:0 8px;font-size:14px}.acts{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}textarea{width:100%;min-height:64px}
table{border-collapse:collapse;background:var(--card);width:100%}th,td{border:1px solid var(--line);padding:8px 10px;text-align:start;vertical-align:top}td button{border:0;background:none;padding:0;min-height:0;color:var(--act);text-decoration:underline;text-align:start}
#test{position:absolute;left:0;top:0;visibility:hidden;width:0;height:0;overflow:hidden}#paper{display:none}
@media (max-width:900px){body{height:auto}main{flex-direction:column}aside{width:auto;max-width:none;border-inline-start:0;border-top:1px solid var(--line)}.row{flex-direction:column}.col{width:100%}}
@media print{@page{size:A4 landscape;margin:12mm}body{height:auto;background:#fff;display:block}header,main{display:none}#paper{display:block}.sheet{break-after:page}.sheet:last-child{break-after:auto}.sheet h2{font-size:18px;margin:0 0 8px}.sheet .row{display:flex;flex-direction:row}.sheet .col{break-inside:avoid}.sheet .view{overflow:hidden}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
</style></head><body><header><h1></h1><label><span id="lshow"></span><select id="show"></select></label><label><span id="lname"></span><input id="name" size="14" autocomplete="off"></label><span id="done" role="status"></span><button id="copy"></button><button id="print"></button><button id="save" class="main"></button></header>
<main><div id="stage"></div><aside id="side" aria-live="polite"></aside></main><div id="test" aria-hidden="true"></div><div id="paper"></div>
<script type="application/json" id="data">@DATA@</script><script>
"use strict";
const D = JSON.parse(document.getElementById("data").textContent), L = D.labels, MEASURE = @MEASURE@;
const $ = i => document.getElementById(i), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; return e; };
const act = (x, f, c) => { const b = el("button", c, x); b.type = "button"; b.addEventListener("click", f); return b; };
const say = (k, ...a) => a.reduce((s, v) => s.replace("{}", v), L[k]), id = (k, l) => k + "\u0000" + l, rtl = l => D.rtl.includes(l);
const store = "l10n-review-" + D.print; let dec = {}, at = -1, sheet = 0, first = 0, real = false, sel = null, fits = {};
try { const s = JSON.parse(localStorage.getItem(store) || "{}"); dec = s.dec || {}; $("name").value = s.name || ""; } catch (e) { }
const keep = () => { try { localStorage.setItem(store, JSON.stringify({ dec, name: $("name").value })); } catch (e) { } count(); };
const row = (k, l) => D.texts[k] && D.texts[k].to[l], now = (k, l) => { const d = dec[id(k, l)], r = row(k, l); if (d && d.kind === "option") { const o = (r.options || []).find(o => o.n === d.option); if (o) return o.target; } return r ? r.target : ""; };
function put(html, l, screen) {                       // the frame with the words that are wanted now
  const box = el("div"); box.innerHTML = html;
  if (l) for (const t of box.querySelectorAll("[data-text]")) { const k = screen.nodes[t.dataset.text], d = k && dec[id(k, l)]; if (d && d.kind === "option") t.textContent = now(k, l); }
  return box;
}
function measure(screen, l) {
  const box = put(l ? screen.html[l] : screen.source, l, screen); box.style.width = screen.width + "px"; $("test").replaceChildren(box);
  const out = {}; for (const m of MEASURE(box)) out[m.id] = m; $("test").replaceChildren(); return out;
}
const open_ = /[\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff]/;
function judge(m, key, words, l) {
  const f = [], n = D.texts[key].lines; if (!m) return f;
  if (m.lost) f.push(say("f_lost", m.lost));
  if (m.word > m.room + 1 && !open_.test(words)) f.push(say("f_word", m.room, m.word));
  if (n && m.lines > n) f.push(say("f_lines", m.lines, n));
  for (const x of ["own", "out", "off", "over", "tall"]) if (m[x]) f.push(L["f_" + x]);
  if (m.spaced && /^(ar|fa|ur)(-|$)/.test(l)) f.push(L.f_spaced);
  return f;
}
function look(s, l) {
  if (!s.html || !s.html[l]) return;
  s.base = s.base || measure(s, ""); const m = measure(s, l), r = fits[s.id + l] = {};
  for (const [node, key] of Object.entries(s.nodes)) { const t = row(key, l); if (!t || !t.target) continue; const f = judge(m[node], key, now(key, l), l); if (f.length) { if (judge(s.base[node], key, D.texts[key].source, "").length) f.push(L.f_source); if (m[node] && !m[node].font) f.push(L.f_font); r[node] = f; } }
}
function marks(s, l) {                                // one for each text that needs a look, in reading order
  const out = [], drawn = s.html && s.html[l], places = drawn ? Object.entries(s.nodes) : s.keys.map(k => ["", k]);
  for (const [node, key] of places) {
    const t = row(key, l), d = dec[id(key, l)];
    if (!t || !t.target) { if (D.texts[key].wanted) out.push({ node, key, kind: "missing", why: [L.missing] }); continue; }
    const same = now(key, l) === t.target, fit = [...((fits[s.id + l] || {})[node] || []), ...(same ? t.found.filter(f => f.fit).map(f => f.text) : [])], other = same ? t.found.filter(f => !f.fit) : [];
    const hard = other.some(f => f.hard), kind = fit.length ? "problem" : other.length ? "doubt" : (t.options || []).length ? "choice" : "";
    if (kind) out.push({ node, key, kind, hard, why: [...fit, ...other.map(f => f.text), ...(kind === "choice" ? [L.choice] : [])] });
  }
  return out;
}
const todo = (s, l) => marks(s, l).filter(m => !dec[id(m.key, l)]);
function shown() { const w = $("show").value; return D.screens.filter(s => w === "all" || D.locales.some(l => (w === "marked" ? marks(s, l) : todo(s, l)).length)); }
function count() { let n = 0, d = 0; const seen = new Set(); for (const s of D.screens) for (const l of D.locales) for (const m of marks(s, l)) { const i = id(m.key, l); if (!seen.has(i)) { seen.add(i); n++; if (dec[i]) d++; } } $("done").textContent = d + " / " + n + " " + L.decided; }
function column(s, l, high, wide, live) {
  const c = el("div", "col"), h = el("h3", "", l || L.original + " (" + D.source + ")"), list = l ? marks(s, l) : [];
  const drawn = l ? s.html && s.html[l] : s.source, pic = (s.pictures || {})[l || D.source];
  c.append(h, el("p", "how", drawn ? L.drawn : pic ? L.picture : L.text_only));
  if (drawn) {
    const v = el("div", "view"), z = put(drawn, l, s); z.className = "zoom"; z.style.width = s.width + "px"; z.style.height = s.height + "px";
    const k = real && live ? 1 : Math.min(1, wide / s.width, Math.max(high / s.height, .5)), hold = el("div"); hold.style.cssText = `width:${s.width * k}px;height:${s.height * k}px`; z.style.transform = `scale(${k})`; hold.append(z); v.append(hold); if (k < 1) v.style.maxWidth = Math.ceil(s.width * k) + 2 + "px"; v.style.maxHeight = high + "px"; if (live) v.tabIndex = 0; c.append(v);
    list.forEach((m, i) => { const t = [...z.querySelectorAll("[data-text]")].find(e => e.dataset.text === m.node); if (!t) return; t.classList.add("m-" + m.kind); m.el = t; });
    if (l && live) z.addEventListener("click", e => { const t = e.target.closest("[data-text]"), k = t && s.nodes[t.dataset.text]; if (k && row(k, l)) pick(k, l); });
    requestAnimationFrame(() => pins(z, list, k));
    c.pins = () => pins(z, list, k);
  } else if (pic) { const v = el("div", "view"), i = el("img"); i.src = pic; i.alt = s.name + ", " + (l || D.source); v.append(i); v.style.maxHeight = high + "px"; c.append(v); }
  const ol = el("ol", "marks"), all = drawn ? [] : s.keys.filter(k => !list.some(m => m.key === k));
  const line = (key, head, kind, words) => { const li = el("li"), b = act("", () => l && pick(key, l)), x = el("span", "", words); if (head) b.append(el("b", kind, head + " "));
    x.dir = "auto"; x.lang = l || D.source; b.append(x); if (l && dec[id(key, l)]) b.append(el("span", "yes", " \u2713 " + L.decided)); if (l && !live) { const t = row(key, l), m = list.find(m => m.key === key), o = t && (t.options || []).find(o => o.target === words), lit = o ? o.literal : t && t.literal; if (lit) b.append(el("span", "more", "\u201c" + lit + "\u201d")); if (m && kind !== "choice" && kind !== "missing") m.why.forEach(w => b.append(el("span", "more", w))); }
    if (!l) b.disabled = true, b.style.opacity = 1; li.append(b); return li; };
  list.forEach((m, i) => ol.append(line(m.key, (i + 1) + ". " + L[m.kind], m.kind, now(m.key, l) || D.texts[m.key].source)));
  all.forEach(k => ol.append(line(k, "", "", l ? now(k, l) : D.texts[k].source)));
  if (l && !list.length && drawn) ol.append(el("li", "soft", L.nothing)); c.append(ol); return c;
}
function pins(z, list, k) { z.querySelectorAll(".pin").forEach(p => p.remove()); const b = z.getBoundingClientRect(); if (!b.width) return; list.forEach((m, i) => { if (!m.el) return; const r = m.el.getBoundingClientRect(), p = el("span", "pin " + m.kind, i + 1); p.style.left = Math.max(0, (r.left - b.left) / k - 10) + "px"; p.style.top = Math.max(0, (r.top - b.top) / k - 24 / k) + "px"; p.style.transform = `scale(${1 / k})`; z.append(p); }); }
const wide_ = w => innerWidth <= 900 ? $("stage").clientWidth - 44 : w;
function per() { return Math.max(1, Math.min(3, Math.floor(($("stage").clientWidth - 40) / 300) - 1)); }
function overview(part) {
  const t = el("table"), h = el("tr"); h.append(el("th", "", L.screen), ...D.locales.map(l => el("th", "", l))); t.append(h);
  const all = shown(); (part === undefined ? all : all.slice(part * 10, part * 10 + 10)).forEach(s => { const i = D.screens.indexOf(s), r = el("tr"), n = el("td"); n.append(act(s.name || L.no_place, () => go(i, 0))); r.append(n);
    D.locales.forEach((l, j) => { const c = el("td"), m = marks(s, l), k = ["problem", "doubt", "choice", "missing"].map(x => [x, m.filter(y => y.kind === x).length]).filter(x => x[1]); if (k.length) c.append(act(k.map(x => L[x[0]] + ": " + x[1]).join(", "), () => go(i, j))); else c.textContent = L.nothing; r.append(c); }); t.append(r); });
  return t;
}
function go(n, j) { at = n; $("side").hidden = at < 0; if (j !== undefined) first = Math.floor(j / per()) * per(); sel = null; draw(); }
function draw() {
  $("side").hidden = at < 0;                          // before anything is measured: it takes room from the screens
  const st = $("stage"), bar = el("div"), list = shown(); bar.id = "bar"; st.replaceChildren(bar);
  if (at < 0) { const h = el("h2", "", L.overview); bar.append(h, act(L.next, () => list.length && go(D.screens.indexOf(list[0])), "main")); st.append(el("p", "", L.how), el("p", "soft", L.limit));
    const more = Math.ceil(list.length / 10); if (sheet >= more) sheet = 0;
    if (more > 1) { const b1 = act("\u2039", () => { sheet--; draw(); }), b2 = act("\u203a", () => { sheet++; draw(); }); b1.disabled = !sheet; b2.disabled = sheet + 1 >= more; b1.setAttribute("aria-label", L.overview + ": " + L.back); b2.setAttribute("aria-label", L.overview + ": " + L.next); bar.insertBefore(b1, bar.lastChild); bar.insertBefore(el("span", "", (sheet + 1) + " / " + more), bar.lastChild); bar.insertBefore(b2, bar.lastChild); }
    st.append(overview(sheet)); side(); count(); return; }
  const s = D.screens[at], n = per(), pos = list.indexOf(s), prev = pos > 0 ? D.screens.indexOf(list[pos - 1]) : -1, after = list.find(x => D.screens.indexOf(x) > at);
  if (first >= D.locales.length) first = 0;
  bar.append(el("h2", "", (s.name || L.no_place) + "  (" + (at + 1) + " / " + D.screens.length + ")"));
  if (D.locales.length > n) { const part = D.locales.slice(first, first + n).join(", "), b1 = act("\u2039", () => { first -= n; sel = null; draw(); }), b2 = act("\u203a", () => { first += n; sel = null; draw(); }); b1.disabled = first <= 0; b2.disabled = first + n >= D.locales.length; b1.setAttribute("aria-label", L.languages + ": " + L.back); b2.setAttribute("aria-label", L.languages + ": " + L.next); bar.append(b1, el("span", "", L.languages + ": " + part), b2); }
  if (s.source) { const b = act(real ? L.fit : L.real, () => { real = !real; draw(); }); bar.append(b); }
  bar.append(act(L.overview, () => go(-1)), act(L.back, () => go(prev))); const nx = act(L.next, () => go(D.screens.indexOf(after)), "main"); nx.disabled = !after; bar.append(nx);
  const r = el("div", "row"), some = D.locales.slice(first, first + n), wide = (st.clientWidth - 40 - 16 * some.length) / (some.length + 1) - 4, high = innerWidth <= 900 ? 2000 : Math.max(320, st.clientHeight - 190);
  r.append(column(s, "", high, wide_(wide), true), ...some.map(l => column(s, l, high, wide_(wide), true))); st.append(r); side(); count(); paint();
}
function paint() { document.querySelectorAll(".sel").forEach(e => e.classList.remove("sel")); if (!sel || at < 0) return; const s = D.screens[at], cols = [...document.querySelectorAll("#stage .col")], j = D.locales.indexOf(sel.l) - first; for (const c of [cols[0], cols[j + 1]]) if (c) for (const t of c.querySelectorAll("[data-text]")) if (s.nodes[t.dataset.text] === sel.k) t.classList.add("sel"); }
function pick(k, l) { sel = { k, l }; side(); paint(); if (innerWidth <= 900) $("side").scrollIntoView(); }
function decide(kind, option) { const i = id(sel.k, sel.l), old = dec[i] || {}, c = $("comment"); dec[i] = { kind, option: option || "", comment: c ? c.value : old.comment || "" }; again(); }
function again() { for (const s of D.screens) if (s.html && Object.values(s.nodes).includes(sel.k)) look(s, sel.l); keep(); draw(); }
function side() {
  const a = $("side"); a.replaceChildren(); a.hidden = at < 0; if (!sel) { a.append(el("p", "soft", L.select)); return; }
  const { k, l } = sel, x = D.texts[k], t = row(k, l) || { target: "", found: [] }, d = dec[id(k, l)] || {}, put_ = (h, v, c, lang) => { if (!v) return; a.append(el("h3", "", h)); const p = el("p", c || "", v); if (lang) { p.lang = lang; p.dir = "auto"; } a.append(p); };
  a.append(el("h2", "", l), el("p", "soft", [k, x.role, t.status].filter(Boolean).join(" \u00b7 ")));
  put_(L.original, x.source, "big", D.source); put_(L.translation, now(k, l) || L.missing, "big", l);
  const o = (t.options || []).find(o => o.target === now(k, l)), lit = o ? o.literal : t.literal; put_(L.meaning, lit || L.no_meaning); if (o ? o.same : t.same) a.append(el("p", "soft", L.meaning_same));
  const m = at >= 0 && marks(D.screens[at], l).find(m => m.key === k); if (m && m.kind !== "choice" && m.kind !== "missing") { a.append(el("h3", "", L.found)); m.why.forEach(w => a.append(el("p", "", w))); }
  if ((t.options || []).length) { a.append(el("h3", "", L.versions)); t.options.forEach(o => { const v = el("div", "ver" + (d.kind === "option" && d.option === o.n ? " on" : "")), w = el("p", "big", o.target); w.lang = l; w.dir = "auto"; if (o.best) v.append(el("span", "tag", L.recommended)); v.append(w, el("p", "", "\u201c" + o.literal + "\u201d"), el("p", "soft", L.differs + ": " + o.differs), el("p", "soft", L.effect + ": " + o.effect)); if (o.best) v.append(el("p", "soft", L.because + ": " + o.reason)); if (o.basis) v.append(el("p", "soft", L.basis + ": " + o.basis)); if (o.target === t.target) v.append(el("p", "soft", "(" + L.present + ")")); const b = act(L.option, () => decide("option", o.n)); b.setAttribute("aria-pressed", d.kind === "option" && d.option === o.n); v.append(b); a.append(v); }); }
  if (!t.target) return;
  a.append(el("h3", "", L.your)); const g = el("div", "acts"); for (const n of ["ok", "change", "ask"]) { const b = act(L[n], () => decide(n)); b.setAttribute("aria-pressed", d.kind === n); g.append(b); } a.append(g);
  const lab = el("label", "soft", L.comment), c = el("textarea"); c.id = "comment"; c.value = d.comment || ""; c.addEventListener("input", () => { const i = id(k, l); if (dec[i]) { dec[i].comment = c.value; keep(); } }); lab.append(c); a.append(lab);
  if (d.kind) a.append(act(L.clear, () => { delete dec[id(k, l)]; again(); })); a.append(el("p", "soft", L.note));
}
function table() {
  const safe = v => /^[=+\-@\t]/.test(v) ? "'" + v : v;       // a comment is never a formula in Excel
  const q = v => '"' + String(v).replace(/"/g, '""') + '"', out = [["Key", "Locale", "Seen", "Decision", "Option", "Target", "Comment", "Decided_By"].join(",")];
  for (const [i, d] of Object.entries(dec)) { const [k, l] = i.split("\u0000"); if (row(k, l)) out.push([k, l, row(k, l).target, d.kind, d.kind === "option" ? d.option : "", now(k, l), safe(d.comment), safe($("name").value.trim())].map(q).join(",")); }
  return "\ufeff" + out.join("\r\n") + "\r\n";
}
const named = () => { if ($("name").value.trim()) return true; $("done").textContent = L.need_name; $("name").focus(); return false; };
function sheets() {
  const p = $("paper"); p.replaceChildren(); const o = el("div", "sheet"); o.append(el("h2", "", D.title), el("p", "", L.limit), overview()); p.append(o);
  for (const s of shown()) for (let j = 0; j < D.locales.length; j += 2) { const h = el("div", "sheet"), r = el("div", "row"), some = D.locales.slice(j, j + 2), wide = (1030 - 16 * some.length) / (some.length + 1); h.append(el("h2", "", s.name || L.no_place)); r.append(column(s, "", 480, wide, false), ...some.map(l => column(s, l, 480, wide, false))); h.append(r); p.append(h); }
  p.style.cssText = "display:block;position:absolute;left:0;top:0;width:1030px;visibility:hidden"; p.querySelectorAll(".col").forEach(c => c.pins && c.pins()); p.style.cssText = "";
}
$("print").addEventListener("click", () => print()); addEventListener("beforeprint", sheets); addEventListener("afterprint", () => $("paper").replaceChildren());
$("save").addEventListener("click", () => { if (!named()) return; const a = el("a"); a.href = URL.createObjectURL(new Blob([table()], { type: "text/csv" })); a.download = "decisions.csv"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); count(); });
$("copy").addEventListener("click", async () => { if (!named()) return; const t = table().slice(1); try { await navigator.clipboard.writeText(t); } catch (e) { const x = el("textarea"); x.value = t; document.body.append(x); x.select(); document.execCommand("copy"); x.remove(); } $("done").textContent = L.copied; });
$("name").addEventListener("input", keep); $("show").addEventListener("change", () => { if (at >= 0 && !shown().includes(D.screens[at])) at = -1; draw(); });
addEventListener("keydown", e => { if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || e.ctrlKey || e.metaKey || e.altKey) return; const l = shown(), i = at < 0 ? -1 : l.indexOf(D.screens[at]); if (e.key === "PageDown" && l[i + 1]) { e.preventDefault(); go(D.screens.indexOf(l[i + 1])); } if (e.key === "PageUp" && i >= 0) { e.preventDefault(); go(i ? D.screens.indexOf(l[i - 1]) : -1); } });
let wait; addEventListener("resize", () => { clearTimeout(wait); wait = setTimeout(draw, 150); });
document.querySelector("h1").textContent = D.title; $("lshow").textContent = L.show; $("lname").textContent = L.name; $("save").textContent = L.save; $("copy").textContent = L.copy; $("print").textContent = L.print;
for (const v of ["all", "marked", "undecided"]) { const o = el("option", "", L[v]); o.value = v; $("show").append(o); }
(async () => { draw(); if (document.fonts) await document.fonts.ready; for (const s of D.screens) for (const l of D.locales) { look(s, l); await new Promise(r => setTimeout(r)); } draw(); document.body.dataset.ready = "1"; })();
</script></body></html>"""


def findings(path, locale=""):
    """Rows of any table of findings as (Key, Locale, {text, hard, fit})."""
    out = []
    for r in fc.rows_of(path):
        get = lambda *names: next((r[n].strip() for n in names if (r.get(n) or "").strip()), "")
        if "Key" not in r or not (r.get("Locale") or locale):
            raise ValueError("%s: findings need the columns Key and Locale (or %s@de-DE)" % (path, path))
        level = get("Verdict", "Severity", "Result").upper()
        text = get("Finding", "Issue", "Reason", "Detail", "Consequence", "What", "Findings")
        if level in QUIET or not text and level not in HARD:
            continue
        quote, fix = get("Evidence_Target"), get("Fix", "Try_first")
        text = text + (" [%s]" % quote if quote and quote not in text else "") + (". %s" % fix if fix and "Try_first" not in r else "")
        out.append((r["Key"], r.get("Locale") or locale, {"text": text or level, "hard": level in HARD, "fit": "Room_px" in r or "Available_px" in r}))
    return out


def picture(path, base):
    p = pathlib.Path(path) if pathlib.Path(path).is_absolute() else base / path
    if p.suffix.lower() not in KINDS:
        raise ValueError("%s: a picture is PNG, JPEG or WebP" % p)
    return "data:image/%s;base64,%s" % (KINDS[p.suffix.lower()], base64.b64encode(p.read_bytes()).decode())


def make(context, translations, design=None, pictures=(), found=(), options=(), locales=(), screens=(), labels=None, title="", base=pathlib.Path(".")):
    """(html, what to say about it)."""
    label = dict(LABELS, **{k: v for k, v in (labels or {}).items() if k in LABELS and str(v).strip()})
    for k, v in label.items():
        if v.count("{}") != LABELS[k].count("{}"):
            raise ValueError("labels: %s needs %d {}" % (k, LABELS[k].count("{}")))
    locales = list(locales) or list(dict.fromkeys(r["Locale"] for r in translations if r.get("Locale")))
    if not locales:
        raise ValueError("the translations name no Locale")
    if not context or "Key" not in context[0]:
        raise ValueError("the context is empty or has no column Key")
    source = next((r["Source_Locale"] for r in context if r.get("Source_Locale")), "en" if "EN" in context[0] else "und")
    texts, say = {}, []
    for r in context:
        if r.get("Key") and r["Key"] not in texts:
            texts[r["Key"]] = {"source": r.get("Source_Text") or r.get("EN") or "", "role": r.get("Role", ""), "lines": int(r["Max_Lines"]) if (r.get("Max_Lines") or "").isdigit() else 0, "wanted": (r.get("Context_Status") or "").upper() != "OUT_OF_SCOPE", "to": {}}
    unknown = collections.Counter()
    for r in translations:
        if r.get("Locale") not in locales:
            continue
        if r["Key"] not in texts:
            unknown["translations"] += 1
            continue
        if r["Locale"] in texts[r["Key"]]["to"]:
            raise ValueError("%s (%s): two translations" % (r["Key"], r["Locale"]))
        texts[r["Key"]]["to"][r["Locale"]] = {"target": r.get("Target", ""), "status": r.get("Target_Status", ""), "literal": r.get("Back_EN") or r.get("Back") or r.get("Literal") or "", "same": (r.get("Isolation") or r.get("Literal_By") or "") in ("SAME_SESSION", "SAME_CONTEXT"), "found": [], "options": []}
    for key, loc, f in found:
        if loc not in locales:
            continue
        t = texts.get(key, {}).get("to", {}).get(loc)
        if not t:
            unknown["findings"] += 1
        elif f not in t["found"]:
            t["found"].append(f)
    for o in options:
        t = texts.get(o["Key"], {}).get("to", {}).get(o["Locale"])
        if not t:
            unknown["versions"] += o["Locale"] in locales
            continue
        t["options"].append({"n": o["Option"].strip(), "target": o["Target"], "literal": o["Literal"], "differs": o["Differs"], "effect": o["Effect"], "basis": o.get("Basis", ""), "reason": o.get("Reason", ""), "best": o.get("Recommended", "").strip().lower() in ("yes", "y", "x", "1", "true"), "same": o.get("Literal_By", "") == "SAME_CONTEXT"})
    pages, placed = [], set()
    if design:
        at = {r["Node_ID"]: r["Key"] for r in context if r.get("Node_ID") and r.get("Key")}
        frames = {f["id"]: f for f, way in fc.walk(design.get("document", design)) if f.get("type") in ("FRAME", "COMPONENT")}
        drawn = {l: {s["id"]: s for s in sf.sections(design, {n: texts[k]["to"][l]["target"] for n, k in at.items() if texts[k]["to"].get(l, {}).get("target")}, l, screens)} for l in locales}
        for s in sf.sections(design, {}, source, screens):
            nodes = {n["id"]: at[n["id"]] for n, _ in fc.walk(frames[s["id"]]) if n["type"] == "TEXT" and n["id"] in at}
            if not nodes:
                continue                                                 # a frame without a text of this work
            keys = list(dict.fromkeys(nodes.values()))
            placed |= set(keys)
            pages.append({"id": s["id"], "name": s["name"], "width": s["width"], "height": s["height"], "source": s["html"], "html": {l: drawn[l][s["id"]]["html"] for l in locales}, "nodes": nodes, "keys": keys})
        if not pages:
            raise ValueError("no text of the context stands in this design: Node_ID is missing or belongs to another file")
    shots = collections.defaultdict(dict)
    for p in pictures:
        shots[p["Screen"]][p["Locale"]] = picture(p["File"], base)
    rest = collections.OrderedDict()
    for r in context:
        name = r.get("Screen", "")
        if r.get("Key") in texts and r["Key"] not in placed and (not screens or name in screens) and texts[r["Key"]]["wanted"]:
            if r["Key"] not in rest.setdefault(name, []):
                rest[name].append(r["Key"])
    for name, keys in rest.items():                                     # nobody scrolls through a long list: eight texts a page, a picture keeps its own together
        step = len(keys) if name in shots else 8
        for n in range(0, len(keys), step):
            pages.append({"id": "list:%s:%d" % (name, n), "name": name + (" (%d)" % (n // step + 1) if len(keys) > step else ""), "keys": keys[n:n + step], "nodes": {}, "pictures": shots.get(name, {})})
    lone = [n for n in shots if n not in rest]
    if lone:
        say.append("pictures of screens that are not listed as text and are left out: " + ", ".join(lone[:5]))
    say += ["%d %s belong to no text of the context and are left out" % (n, w) for w, n in unknown.items() if n]
    none = sum(1 for t in texts.values() for l in locales for x in [t["to"].get(l)] if x and x["target"] and not x["literal"] and not x["options"])
    if none:
        say.append("%d translations have no literal meaning (Back_EN): a reader who does not know the language cannot judge them" % none)
    data = {"title": title or "Translations to look at", "source": source, "locales": locales, "rtl": [l for l in locales if sf.rtl(l)], "labels": label, "texts": texts, "screens": pages}
    data["print"] = hashlib.sha256(json.dumps([texts, [p["id"] for p in pages]], sort_keys=True).encode()).hexdigest()[:16]
    safe = json.dumps(data, ensure_ascii=False).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    parts = {"@LANG@": html.escape((labels or {}).get("lang", "en")), "@TITLE@": html.escape(data["title"]), "@MEASURE@": sf.MEASURE, "@DATA@": safe}
    out = PAGE
    for k in ("@LANG@", "@MEASURE@", "@TITLE@", "@DATA@"):               # the data last: what stands in it is never looked at again
        out = out.replace(k, parts[k], 1)
    return out, ["%d screens, %d of them drawn, %d with pictures; %s" % (len(pages), sum("source" in p for p in pages), sum(bool(p.get("pictures")) for p in pages), ", ".join(locales))] + say


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    try:
        many = lambda n: [argv[i + 1] for i, a in enumerate(argv[:-1]) if a == n]
        o = lambda n: (many(n) or [""])[-1]
        if not argv or argv[0] not in ("make", "labels") or not o("--out"):
            print(__doc__)
            return 2
        out = pathlib.Path(o("--out"))
        if out.exists() and argv[0] == "labels":
            raise ValueError("%s exists" % out)
        if argv[0] == "labels":
            out.write_text(json.dumps(dict({"lang": "en"}, **LABELS), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("written: %s. Put the values into the language of the reader, keep the names and each {}, set lang" % out)
            return 0
        files = []
        for a in argv[1:]:
            if a.startswith("--"):
                break
            files.append(a)
        if not files or not o("--context"):
            raise ValueError("translations and --context are needed")
        found = []
        for f in many("--findings"):
            path, _, loc = f.rpartition("@") if "@" in pathlib.Path(f).name and not pathlib.Path(f).is_file() else (f, "", "")
            found += findings(path, loc)
        load = lambda n: json.loads(pathlib.Path(o(n)).read_text(encoding="utf-8")) if o(n) else None
        shots = fc.rows_of(o("--pictures")) if o("--pictures") else []
        text, say = make(fc.rows_of(o("--context")), [r for f in files for r in fc.rows_of(f)], load("--design"), shots, found, fc.rows_of(o("--options")) if o("--options") else (), [x.strip() for x in o("--locales").split(",") if x.strip()],
                         [x for x in o("--screens").split("|") if x], load("--labels"), o("--title"), pathlib.Path(o("--pictures") or ".").resolve().parent)
        out.write_text(text, encoding="utf-8")
        print("written: %s (%.1f MB). %s" % (out, len(text.encode()) / 1e6, "\n".join(say)))
        print("What does not fit is measured when the page is opened, with the fonts of that computer. Nothing was measured now")
        return 0
    except (OSError, ValueError, KeyError) as err:
        print("stopped: %s" % err)
        return 2


if __name__ == "__main__":
    sys.exit(main())
