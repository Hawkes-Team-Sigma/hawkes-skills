// RETIRED 2026-10-13. Do not run. This builds the old four-stage (GAISE II) general
// guide from scratch and would wipe the hand-edited guide kept on SharePoint. Update a
// thread's entry with scripts/update_general_guide.py instead (SKILL.md, General guide update).
// Clean, boxed, GAISE-emphasized general instructor guide for the threaded datasets.
const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  BorderStyle, ShadingType, AlignmentType, PageBreak, ExternalHyperlink, LevelFormat } = require('docx');

const D = JSON.parse(fs.readFileSync('datasets2.json', 'utf8'));
const NM = JSON.parse(fs.readFileSync('names.json', 'utf8'));
const NAVY = "1F4E78", ACCENT = "1F6FB2", GREY = "555555", LIGHT = "EEF3F8", W = 9360;

// GAISE stage palette (color + light fill + icon)
const GA = [
  { ic: "🔎", name: "Formulate", desc: "Turn a real-world concern into a statistical question worth answering.", col: "1F6FB2", lt: "E7F0F9" },
  { ic: "🗂️", name: "Collect",   desc: "Gather and evaluate the real data needed to answer it—and judge its limits.", col: "2E7D32", lt: "E9F3EA" },
  { ic: "📊", name: "Analyze",    desc: "Display, summarize, and model the data with each chapter’s tools.", col: "C77400", lt: "FBF1E3" },
  { ic: "🎯", name: "Interpret",  desc: "Draw a conclusion from the evidence and make a decision.", col: "7B4FA3", lt: "F1EAF7" },
];
const STAGECOL = { Formulate: "1F6FB2", Collect: "2E7D32", Analyze: "C77400", Interpret: "7B4FA3" };
const GAISE1 = { "1.1": "Formulate", "1.2": "Collect", "2.3": "Analyze · Display", "8.2": "Analyze · Estimate", "9.2": "Analyze · Compare", "9.3": "Analyze · Aggregate", "11.3": "Interpret · Decide" };

const styles = {
  default: { document: { run: { font: "Calibri", size: 22 } } },
  paragraphStyles: [
    { id: "H1", name: "H1", basedOn: "Normal", next: "Normal", run: { size: 34, bold: true, color: NAVY }, paragraph: { spacing: { before: 240, after: 120 } } },
    { id: "H2", name: "H2", basedOn: "Normal", next: "Normal", run: { size: 26, bold: true, color: NAVY }, paragraph: { spacing: { before: 220, after: 90 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 3 } } } },
  ],
};
const numbering = { config: [
  { reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 200 } } } }] },
  { reference: "s", levels: [{ level: 0, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 200 } } } }] },
] };

const dash = (t) => String(t).replace(/\s*—\s*/g, "—");
const R = (t, o = {}) => new TextRun({ text: dash(t), bold: o.b, italics: o.i, color: o.c, size: o.sz, highlight: o.hl, font: "Calibri" });
const H = (t, s) => new Paragraph({ style: s, children: [R(t)] });
const P = (kids, o = {}) => new Paragraph({ spacing: { after: o.after == null ? 90 : o.after, before: o.before || 0, line: 272 }, alignment: o.align, children: Array.isArray(kids) ? kids : [R(kids)] });
const BUL = (kids, ref = "b") => new Paragraph({ numbering: { reference: ref, level: 0 }, spacing: { after: 60, line: 268 }, children: Array.isArray(kids) ? kids : [R(kids)] });
const link = (t, url) => new ExternalHyperlink({ link: url, children: [new TextRun({ text: t, style: "Hyperlink" })] });
const yellow = (t) => R(t, { hl: "yellow" });
const NOB = { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } };

