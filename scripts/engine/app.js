/* ============ Grokking Study Book — client engine (book edition) ============ */
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* ---------- progress ---------- */
const PKEY = "gsb-progress-v2";
let PROG = { read: {}, solved: {}, readDates: {}, stage: {}, palace: {}, lcManual: [], dismissedUpdate: 0, lcRemote: { numbers: [], slugs: [], ts: null } };
try { const _p = JSON.parse(localStorage.getItem(PKEY) || "{}"); PROG = { ...PROG, ..._p, readDates: _p.readDates || {}, stage: _p.stage || {}, palace: _p.palace || {}, lcManual: _p.lcManual || [], dismissedUpdate: _p.dismissedUpdate || 0, lcRemote: _p.lcRemote || { numbers: [], slugs: [], ts: null } }; } catch {}
const saveProg = () => { try { localStorage.setItem(PKEY, JSON.stringify(PROG)); } catch {} updateProgressPill(); };

/* ---------- book structure ---------- */
const CHAPTERS = DATA.atlas.families.flatMap(f => f.patterns.map(p => ({ ...p, part: f.id, partName: f.name })));
const CH_BY_ID = Object.fromEntries(CHAPTERS.map(c => [c.id, c]));
const PROBLEMS = DATA.modules.flatMap(m => (m.problems || []).map(p => ({ ...p, mod: m.id, modNum: m.num, modTitle: m.title })));
const problemsFor = id => PROBLEMS.filter(p => (p.atlas || []).includes(id));
/* core-ladder counts per pattern — exact same predicate + slug dedupe as the chapter ladder in viewChapter */
const coreCountFor = id => { const seen = new Set(); let n = 0; for (const p of PROBLEMS) { if (p.tier !== "core" || p.corePattern !== id || !(p.atlas || []).includes(id)) continue; const k = (p.lc && p.lc.slug) || String(p.name || "").toLowerCase(); if (seen.has(k)) continue; seen.add(k); n++; } return n; };
const CORE_COUNT = Object.fromEntries(CHAPTERS.map(c => [c.id, coreCountFor(c.id)]));
const PART_CORE = Object.fromEntries(DATA.atlas.families.map(f => [f.id, f.patterns.reduce((a, p) => a + (CORE_COUNT[p.id] || 0), 0)]));
const coreBadge = id => `<span class="core-n" data-core="${id}" title="${CORE_COUNT[id]} core ladder question${CORE_COUNT[id] === 1 ? "" : "s"} — click to jump to the ladder">★${CORE_COUNT[id]}</span>`;
const LC_SOLVED = new Set([...(((DATA.leetcodeSolved || {}).numbers) || []).map(String), ...(((DATA.leetcodeSolved || {}).slugs) || []), ...(((PROG.lcRemote || {}).numbers) || []).map(String), ...(((PROG.lcRemote || {}).slugs) || [])]);
const lcSolved = p => !!p.lc && (LC_SOLVED.has(String(p.lc.n)) || LC_SOLVED.has(p.lc.slug));
const manualSolved = p => !!p.lc && ((PROG.lcManual || []).includes(String(p.lc.n)) || (PROG.lcManual || []).includes(p.lc.slug));
const P_BY_KEY = {};
for (const p of PROBLEMS) P_BY_KEY[p.mod + ":" + p.name] = p;
const isSolvedKey = k => !!PROG.solved[k] || !!(P_BY_KEY[k] && (lcSolved(P_BY_KEY[k]) || manualSolved(P_BY_KEY[k])));
/* pattern -> module visualization mapping [moduleNum, vizIndex] */
const PVIZ = {
  A1: [1, 0], A2: [1, 1], A4: [2, 0], A5: [2, 0], A7: [3, 0], A8: [3, 0], A13: [14, 0], A14: [5, 0], A15: [5, 0],
  A17: [24, 0], A19: [4, 0], A10: [30, 0], A9: [30, 0], A11: [31, 0], A12: [31, 0],
  B1: [9, 0], B3: [9, 1], B7: [16, 0], B9: [32, 0], B11: [33, 0], B12: [34, 0],
  C1: [8, 0], C2: [7, 0], C3: [6, 0],
  D2: [10, 0], D5: [12, 0],
  E1: [13, 0], E2: [13, 0], E3: [13, 1], E4: [13, 2],
  F2: [11, 0],
  G2: [21, 0], G5: [20, 0], G8: [22, 0],
  H2: [35, 0], H3: [36, 0], H5: [37, 0], H6: [38, 0], H7: [15, 0], H8: [25, 0], H9: [39, 0], H12: [40, 0], H15: [41, 0],
  I1: [23, 0], I4: [26, 0],
  J1: [27, 0], J4: [28, 0]
};
const vizFor = id => {
  const m = PVIZ[id];
  if (!m) return null;
  const mod = DATA.modules.find(x => x.num === m[0]);
  const v = mod && (mod.sections || []).filter(s => s.viz)[m[1]];
  return v ? v.viz : null;
};
const modFor = id => {
  const m = PVIZ[id];
  return m ? DATA.modules.find(x => x.num === m[0]) : (DATA.modules.find(x => (x.atlas || []).includes(id)) || null);
};

/* ---------- routing ---------- */
const route = () => (location.hash || "#/").slice(1);
const SCROLL_MEM = {};          // route -> last scrollY, so back/forward returns you where you were
let EXPECT_TOP = true;          // explicit link clicks start at top; browser back/forward restores
let PENDING_PROB = null;        // problem key to scroll to after landing (from search)
let PENDING_CORE = false;       // scroll to the core-ladder section after landing (from a ★ pill)
function flashTarget(el) { el.classList.add("prob-target"); setTimeout(() => el.classList.remove("prob-target"), 2400); }
function scrollToProblemKey(pk) {
  const el = $$("[data-pkey]").find(e => e.dataset.pkey === pk);
  if (!el) return false;
  el.scrollIntoView({ block: "start", behavior: "instant" });
  flashTarget(el);
  return true;
}
function scrollToCoreLadder() {
  const el = document.getElementById("core-ladder") || $(".ladder-h") || document.getElementById("practice");
  if (!el) return false;
  el.scrollIntoView({ block: "start", behavior: "instant" });
  flashTarget(el);
  return true;
}
function nav(r) { EXPECT_TOP = true; location.hash = "#" + r; }
window.addEventListener("hashchange", () => render());
document.addEventListener("click", e => { if (e.target.closest('a[href^="#/"]')) EXPECT_TOP = true; }, true);

/* ---------- sidebar ---------- */
function buildNav() {
  const g = [];
  g.push(group("The Book", [item("/", "✦", "Cover & Contents"), item("/plan", "➤", "How to read / Study plan")]));
  g.push(group("Front matter", DATA.foundations.map(f => item("/foundations/" + f.id, "§", f.title))));
  g.push(group("Memory gym", [item("/palace", "Pal", "Memory palace"), item("/review", "Rev", "Review queue"), item("/quiz", "?", "Pattern quiz")]));
  for (const f of DATA.atlas.families) {
    g.push(group("Part " + f.id + " · " + f.name.split(" ")[0], f.patterns.map((p, i) =>
      item("/read/" + p.id, f.id + (i + 1), p.name, coreBadge(p.id))), `${f.patterns.length} patterns · ${PART_CORE[f.id]} core`));
  }
  g.push(group("Course companion", DATA.modules.map(m => item("/module/" + m.id, String(m.num).padStart(2, "0"), m.title))));
  $("#nav").innerHTML = g.join("");
  $$(".nav-group > .nav-head").forEach(h => h.addEventListener("click", () => h.parentElement.classList.toggle("collapsed")));
  $$(".nav-item").forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    document.body.classList.remove("nav-open");
    if (e.target.closest("[data-core]")) {   // ★ pill: jump straight to that pattern's core ladder
      practiceFilter = "core"; PENDING_CORE = true; PENDING_PROB = null;
      if (a.dataset.r === route()) render(); else nav(a.dataset.r);
      return;
    }
    nav(a.dataset.r);
  }));
  // collapse all parts except the active one
  const r = route();
  $$(".nav-group").forEach(gr => {
    const head = $(".nav-head", gr).textContent;
    const active = $$("#nav .nav-item", gr).some(a => a.dataset.r === r);
    if (/^Part /.test(head) && !active) gr.classList.add("collapsed");
  });
}
const group = (name, items, meta) =>
  `<div class="nav-group"><button class="nav-head">${esc(name)}${meta ? `<span class="nav-meta">${esc(meta)}</span>` : ""}<span class="chev">▼</span></button><div class="nav-items">${items.join("")}</div></div>`;
const item = (r, n, t, extra) => `<a class="nav-item" data-r="${r}" href="#${r}"><span class="n">${esc(n)}</span><span class="t">${esc(t)}</span>${extra || ""}<span class="done-dot" hidden></span></a>`;
function markActive() {
  const r = route();
  $$(".nav-item").forEach(a => {
    a.classList.toggle("active", a.dataset.r === r);
    const dot = $(".done-dot", a);
    if (!dot) return;
    const ch = a.dataset.r.match(/^\/read\/(.+)$/);
    const mo = a.dataset.r.match(/^\/module\/(.+)$/);
    const fo = a.dataset.r.match(/^\/foundations\/(.+)$/);
    dot.hidden = !( (ch && PROG.read["chap:" + ch[1]]) || (mo && PROG.read["mod:" + mo[1]]) || (fo && PROG.read["found:" + fo[1]]) );
  });
  const mn = r.startsWith("/palace") ? "palace" : r.startsWith("/quiz") ? "quiz" : r.startsWith("/review") ? "review" : "book";
  $$("#mobile-nav [data-mnav]").forEach(a => a.classList.toggle("active", a.dataset.mnav === mn));
}
function updateProgressPill() {
  const read = CHAPTERS.filter(c => PROG.read["chap:" + c.id]).length;
  const solved = Object.keys(PROG.solved).length;
  const pct = Math.round(read / CHAPTERS.length * 100);
  $("#progress-pill").innerHTML = `<span>${read}/${CHAPTERS.length} chapters</span><span class="bar"><i style="width:${pct}%"></i></span><span>${solved} solved</span>`;
  const sp = $("#side-progress");
  if (sp) sp.textContent = `${read}/${CHAPTERS.length} chapters read · ${solved} solved`;
}

