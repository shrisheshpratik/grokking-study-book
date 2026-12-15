// Build the single-file study book: content JSON -> site/index.html
// Usage: node scripts/build.mjs   (from C:\Shri\Temp\grokking-study)
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from "node:fs"
import { join, dirname } from "node:path"
import { fileURLToPath } from "node:url"

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..")
const read = p => JSON.parse(readFileSync(join(ROOT, p), "utf8"))
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

/* ---------------- Python syntax highlighter ---------------- */
const KW = /\b(?:def|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|class|import|from|as|with|try|except|finally|raise|lambda|yield|global|nonlocal|pass|break|continue|assert|del|async|await|match|case)\b/;
const BI = /\b(?:len|range|enumerate|zip|map|filter|sorted|sum|min|max|abs|int|str|float|list|dict|set|tuple|print|isinstance|super|any|all|reversed|heapq|heappush|heappop|heapify|nlargest|nsmallest|deque|defaultdict|Counter|OrderedDict|bisect|bisect_left|bisect_right|insort|inf|gcd|lru_cache|cache|next|iter|ord|chr|bin|hex|divmod|pow|round|format|input|open|type|id|hash|callable|getattr|setattr|hasattr|staticmethod|classmethod|property)\b/;
const TOKEN = new RegExp([
  "(?<com>#[^\\n]*)",
  "(?<str>\"\"\"[\\s\\S]*?\"\"\"|'''[\\s\\S]*?'''|\"(?:\\\\.|[^\"\\\\\\n])*\"|'(?:\\\\.|[^'\\\\\\n])*')",
  "(?<dec>@[A-Za-z_][\\w.]*)",
  "(?<kw>" + KW.source + ")",
  "(?<bi>" + BI.source + ")",
  "(?<num>\\b\\d+(?:\\.\\d+)?\\b)",
  "(?<fn>[A-Za-z_][\\w]*(?=\\s*\\())",
].join("|"), "g");
function highlight(src) {
  let out = "", last = 0;
  for (const m of src.matchAll(TOKEN)) {
    out += esc(src.slice(last, m.index));
    const g = m.groups;
    const cls = g.com ? "tok-com" : g.str ? "tok-str" : g.dec ? "tok-dec" : g.kw ? "tok-kw" : g.bi ? "tok-bi" : g.num ? "tok-num" : "tok-fn";
    out += `<span class="${cls}">${esc(m[0])}</span>`;
    last = m.index + m[0].length;
  }
  out += esc(src.slice(last));
  return out;
}
const codeObj = c => c ? { title: c.title || "", lang: c.lang || "python", html: highlight(c.src || "") } : null;