function cell(children, o = {}) {
  const bd = { style: BorderStyle.SINGLE, size: 4, color: o.bc || "BBBBBB" };
  return new TableCell({ width: { size: o.w, type: WidthType.DXA },
    borders: o.nob ? NOB : { top: bd, bottom: bd, left: o.leftAccent ? { style: BorderStyle.SINGLE, size: 22, color: o.leftAccent } : bd, right: bd },
    shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill } : undefined,
    verticalAlign: o.va, margins: { top: o.m ?? 60, bottom: o.m ?? 60, left: 120, right: 120 },
    children: Array.isArray(children) ? children : [new Paragraph({ spacing: { after: 0 }, alignment: o.center ? AlignmentType.CENTER : undefined, children: [R(String(children), { b: o.b, c: o.c })] })] });
}
// full-width shaded callout box with colored left rule
function box(inner, { fill = LIGHT, accent = ACCENT } = {}) {
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [W],
    rows: [new TableRow({ children: [new TableCell({ width: { size: W, type: WidthType.DXA },
      borders: { top: { style: BorderStyle.SINGLE, size: 4, color: accent }, bottom: { style: BorderStyle.SINGLE, size: 4, color: accent }, left: { style: BorderStyle.SINGLE, size: 26, color: accent }, right: { style: BorderStyle.SINGLE, size: 4, color: accent } },
      shading: { type: ShadingType.CLEAR, fill }, margins: { top: 130, bottom: 130, left: 170, right: 170 }, children: inner })] })] });
}
const spacer = (h = 100) => new Paragraph({ spacing: { after: h }, children: [R("")] });

// GAISE colored icon table
function gaiseTable() {
  const cw = [2500, 6860];
  const rows = GA.map(g => new TableRow({ children: [
    cell([new Paragraph({ spacing: { after: 0 }, children: [R(g.ic + "  ", { sz: 26 }), R(g.name, { b: true, c: g.col, sz: 24 })] })], { w: cw[0], fill: g.lt, bc: g.col, leftAccent: g.col, m: 90 }),
    cell([new Paragraph({ spacing: { after: 0 }, children: [R(g.desc)] })], { w: cw[1], bc: "DDDDDD", m: 90, va: "center" }),
  ] }));
  return new Table({ columnWidths: cw, width: { size: W, type: WidthType.DXA }, rows });
}
function glanceTable() {
  const cw = [500, 3400, 2760, 1000, 1700];
  const head = ["#", "Dataset", "Field", "Lessons", "Chapters"];
  const rows = [new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, { w: cw[i], fill: NAVY, b: true, c: "FFFFFF", center: i != 1 && i != 2 })) })];
  let total = 0;
  D.forEach(d => { total += d.count;
    rows.push(new TableRow({ children: [
      cell(d.n, { w: cw[0], center: true }),
      cell((d.emoji ? d.emoji + "  " : "") + d.name + (d.built ? "  (built)" : ""), { w: cw[1] }),
      cell(d.field, { w: cw[2] }),
      cell(d.count + (d.built ? " (built)" : ""), { w: cw[3], center: true }),
      cell(d.chrange, { w: cw[4], center: true }),
    ] })); });
  rows.push(new TableRow({ children: [cell("", { w: cw[0] }), cell("Total", { w: cw[1], b: true, c: NAVY }), cell("9 distinct fields", { w: cw[2], b: true, c: NAVY }), cell(String(total), { w: cw[3], b: true, c: NAVY, center: true }), cell("Ch 1–12", { w: cw[4], b: true, c: NAVY, center: true })] }));
  return new Table({ columnWidths: cw, width: { size: W, type: WidthType.DXA }, rows });
}

const kids = [];
// ---- Title ----
kids.push(new Paragraph({ spacing: { before: 1500, after: 60 }, alignment: AlignmentType.CENTER, children: [R("The Threaded Datasets", { sz: 54, b: true, c: NAVY })] }));
kids.push(new Paragraph({ spacing: { after: 40 }, alignment: AlignmentType.CENTER, children: [R("Instructor Guide", { sz: 30, c: ACCENT })] }));
kids.push(new Paragraph({ spacing: { after: 0 }, alignment: AlignmentType.CENTER, children: [R("Statistics Course · a companion to the Real Data Library", { sz: 22, i: true, c: GREY })] }));
kids.push(new Paragraph({ children: [new PageBreak()] }));

// ---- Purpose (mission box + bullets) ----
kids.push(H("What these threads are for", "H1"));
kids.push(box([new Paragraph({ spacing: { after: 0 }, children: [R("A thread lets students interact with real data and follow one dataset through an entire statistical investigation—not drill an isolated skill. The goal is students making sense of ", { sz: 24 }), R("why they need statistics in their own lives.", { sz: 24, b: true, c: NAVY })] })], { fill: "EAF3EA", accent: "2E7D32" }));
kids.push(spacer(120));
kids.push(BUL([R("Interact with real data.", { b: true }), R(" Real, published numbers from NOAA, Census, BLS, CDC, Pew—not made-up values.")]));
kids.push(BUL([R("Follow one dataset through a whole process.", { b: true }), R(" The same data returns lesson after lesson until students reach a real conclusion.")]));
kids.push(BUL([R("Carry the full GAISE cycle.", { b: true }), R(" Every thread runs all four stages, not just one (below).")]));
kids.push(BUL([R("Reasoning, not repetition.", { b: true }), R(" Threads are not single-skill practice—that is what the algorithmically-varied questions are for.")]));