/* ---------- viz stepper (unchanged engine) ---------- */
let VIZID = 0;
const vizRegistry = new Map();
function vizHTML(spec) {
  const id = "viz" + (++VIZID);
  vizRegistry.set(id, { spec, i: 0, timer: null });
  return `<div class="viz" id="${id}">
    <div class="v-head"><span class="v-badge">INTERACTIVE</span><span class="v-title">${esc(spec.title || "")}</span></div>
    <div class="v-stage"></div><div class="v-note"></div>
    <div class="v-track"><i style="width:0%"></i></div>
    <div class="v-controls">
      <button data-a="prev">‹ Prev</button><button data-a="play" class="play">Play</button>
      <button data-a="next">Next ›</button><span class="count"></span>
    </div></div>`;
}
function mountViz() {
  for (const [id, st] of vizRegistry) {
    const el = document.getElementById(id);
    if (!el || el.dataset.mounted) continue;
    el.dataset.mounted = "1";
    const show = () => {
      const f = st.spec.frames[st.i];
      $(".v-stage", el).innerHTML = renderFrame(st.spec.type, f, st.spec);
      $(".v-note", el).innerHTML = f.note || "";
      $(".count", el).textContent = (st.i + 1) + " / " + st.spec.frames.length;
      $(".v-track i", el).style.width = ((st.i + 1) / st.spec.frames.length * 100) + "%";
    };
    st.show = show;
    const stop = () => { if (st.timer) { clearInterval(st.timer); st.timer = null; } const b = $('[data-a=play]', el); if (b) b.textContent = "Play"; };
    st.stop = stop;
    el.addEventListener("click", e => {
      const b = e.target.closest("button"); if (!b) return;
      const a = b.dataset.a;
      if (a === "prev") { stop(); st.i = Math.max(0, st.i - 1); show(); }
      if (a === "next") { stop(); st.i = Math.min(st.spec.frames.length - 1, st.i + 1); show(); }
      if (a === "play") {
        if (st.timer) stop();
        else {
          for (const [, o] of vizRegistry) if (o !== st && o.stop) o.stop();
          if (st.i >= st.spec.frames.length - 1) st.i = 0;
          show();
          st.timer = setInterval(() => { if (st.i >= st.spec.frames.length - 1) { stop(); return; } st.i++; show(); }, st.spec.speed || 1500);
          b.textContent = "Pause";
        }
      }
    });
    $(".v-track", el).addEventListener("click", e => {
      const r = e.currentTarget.getBoundingClientRect();
      stop(); st.i = Math.min(st.spec.frames.length - 1, Math.max(0, Math.floor((e.clientX - r.left) / r.width * st.spec.frames.length))); show();
    });
    show();
  }
}
function renderFrame(type, f, spec) {
  const W = spec.width || 760;
  const H = (spec.height || 200) + 44;
  const head = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg"><defs><marker id="varrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#22d3ee"/></marker></defs><g transform="translate(0,26)">`;
  const end = "</g></svg>";
  if (type === "array" || type === "stack") return head + arrSVG(f, W, type) + end;
  if (type === "list") return head + listSVG(f, W) + end;
  if (type === "tree" || type === "graph") return head + treeSVG(f, W) + end;
  if (type === "grid") return head + gridSVG(f, W) + end;
  if (type === "table") return head + tableSVG(f, W) + end;
  return head + `<text x="${W / 2}" y="60" class="lbl">unknown viz type</text>` + end;
}
function cellClass(f, i) {
  if ((f.ok || []).includes(i)) return "cell ok";
  if ((f.bad || []).includes(i)) return "cell bad";
  if ((f.hl || []).includes(i)) return "cell hl";
  if ((f.hl2 || []).includes(i)) return "cell hl2";
  if ((f.dim || []).includes(i)) return "cell dim";
  return "cell";
}
function arrSVG(f, W, type) {
  const vals = f.cells || [];
  const vert = type === "stack";
  const n = vals.length || 1;
  let s = "";
  if (vert) {
    const cw = 120, ch = 34, x = W / 2 - cw / 2, y0 = 16;
    vals.forEach((v, i) => {
      const y = y0 + (vals.length - 1 - i) * (ch + 4);
      s += `<rect x="${x}" y="${y}" width="${cw}" height="${ch}" rx="7" class="${cellClass(f, i)}"/><text x="${x + cw / 2}" y="${y + ch / 2}" class="celltxt">${esc(v)}</text>`;
    });
    s += `<text x="${x + cw + 16}" y="${y0 + 10}" class="lbl cy">top ↑</text>`;
    (f.labels || []).forEach(l => { s += `<text x="${x - 14}" y="${y0 + (vals.length - 1 - l.at) * (ch + 4) + ch / 2}" class="lbl ${l.c || ""}" text-anchor="end">${esc(l.t)}</text>`; });
    return s;
  }
  const cw = Math.min(64, (W - 60) / n), ch = 46, x0 = (W - cw * n) / 2, y = 62;
  vals.forEach((v, i) => {
    const x = x0 + i * cw;
    s += `<rect x="${x + 2}" y="${y}" width="${cw - 4}" height="${ch}" rx="8" class="${cellClass(f, i)}"/>`;
    s += `<text x="${x + cw / 2}" y="${y + ch / 2}" class="celltxt">${esc(v)}</text>`;
    s += `<text x="${x + cw / 2}" y="${y + ch + 16}" class="idx">${i}</text>`;
  });
  const sortedMarks = Object.entries(f.marks || {}).sort((a, b) => a[1] - b[1]);
  const placed = [];
  for (const [name, at] of sortedMarks) {
    const x = x0 + at * cw + cw / 2;
    let dy = 26;
    for (const p of placed) if (Math.abs(p - x) < cw * 1.3) dy += 17;
    placed.push(x);
    const col = name === "L" || name === "left" || name === "i" || name === "slow" ? "#22d3ee" : name === "R" || name === "right" || name === "j" || name === "fast" ? "#a78bfa" : "#fbbf24";
    s += `<text x="${x}" y="${y - dy}" class="ptr" fill="${col}">${esc(name)}</text>`;
    s += `<path d="M${x},${y - dy + 6} L${x},${y - 6}" class="ptrarrow" stroke="${col}"/>`;
  }
  (f.labels || []).forEach(l => { s += `<text x="${l.x ?? W / 2}" y="${l.y ?? 24}" class="lbl ${l.c || ""}" text-anchor="${l.anchor || "middle"}">${esc(l.t)}</text>`; });
  (f.brackets || []).forEach(b => {
    const x1 = x0 + b[0] * cw + 2, x2 = x0 + (b[1] + 1) * cw - 2;
    s += `<path d="M${x1},${y + ch + 24} L${x1},${y + ch + 30} L${x2},${y + ch + 30} L${x2},${y + ch + 24}" stroke="#34d399" stroke-width="2" fill="none"/>`;
  });
  return s;
}
function listSVG(f, W) {
  const nodes = f.nodes || [];
  const n = nodes.length || 1;
  const cw = Math.min(70, (W - 80) / n), ch = 42, x0 = (W - (cw * n + 18 * (n - 1))) / 2, y = 70;
  let s = "";
  nodes.forEach((nd, i) => {
    const x = x0 + i * (cw + 18);
    const st = nd.s === "hl" ? "node hl" : nd.s === "ok" ? "node ok" : nd.s === "bad" ? "node bad" : "node";
    s += `<rect x="${x}" y="${y}" width="${cw}" height="${ch}" rx="9" class="${st}"/>`;
    s += `<text x="${x + cw / 2}" y="${y + ch / 2}" class="nodetxt">${esc(nd.v)}</text>`;
    if (i < n - 1) s += `<path d="M${x + cw},${y + ch / 2} L${x + cw + 14},${y + ch / 2}" class="edge" marker-end="url(#varrow)"/>`;
    if (nd.lbl) s += `<text x="${x + cw / 2}" y="${y - 12}" class="lbl ${nd.lc || "cy"}" text-anchor="middle">${esc(nd.lbl)}</text>`;
  });
  s += `<text x="${x0 + n * (cw + 18) - 18 + 8}" y="${y + ch / 2}" class="lbl">∅</text>`;
  for (const [name, at] of Object.entries(f.marks || {})) {
    if (at == null || at < 0) continue;
    const x = x0 + at * (cw + 18) + cw / 2;
    const col = name.toLowerCase().includes("slow") || name === "p" || name === "prev" ? "#22d3ee" : "#a78bfa";
    s += `<text x="${x}" y="${y + ch + 26}" class="ptr" fill="${col}">${esc(name)}</text>`;
    s += `<path d="M${x},${y + ch + 18} L${x},${y + ch + 6}" class="ptrarrow" stroke="${col}"/>`;
  }
  (f.labels || []).forEach(l => { s += `<text x="${l.x ?? W / 2}" y="${l.y ?? 24}" class="lbl ${l.c || ""}" text-anchor="middle">${esc(l.t)}</text>`; });
  return s;
}
function treeSVG(f, W) {
  let s = "";
  const pos = {};
  (f.nodes || []).forEach(nd => { pos[nd.id] = nd; });
  (f.edges || []).forEach(e => {
    const a = pos[e[0]], b = pos[e[1]];
    if (!a || !b) return;
    const cls = e[2] === "hl" ? "edge hl" : "edge";
    if (e[3] === "curve") {
      const mx = (a.x + b.x) / 2, my = Math.max(a.y, b.y) + (e[4] || 60);
      s += `<path d="M${a.x},${a.y + 18} Q${mx},${my} ${b.x},${b.y + 18}" class="${cls}" marker-end="url(#varrow)"/>`;
    } else {
      const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
      const ra = (a.r || 20) + 3, rb = (b.r || 20) + 9;
      s += `<path d="M${a.x + dx / len * ra},${a.y + dy / len * ra} L${b.x - dx / len * rb},${b.y - dy / len * rb}" class="${cls}"/>`;
    }
  });
  (f.nodes || []).forEach(nd => {
    const r = nd.r || 20;
    const cls = nd.s === "hl" ? "node hl" : nd.s === "ok" ? "node ok" : nd.s === "bad" ? "node bad" : nd.s === "dim" ? "node dim" : "node";
    s += `<circle cx="${nd.x}" cy="${nd.y}" r="${r}" class="${cls}"/>`;
    s += `<text x="${nd.x}" y="${nd.y}" class="nodetxt">${esc(nd.v)}</text>`;
    if (nd.lbl) {
      const r0 = nd.r || 20, est = String(nd.lbl).length * 7;
      let left = nd.x < W / 2;
      if (!left && nd.x + r0 + 8 + est > W - 6) left = true;
      if (left && nd.x - r0 - 8 - est < 6) left = false;
      const lx = left ? nd.x - r0 - 8 : nd.x + r0 + 8;
      s += `<text x="${lx}" y="${nd.y + 4}" class="lbl ${nd.lc || ""}" text-anchor="${left ? "end" : "start"}">${esc(nd.lbl)}</text>`;
    }
  });
  (f.labels || []).forEach(l => { s += `<text x="${l.x ?? W / 2}" y="${l.y ?? 20}" class="lbl ${l.c || ""}" text-anchor="${l.anchor || "middle"}">${esc(l.t)}</text>`; });
  return s;
}
function gridSVG(f, W) {
  const rows = f.rows || [];
  const nr = rows.length, nc = (rows[0] || []).length || 1;
  const cs = Math.min(46, (W - 60) / nc, 300 / nr);
  const x0 = (W - cs * nc) / 2, y0 = 30;
  let s = "";
  rows.forEach((row, r) => row.forEach((cell, c) => {
    const v = typeof cell === "object" ? cell.v : cell;
    const st = typeof cell === "object" ? cell.s : "";
    const cls = st === "hl" ? "cell hl" : st === "ok" ? "cell ok" : st === "bad" ? "cell bad" : st === "dim" ? "cell dim" : st === "hl2" ? "cell hl2" : "cell";
    const x = x0 + c * cs, y = y0 + r * cs;
    const fs = String(v).length <= 2 ? Math.min(14, cs * .38) : String(v).length <= 5 ? Math.min(11, cs * .3) : Math.min(9, cs * .24);
    s += `<rect x="${x + 1.5}" y="${y + 1.5}" width="${cs - 3}" height="${cs - 3}" rx="6" class="${cls}"/>`;
    s += `<text x="${x + cs / 2}" y="${y + cs / 2}" class="celltxt" style="font-size:${fs}px">${esc(v)}</text>`;
  }));
  (f.labels || []).forEach(l => { s += `<text x="${l.x ?? W / 2}" y="${l.y ?? 16}" class="lbl ${l.c || ""}" text-anchor="middle">${esc(l.t)}</text>`; });
  return s;
}
function tableSVG(f, W) {
  const rows = f.rows || [], nr = rows.length, nc = (rows[0] || []).length || 1;
  const cw = Math.min(56, (W - 120) / nc), ch = 32;
  const x0 = (W - cw * nc) / 2 + 24, y0 = 40;
  let s = "";
  (f.colLabels || []).forEach((t, c) => { s += `<text x="${x0 + c * cw + cw / 2}" y="${y0 - 10}" class="idx">${esc(t)}</text>`; });
  (f.rowLabels || []).forEach((t, r) => { s += `<text x="${x0 - 12}" y="${y0 + r * ch + ch / 2}" class="idx" text-anchor="end">${esc(t)}</text>`; });
  rows.forEach((row, r) => row.forEach((cell, c) => {
    const v = typeof cell === "object" ? cell.v : cell;
    const st = typeof cell === "object" ? cell.s : "";
    const cls = st === "hl" ? "cell hl" : st === "ok" ? "cell ok" : st === "bad" ? "cell bad" : st === "hl2" ? "cell hl2" : "cell";
    const x = x0 + c * cw, y = y0 + r * ch;
    const tfs = String(v).length <= 2 ? 12.5 : String(v).length <= 5 ? 11 : 9;
    s += `<rect x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${ch - 2}" rx="5" class="${cls}"/>`;
    s += `<text x="${x + cw / 2}" y="${y + ch / 2}" class="celltxt" style="font-size:${tfs}px">${esc(v)}</text>`;
  }));
  (f.labels || []).forEach(l => { s += `<text x="${l.x ?? W / 2}" y="${l.y ?? 16}" class="lbl ${l.c || ""}" text-anchor="middle">${esc(l.t)}</text>`; });
  return s;
}

