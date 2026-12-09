/* ============ Grokking Study Book — client engine (book edition) ============ */
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* ---------- progress ---------- */
const PKEY = "gsb-progress-v2";
let PROG = { read: {}, solved: {} };
try { PROG = Object.assign(PROG, JSON.parse(localStorage.getItem(PKEY) || "{}")); } catch {}
const saveProg = () => { try { localStorage.setItem(PKEY, JSON.stringify(PROG)); } catch {} updateProgressPill(); };

/* ---------- book structure ---------- */
const CHAPTERS = DATA.atlas.families.flatMap(f => f.patterns.map(p => ({ ...p, part: f.id, partName: f.name })));
const CH_BY_ID = Object.fromEntries(CHAPTERS.map(c => [c.id, c]));
const PROBLEMS = DATA.modules.flatMap(m => (m.problems || []).map(p => ({ ...p, mod: m.id, modNum: m.num, modTitle: m.title })));
const problemsFor = id => PROBLEMS.filter(p => (p.atlas || []).includes(id));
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
function nav(r) { location.hash = "#" + r; }
window.addEventListener("hashchange", () => render());

/* ---------- sidebar ---------- */
function buildNav() {
  const g = [];
  g.push(group("The Book", [item("/", "✦", "Cover & Contents"), item("/plan", "➤", "How to read / Study plan")]));
  g.push(group("Front matter", DATA.foundations.map(f => item("/foundations/" + f.id, "§", f.title))));
  for (const f of DATA.atlas.families) {
    g.push(group("Part " + f.id + " · " + f.name.split(" ")[0], f.patterns.map((p, i) =>
      item("/read/" + p.id, f.id + (i + 1), p.name))));
  }
  g.push(group("Course companion", DATA.modules.map(m => item("/module/" + m.id, String(m.num).padStart(2, "0"), m.title))));
  $("#nav").innerHTML = g.join("");
  $$(".nav-group > .nav-head").forEach(h => h.addEventListener("click", () => h.parentElement.classList.toggle("collapsed")));
  $$(".nav-item").forEach(a => a.addEventListener("click", e => { e.preventDefault(); nav(a.dataset.r); document.body.classList.remove("nav-open"); }));
  // collapse all parts except the active one
  const r = route();
  $$(".nav-group").forEach(gr => {
    const head = $(".nav-head", gr).textContent;
    const active = $$("#nav .nav-item", gr).some(a => a.dataset.r === r);
    if (/^Part /.test(head) && !active) gr.classList.add("collapsed");
  });
}
const group = (name, items) =>
  `<div class="nav-group"><button class="nav-head">${esc(name)}<span class="chev">▼</span></button><div class="nav-items">${items.join("")}</div></div>`;
