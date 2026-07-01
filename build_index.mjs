#!/usr/bin/env node
/*
  build_index.mjs
  Auto-generates index.html: a searchable, filterable library of the repo's
  HTML/SVG interactives. Each file row has Copy-URL, QR, Copy-embed and Preview
  actions; the page has type/chapter filter chips, dates & sizes, copy-all /
  CSV export, and a dark-mode toggle. Browser logic lives in scripts/lib_client.js
  and is injected here so there is still no runtime dependency.

  Run locally:  node scripts/build_index.mjs
  In CI: runs before the Azure deploy so the live landing page always matches the repo.
*/
import { promises as fs } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

const TOP = ["BEG", "DBS", "DIS", "shared", "archive", "_dev"];
const EXT = new Set([".html", ".svg", ".py", ".csv", ".css", ".md", ".png"]);
const SKIP = new Set([".git", ".github", "node_modules", "scripts", ".gitkeep"]);

const typesSeen = new Map();
const chsSeen = new Map();

function esc(s) {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function slug(t) { return t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }

function fileType(name) {
  if (name.startsWith("CYU_")) return "CYU";
  if (name.indexOf("_other_technologies") !== -1) return "Other Tech";
  if (name.startsWith("Interactive_")) return "Interactive";
  if (name.startsWith("Activity_")) return "Activity";
  if (/_QR\.svg$/i.test(name)) return "QR";
  if (name.startsWith("Example_")) return "Example";
  if (name === "index.html") return "Index";
  if (/\.svg$/i.test(name)) return "Asset";
  if (/\.py$/i.test(name)) return "Script";
  if (/\.csv$/i.test(name)) return "Data";
  if (/\.png$/i.test(name)) return "Image";
  if (/\.md$/i.test(name)) return "Doc";
  if (/\.css$/i.test(name)) return "Style";
  return "Tool";
}
function chapter(relHref, name) {
  let m = relHref.match(/\/ch(\d{2})(\/|$)/i);
  if (m) return "ch" + m[1];
  m = name.match(/(\d+)\.\d+/);
  if (m) return "ch" + String(m[1]).padStart(2, "0");
  return "";
}
function humanSize(b) {
  if (b < 1024) return b + " B";
  if (b < 1048576) return Math.round(b / 1024) + " KB";
  return (b / 1048576).toFixed(1) + " MB";
}

async function walk(absDir, relDir, depth) {
  let entries;
  try { entries = await fs.readdir(absDir, { withFileTypes: true }); }
  catch { return { html: "", count: 0 }; }

  const dirs = entries.filter(e => e.isDirectory() && !SKIP.has(e.name)).sort((a, b) => a.name.localeCompare(b.name));
  const files = entries.filter(e => e.isFile() && EXT.has(path.extname(e.name).toLowerCase()) && !SKIP.has(e.name))
                       .sort((a, b) => a.name.localeCompare(b.name));

  let html = "";
  let count = 0;
  const pad = "  ".repeat(depth);

  for (const d of dirs) {
    const childRel = relDir ? `${relDir}/${d.name}` : d.name;
    const child = await walk(path.join(absDir, d.name), childRel, depth + 1);
    const label = child.count === 0
      ? `${esc(d.name)} <span class="empty">&mdash; empty</span>`
      : `${esc(d.name)} <span class="count">${child.count}</span>`;
    html += `${pad}<details open><summary>${label}</summary>\n${pad}<ul>\n${child.html}${pad}</ul></details>\n`;
    count += child.count;
  }

  for (const f of files) {
    const href = (relDir ? `${relDir}/${f.name}` : f.name).split(path.sep).join("/");
    const type = fileType(f.name);
    const tslug = slug(type);
    const ch = chapter(href, f.name);
    let date = "", size = 0;
    try { const st = await fs.stat(path.join(absDir, f.name)); date = st.mtime.toISOString().slice(0, 10); size = st.size; } catch {}
    typesSeen.set(type, (typesSeen.get(type) || 0) + 1);
    if (ch) chsSeen.set(ch, (chsSeen.get(ch) || 0) + 1);

    html += `${pad}<li class="row" data-name="${esc(f.name.toLowerCase())}" data-type="${tslug}" data-ch="${ch}" data-date="${date}" data-size="${size}">`
      + `<a class="file" href="${esc(href)}" target="_blank" rel="noopener">${esc(f.name)}</a>`
      + `<span class="badge ${tslug}">${esc(type)}</span>`
      + `<span class="meta">${date} &middot; ${humanSize(size)}</span>`
      + `<span class="acts">`
      + `<button type="button" class="act" data-act="copy" title="Copy URL" aria-label="Copy URL">Copy</button>`
      + `<button type="button" class="act" data-act="qr" title="QR code" aria-label="QR code">QR</button>`
      + `<button type="button" class="act" data-act="embed" title="Copy embed snippet" aria-label="Copy embed snippet">Embed</button>`
      + `<button type="button" class="act" data-act="preview" title="Preview" aria-label="Preview">Preview</button>`
      + `</span></li>\n`;
    count += 1;
  }

  return { html, count };
}

function buildChips() {
  const TYPE_ORDER = ["CYU", "Interactive", "Other Tech", "Example", "Activity", "Tool", "Index", "Asset", "QR"];
  let typeChips = `<span class="lbl">Type</span><button type="button" class="chip active" data-f="type" data-v="">All</button>`;
  const emit = t => { typeChips += `<button type="button" class="chip" data-f="type" data-v="${slug(t)}">${esc(t)}<span class="n">${typesSeen.get(t)}</span></button>`; };
  TYPE_ORDER.forEach(t => { if (typesSeen.has(t)) emit(t); });
  [...typesSeen.keys()].forEach(t => { if (!TYPE_ORDER.includes(t)) emit(t); });

  const chs = [...chsSeen.keys()].sort();
  let chChips = `<span class="lbl">Chapter</span><button type="button" class="chip active" data-f="ch" data-v="">All</button>`;
  chs.forEach(c => { chChips += `<button type="button" class="chip" data-f="ch" data-v="${c}">Ch ${parseInt(c.slice(2), 10)}<span class="n">${chsSeen.get(c)}</span></button>`; });

  return { typeChips, chChips };
}

async function main() {
  let tree = "";
  let total = 0;
  for (const top of TOP) {
    const abs = path.join(ROOT, top);
    try { await fs.access(abs); } catch { continue; }
    const r = await walk(abs, top, 2);
    const label = r.count === 0
      ? `${esc(top)} <span class="empty">&mdash; empty</span>`
      : `${esc(top)} <span class="count">${r.count}</span>`;
    tree += `    <details open><summary>${label}</summary>\n    <ul>\n${r.html}    </ul></details>\n`;
    total += r.count;
  }

  const { typeChips, chChips } = buildChips();
  const CLIENT = await fs.readFile(path.join(ROOT, "scripts", "lib_client.js"), "utf8");
  const QRLIB = await fs.readFile(path.join(ROOT, "scripts", "vendor", "qrcode.js"), "utf8");
  const now = new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC";

  const page = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hawkes Stats Interactives &middot; Library</title>
<style>
  :root{ --blue:#1f5c9e; --ink:#1f2a37; --muted:#6b7682; --line:#e3e6ea; --bg:#eef0ea;
         --card:#ffffff; --folder:#174a80; --hover:#f1f5fb; }
  :root[data-theme="dark"]{ --blue:#1f5c9e; --ink:#e6e9ed; --muted:#9aa7b1; --line:#2a323c;
         --bg:#0f141a; --card:#161c24; --folder:#7fb0e6; --hover:#1c242e; }
  *{ box-sizing:border-box; }
  body{ margin:0; background:var(--bg); color:var(--ink);
        font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }
  header{ background:var(--blue); color:#fff; padding:20px 28px; }
  header h1{ margin:0; font-size:21px; }
  header p{ margin:6px 0 0; font-size:13px; opacity:.9; }
  main{ max-width:920px; margin:0 auto; padding:18px 24px 56px; }
  .card{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:8px 12px; }
  details{ margin:0; }
  summary{ list-style:none; cursor:pointer; padding:4px 6px; border-radius:5px;
           font-weight:600; color:var(--folder); display:flex; align-items:center; gap:6px; }
  summary::-webkit-details-marker{ display:none; }
  summary::before{ content:"\\25B8"; font-size:11px; color:var(--muted); transition:transform .12s ease; }
  details[open] > summary::before{ transform:rotate(90deg); }
  summary:hover{ background:var(--hover); }
  .count{ font-weight:400; color:var(--muted); font-size:12px; }
  .empty{ font-weight:400; color:var(--muted); font-size:12px; font-style:italic; }
  ul{ list-style:none; margin:0; padding:0 0 0 18px; border-left:1px solid var(--line); margin-left:11px; }
  li.row{ display:flex; align-items:center; gap:8px; padding:3px 6px 3px 22px; border-radius:5px; position:relative; }
  li.row::before{ content:"\\2022"; position:absolute; left:8px; color:#9aa7b1; }
  li.row:hover{ background:var(--hover); }
  a.file{ color:var(--ink); text-decoration:none; font-size:14px; flex:1 1 auto; min-width:90px;
          overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  a.file:hover{ color:var(--folder); text-decoration:underline; }
  .badge{ flex:0 0 auto; font-size:10px; font-weight:700; letter-spacing:.3px; text-transform:uppercase;
          color:#fff; padding:1px 7px; border-radius:999px; }
  .badge.cyu{ background:#0f8ea6; } .badge.interactive{ background:#1f5c9e; }
  .badge.other-tech{ background:#7a4fbf; } .badge.example{ background:#1e7e34; }
  .badge.activity{ background:#c77d11; } .badge.tool{ background:#5b6b7b; }
  .badge.index{ background:#41506b; } .badge.asset,.badge.qr{ background:#9aa7b1; }
  .meta{ flex:0 0 auto; font-size:11px; color:var(--muted); white-space:nowrap; }
  .acts{ flex:0 0 auto; display:flex; gap:4px; opacity:0; transition:opacity .1s; }
  li.row:hover .acts, li.row:focus-within .acts{ opacity:1; }
  @media (hover:none){ .acts{ opacity:1; } }
  .act{ font:inherit; font-size:11px; color:var(--folder); background:var(--card);
        border:1px solid var(--line); border-radius:5px; padding:2px 7px; cursor:pointer; }
  .act:hover{ background:var(--hover); }
  .toolbar{ margin:0 0 10px; display:flex; gap:8px; flex-wrap:wrap; }
  .toolbar button{ font:inherit; font-size:12px; color:var(--folder); background:var(--card);
                   border:1px solid var(--line); border-radius:6px; padding:5px 10px; cursor:pointer; }
  .toolbar button:hover{ background:var(--hover); }
  .search{ font:inherit; font-size:13px; padding:6px 10px; border:1px solid var(--line);
           border-radius:6px; flex:1; min-width:140px; background:var(--card); color:var(--ink); }
  .chips{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:0 0 8px; }
  .chips .lbl{ font-size:11px; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.4px; margin-right:2px; }
  .chip{ font:inherit; font-size:12px; color:var(--folder); background:var(--card);
         border:1px solid var(--line); border-radius:999px; padding:3px 10px; cursor:pointer; }
  .chip:hover{ background:var(--hover); }
  .chip.active{ background:var(--folder); color:#fff; border-color:var(--folder); }
  .chip .n{ opacity:.7; font-size:11px; margin-left:4px; }
  footer{ max-width:920px; margin:0 auto; padding:0 24px 40px; color:var(--muted); font-size:12px; }
  code{ background:var(--hover); padding:1px 5px; border-radius:4px; }
  #ov{ position:fixed; inset:0; background:rgba(10,14,20,.55); display:none; align-items:center;
       justify-content:center; z-index:60; padding:20px; }
  #ov.on{ display:flex; }
  .ovcard{ background:var(--card); color:var(--ink); border-radius:12px; max-width:780px; width:100%;
           max-height:90vh; overflow:auto; padding:18px 20px; position:relative; border:1px solid var(--line); }
  #ovClose{ position:absolute; top:8px; right:12px; border:none; background:none; font-size:22px;
            line-height:1; color:var(--muted); cursor:pointer; }
  .ovcard h3{ margin:0 0 12px; color:var(--folder); font-size:16px; }
  .qrbox{ width:220px; margin:0 auto; background:#fff; padding:8px; border-radius:8px; }
  .qrbox svg{ width:100%; height:auto; display:block; }
  .ovurl{ font-size:12px; color:var(--muted); word-break:break-all; text-align:center; margin:10px 0; }
  .ovbtns{ display:flex; gap:8px; flex-wrap:wrap; justify-content:center; }
  .btn{ font:inherit; font-size:13px; color:#fff; background:var(--folder); border:none;
        border-radius:7px; padding:7px 14px; cursor:pointer; text-decoration:none; display:inline-block; }
  .btn:hover{ opacity:.92; }
  .btn.ghost{ background:var(--card); color:var(--folder); border:1px solid var(--line); }
  .pvwrap{ width:100%; }
  .pv{ width:100%; height:460px; border:1px solid var(--line); border-radius:8px; background:#fff; }
  #toast{ position:fixed; bottom:22px; left:50%; transform:translateX(-50%) translateY(18px);
          background:#1f2a37; color:#fff; padding:9px 16px; border-radius:8px; font-size:13px;
          opacity:0; pointer-events:none; transition:opacity .15s, transform .15s; z-index:70; }
  #toast.on{ opacity:1; transform:translateX(-50%) translateY(0); }
</style>
</head>
<body>
<header>
  <h1>Hawkes Stats Interactives</h1>
  <p>Library index &middot; auto-generated from the repo &middot; ${total} files &middot; updated ${now}</p>
</header>
<main>
  <div class="toolbar">
    <input class="search" id="q" type="search" placeholder="Filter files…" aria-label="Filter files">
    <button type="button" id="expandAll">Expand all</button>
    <button type="button" id="collapseAll">Collapse all</button>
    <button type="button" id="copyAll">Copy URLs</button>
    <button type="button" id="exportCsv">Export CSV</button>
    <button type="button" id="themeBtn">Dark</button>
  </div>
  <div class="chips" id="typeChips">${typeChips}</div>
  <div class="chips" id="chChips">${chChips}</div>
  <div class="card" id="tree">
${tree}  </div>
</main>
<footer>
  Auto-generated by <code>scripts/build_index.mjs</code> on each deploy. Folder order mirrors the
  GitHub repo and the live URL path, so migrating hosts changes only the domain. Per-file URLs,
  QR codes and embed snippets are resolved live from this page's own address.
</footer>
<div id="ov"><div class="ovcard"><button type="button" id="ovClose" aria-label="Close">&times;</button><div id="ovBody"></div></div></div>
<div id="toast" role="status" aria-live="polite"></div>
<script>
${QRLIB}
</script>
<script>
${CLIENT}
</script>
</body>
</html>
`;

  await fs.writeFile(path.join(ROOT, "index.html"), page, "utf8");
  console.log(`index.html generated: ${total} files.`);
}

main();