/* ---------- views ---------- */
let practiceFilter = "all";
function render() {
  const r = route();
  const c = $("#content");
  vizRegistry.forEach(v => v.stop && v.stop());
  vizRegistry.clear(); VIZID = 0;
  if (PAL.timer) { clearInterval(PAL.timer); PAL.timer = null }
  let html = "", crumb = "";
  if (r === "/" || r === "") { html = viewCover(); crumb = "Cover & Contents"; }
  else if (r === "/plan") { html = viewPlan(); crumb = "How to read"; }
  else if (r === "/palace") { html = viewPalaceIndex(); crumb = "Memory palace"; }
  else if (r.startsWith("/palace/")) { const f = DATA.atlas.families.find(x => x.id === r.slice(8)); html = f ? viewPalace(f) : notFound(); crumb = "Memory palace / " + (f ? f.id : "?"); }
  else if (r === "/review") { html = viewReview(); crumb = "Review queue"; }
  else if (r === "/quiz") { html = viewQuiz(); crumb = "Pattern quiz"; }
  else if (r.startsWith("/foundations/")) { const f = DATA.foundations.find(x => x.id === r.slice(13)); html = f ? viewFoundations(f) : notFound(); crumb = "Front matter / " + (f ? f.title : "?"); }
  else if (r.startsWith("/part/")) { const f = DATA.atlas.families.find(x => x.id === r.slice(6)); html = f ? viewPart(f) : notFound(); crumb = "Part " + (f ? f.id : "?"); }
  else if (r.startsWith("/read/")) { const ch = CH_BY_ID[r.slice(6)]; html = ch ? viewChapter(ch) : notFound(); crumb = ch ? "Part " + ch.part + " / " + ch.id : "?"; }
  else if (r.startsWith("/pattern/")) { nav("/read/" + r.slice(9)); return; }
  else if (r === "/atlas") { nav("/"); return; }
  else if (r.startsWith("/atlas/")) { nav("/part/" + r.slice(7)); return; }
  else if (r.startsWith("/module/")) { const m = DATA.modules.find(x => x.id === r.slice(8)); html = m ? viewModule(m) : notFound(); crumb = "Companion / Module " + (m ? m.num : "?"); }
  else { html = notFound(); crumb = "Not found"; }
  c.innerHTML = `<div class="view">${html}</div>`;
  $("#topbar .crumb").innerHTML = `<b>${esc(crumb)}</b>`;
  mountViz();
  bindPage();
  buildOnpage();
  markActive();
  updateProgressPill();
  const _saved = SCROLL_MEM[r];
  if (EXPECT_TOP || _saved == null) window.scrollTo({ top: 0, behavior: "instant" });
  else window.scrollTo({ top: _saved, behavior: "instant" });   // back/forward: resume where you were
  EXPECT_TOP = false;
  if (PENDING_PROB) { const pk = PENDING_PROB; PENDING_PROB = null; if (!scrollToProblemKey(pk)) scrollToCoreLadder(); }
  else if (PENDING_CORE) { PENDING_CORE = false; scrollToCoreLadder(); }
  closeJump();
  document.title = crumb + " · Grokking Study Book";
}
const notFound = () => `<h1 class="page-title">Page not found</h1><p class="page-sub">Use the sidebar or search (Ctrl+K).</p>`;

function viewCover() {
  const read = CHAPTERS.filter(c => PROG.read["chap:" + c.id]).length;
  const next = CHAPTERS.find(c => !PROG.read["chap:" + c.id]) || CHAPTERS[0];
  const probs = PROBLEMS.length;
  return `<div class="cover">
    <div class="cover-kicker">A FIELD MANUAL FOR CODING INTERVIEWS</div>
    <h1 class="cover-title">The Pattern <span class="grad">Holy Grail</span></h1>
    <p class="cover-sub">Every interview question is a disguise. This book teaches you the ${CHAPTERS.length} patterns underneath —
    in plain words, in depth, one chapter at a time — and then hands you the exact course problems each pattern solves.
    Read a chapter. Recognize the shape. Solve its problems. Repeat.</p>
    <div class="cover-cta">
      <a class="btn-primary" href="#/read/${next.id}">${read ? "Continue reading" : "Start reading"} → <span>${esc(next.id + " · " + next.name)}</span></a>
      <a class="btn-ghost" href="#/plan">How to read this book</a>
    </div>
    <div class="statrow">
      <div class="stat"><div class="v">${CHAPTERS.length}</div><div class="l">Chapters</div></div>
      <div class="stat"><div class="v">${DATA.atlas.families.length}</div><div class="l">Parts</div></div>
      <div class="stat"><div class="v">${probs}</div><div class="l">Practice problems</div></div>
      <div class="stat"><div class="v">${read}/${CHAPTERS.length}</div><div class="l">Chapters read</div></div>
    </div>
    <h2 class="sec">Contents</h2>
    <div class="toc-parts">
      ${DATA.atlas.families.map(f => {
        const done = f.patterns.filter(p => PROG.read["chap:" + p.id]).length;
        return `<a class="toc-part" href="#/part/${f.id}">
          <span class="tp-id">${f.id}</span>
          <span class="tp-body"><b>${esc(f.name)}</b><i>${f.patterns.length} chapters · ${done} read</i></span>
          <span class="tp-arrow">→</span></a>`;
      }).join("")}
    </div>
    <h2 class="sec">Front matter & companion</h2>
    <div class="cardgrid">
      ${DATA.foundations.map(f => `<div class="card" data-nav="/foundations/${f.id}"><span class="k">FRONT MATTER</span><h4>${esc(f.title)}</h4><p>${esc(f.sub || "")}</p></div>`).join("")}
      <div class="card" data-nav="/plan"><span class="k">APPENDIX</span><h4>Study plan & recognition rules</h4><p>14 phases, constraint budgets, and the meta-rules that pick patterns for you.</p></div>
      <div class="card" data-nav="/palace"><span class="k">MEMORY GYM</span><h4>Memory palace</h4><p>Walk ten themed palaces — every pattern is a vivid station on a journey you can tour, test yourself on, and revisit.</p></div>
      <div class="card" data-nav="/review"><span class="k">MEMORY GYM</span><h4>Review queue</h4><p>Spaced repetition (1→3→7→14→30 days) seeded by the chapters you mark read, plus one-click Anki export.</p></div>
      <div class="card" data-nav="/quiz"><span class="k">MEMORY GYM</span><h4>Pattern quiz</h4><p>See a real question, name its pattern. Recognition is the first interview skill — drill it cold.</p></div>
    </div>
    <div class="footer-note">Original study material written to accompany your purchased Educative course. Practice links open your licensed lessons.</div>
  </div>`;
}

function viewPart(f) {
  return `<div class="chapter">
    <div class="ch-kicker">PART ${f.id}</div>
    <h1 class="ch-title">${esc(f.name)}</h1>
    <p class="ch-lede">${esc(f.blurb || "")}</p>
    <div class="toc-chapters">
      ${f.patterns.map((p, i) => {
        const n = problemsFor(p.id).length;
        const done = PROG.read["chap:" + p.id];
        return `<a class="toc-ch" href="#/read/${p.id}">
          <span class="tc-n">${f.id}${i + 1}</span>
          <span class="tc-body"><b>${esc(p.name)}</b><i>${esc(p.trigger)}</i></span>
          <span class="tc-meta">${n} problems${done ? " · ✓ read" : ""}</span></a>`;
      }).join("")}
    </div>
    <div class="palace"><h3 class="sub">Walk the memory palace — ${f.patterns.length} stations in order</h3><p class="practice-lede">Picture walking through this part as a familiar place. At each station sits one pattern's memory hook. Reciting the walk in order is a complete recall drill for the whole part.</p><ol>${f.patterns.map(p => `<li><b>${p.id}</b> — ${esc(p.mnemonic || p.cue || "")}</li>`).join("")}</ol></div>
    <div class="ch-nav"><span></span><a class="next" href="#/read/${f.patterns[0].id}">Begin part ${f.id} →<b>${esc(f.patterns[0].name)}</b></a></div>
  </div>`;
}