// ---- GAISE (color + icons) ----
kids.push(H("Every thread carries the full GAISE cycle", "H1"));
kids.push(P([R("Each thread moves a real question through all four stages of a statistical investigation:", { c: GREY })], { after: 120 }));
kids.push(gaiseTable());

// ---- How to assign (two boxes) ----
kids.push(new Paragraph({ children: [new PageBreak()] }));
kids.push(H("How to assign a thread", "H1"));
kids.push(P("Each thread can be run two ways, and you can mix them:", { after: 120 }));
kids.push(box([
  new Paragraph({ spacing: { after: 40 }, children: [R("① Auto-graded — Question Bank", { b: true, c: NAVY, sz: 24 })] }),
  new Paragraph({ spacing: { after: 0 }, children: [R("The thread’s questions live in the question bank, grouped and numbered by thread (Thread 1, Thread 2, …); multiple-choice and free-response parts are scored automatically.  "), yellow("(Exact placement and name is still being finalized; for now, look for the TH-labeled questions in QB Team Sigma)")] }),
], { fill: "E7F0F9", accent: ACCENT }));
kids.push(spacer(90));
kids.push(box([
  new Paragraph({ spacing: { after: 40 }, children: [R("② Essay — Student Thread Guide", { b: true, c: "2E7D32", sz: 24 })] }),
  new Paragraph({ spacing: { after: 0 }, children: [R("Hand out the Student Thread Guide—the same questions as open-response, with no answer choices—and grade against the sample responses in the matching Instructor Guide.")] }),
], { fill: "E9F3EA", accent: "2E7D32" }));
kids.push(H("When to use a thread vs. practice questions", "H2"));
kids.push(BUL([R("Use a thread", { b: true }), R(" for the whole investigation: in-class work-throughs, group work, or low-stakes assignments where the reasoning is the point. The data is fixed and shared, so everyone sees the same numbers.")]));
kids.push(BUL([R("Use practice questions", { b: true }), R(" for drill, many reps on one technique, or higher-stakes graded work—algorithmically varied, so each student gets different numbers.")]));

// ---- Status box ----
kids.push(H("Status", "H2"));
kids.push(box([
  new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 60 }, children: [R("Thread 1 (Climate) is built and available now.", { b: true })] }),
  new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 0 }, children: [R("Threads 2–12 are recommendations.  "), yellow("The dataset and the specific lessons each one touches may change, be reordered, or be dropped as the threads are built.")] }),
], { fill: "FFFDF2", accent: "C77400" }));

// ---- At a glance ----
kids.push(H("The threads at a glance", "H1"));
kids.push(glanceTable());

// ---- Per-thread entries ----
kids.push(new Paragraph({ children: [new PageBreak()] }));
kids.push(H("The threads", "H1"));
D.forEach(d => {
  kids.push(H(`${d.n}.  ${d.emoji ? d.emoji + "  " : ""}${d.name}${d.built ? "  (built)" : ""}`, "H2"));
  kids.push(BUL([R("Field: ", { b: true }), R(d.field)]));
  if (d.src) kids.push(BUL([R("Source: ", { b: true }), link(d.src.replace(/^https?:\/\//, ""), d.src.startsWith("http") ? d.src : "https://" + d.src)]));
  if (d.why) kids.push(BUL([R("Why it works: ", { b: true }), R(d.why)]));
  kids.push(BUL([R("Lessons:", { b: true })]));
  d.secs.forEach(s => {
    const nm = NM[s] || "";
    const runs = [R(`§${s}  `, { b: true })];
    if (d.built && GAISE1[s]) { const base = GAISE1[s].split(" ")[0]; runs.push(R(`${GAISE1[s]}`, { b: true, c: STAGECOL[base] || NAVY })); runs.push(R("  ")); }
    runs.push(R(nm));
    kids.push(BUL(runs, "s"));
  });
});

(async () => {
  const doc = new Document({ styles, numbering, sections: [{ properties: { page: { size: { width: 12240, height: 15840 } } }, children: kids }] });
  fs.writeFileSync("BEG_4e_Threaded_Datasets_Instructor_Guide.docx", await Packer.toBuffer(doc));
  console.log("built boxed + GAISE-colored guide");
})();