/* ---------------- minimal markdown ---------------- */
function inline(s) {
  s = esc(s);
  s = s.replace(/`([^`]+)`/g, (_, c) => `<code class="inline">${c}</code>`);
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/(^|[\s(])\*([^*\n]+)\*/g, "$1<em>$2</em>");
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, t, u) => /^https?:|^#/.test(u) ? `<a href="${u}"${u.startsWith("http") ? ' target="_blank"' : ""}>${t}</a>` : t);
  return s;
}
function md(src) {
  if (!src) return "";
  const lines = String(src).replace(/\r\n/g, "\n").split("\n");
  let out = [], i = 0, para = [];
  const flush = () => { if (para.length) { out.push(`<p>${inline(para.join(" "))}</p>`); para = []; } };
  while (i < lines.length) {
    const L = lines[i];
    if (/^```/.test(L)) {
      flush();
      const lang = L.slice(3).trim() || "python";
      const buf = [];
      i++;
      while (i < lines.length && !/^```/.test(lines[i])) buf.push(lines[i++]);
      i++;
      out.push(`<div class="codeblock"><div class="cb-head"><span class="cb-lang">${esc(lang.toUpperCase())}</span><span class="cb-title"></span><button class="cb-copy">copy</button></div><pre>${highlight(buf.join("\n"))}</pre></div>`);
      continue;
    }
    if (/^:::(idea|warn|trap|tip)/.test(L)) {
      flush();
      const kind = L.match(/^:::(\w+)/)[1];
      const title = L.replace(/^:::\w+\s*/, "").trim();
      const buf = [];
      i++;
      while (i < lines.length && !/^:::\s*$/.test(lines[i])) buf.push(lines[i++]);
      i++;
      const ico = { idea: "💡", warn: "⚠️", trap: "🪤", tip: "✅" }[kind];
      out.push(`<div class="callout ${kind}"><span class="ico">${ico}</span><div class="body"><b>${esc(title || kind)}</b>${md(buf.join("\n"))}</div></div>`);
      continue;
    }
    if (/^###\s+/.test(L)) { flush(); out.push(`<h3 class="sub" id="${slug(L.replace(/^###\s+/, ""))}">${inline(L.replace(/^###\s+/, ""))}</h3>`); i++; continue; }
    if (/^>\s?/.test(L)) {
      flush();
      const buf = [];
      while (i < lines.length && /^>\s?/.test(lines[i])) buf.push(lines[i++].replace(/^>\s?/, ""));
      out.push(`<blockquote>${md(buf.join("\n"))}</blockquote>`);
      continue;
    }
    if (/^\|/.test(L)) {
      flush();
      const rows = [];
      while (i < lines.length && /^\|/.test(lines[i])) { rows.push(lines[i++]); }
      const cells = r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim());
      const head = cells(rows[0]);
      const body = rows.slice(rows[1] && /^[\s|:-]+$/.test(rows[1]) ? 2 : 1);
      out.push(`<table class="md"><tr>${head.map(c => `<th>${inline(c)}</th>`).join("")}</tr>${body.map(r => `<tr>${cells(r).map(c => `<td>${inline(c)}</td>`).join("")}</tr>`).join("")}</table>`);
      continue;
    }
    if (/^\s*[-*]\s+/.test(L)) {
      flush();
      const items = [];
      while (i < lines.length && /^\s*[-*]\s+/.test(lines[i])) {
        const indent = lines[i].match(/^\s*/)[0].length;
        items.push({ indent, text: lines[i].replace(/^\s*[-*]\s+/, "") });
        i++;
      }
      out.push(listHTML(items));
      continue;
    }
    if (/^\s*\d+[.)]\s+/.test(L)) {
      flush();
      const items = [];
      while (i < lines.length && /^\s*\d+[.)]\s+/.test(lines[i])) { items.push(lines[i].replace(/^\s*\d+[.)]\s+/, "")); i++; }
      out.push(`<ol>${items.map(t => `<li>${inline(t)}</li>`).join("")}</ol>`);
      continue;
    }
    if (/^\s*$/.test(L)) { flush(); i++; continue; }
    if (/^---+\s*$/.test(L)) { flush(); out.push("<hr>"); i++; continue; }
    para.push(L.trim()); i++;
  }
  flush();
  return out.join("\n");
}
function listHTML(items) {
  // two-level nesting by indent
  let html = "<ul>", open = false;
  for (const it of items) {
    if (it.indent >= 2) {
      if (!open) { html += "<ul>"; open = true; }
      html += `<li>${inline(it.text)}</li>`;
    } else {
      if (open) { html += "</ul>"; open = false; }
      html += `<li>${inline(it.text)}</li>`;
    }
  }
  if (open) html += "</ul>";
  return html + "</ul>";
}
const slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

/* ---------------- load content ---------------- */
const foundations = existsSync(join(ROOT, "content/foundations.json")) ? read("content/foundations.json") : [];
const atlas = existsSync(join(ROOT, "content/atlas.json")) ? read("content/atlas.json") : { families: [] };
const atlasDir = join(ROOT, "content/atlas");
if (existsSync(atlasDir)) {
  const fams = readdirSync(atlasDir).filter(f => f.endsWith(".json")).sort()
    .map(f => JSON.parse(readFileSync(join(atlasDir, f), "utf8")));
  atlas.families = [...atlas.families, ...fams].sort((a, b) => a.id.localeCompare(b.id));
}
const plan = existsSync(join(ROOT, "content/plan.json")) ? read("content/plan.json") : { intro: "", phases: [] };
const meta = existsSync(join(ROOT, "content/meta.json")) ? read("content/meta.json") : { rules: [] };
const modDir = join(ROOT, "content/modules")
const modules = existsSync(modDir) ? readdirSync(modDir).filter(f => f.endsWith(".json")).sort().map(f => JSON.parse(readFileSync(join(modDir, f), "utf8"))) : [];
const probDir = join(ROOT, "content/problems");
if (existsSync(probDir)) {
  for (const m of modules) {
    const pf = join(probDir, String(m.num).padStart(2, "0") + ".json");
    if (existsSync(pf)) m.problems = JSON.parse(readFileSync(pf, "utf8"));
  }
}
const extrasPath = join(ROOT, "content/problems-extra.json");
if (existsSync(extrasPath)) {
  for (const ex of JSON.parse(readFileSync(extrasPath, "utf8"))) {
    const m = modules.find(x => x.num === Number(ex.moduleNum));
    if (m) (m.problems = m.problems || []).push(ex);
  }
}

/* ---------------- transform ---------------- */
const search = [];
const S = (t, k, r, c, x, pk) => search.push({ t, k, r, c: c || "", x: x || "", ...(pk ? { pk } : {}) });