function viewChapter(ch) {
  const idx = CHAPTERS.indexOf(ch);
  const prev = CHAPTERS[idx - 1], next = CHAPTERS[idx + 1];
  const fam = DATA.atlas.families.find(f => f.id === ch.part);
  const numInPart = fam.patterns.findIndex(p => p.id === ch.id) + 1;
  const probs = problemsFor(ch.id);
  const viz = vizFor(ch.id);
  const mod = modFor(ch.id);
  const dRank = d => { const x = String(d || "").toLowerCase(); return x === "easy" ? 0 : x === "medium" ? 1 : 2; };
  const numCmp = (a, b) => String((a.lc && a.lc.n) || 9999).localeCompare(String((b.lc && b.lc.n) || 9999), undefined, { numeric: true });
  let core = probs.filter(p => p.tier === "core" && p.corePattern === ch.id).sort((a, b) => dRank(a.difficulty) - dRank(b.difficulty) || numCmp(a, b));
  { const seenCore = new Set(); core = core.filter(p => { const k = (p.lc && p.lc.slug) || p.name.toLowerCase(); if (seenCore.has(k)) return false; seenCore.add(k); return true; }); }
  core.forEach((p, i) => p._ladderN = i + 1);
  const rest = probs.filter(p => !(p.tier === "core" && p.corePattern === ch.id)).sort((a, b) => dRank(a.difficulty) - dRank(b.difficulty) || numCmp(a, b));
  const applyF = arr => practiceFilter === "all" ? arr : arr.filter(p => (p.difficulty || "").toLowerCase() === practiceFilter);
  const read = PROG.read["chap:" + ch.id];
  const hasEx = (ch.examples || []).length > 0;
  const hasDrill = !!ch.cue;
  const hasTraps = mod && (mod.pitfalls || []).length;
  const tocItems = [["idea", "The idea"], ["recognition", "Recognition"], ["depth", "In depth"]];
  if (hasDrill) tocItems.push(["drill", "Drill it in"]);
  if (hasEx) tocItems.push(["examples", "Worked examples"]);
  if (hasTraps) tocItems.push(["traps", "Traps"]);
  tocItems.push(["practice", `Practice (${probs.length})`]);
  let n = 0;
  const H = (t, extra, id) => `<h2 class="ch-h"${id ? ` id="${id}"` : ""}><span class="hnum">${++n}</span>${t}${extra || ""}</h2>`;
  return `<div class="chapter">
    <div class="ch-kicker">PART ${ch.part} · CHAPTER ${ch.id}${numInPart} <a class="ch-partname" href="#/part/${ch.part}">${esc(fam.name)} ↗</a></div>
    <h1 class="ch-title">${esc(ch.name)}</h1>
    <div class="ch-meta">
      ${(ch.complexity || []).map(c => `<span class="chip am">${esc(c)}</span>`).join("")}
      <a class="chip cy" href="#practice" data-scroll="practice">${probs.length} practice problems ↓</a>
      ${hasEx ? `<a class="chip gr" href="#examples" data-scroll="examples">${ch.examples.length} worked examples ↓</a>` : ""}
      ${mod ? `<a class="chip vi" href="#/module/${mod.id}">course companion: module ${mod.num} ↗</a>` : ""}
      <button class="markread ${read ? "on" : ""}" data-read="chap:${ch.id}">${read ? "✓ Chapter read" : "Mark chapter read"}</button>
    </div>
    <nav class="ch-toc"><span class="t">In this chapter</span>
      ${tocItems.map((t, i) => `<a href="#${t[0]}" data-scroll="${t[0]}">${i + 1} · ${t[1]}</a>`).join("")}
    </nav>

    ${H("The idea in plain words", "", "idea")}
    <div class="p-boils"><b>What the question really boils down to</b>${esc(ch.boils || ch.trigger)}</div>
    ${ch.story ? `<div class="p-story">${esc(ch.story)}</div>` : ""}

    ${H("Know it when you see it", "", "recognition")}
    ${ch.when && ch.when.length ? `<div class="p-when"><b>Apply this pattern when you see…</b><ul>${ch.when.map(w => `<li>${esc(w)}</li>`).join("")}</ul></div>` : ""}
    ${ch.looks && ch.looks.length ? `<div class="p-looks"><b>Typical questions sound like…</b>${ch.looks.map(q => `<div class="q">${esc(q)}</div>`).join("")}</div>` : ""}

    ${H("How it works, in depth", "", "depth")}
    <div class="prose">${ch.html || ""}</div>
    ${viz ? vizHTML(viz) : ""}
    ${ch.template ? `<h3 class="sub">The template — memorize this shape</h3>${codeHTML(ch.template)}` : ""}
    ${ch.classics && ch.classics.length ? `<p class="classics"><b>Classics to know:</b> ${ch.classics.map(esc).join(" · ")}</p>` : ""}

    ${hasDrill ? H("Drill it into memory", "", "drill") + drillHTML(ch) : ""}

    ${hasEx ? H("Worked examples — see the pattern think", "", "examples") + ch.examples.map((ex, i) => `<div class="example">
      <div class="ex-head"><span class="ex-tag">WORKED EXAMPLE ${i + 1}</span><h4>${esc(ex.title)}</h4>${ex.difficulty ? `<span class="diff ${String(ex.difficulty).toLowerCase()}">${esc(ex.difficulty)}</span>` : ""}</div>
      <div class="ex-ask">${esc(ex.ask)}</div>
      <div class="ex-walk"><ol>${(ex.walk || []).map(w => `<li>${esc(w)}</li>`).join("")}</ol></div>
      ${ex.codeHtml ? codeHTML({ title: "Solution", html: ex.codeHtml }) : ""}
      ${ex.complexity ? `<p class="classics"><b>Cost:</b> ${esc(ex.complexity)}</p>` : ""}
      ${ex.why ? `<div class="ex-why"><b>Why this pattern:</b> ${esc(ex.why)}</div>` : ""}
    </div>`).join("") : ""}

    ${hasTraps ? H("Traps that cost real interviews", "", "traps") + `<ul class="traps">${mod.pitfalls.map(p => `<li>${p}</li>`).join("")}</ul>` : ""}

    ${H(`Practice — problems of this pattern <span class="ch-count">${probs.length}</span>`, "", "practice")}
    ${probs.length ? `<p class="practice-lede">These are exactly the ${probs.length} course questions tagged with this pattern. Read the concepts above first. Open a problem in your course — or on LeetCode where a twin exists (linked on each card) — attempt it cold for at least 10 minutes before any hint: struggling first is what makes the hint stick afterward. Mark solved when done.</p>` : `<p class="practice-lede">This is an <b>awareness pattern</b>: the course has no direct problem for it, which is itself useful knowledge — interviews expect recognition and the reduction, not a from-scratch implementation. Practice with the worked examples above, then try the related chapters: ${({"H16": ["H2", "H8", "C4"], "F5": ["F6", "C4"]}[ch.id] || []).map(r => `<a href="#/read/${r}">chapter ${r}</a>`).join(", ")}.</p>`}
    ${probs.length ? `<div class="chips filter">
      ${["all", "core", "easy", "medium", "hard"].map(d => `<button class="chip ${practiceFilter === d ? "cy" : ""}" data-filter="${d}">${d === "all" ? "All (" + probs.length + ")" : d === "core" ? "★ Core ladder (" + core.length + ")" : d[0].toUpperCase() + d.slice(1) + " (" + probs.filter(p => (p.difficulty || "").toLowerCase() === d).length + ")"}</button>`).join("")}
    </div>` : ""}
    <div id="practice-list">
    ${practiceFilter === "core" ? `
      ${core.length ? `<h3 class="sub ladder-h" id="core-ladder">★ Core ladder — the minimum set, in order (${core.length})</h3><p class="practice-lede">Just the core set for this pattern — solve top to bottom.</p>` + core.map((p, i) => problemCard(ch, p, i)).join("") : '<p class="page-sub">No core-ladder problems assigned to this pattern — evaluators placed its problems in better-fit patterns\' ladders. Use All to browse them as Extended.</p>'}
    ` : practiceFilter === "all" ? `
      ${core.length ? `<h3 class="sub ladder-h" id="core-ladder">★ Core ladder — the minimum set, in order (${core.length})</h3><p class="practice-lede">Solve these first, top to bottom. They are the most-asked, pure-pattern problems (drawn from Blind 75 + NeetCode 150 frequency lists) arranged Easy → Medium → Hard so each step feels like a small lift from the last.</p>` + core.map((p, i) => problemCard(ch, p, i)).join("") : ""}
      ${rest.length ? `<h3 class="sub ladder-h">Extended practice (${rest.length})</h3>` + rest.map((p, i) => problemCard(ch, p, i)).join("") : ""}
      ${probs.length ? "" : '<p class="page-sub">No course problems tagged with this pattern yet — see the awareness note above.</p>'}
    ` : [...core, ...rest].filter(p => (p.difficulty || "").toLowerCase() === practiceFilter).map((p, i) => problemCard(ch, p, i)).join("") || '<p class="page-sub">No problems at this difficulty.</p>'}
    </div>

    <div class="ch-nav">
      ${prev ? `<a href="#/read/${prev.id}">← Previous chapter<b>${esc(prev.id + " · " + prev.name)}</b></a>` : "<span></span>"}
      ${next ? `<a class="next" href="#/read/${next.id}">Next chapter →<b>${esc(next.id + " · " + next.name)}</b></a>` : `<a class="next" href="#/">Back to contents<b>Cover</b></a>`}
    </div>
  </div>`;
}

function problemCard(ctx, p, i) {
  const key = (p.mod || ctx.mod || ctx.id) + ":" + (p.name || i);
  const on = isSolvedKey(key);
  const tags = ctx.num ? (p.atlas || []).map(a => `<a class="chip cy" href="#/read/${a}">chapter ${a} ↗</a>`).join("") : "";
  return `<div class="card problem" data-pkey="${esc(key)}">
    <div class="p-head"><h4>${esc(p.name)}</h4>${p.difficulty ? `<span class="diff ${p.difficulty.toLowerCase()}">${esc(p.difficulty)}</span>` : ""}</div>
    <div class="ask">${p.ask || ""}</div>
    <div class="chips">${p.tier === "core" && ctx.id === p.corePattern ? `<span class="chip gr" title="${esc(p.coreReason || "")}">★ Core ladder${p._ladderN ? " #" + p._ladderN : ""}</span>` : ""}${lcSolved(p) ? `<span class="chip gr">✓ Solved on LeetCode</span>` : ""}${tags}${(p.concepts || []).map(c => `<span class="chip">${esc(c)}</span>`).join("")}</div>
    <div class="hints">${(p.hints || []).map((h, j) => `<details><summary>Hint ${j + 1}</summary><div class="h-body">${h}</div></details>`).join("")}
    ${p.pitfall ? `<details><summary>Trap to avoid</summary><div class="h-body">${p.pitfall}</div></details>` : ""}</div>
    <div class="p-foot">${p.url ? `<a href="${esc(p.url)}" target="_blank">Open problem ↗</a>` : ""}
      ${p.lc ? `<a class="chip" href="${esc(p.lc.url)}" target="_blank" title="${esc("LeetCode #" + p.lc.n + " · " + p.lc.title)}">LeetCode #${esc(p.lc.n)}${p.lc.paid ? " · Premium" : ""} ↗</a>` : ""}
      ${p.videoUrl ? `<a class="chip" href="${esc(p.videoUrl)}" target="_blank">Watch video ↗</a>` : ""}
      <button class="solved-toggle ${on ? "on" : ""}" data-solved="${esc(key)}"${lcSolved(p) ? ' title="Solved on LeetCode (synced)"' : ""}>${on ? "✓ Solved" : "Mark solved"}</button></div>
  </div>`;
}

function viewPlan() { return `<div class="chapter"><h1 class="ch-title">How to read this book</h1><p class="ch-lede">${DATA.plan.intro || ""}</p>` + `<div class="drill-box"><div class="drill-cue"><b>The evidence-based chapter loop (25 minutes)</b></div><ol class="session-loop"><li><b>Cold recall (2 min):</b> before opening the chapter, write what pattern you think a core problem needs — generation before instruction.</li><li><b>Plain idea (§1–2):</b> read until you can retell it in your own words out loud (elaboration beats highlighting).</li><li><b>Depth (§3):</b> play the animation, then predict each step before clicking Next.</li><li><b>Worked examples (§4):</b> cover the solution; produce the last step yourself.</li><li><b>Recall (§5→drill):</b> answer the Recall questions cold; only then mark the chapter read — it enters tomorrow's review queue.</li><li><b>Practice:</b> core ladder top-to-bottom, hints only after 10 cold minutes.</li></ol><p>Why: retrieval practice, spacing, interleaving, and elaboration outperform re-reading (Brown, Roediger &amp; McDermott, <em>Make It Stick</em>); meaning before procedure and dual verbal+visual coding build durable memory (Willingham, <em>Why Don't Students Like School?</em>); tight feedback loops and first-principles models drive fast skill growth (Young, <em>Ultralearning</em>).</p></div>` + (DATA.plan.phases || []).map((p, i) => `<div class="phase"><div class="pnum">${i + 1}</div><div class="pbody"><h4>${esc(p.title)}</h4><p>${p.html || ""}</p><div class="chips">${(p.items || []).map(x => `<a class="chip cy" href="#${x.r}">${esc(x.t)}</a>`).join("")}</div></div></div>`).join("") + `<h2 class="sec">Recognition meta-rules</h2>${DATA.metaRulesHtml || ""}</div>`; }

function viewFoundations(f) {
  return `<div class="chapter"><div class="ch-kicker">FRONT MATTER</div><h1 class="ch-title">${esc(f.title)}</h1><p class="ch-lede">${esc(f.sub || "")}</p>` +
    f.sections.map(s => sectionHTML(s)).join("") + markReadBtn("found:" + f.id) + `</div>`;
}
function sectionHTML(s) {
  let h = s.h ? `<h2 class="sec" id="${slug(s.h)}">${esc(s.h)}<span class="anchor">#</span></h2>` : "";
  if (s.html) h += `<div class="prose">${s.html}</div>`;
  if (s.viz) h += vizHTML(s.viz);
  if (s.code) h += codeHTML(s.code);
  return h;
}
const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
function codeHTML(c) {
  return `<div class="codeblock"><div class="cb-head"><span class="cb-lang">${esc((c.lang || "python").toUpperCase())}</span><span class="cb-title">${esc(c.title || "")}</span><button class="cb-copy">copy</button></div><pre>${c.html || esc(c.src || "")}</pre></div>`;
}
function markReadBtn(key) {
  const on = PROG.read[key];
  return `<button class="markread ${on ? "on" : ""}" data-read="${key}">${on ? "✓ Marked as read" : "Mark this chapter as read"}</button>`;
}