const item = (r, n, t) => `<a class="nav-item" data-r="${r}" href="#${r}"><span class="n">${esc(n)}</span><span class="t">${esc(t)}</span><span class="done-dot" hidden></span></a>`;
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
}
function updateProgressPill() {
  const read = CHAPTERS.filter(c => PROG.read["chap:" + c.id]).length;
  const solved = Object.keys(PROG.solved).length;
  const pct = Math.round(read / CHAPTERS.length * 100);
  $("#progress-pill").innerHTML = `<span>${read}/${CHAPTERS.length} chapters</span><span class="bar"><i style="width:${pct}%"></i></span><span>${solved} solved</span>`;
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
      <button data-a="prev">‹ Prev</button><button data-a="play" class="play">▶ Play</button>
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
    const stop = () => { if (st.timer) { clearInterval(st.timer); st.timer = null; } const b = $('[data-a=play]', el); if (b) b.textContent = "▶ Play"; };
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
          b.textContent = "❚❚ Pause";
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
  const head = `<svg viewBox="0 0 ${W} ${spec.height || 200}" xmlns="http://www.w3.org/2000/svg"><defs><marker id="varrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#22d3ee"/></marker></defs>`;
  const end = "</svg>";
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
  for (const [name, at] of Object.entries(f.marks || {})) {
    const x = x0 + at * cw + cw / 2;
    const col = name === "L" || name === "left" || name === "i" || name === "slow" ? "#22d3ee" : name === "R" || name === "right" || name === "j" || name === "fast" ? "#a78bfa" : "#fbbf24";
    s += `<text x="${x}" y="${y - 26}" class="ptr" fill="${col}">${esc(name)}</text>`;
    s += `<path d="M${x},${y - 20} L${x},${y - 6}" class="ptrarrow" stroke="${col}"/>`;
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
      const ra = (a.r || 20) + 2, rb = (b.r || 20) + 4;
      s += `<path d="M${a.x + dx / len * ra},${a.y + dy / len * ra} L${b.x - dx / len * rb},${b.y - dy / len * rb}" class="${cls}"/>`;
    }
  });
  (f.nodes || []).forEach(nd => {
    const r = nd.r || 20;
    const cls = nd.s === "hl" ? "node hl" : nd.s === "ok" ? "node ok" : nd.s === "bad" ? "node bad" : nd.s === "dim" ? "node dim" : "node";
    s += `<circle cx="${nd.x}" cy="${nd.y}" r="${r}" class="${cls}"/>`;
    s += `<text x="${nd.x}" y="${nd.y}" class="nodetxt">${esc(nd.v)}</text>`;
    if (nd.lbl) s += `<text x="${nd.x}" y="${nd.y - r - 8}" class="lbl ${nd.lc || ""}" text-anchor="middle">${esc(nd.lbl)}</text>`;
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
    s += `<rect x="${x + 1.5}" y="${y + 1.5}" width="${cs - 3}" height="${cs - 3}" rx="6" class="${cls}"/>`;
    s += `<text x="${x + cs / 2}" y="${y + cs / 2}" class="celltxt" style="font-size:${Math.min(14, cs * .38)}px">${esc(v)}</text>`;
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
    s += `<rect x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${ch - 2}" rx="5" class="${cls}"/>`;
    s += `<text x="${x + cw / 2}" y="${y + ch / 2}" class="celltxt" style="font-size:12.5px">${esc(v)}</text>`;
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
  let html = "", crumb = "";
  if (r === "/" || r === "") { html = viewCover(); crumb = "Cover & Contents"; }
  else if (r === "/plan") { html = viewPlan(); crumb = "How to read"; }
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
  markActive();
  updateProgressPill();
  window.scrollTo({ top: 0 });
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
  const filtered = practiceFilter === "all" ? probs : probs.filter(p => (p.difficulty || "").toLowerCase() === practiceFilter);
  const read = PROG.read["chap:" + ch.id];
  let n = 0;
  const H = (t, extra, id) => `<h2 class="ch-h"${id ? ` id="${id}"` : ""}><span class="hnum">${++n}</span>${t}${extra || ""}</h2>`;
  const hasEx = (ch.examples || []).length > 0;
  const hasTraps = mod && (mod.pitfalls || []).length;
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
      <a href="#idea" data-scroll="idea">1 · The idea</a><a href="#recognition" data-scroll="recognition">2 · Recognition</a><a href="#depth" data-scroll="depth">3 · In depth</a>
      ${hasEx ? `<a href="#examples" data-scroll="examples">4 · Worked examples</a>` : ""}
      ${hasTraps ? `<a href="#traps" data-scroll="traps">${hasEx ? 5 : 4} · Traps</a>` : ""}
      <a href="#practice" data-scroll="practice">${4 + (hasEx ? 1 : 0) + (hasTraps ? 1 : 0)} · Practice (${probs.length})</a>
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
    ${probs.length ? `<p class="practice-lede">These are exactly the ${probs.length} course questions tagged with this pattern. Read the concepts above first. Open a problem in your course — or on LeetCode where a twin exists (linked on each card) — attempt it, and reveal hints here only when stuck. Mark solved when done.</p>` : `<p class="practice-lede">This is an <b>awareness pattern</b>: the course has no direct problem for it, which is itself useful knowledge — interviews expect recognition and the reduction, not a from-scratch implementation. Practice with the worked examples above, then try the related chapters: ${({"H16": ["H2", "H8", "C4"], "F5": ["F6", "C4"]}[ch.id] || []).map(r => `<a href="#/read/${r}">chapter ${r}</a>`).join(", ")}.</p>`}
    ${probs.length ? `<div class="chips filter">
      ${["all", "easy", "medium", "hard"].map(d => `<button class="chip ${practiceFilter === d ? "cy" : ""}" data-filter="${d}">${d === "all" ? "All (" + probs.length + ")" : d[0].toUpperCase() + d.slice(1) + " (" + probs.filter(p => (p.difficulty || "").toLowerCase() === d).length + ")"}</button>`).join("")}
    </div>` : ""}
    <div id="practice-list">${filtered.map((p, i) => problemCard(ch, p, i)).join("") || '<p class="page-sub">No problems at this difficulty.</p>'}</div>

    <div class="ch-nav">
      ${prev ? `<a href="#/read/${prev.id}">← Previous chapter<b>${esc(prev.id + " · " + prev.name)}</b></a>` : "<span></span>"}
      ${next ? `<a class="next" href="#/read/${next.id}">Next chapter →<b>${esc(next.id + " · " + next.name)}</b></a>` : `<a class="next" href="#/">Back to contents<b>Cover</b></a>`}
    </div>
  </div>`;
}

function problemCard(ctx, p, i) {
  const key = (p.mod || ctx.mod || ctx.id) + ":" + (p.name || i);
  const on = PROG.solved[key];
  const tags = ctx.num ? (p.atlas || []).map(a => `<a class="chip cy" href="#/read/${a}">chapter ${a} ↗</a>`).join("") : "";
  return `<div class="card problem">
    <div class="p-head"><h4>${esc(p.name)}</h4>${p.difficulty ? `<span class="diff ${p.difficulty.toLowerCase()}">${esc(p.difficulty)}</span>` : ""}</div>
    <div class="ask">${p.ask || ""}</div>
    <div class="chips">${tags}${(p.concepts || []).map(c => `<span class="chip">${esc(c)}</span>`).join("")}</div>
    <div class="hints">${(p.hints || []).map((h, j) => `<details><summary>Hint ${j + 1}</summary><div class="h-body">${h}</div></details>`).join("")}
    ${p.pitfall ? `<details><summary>Trap to avoid</summary><div class="h-body">${p.pitfall}</div></details>` : ""}</div>
    <div class="p-foot">${p.url ? `<a href="${esc(p.url)}" target="_blank">Open in course ↗</a>` : ""}
      ${p.lc ? `<a class="chip" href="${esc(p.lc.url)}" target="_blank" title="${esc("LeetCode #" + p.lc.n + " · " + p.lc.title)}">LeetCode #${esc(p.lc.n)}${p.lc.paid ? " · Premium" : ""} ↗</a>` : ""}
      <button class="solved-toggle ${on ? "on" : ""}" data-solved="${esc(key)}">${on ? "✓ Solved" : "Mark solved"}</button></div>
  </div>`;
}

function viewPlan() { return `<div class="chapter"><h1 class="ch-title">How to read this book</h1><p class="ch-lede">${DATA.plan.intro || ""}</p>` + (DATA.plan.phases || []).map((p, i) => `<div class="phase"><div class="pnum">${i + 1}</div><div class="pbody"><h4>${esc(p.title)}</h4><p>${p.html || ""}</p><div class="chips">${(p.items || []).map(x => `<a class="chip cy" href="#${x.r}">${esc(x.t)}</a>`).join("")}</div></div></div>`).join("") + `<h2 class="sec">Recognition meta-rules</h2>${DATA.metaRulesHtml || ""}</div>`; }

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
    PROG.read[k] = PROG.read[k] ? 0 : 1; saveProg();
    b.classList.toggle("on", !!PROG.read[k]);
    b.textContent = PROG.read[k] ? (k.startsWith("chap:") ? "✓ Chapter read" : "✓ Marked as read") : (k.startsWith("chap:") ? "Mark chapter read" : "Mark this chapter as read");
    markActive();
  }));
  $$("[data-solved]").forEach(b => b.addEventListener("click", () => {
    const k = b.dataset.solved;
    if (PROG.solved[k]) delete PROG.solved[k]; else PROG.solved[k] = 1;
    saveProg();
    b.classList.toggle("on", !!PROG.solved[k]);
    b.textContent = PROG.solved[k] ? "✓ Solved" : "Mark solved";
  }));
  $$("[data-filter]").forEach(b => b.addEventListener("click", () => {
    practiceFilter = b.dataset.filter;
    const r = route();
    if (r.startsWith("/read/")) {
      const ch = CH_BY_ID[r.slice(6)];
      const probs = problemsFor(ch.id);
      const filtered = practiceFilter === "all" ? probs : probs.filter(p => (p.difficulty || "").toLowerCase() === practiceFilter);
      $("#practice-list").innerHTML = filtered.map((p, i) => problemCard(ch, p, i)).join("") || '<p class="page-sub">No problems at this difficulty.</p>';
      $$("[data-filter]").forEach(x => x.classList.toggle("cy", x.dataset.filter === practiceFilter));
      bindSolved();
    }
  }));
  bindSolved();
  $$(".cb-copy").forEach(b => b.addEventListener("click", () => {
    const pre = b.closest(".codeblock").querySelector("pre");
    navigator.clipboard?.writeText(pre.innerText).then(() => { b.textContent = "copied ✓"; setTimeout(() => b.textContent = "copy", 1200); });
  }));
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
function openSearch() { $("#search-overlay").classList.add("open"); $("#search-input").value = ""; $("#search-input").focus(); runSearch(""); }
function closeSearch() { $("#search-overlay").classList.remove("open"); }
function runSearch(q) {
  q = q.trim().toLowerCase();
  const res = q ? DATA.search.filter(e => (e.t + " " + (e.x || "")).toLowerCase().includes(q)).slice(0, 30) : DATA.search.slice(0, 12);
  searchSel = 0;
  $("#search-results").innerHTML = res.length ? res.map((e, i) =>
    `<div class="sr-item ${i === 0 ? "sel" : ""}" data-r="${e.r}"><span class="sr-type">${esc(e.k)}</span><span class="sr-title">${esc(e.t)}</span><span class="sr-ctx">${esc(e.c || "")}</span></div>`).join("")
    : `<div class="sr-empty">No matches.</div>`;
  $$(".sr-item").forEach(el => el.addEventListener("click", () => { closeSearch(); nav(el.dataset.r); }));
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
    if (e.key === "Enter" && items[searchSel]) { closeSearch(); nav(items[searchSel].dataset.r); }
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

/* ---------- boot ---------- */
buildNav();
$("#search-btn").addEventListener("click", openSearch);
$("#search-overlay").addEventListener("click", e => { if (e.target.id === "search-overlay") closeSearch(); });
$("#search-input").addEventListener("input", e => runSearch(e.target.value));
$("#menu-btn").addEventListener("click", () => document.body.classList.toggle("nav-open"));
const _rp = $("#read-progress");
addEventListener("scroll", () => {
  const h = document.documentElement;
  const max = h.scrollHeight - h.clientHeight;
  if (_rp) _rp.style.width = (max > 0 ? (h.scrollTop / max * 100) : 0) + "%";
}, { passive: true });
render();