for (const f of foundations) {
  f.sections = (f.sections || []).map(s => ({ h: s.h, html: md(s.md), viz: s.viz || null, code: codeObj(s.code) }));
  S(f.title, "GUIDE", "/foundations/" + f.id, "Foundations");
  for (const s of f.sections || []) if (s.h) S(s.h, "GUIDE", "/foundations/" + f.id, f.title);
}
for (const fam of atlas.families) {
  S(fam.id + " · " + fam.name, "FAMILY", "/part/" + fam.id, "Atlas");
  for (const p of fam.patterns) {
    p.html = md(p.md);
    p.template = codeObj(p.template);
    p.examples = (p.examples || []).map(e => ({ ...e, codeHtml: e.code ? highlight(e.code) : null }));
    S(p.id + " " + p.name, "PATTERN", "/read/" + p.id, fam.id, p.trigger);
  }
}
const lcMap = existsSync(join(ROOT, "content/leetcode-map.json")) ? read("content/leetcode-map.json") : {};
const PAT_NAME = {};
for (const fam of atlas.families) for (const p of fam.patterns) PAT_NAME[p.id] = p.name;
const striverVids = existsSync(join(ROOT, "content/striver-videos.json")) ? read("content/striver-videos.json") : [];
const vidBySlug = new Map(), vidByTitle = new Map();
for (const v of striverVids) {
  if (!v.videoUrl) continue;
  if (v.lcSlug) vidBySlug.set(v.lcSlug, v.videoUrl);
  vidByTitle.set(String(v.title).toLowerCase().replace(/[^a-z0-9]/g, ""), v.videoUrl);
}
const normT = s => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");
const ladderMap = existsSync(join(ROOT, "content/ladder-map.json")) ? read("content/ladder-map.json") : {};
for (const m of modules) {
  m.sections = (m.sections || []).map(s => ({ h: s.h, html: md(s.md), viz: s.viz || null, code: codeObj(s.code) }));
  m.template = codeObj(m.template);
  m.pitfalls = (m.pitfalls || []).map(md);
  S(m.title, "MODULE", "/module/" + m.id, "Module " + m.num, m.tagline);
  for (const s of m.sections || []) if (s.h) S(s.h, "CONCEPT", "/module/" + m.id, m.title);
  (m.problems || []).forEach((p, i) => {
    p.lc = lcMap[String(m.num).padStart(2, "0") + "|" + p.name] || p.lc || null;
    p.videoUrl = (p.lc && vidBySlug.get(p.lc.slug)) || vidByTitle.get(normT(p.name)) || p.videoUrl || null;
    const _le = ladderMap[String(m.num).padStart(2, "0") + "|" + p.name];
    p.tier = _le ? _le.tier : null;
    p.corePattern = _le ? (_le.pattern || null) : null;
    p.coreReason = _le ? (_le.reason || "") : "";
    p.coreSub = _le ? (_le.sub || "") : "";
    p.ask = md(p.ask);
    p.hints = (p.hints || []).map(md);
    p.pitfall = p.pitfall ? md(p.pitfall) : null;
    S(p.name, "QUESTION", (p.atlas || [])[0] ? "/read/" + p.atlas[0] : "/module/" + m.id,
      (p.atlas || [])[0] ? p.atlas[0] + " · " + (PAT_NAME[p.atlas[0]] || "") : m.title,
      ((p.concepts || []).join(" ") + " " + (p.atlas || []).join(" ")), m.id + ":" + p.name);
  });
}
const planOut = { intro: plan.intro, phases: (plan.phases || []).map(p => ({ title: p.title, html: md(p.md), items: p.items || [] })) };
const metaRulesHtml = "<ul>" + (meta.rules || []).map(r => `<li>${md(r).replace(/^<p>|<\/p>$/g, "")}</li>`).join("") + "</ul>";

const DATA = { foundations, atlas, modules, plan: planOut, metaRulesHtml, search };
DATA.leetcodeSolved = existsSync(join(ROOT, "content/leetcode-solved.json")) ? read("content/leetcode-solved.json") : { numbers: [], slugs: [], ts: null, count: 0 };
const atlasCounts = {};
for (const m of modules) for (const p of m.problems || []) for (const a of p.atlas || []) atlasCounts[a] = (atlasCounts[a] || 0) + 1;
DATA.atlasCounts = atlasCounts;

/* ---------------- emit ---------------- */
const css = readFileSync(join(ROOT, "scripts/engine/style.css"), "utf8");
const app = readFileSync(join(ROOT, "scripts/engine/app.js"), "utf8");
const tpl = readFileSync(join(ROOT, "scripts/engine/template.html"), "utf8");
const json = JSON.stringify(DATA).replace(/</g, "\\u003c");
const html = tpl.replace("__CSS__", () => css).replace("__APP__", () => app).replace("__DATA__", () => json);
mkdirSync(join(ROOT, "site"), { recursive: true });
writeFileSync(join(ROOT, "site/index.html"), html, "utf8");
mkdirSync(join(ROOT, "docs"), { recursive: true });
writeFileSync(join(ROOT, "docs/leetcode-solved.json"), JSON.stringify(DATA.leetcodeSolved, null, 1), "utf8");
const kb = (Buffer.byteLength(html) / 1024).toFixed(0);
console.log(`built site/index.html  (${kb} KB) — foundations:${foundations.length} families:${atlas.families.length} patterns:${atlas.families.reduce((a, f) => a + f.patterns.length, 0)} modules:${modules.length} problems:${modules.reduce((a, m) => a + (m.problems || []).length, 0)} search:${search.length}`);