function viewModule(m) {
  const idx = DATA.modules.indexOf(m);
  const prev = DATA.modules[idx - 1], next = DATA.modules[idx + 1];
  const toc = (m.sections || []).filter(s => s.h).map(s => `<a href="#${slug(s.h)}" data-scroll="${slug(s.h)}">${esc(s.h)}</a>`).join("");
  return `<div class="chapter"><div class="ch-kicker">COURSE COMPANION · MODULE ${String(m.num).padStart(2, "0")}</div>
  <h1 class="ch-title">${esc(m.title)}</h1>
  <p class="ch-lede">${esc(m.tagline || "")}</p>
  <div class="ch-meta">${(m.atlas || []).map(a => `<a class="chip cy" href="#/read/${a}">chapter ${a} ↗</a>`).join("")}
    ${m.courseUrl ? `<a class="chip" href="${esc(m.courseUrl)}" target="_blank">course ↗</a>` : ""}</div>
  ${toc ? `<div class="toc-inline"><div class="t">In this chapter</div>${toc}</div>` : ""}
  ${(m.sections || []).map(sectionHTML).join("")}
  ${m.template ? `<h2 class="sec" id="template">The template<span class="anchor">#</span></h2>${codeHTML(m.template)}` : ""}
  ${m.complexity && m.complexity.length ? `<h2 class="sec" id="complexity">Complexity<span class="anchor">#</span></h2><table class="md"><tr><th>Variant</th><th>Time</th><th>Space</th></tr>${m.complexity.map(r => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}</td><td>${esc(r[2])}</td></tr>`).join("")}</table>` : ""}
  ${m.pitfalls && m.pitfalls.length ? `<h2 class="sec" id="pitfalls">Pitfalls & interview traps<span class="anchor">#</span></h2><ul class="traps">${m.pitfalls.map(p => `<li>${p}</li>`).join("")}</ul>` : ""}
  ${m.problems && m.problems.length ? `<h2 class="sec" id="problems">Question guides (${m.problems.length})<span class="anchor">#</span></h2>
    <p class="practice-lede">Concepts first; hints only when stuck; solve in the course; mark solved here.</p>` + m.problems.map((p, i) => problemCard(m, p, i)).join("") : ""}
  ${m.selfTest && m.selfTest.length ? `<h2 class="sec" id="selftest">Self-test<span class="anchor">#</span></h2>` + m.selfTest.map(q => `<div class="card"><p><strong>Q.</strong> ${q.q}</p><details><summary style="cursor:pointer;color:var(--cyan)">Answer</summary><p style="margin-top:8px">${q.a}</p></details></div>`).join("") : ""}
  ${markReadBtn("mod:" + m.id)}
  <div class="ch-nav">${prev ? `<a href="#/module/${prev.id}">← Previous<b>${esc(prev.title)}</b></a>` : "<span></span>"}${next ? `<a class="next" href="#/module/${next.id}">Next →<b>${esc(next.title)}</b></a>` : "<span></span>"}</div></div>`;
}

function drillHTML(ch) {
  return `<div class="drill-box">
    <div class="drill-cue"><b>Trigger sentence — say it until it is automatic</b>${esc(ch.cue || "")}</div>
    <div class="chips">${(ch.keys || []).map(k => `<span class="chip cy">${esc(k)}</span>`).join("")}</div>
    ${ch.mnemonic ? `<div class="p-story">${esc(ch.mnemonic)}</div>` : ""}
    ${ch.proof ? `<p><strong>Why it works:</strong> ${esc(ch.proof)}</p>` : ""}
    ${(ch.edges || []).length ? `<p><strong>Edges to check:</strong> ${(ch.edges || []).map(e => esc(e)).join(" · ")}</p>` : ""}
  </div>
  ${(ch.selfcheck || []).map((s, i) => `<div class="card"><p><strong>Recall ${i + 1}.</strong> ${esc(s.q)}</p><details><summary style="cursor:pointer;color:var(--cyan)">Reveal answer</summary><p style="margin-top:8px">${esc(s.a)}</p></details></div>`).join("")}`;
}

const SRS_INTERVALS = [1, 3, 7, 14, 30];
function viewReview() {
  const now = Date.now(), DAY = 86400000;
  let due = [], upcoming = [], mastered = 0, started = 0;
  for (const c of CHAPTERS) {
    const key = "chap:" + c.id, d = PROG.readDates[key];
    if (!d) continue;
    started++;
    const st = PROG.stage[key] || 0;
    if (st >= 5) { mastered++; continue }
    const dueAt = d + SRS_INTERVALS[st] * DAY;
    (now >= dueAt ? due : upcoming).push({ c, st, dueAt });
  }
  due.sort((a, b) => a.dueAt - b.dueAt);
  upcoming.sort((a, b) => a.dueAt - b.dueAt);
  const lcData = DATA.leetcodeSolved || {};
  const lcMatched = PROBLEMS.filter(p => lcSolved(p) || manualSolved(p)).length;
  const lcTs = [lcData.ts, PROG.lcRemote && PROG.lcRemote.ts].filter(Boolean).sort().pop() || null;
  const fmt = t => new Date(t).toLocaleDateString(undefined, { month: "short", day: "numeric" });
  const card = x => `<div class="card srs-card">
    <div class="p-head"><h4><a href="#/read/${x.c.id}">${esc(x.c.id + " · " + x.c.name)}</a></h4><span class="chip am">step ${x.st + 1}/5 · due ${fmt(x.dueAt)}</span></div>
    <p>${esc(x.c.cue || x.c.trigger)}</p>
    <div class="p-foot"><button class="solved-toggle" data-review="again" data-key="chap:${x.c.id}">Still fuzzy — repeat soon</button>
    <button class="solved-toggle on" data-review="got" data-key="chap:${x.c.id}">✓ Got it — stretch interval</button></div></div>`;
  return `<div class="chapter">
    <div class="ch-kicker">MEMORY GYM · SPACED REPETITION</div>
    <h1 class="ch-title">Review queue</h1>
    <p class="ch-lede">Patterns stick when you revisit them just as you are about to forget — after 1 day, then 3, 7, 14, 30. Mark a chapter read and it enters this queue automatically. Due: <b>${due.length}</b> · mastered: <b>${mastered}</b> · started: <b>${started}/${CHAPTERS.length}</b>.</p>
    <div class="cover-cta"><button class="btn-primary" id="anki-export">Export Anki deck (.tsv)</button><a class="btn-ghost" href="#/quiz">Train recall with the pattern quiz →</a></div>
    <div class="card"><span class="k">LEETCODE SYNC</span><h4>${lcMatched} solved on LeetCode reflected here</h4>
    <p>${lcData.ts ? `Synced ${new Date(lcTs).toLocaleString()} · ${lcData.count || 0} accepted on LeetCode. Solve more there, run the PC sync + publish, then tap Sync now here.` : "Not auto-synced yet: run the one-time LeetCode login + `sync_leetcode.mjs` on the PC (see DELIVERY.md), or import manually below."}</p>
    <textarea id="lc-import" rows="3" placeholder="Paste LeetCode problem numbers (e.g. 1, 49, 300) or slugs (two-sum), comma or newline separated"></textarea>
    <div class="p-foot"><button class="solved-toggle on" id="lc-sync-btn">Sync now</button><button class="solved-toggle" id="lc-import-btn">Import solved list</button><span id="lc-import-msg" style="color:var(--text3);font-size:12px"></span></div></div>
    <h2 class="ch-h"><span class="hnum">!</span>Due now (${due.length})</h2>
    ${due.length ? due.map(card).join("") : `<p class="practice-lede">Nothing due. Read a chapter and mark it read — it will appear here tomorrow. ${started ? "" : "Tip: finish one chapter, then start its core ladder."}</p>`}
    <h2 class="ch-h"><span class="hnum">»</span>Coming up</h2>
    ${upcoming.length ? upcoming.slice(0, 10).map(x => `<div class="srs-up"><a href="#/read/${x.c.id}">${esc(x.c.id + " · " + x.c.name)}</a><span>step ${x.st + 1}/5 · ${fmt(x.dueAt)}</span></div>`).join("") : '<p class="practice-lede">Nothing scheduled.</p>'}
    <h2 class="ch-h"><span class="hnum">✓</span>How the stretching works</h2>
    <div class="prose"><p>When you mark a chapter read, it is scheduled for tomorrow. Revisit it, try its <em>Recall</em> questions cold, then:</p>
    <p><strong>Retrieval first (the whole point):</strong> answer from memory <em>before</em> re-reading anything. Re-reading first feels fluent but creates weak memory — psychologists call the durable kind the <em>testing effect</em>: pulling an answer out of memory is what makes it stay. If you cannot recall it, that struggle is the learning, not a failure.</p>
    <ul><li><b>Got it</b> → next review stretches (1 → 3 → 7 → 14 → 30 days), then the chapter is mastered.</li>
    <li><b>Still fuzzy</b> → it comes back tomorrow at step 1. No shame — that reset is exactly how the spacing effect works.</li></ul>
    <p>Prefer Anki? Export the deck above (222 cards: one recognition + one recall card per pattern) and import it in Anki desktop: File → Import → select the .tsv, separator Tab, allow HTML.</p></div>
  </div>`;
}

let QUIZ = { p: null, correct: null, opts: [], done: false, score: 0, total: 0 };
function newQuizProblem() {
  const pool = PROBLEMS.filter(p => (p.atlas || []).length);
  const p = pool[Math.floor(Math.random() * pool.length)];
  const correct = p.atlas[0];
  const others = CHAPTERS.map(c => c.id).filter(id => id !== correct);
  const picks = [];
  while (picks.length < 3) { const x = others[Math.floor(Math.random() * others.length)]; if (!picks.includes(x)) picks.push(x) }
  const opts = [correct, ...picks].sort(() => Math.random() - 0.5);
  QUIZ = { ...QUIZ, p, correct, opts, done: false };
}
function viewQuiz() {
  if (!QUIZ.p) newQuizProblem();
  const ch = CH_BY_ID[QUIZ.p.atlas[0]];
  return `<div class="chapter">
    <div class="ch-kicker">MEMORY GYM · PATTERN QUIZ</div>
    <h1 class="ch-title">Name that pattern</h1>
    <p class="ch-lede">A real question appears. Your only job: recognize which pattern it secretly is — before reading any hints. Score: <b>${QUIZ.score}/${QUIZ.total}</b>.</p>
    <div id="quiz-root">
      <div class="card quiz-card">
        <div class="p-head"><h4>${esc(QUIZ.p.name)}</h4>${QUIZ.p.difficulty ? `<span class="diff ${QUIZ.p.difficulty.toLowerCase()}">${esc(QUIZ.p.difficulty)}</span>` : ""}</div>
        <div class="ask">${QUIZ.p.ask || ""}</div>
        <div class="quiz-opts">${QUIZ.opts.map(id => { const c = CH_BY_ID[id]; return `<button class="quiz-opt" data-pick="${id}"><b>${id}</b> ${esc(c.name)}</button>` }).join("")}</div>
        <div id="quiz-feedback"></div>
        <div class="p-foot" id="quiz-next-wrap" hidden><button class="btn-primary" id="quiz-next">Next question →</button>
        ${QUIZ.p.lc ? `<a class="chip" href="${esc(QUIZ.p.lc.url)}" target="_blank">LeetCode #${esc(QUIZ.p.lc.n)} ↗</a>` : ""}
        <a class="chip gr" href="#/read/${ch.id}">Open chapter ${ch.id} ↗</a></div>
      </div>
    </div>
    <p class="practice-lede">Why this works: recognition is a separate skill from solving, and it is the one interviews test first. Guessing wrong here costs nothing — opening the chapter and re-reading its <em>Know it when you see it</em> section is the fix.</p>
  </div>`;
}
function bindQuiz() {
  const root = $("#quiz-root");
  if (!root) return;
  root.querySelectorAll("[data-pick]").forEach(b => b.addEventListener("click", () => {
    if (QUIZ.done) return;
    QUIZ.done = true; QUIZ.total++;
    const pick = b.dataset.pick, ok = pick === QUIZ.correct;
    if (ok) QUIZ.score++;
    root.querySelectorAll("[data-pick]").forEach(x => {
      x.classList.toggle("correct", x.dataset.pick === QUIZ.correct);
      x.classList.toggle("wrong", x.dataset.pick === pick && !ok);
      x.disabled = true;
    });
    const ch = CH_BY_ID[QUIZ.correct];
    $("#quiz-feedback").innerHTML = `<div class="ex-why"><b>${ok ? "✓ Correct — " : "✗ Not quite — "}it is ${QUIZ.correct} · ${esc(ch.name)}.</b> ${esc(ch.boils || "")}<br><b>Trigger to memorize:</b> ${esc(ch.cue || "")} <a href="#/read/${ch.id}">Open the chapter →</a></div>`;
    $("#quiz-next-wrap").hidden = false;
  }));
  const nx = $("#quiz-next");
  if (nx) nx.addEventListener("click", () => { newQuizProblem(); render(); });
}
function exportAnki() {
  const clean = s => String(s || "").replace(/\t/g, " ").replace(/\n/g, "<br>");
  const lines = ["#separator:tab", "#html:true", "#tags column:4"];
  for (const ch of CHAPTERS) {
    const tag = "grokking " + ch.id.toLowerCase() + " part" + ch.part.toLowerCase();
    lines.push([clean(`<b>${ch.id} · ${esc(ch.name)}</b><br><br>Which pattern solves questions like these?<br>${(ch.looks || []).map(l => "• " + esc(l)).join("<br>")}`),
      clean(`<b>Boils down to:</b> ${esc(ch.boils || "")}<br><br><b>Use when:</b><br>${(ch.when || []).map(w => "• " + esc(w)).join("<br>")}`), "", tag].join("\t"));
    lines.push([clean(`<b>${ch.id} · ${esc(ch.name)}</b><br><br>State the trigger sentence, the keywords, and why it works.`),
      clean(`<b>Trigger:</b> ${esc(ch.cue || "")}<br><b>Keywords:</b> ${esc((ch.keys || []).join(" · "))}<br><b>Memory hook:</b> ${esc(ch.mnemonic || "")}<br><b>Why it works:</b> ${esc(ch.proof || "")}`), "", tag].join("\t"));
  }
  const blob = new Blob([lines.join("\n")], { type: "text/tab-separated-values" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "grokking-patterns.tsv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

/* ---------- memory palace ---------- */
const PALACE_THEMES = {
  A: { name: "The Grand Library", story: "Pip and the Locked Reading Room", premise: "The parcel hums like a trapped bee. Sunrise is coming, and the first clue is locked in the Grand Library's reading room — a hall so vast it has its own weather. The librarian only opens doors for visitors who can find things WITHOUT reading every book.", intro: "Ten aisles of singing shelves that smell of lemon polish and old paper. Rubber bands squeak along the stacks; chains of boxes rattle down the aisles." },
  B: { name: "The Observatory Tower", story: "Pip Climbs the Halving Tower", premise: "The bridge keeper wants directions, and the only map in the valley sits atop a tower with a thousand floors. Pip's legs are tiny and the elevator is dead. But every floor's lantern answers one yes-or-no question — and each answer deletes half the climb.", intro: "A spiral of sorted shelves under a telescope that halves the sky. Lanterns blink yes or no; the stairs smell of cold brass and candle smoke." },
  C: { name: "The Market Square", story: "Market Day: Win the Golden Token", premise: "The river bridge eats golden tokens, and the market awards one only to whoever survives its games: a velvet-rope VIP club, a tournament where only the front of the queue matters, and two brass scales that must agree on the exact middle of everything.", intro: "A roaring square of velvet seats, queue gates and brass scales. Coins smell of hot metal; the crowd never stops chanting the middle number." },
  D: { name: "The Wardrobe Maze", story: "The Wardrobe Maze", premise: "Past the bridge, guards check every disguise at the gate. The shortcut runs through a wardrobe maze where every outfit must get its turn — chalk marks remember the path, and erasing a mark is the only way back. The guards' boots are getting closer.", intro: "Endless racks of costumes that rustle like dry leaves. Chalk dust hangs in the air; every wrong turn smells of mothballs and panic." },
  E: { name: "The Suitcase Factory", story: "Packing for the Expedition", premise: "The parcel needs a magic suitcase that never loses anything, and the factory builds it one bench at a time. Each bench is labeled items-so-far × space-left, and the rule is iron: no label is ever packed twice — finished boxes feed the next bench.", intro: "Steam, canvas and hot glue. Benches of labeled boxes click like abacuses; yesterday's answers are today's raw material, and the foreman hates rework." },
  F: { name: "The Scheduler's Office & Rope Workshop", story: "Running Festival Day", premise: "The mountain road opens only during the village festival, and the festival is chaos: double-booked boats, tangled ropes, a mayor who screams. Pip has one day to run the whole show — book smart, cut smart, merge smart — and earn the road.", intro: "A booking desk whose wall calendar is sorted by finishing time; out back, rope piles smell of tar, and workers always tie the two smallest piles first." },
  G: { name: "The Family Garden & Dictionary Vault", story: "The Family Reunion", premise: "Under the great tree, Pip's robot family is having its reunion — and Grandmother Robot knows a shortcut through the word vault below. Gossip flows down the branches, reports flow up, and every tunnel forks one letter at a time. Be home before the cake is cut.", intro: "One enormous tree where whispers rustle downward and receipts climb up; below, letter-tunnels echo with every word ever spoken. The cake smells of warm oil." },
  H: { name: "The City Map Room", story: "The Night Courier", premise: "The final city sleeps, and the parcel must cross it street by street before dawn. The wall map is alive: rumors spread block by block, toll dispatch always sends the cheapest known route first, and one wrong turn costs minutes Pip does not have.", intro: "A wall-sized map with pins that glow like embers. Streets hum with rumor; the dispatch bell rings for the cheapest road first, and dawn is a thin grey line." },
  I: { name: "The Coat-Check & Notebook Archive", story: "The Lost Red Coat Mystery", premise: "The palace gate is locked and the keeper's red coat is missing — no coat, no entry. The archive clerk recalls any coat instantly from her ticket notebook, while the newest-first shelf quietly retires the stalest coat. The keeper's patience is running out.", intro: "A coat-check that smells of wool and rain. Ticket stubs snap like tiny flags; the notebook remembers everything instantly, and the red coat is nowhere." },
  J: { name: "The Light-Switch Laboratory", story: "Restoring Power to the Palace of Memory", premise: "The palace itself is dark — the parcel's glow is the only light left. Bench by bench Pip restores power: flip a switch twice and you are back where you started, strain the noise from the signal, survey every corner. When the great door lights up, the parcel comes home.", intro: "Walls of toggles that click like rain on tin. Flip twice, back to start; the strainer bench hums, and the survey terrace smells of ozone after a storm." }
};
let PAL = { part: null, sel: 0, recall: false, timer: null };
function palVisited(f) { return f.patterns.filter(p => PROG.palace[p.id]).length }
function viewPalaceIndex() {
  return `<div class="chapter">
    <div class="ch-kicker">MEMORY GYM · METHOD OF LOCI</div>
    <h1 class="ch-title">The Memory Palace</h1>
    <p class="ch-lede">One story, ten lands, 111 stations: <b>Pip the tiny robot courier racing the sunrise to deliver a glowing parcel.</b> Every station is a plot beat where the pattern's mechanism is acted out — with smells, sounds, absurd exaggeration and real stakes, because <b>bizarre + emotional + multi-sensory images are the ones the brain keeps</b> (Make It Stick; Willingham). Each station carries one short <b>trigger sentence</b>: say it aloud until it is automatic, and the whole scene comes back with it. Walk a palace once to learn it, again in <b>Recall mode</b> (names hidden) to lock it in, then revisit on the spaced schedule.</p>
    <div class="toc-parts">
      ${DATA.atlas.families.map(f => { const t = PALACE_THEMES[f.id], v = palVisited(f); return `<a class="toc-part" href="#/palace/${f.id}"><span class="tp-id">${f.id}</span><span class="tp-body"><b>${esc(t.name)} <span style="color:var(--violet);font-weight:600">· ${esc(t.story || "")}</span> <span style="color:var(--text3);font-weight:600">· ${esc(f.name)}</span></b><i>${f.patterns.length} stations · ${v} visited</i></span><span class="tp-arrow">→</span></a>` }).join("")}
    </div>
    <div class="prose"><p><strong>How to walk:</strong> open a palace, press <em>Walk me through</em> and follow the scenes station by station. At each station: picture the scene for three seconds (see the absurdity, hear the sounds), then <b>say the trigger sentence out loud</b> — the cue and the scene are wired together, so one summons the other. When the walk feels familiar, switch on <em>Recall mode</em>: names vanish, and you must name the pattern and its first move before revealing. Green stations are ones you have stepped on. Finish a palace and its whole pattern family is one mental stroll away.</p><p><strong>Why the scenes are weird:</strong> ordinary images fade; outrageous ones stick. Memory champions exaggerate, add sound and smell, and attach emotion — the amygdala tags bizarre and emotional events as worth keeping. That is also why every scene acts out the pattern's <em>real decision rule</em>: meaning first, mnemonic second (Willingham). A funny scene that encodes the wrong mechanism would be worse than none.</p></div>
  </div>`;
}
function palacePos(i, cols) {
  const r = Math.floor(i / cols); let c = i % cols;
  if (r % 2) c = cols - 1 - c;
  return [76 + c * 152, 58 + r * 108];
}
function palaceSVG(fam) {
  const n = fam.patterns.length, cols = 5, rows = Math.ceil(n / cols);
  const W = 760, H = 58 + (rows - 1) * 108 + 86;
  const pts = fam.patterns.map((p, i) => palacePos(i, cols));
  const path = pts.map(p => p.join(",")).join(" ");
  let nodes = "";
  fam.patterns.forEach((p, i) => {
    const [x, y] = pts[i];
    const vis = PROG.palace[p.id], sel = i === PAL.sel;
    nodes += `<g class="pal-node ${vis ? "vis" : ""} ${sel ? "sel" : ""}" data-station="${i}"><circle cx="${x}" cy="${y}" r="25"/><text x="${x}" y="${y + 1}" class="pal-num">${PAL.recall ? "?" : i + 1}</text></g><text x="${x}" y="${y + 42}" class="pal-lbl">${PAL.recall ? "station" : p.id}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Memory palace map"><polyline points="${path}" fill="none" stroke="#33456b" stroke-width="2" stroke-dasharray="7 6"/>${nodes}</svg>`;
}
function palaceDetailHTML(ch, fam) {
  const i = fam.patterns.findIndex(p => p.id === ch.id);
  const nameInner = PAL.recall
    ? `<span data-palname hidden><b>${esc(ch.id)} · ${esc(ch.name)}</b></span><button class="chip vi" data-reveal type="button">Reveal pattern — what is this station?</button>`
    : `<b>${esc(ch.id)} · ${esc(ch.name)}</b>`;
  return `<div class="p-head"><h4>Station ${i + 1} of ${fam.patterns.length} — ${nameInner}</h4></div>
    <p class="pal-scene">${esc(ch.palace || ch.mnemonic || "")}</p>
    ${ch.mnemonic ? `<div class="p-story">${esc(ch.mnemonic)}</div>` : ""}
    <div class="chips">${(ch.keys || []).map(k => `<span class="chip cy">${esc(k)}</span>`).join("")}</div>
    ${ch.cue ? `<div class="pal-cue"><span class="pal-cue-tag">SAY IT ALOUD</span><b>${esc(ch.cue)}</b></div>` : ""}
    <div class="p-foot"><a class="btn-ghost" href="#/read/${ch.id}">Open chapter ${ch.id} ↗</a>
    <button class="solved-toggle" data-palstep="-1" ${i === 0 ? "disabled" : ""}>← Previous station</button>
    <button class="solved-toggle" data-palstep="1" ${i === fam.patterns.length - 1 ? "disabled" : ""}>Next station →</button></div>`;
}
function showStation(i, fam) {
  PAL.sel = Math.max(0, Math.min(fam.patterns.length - 1, i));
  const ch = fam.patterns[PAL.sel];
  PROG.palace[ch.id] = 1; saveProg();
  const st = $("#palace-stage"); if (st) st.innerHTML = palaceSVG(fam);
  const dt = $("#palace-detail"); if (dt) dt.innerHTML = palaceDetailHTML(ch, fam);
  const pr = $("#pal-progress"); if (pr) pr.textContent = `Visited ${palVisited(fam)}/${fam.patterns.length} stations`;
  bindPalaceInner(fam);
}
function viewPalace(fam) {
  const t = PALACE_THEMES[fam.id];
  if (PAL.part !== fam.id) { PAL.part = fam.id; PAL.sel = 0 }
  const ch = fam.patterns[PAL.sel];
  return `<div class="chapter" id="palace-root" data-part="${fam.id}">
    <div class="ch-kicker">MEMORY PALACE · PART ${fam.id} <a class="ch-partname" href="#/part/${fam.id}">${esc(fam.name)} ↗</a></div>
    <h1 class="ch-title">${esc(t.name)}</h1>
    <p class="ch-lede">${esc(t.intro)}</p>
    <div class="palace-story"><b>The story: ${esc(t.story || "")}</b><p>${esc(t.premise || "")}</p></div>
    <div class="pal-controls">
      <button data-palstep="-1">‹ Prev station</button>
      <button data-palstep="1" class="play">Walk me through →</button>
      <button id="pal-recall" class="${PAL.recall ? "on" : ""}">Recall mode: ${PAL.recall ? "ON (names hidden)" : "OFF"}</button>
      <span id="pal-progress" class="pal-progress">Visited ${palVisited(fam)}/${fam.patterns.length} stations</span>
    </div>
    <div id="palace-stage" class="pal-stage">${palaceSVG(fam)}</div>
    <div class="card pal-detail" id="palace-detail">${palaceDetailHTML(ch, fam)}</div>
    <p class="practice-lede">Hand-holding route: press <b>Walk me through</b> and follow the path station by station, saying each trigger sentence aloud. Then switch on <b>Recall mode</b> and name each station before revealing it. Green stations are ones you have stepped on. Finish the palace, then open the chapters themselves.</p>
  </div>`;
}
function bindPalaceInner(fam) {
  const root = $("#palace-root");
  if (!root) return;
  root.querySelectorAll("[data-station]").forEach(g => g.addEventListener("click", () => showStation(+g.dataset.station, fam)));
  root.querySelectorAll("[data-palstep]").forEach(b => b.addEventListener("click", () => {
    if (b.id === "pal-tour" || b.dataset.tour !== undefined) return;
    if (b.disabled) return;
    showStation(PAL.sel + (+b.dataset.palstep || 0), fam);
  }));
  const rv = root.querySelector("[data-reveal]");
  if (rv) rv.addEventListener("click", () => { const s = root.querySelector("[data-palname]"); if (s) s.hidden = false; rv.remove() });
}
function bindPalace() {
  const root = $("#palace-root");
  if (!root) return;
  const fam = DATA.atlas.families.find(f => f.id === root.dataset.part);
  bindPalaceInner(fam);
  const tourBtn = root.querySelector('[data-palstep="1"].play') || root.querySelector("[data-tour]");
  const startTour = () => {
    stopTour();
    PAL.timer = setInterval(() => {
      if (PAL.sel >= fam.patterns.length - 1) { stopTour(); return }
      showStation(PAL.sel + 1, fam);
    }, 4500);
  };
  const stopTour = () => { if (PAL.timer) { clearInterval(PAL.timer); PAL.timer = null } const b = $("#pal-tour-btn"); if (b) b.textContent = "Walk me through →" };
  // tag the play button (the data-palstep=1 in controls) as tour toggle
  const play = root.querySelector(".pal-controls [data-palstep='1']");
  if (play) {
    play.id = "pal-tour-btn"; play.dataset.tour = "1"; play.dataset.palstep = "";
    play.addEventListener("click", () => {
      if (PAL.timer) { stopTour() }
      else { play.textContent = "Pause tour"; if (PAL.sel >= fam.patterns.length - 1) showStation(0, fam); startTour() }
    });
  }
  const rc = $("#pal-recall");
  if (rc) rc.addEventListener("click", () => {
    PAL.recall = !PAL.recall;
    const y = window.scrollY; render(); window.scrollTo(0, y);
  });
}
/* ---------- bindings ---------- */
function bindPage() {
  $$("[data-nav]").forEach(el => el.addEventListener("click", () => nav(el.dataset.nav)));
  $$("[data-scroll]").forEach(el => el.addEventListener("click", e => {
    e.preventDefault();
    const t = document.getElementById(el.dataset.scroll);
    if (t) t.scrollIntoView({ behavior: "smooth" });
  }));
  $$("[data-read]").forEach(b => b.addEventListener("click", () => {
    const k = b.dataset.read;
    PROG.read[k] = PROG.read[k] ? 0 : 1;
    if (PROG.read[k]) { PROG.readDates[k] = Date.now(); if (PROG.stage[k] === undefined) PROG.stage[k] = 0; }
    saveProg();
    b.classList.toggle("on", !!PROG.read[k]);
    b.textContent = PROG.read[k] ? (k.startsWith("chap:") ? "✓ Chapter read" : "✓ Marked as read") : (k.startsWith("chap:") ? "Mark chapter read" : "Mark this chapter as read");
    markActive();
  }));
  $$("[data-solved]").forEach(b => { b.dataset.bound = "1"; b.addEventListener("click", () => {
    const k = b.dataset.solved;
    if (PROG.solved[k]) delete PROG.solved[k]; else PROG.solved[k] = 1;
    saveProg();
    const nowOn = isSolvedKey(k);
    b.classList.toggle("on", nowOn);
    b.textContent = nowOn ? "✓ Solved" : "Mark solved";
  }) });
  $$("[data-filter]").forEach(b => b.addEventListener("click", () => {
    practiceFilter = b.dataset.filter;
    const y = window.scrollY;
    render();
    window.scrollTo(0, y);
  }));
  $$("[data-review]").forEach(b => b.addEventListener("click", () => {
    const k = b.dataset.key;
    PROG.stage[k] = b.dataset.review === "got" ? Math.min(5, (PROG.stage[k] || 0) + 1) : 0;
    PROG.readDates[k] = Date.now();
    saveProg();
    render();
  }));
  const ax = $("#anki-export");
  if (ax) ax.addEventListener("click", exportAnki);
  const li = $("#lc-import-btn");
  if (li) li.addEventListener("click", () => {
    const raw = ($("#lc-import") || {}).value || "";
    const tokens = raw.split(/[\s,;]+/).map(s => s.trim()).filter(Boolean);
    const nums = tokens.filter(t => /^\d+$/.test(t));
    const slugs = tokens.filter(t => /^[a-z0-9][a-z0-9-]*$/.test(t) && !/^\d+$/.test(t));
    PROG.lcManual = [...new Set([...(PROG.lcManual || []), ...nums, ...slugs])];
    saveProg();
    const m = $("#lc-import-msg");
    if (m) m.textContent = `Imported ${nums.length + slugs.length} entries — ${PROBLEMS.filter(p => manualSolved(p)).length} book problems now marked solved.`;
    render();
  });
  const sb = $("#lc-sync-btn");
  if (sb) sb.addEventListener("click", async () => {
    sb.textContent = "Syncing\u2026"; sb.disabled = true;
    try {
      const res = await fetch("https://shrisheshpratik.github.io/grokking-study-book/leetcode-solved.json?t=" + Date.now(), { cache: "no-store" });
      if (!res.ok) throw new Error("http " + res.status);
      const v = await res.json();
      PROG.lcRemote = { numbers: v.numbers || [], slugs: v.slugs || [], ts: v.ts || null };
      saveProg();
    } catch (e) {}
    render();
  });
  bindQuiz();
  bindPalace();
  bindSolved();
  $$(".cb-copy").forEach(b => b.addEventListener("click", () => {
    const pre = b.closest(".codeblock").querySelector("pre");
    navigator.clipboard?.writeText(pre.innerText).then(() => { b.textContent = "copied ✓"; setTimeout(() => b.textContent = "copy", 1200); });
  }));
}
function buildOnpage() {
  const rail = $("#onpage");
  if (window._spyObs) { window._spyObs.disconnect(); window._spyObs = null }
  const heads = $$("#content h2[id]");
  document.body.classList.toggle("has-onpage", heads.length >= 2);
  if (!rail || heads.length < 2) return;
  rail.innerHTML = `<div class="op-title">On this page</div>` + heads.map(h =>
    `<a href="#${h.id}" data-scroll="${h.id}" data-spy="${h.id}">${esc(h.textContent.replace(/#$/, "").trim().replace(/^\d+\s*/, ""))}</a>`).join("");
  $$("[data-scroll]", rail).forEach(a => a.addEventListener("click", e => {
    e.preventDefault();
    document.getElementById(a.dataset.scroll)?.scrollIntoView({ behavior: "smooth" });
  }));
  const links = Object.fromEntries($$("[data-spy]", rail).map(a => [a.dataset.spy, a]));
  window._spyObs = new IntersectionObserver(entries => {
    for (const en of entries) {
      if (en.isIntersecting) {
        $$("#onpage a").forEach(a => a.classList.remove("active"));
        links[en.target.id]?.classList.add("active");
      }
    }
  }, { rootMargin: "-70px 0px -60% 0px" });
  heads.forEach(h => window._spyObs.observe(h));
}
/* ---------- long-page navigation: jump cluster, jump sheet, section hop ---------- */
let CUR_SEC = null;
function pageHeads() { return $$("#content h2[id]"); }
function curHead() {
  let cur = null;
  for (const h of pageHeads()) { if (h.getBoundingClientRect().top <= 110) cur = h; else break; }
  return cur;
}
function hopSection(dir) {
  const heads = pageHeads();
  if (!heads.length) return;
  const i = heads.indexOf(curHead());
  if (dir > 0) {
    const t = heads[i + 1];
    if (t) t.scrollIntoView({ behavior: "smooth" });
    else window.scrollTo({ top: document.documentElement.scrollHeight, behavior: "smooth" });
  } else if (i <= 0) window.scrollTo({ top: 0, behavior: "smooth" });
  else heads[i - 1].scrollIntoView({ behavior: "smooth" });
}
function jumpTo(id) {
  if (id === "__top") window.scrollTo({ top: 0, behavior: "smooth" });
  else if (id === "__bottom") window.scrollTo({ top: document.documentElement.scrollHeight, behavior: "smooth" });
  else document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
}
function jumpSheetHTML() {
  const heads = pageHeads();
  const rows = [`<button class="js-item js-end" data-jump="__top" type="button">↑&nbsp; Top of page</button>`]
    .concat(heads.map(h => `<button class="js-item ${h.id === CUR_SEC ? "active" : ""}" data-jump="${h.id}" type="button">${esc(h.textContent.replace(/#$/, "").trim().replace(/^\d+\s*/, ""))}</button>`))
    .concat([`<button class="js-item js-end" data-jump="__bottom" type="button">↓&nbsp; Bottom of page</button>`]);
  return `<div class="js-head"><b>Jump to</b><span class="js-kbd">Alt ↑/↓ hop · Esc close</span></div>` + rows.join("");
}
function openJump() {
  const s = $("#jump-sheet");
  s.innerHTML = jumpSheetHTML();
  s.classList.add("open");
  $$(".js-item", s).forEach(b => b.addEventListener("click", () => { jumpTo(b.dataset.jump); closeJump(); }));
  s.querySelector(".js-item.active")?.scrollIntoView({ block: "nearest" });
}
function closeJump() { $("#jump-sheet")?.classList.remove("open"); }
function updateFloatnav(y) {
  const fn = $("#floatnav");
  if (!fn) return;
  const cur = curHead();
  CUR_SEC = cur ? cur.id : null;
  const lbl = $("#fn-sec");
  if (lbl) lbl.textContent = cur ? cur.textContent.replace(/#$/, "").trim().replace(/^\d+\s*/, "") : "Jump to section";
  fn.classList.toggle("show", y > 480);
}
function bindFloatnav() {
  $("#fn-jump")?.addEventListener("click", () => {
    $("#jump-sheet").classList.contains("open") ? closeJump() : openJump();
  });
  $("#fn-top")?.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  document.addEventListener("click", e => {
    if ($("#jump-sheet").classList.contains("open") && !e.target.closest("#jump-sheet") && !e.target.closest("#fn-jump")) closeJump();
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") closeJump();
    if (e.altKey && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
      e.preventDefault();
      hopSection(e.key === "ArrowDown" ? 1 : -1);
    }
  });
}
function bindSolved() {
  $$("[data-solved]").forEach(b => {
    if (b.dataset.bound) return;
    b.dataset.bound = "1";
    b.addEventListener("click", () => {
      const k = b.dataset.solved;
      if (PROG.solved[k]) delete PROG.solved[k]; else PROG.solved[k] = 1;
      saveProg();
      b.classList.toggle("on", !!PROG.solved[k]);
      b.textContent = PROG.solved[k] ? "✓ Solved" : "Mark solved";
    });
  });
}

/* ---------- search ---------- */
let searchSel = 0;
function openSearch() { $("#topbar").classList.remove("tb-hidden"); $("#search-overlay").classList.add("open"); $("#search-input").value = ""; $("#search-input").focus(); runSearch(""); }
function closeSearch() { $("#search-overlay").classList.remove("open"); }
function pickSearch(el) {
  closeSearch();
  const pk = el.dataset.pk || null;
  if (pk) { practiceFilter = "all"; PENDING_PROB = pk; PENDING_CORE = false; }
  if (el.dataset.r === route()) render(); else nav(el.dataset.r);
}
function runSearch(q) {
  q = q.trim().toLowerCase();
  const res = q ? DATA.search.filter(e => (e.t + " " + (e.x || "")).toLowerCase().includes(q)).slice(0, 30) : DATA.search.slice(0, 12);
  searchSel = 0;
  $("#search-results").innerHTML = res.length ? res.map((e, i) =>
    `<div class="sr-item ${i === 0 ? "sel" : ""}" data-r="${e.r}" data-pk="${esc(e.pk || "")}"><span class="sr-type">${esc(e.k)}</span><span class="sr-title">${esc(e.t)}</span><span class="sr-ctx">${esc(e.c || "")}</span></div>`).join("")
    : `<div class="sr-empty">No matches.</div>`;
  $$(".sr-item").forEach(el => el.addEventListener("click", () => pickSearch(el)));
}
document.addEventListener("keydown", e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); $("#search-overlay").classList.contains("open") ? closeSearch() : openSearch(); }
  if (e.key === "Escape") closeSearch();
  if ($("#search-overlay").classList.contains("open")) {
    const items = $$(".sr-item");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      searchSel = (searchSel + (e.key === "ArrowDown" ? 1 : -1) + items.length) % Math.max(1, items.length);
      items.forEach((el, i) => el.classList.toggle("sel", i === searchSel));
      items[searchSel]?.scrollIntoView({ block: "nearest" });
    }
    if (e.key === "Enter" && items[searchSel]) { pickSearch(items[searchSel]); }
    return;
  }
  // book page turning
  const r = route();
  if (r.startsWith("/read/") && !e.ctrlKey && !e.metaKey && !e.altKey && document.activeElement.tagName !== "INPUT") {
    const idx = CHAPTERS.findIndex(c => c.id === r.slice(6));
    if (e.key === "ArrowRight" && CHAPTERS[idx + 1]) nav("/read/" + CHAPTERS[idx + 1].id);
    if (e.key === "ArrowLeft" && CHAPTERS[idx - 1]) nav("/read/" + CHAPTERS[idx - 1].id);
  }
});

/* ---------- in-app update check (Android APK builds only) ---------- */
const APP_VERSION_CODE = 23;
const APP_VERSION_NAME = "2.12";
async function installUpdate(url) {
  const bar = document.querySelector(".app-update");
  const setStatus = t => { const s = bar && bar.querySelector(".upd-status"); if (s) s.textContent = t; };
  setStatus("Downloading update\u2026");
  try {
    const p = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.ApkInstaller;
    if (p && p.downloadAndInstall) {
      await p.downloadAndInstall({ url });
      setStatus("Downloaded \u2014 confirm Install in the system prompt.");
      return;
    }
  } catch (e) {
    const msg = String((e && e.message) || e);
    if (msg.includes("permission")) {
      setStatus("One-time permission needed: allow \u201cInstall unknown apps\u201d for this app in Settings (just opened), then tap Download & install again.");
      return;
    }
    setStatus("Install could not start (" + msg + "). Opening direct download\u2026");
    window.open(url, "_blank");
    return;
  }
  window.open(url, "_blank");
}
async function checkForUpdate() {
  try {
    if (!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform())) return;
    document.body.classList.add("native-app");
    const pill = document.querySelector(".ver-pill");
    if (pill) pill.textContent = "APP v" + APP_VERSION_NAME;
    try {
      const SB = window.Capacitor.Plugins && window.Capacitor.Plugins.StatusBar;
      if (SB) {
        const light = (window.Capacitor.StatusBarStyle && window.Capacitor.StatusBarStyle.Light) || "LIGHT";
        if (SB.setStyle) await SB.setStyle({ style: light });
        if (SB.setBackgroundColor) await SB.setBackgroundColor({ color: "#0a0c12" });
      }
    } catch (e) {}
    const res = await fetch("https://shrisheshpratik.github.io/grokking-study-book/version.json?t=" + Date.now(), { cache: "no-store" });
    if (!res.ok) return;
    const v = await res.json();
    if (!v || !v.apkUrl) return;
    if (!(v.versionCode > APP_VERSION_CODE)) {
      if (pill) { pill.textContent = "APP v" + APP_VERSION_NAME + " \u00b7 LATEST"; pill.classList.add("ver-ok"); }
      return;
    }
    if (PROG.dismissedUpdate && PROG.dismissedUpdate >= v.versionCode) return;
    const bar = document.createElement("div");
    bar.className = "app-update";
    bar.innerHTML = `<span><b>Update available:</b> v${v.versionName || ""}${v.notes ? " \u2014 " + v.notes : ""} <span class="upd-status"></span></span><button type="button" class="upd-btn">Download & install</button><button type="button" class="upd-x" aria-label="Dismiss">\u00d7</button>`;
    bar.querySelector(".upd-btn").addEventListener("click", () => { bar.remove(); installUpdate(v.apkUrl); });
    bar.querySelector(".upd-x").addEventListener("click", () => { PROG.dismissedUpdate = v.versionCode; saveProg(); bar.remove(); });
    document.body.appendChild(bar);
    try {
      const LN = window.Capacitor.Plugins && window.Capacitor.Plugins.LocalNotifications;
      if (LN) {
        await LN.requestPermissions();
        LN.addListener("localNotificationActionPerformed", e => { const u = e.notification && e.notification.extra && e.notification.extra.url; if (u) installUpdate(u); });
        await LN.schedule({ notifications: [{ id: 42, title: "Grokking DSA update available", body: "Version " + (v.versionName || "") + " is ready. Tap to download and install.", schedule: { at: new Date(Date.now() + 1500) }, extra: { url: v.apkUrl } }] });
      }
    } catch (e) {}
  } catch (e) {}
}

/* ---------- boot ---------- */
buildNav();
$("#search-btn").addEventListener("click", openSearch);
$("#search-overlay").addEventListener("click", e => { if (e.target.id === "search-overlay") closeSearch(); });
$("#search-input").addEventListener("input", e => runSearch(e.target.value));
$("#menu-btn").addEventListener("click", () => document.body.classList.toggle("nav-open"));
const _ms = $("#mnav-search");
if (_ms) _ms.addEventListener("click", openSearch);
bindFloatnav();
const _rp = $("#read-progress");
const _tb = $("#topbar");
let _lastY = 0, _tbTick = false;
function _tbUpdate() {
  _tbTick = false;
  const h = document.documentElement;
  const y = h.scrollTop;
  const max = h.scrollHeight - h.clientHeight;
  if (_rp) _rp.style.width = (max > 0 ? (y / max * 100) : 0) + "%";
  SCROLL_MEM[route()] = y;
  updateFloatnav(y);
  if (_tb) {
    _tb.classList.toggle("tb-scrolled", y > 8);
    const dy = y - _lastY;
    const forceShow = y < 72 || document.body.classList.contains("nav-open") || $("#search-overlay").classList.contains("open");
    if (forceShow) _tb.classList.remove("tb-hidden");
    else if (dy > 6) _tb.classList.add("tb-hidden");      // scrolling down: get out of the way
    else if (dy < -6) _tb.classList.remove("tb-hidden");  // scrolling up: come back
  }
  _lastY = y;
}
addEventListener("scroll", () => { if (!_tbTick) { _tbTick = true; requestAnimationFrame(_tbUpdate); } }, { passive: true });
checkForUpdate();
render();
