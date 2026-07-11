// Build the Student Thread Guide and Instructor Guide from content.json.
const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, ImageRun, ExternalHyperlink, InternalHyperlink, Bookmark,
  AlignmentType, ShadingType, PageBreak, PageOrientation, LevelFormat
} = require('docx');

const C = JSON.parse(fs.readFileSync('content.json', 'utf8'));
// --- thread identity (parametrized; falls back to TH1) ---
const TH = C.thread || 'TH1';
const TITLE = C.threadName || C.name || 'Warming or Weather?';
const FOLDER = C.folder || 'BEG 4e Real Data Thread 1';
const NOAA = "https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily";
const TECH_URL = "https://www.hawkeslearning.com/technology-instructions"; // PLACEHOLDER
const CONTENT_W = 9360;
// General investigation statement for the top blurb (NOT any one lesson's full scenario)
const SOC = "A regional planning board must decide whether to plan for a hotter climate. Have U.S. cities actually gotten warmer in recent decades—enough to act on—or is the apparent rise just year-to-year weather variation? A data analyst takes on the question.";

const NAVY = "1F4E78", ACCENT = "1F6FB2", GREY = "666666", LIGHT = "EEF3F8";

// ---- deterministic shuffle ----
function shuffle(arr, seed) {
  let a = arr.slice(), s = seed;
  const rnd = () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; };
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1));[a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
function seedOf(str){let h=0;for(let i=0;i<str.length;i++){h=(h*31+str.charCodeAt(i))&0x7fffffff;}return h||7;}

// ---- runs -> docx children ----
function runsToChildren(runs, opts = {}) {
  const out = [];
  for (const r of runs || []) {
    if (r.br) { out.push(new TextRun({ text: "", break: 1 })); continue; }
    const base = {
      text: r.text,
      subScript: !!r.sub, superScript: !!r.sup,
      italics: !!r.italic || !!opts.italic, bold: !!r.bold || !!opts.bold,
      size: opts.size || 22, color: opts.color, font: "Calibri",
    };
    if (r.href) {
      out.push(new ExternalHyperlink({ link: r.href, children: [new TextRun({ ...base, style: "Hyperlink" })] }));
    } else {
      out.push(new TextRun(base));
    }
  }
  return out.length ? out : [new TextRun({ text: "" })];
}

function para(runs, opts = {}) {
  return new Paragraph({
    children: runsToChildren(runs, opts),
    spacing: { after: opts.after == null ? 140 : opts.after, before: opts.before || 0, line: 276 },
    alignment: opts.align,
  });
}
function text(str, opts = {}) { return para([{ text: str }], opts); }

// ---- data table -> docx Table ----
function dataTable(block) {
  const ncol = (block.heads.length || (block.rows[0] || []).length);
  const first = ncol >= 3 ? 2600 : 3000;
  const rest = Math.floor((CONTENT_W - first) / Math.max(1, ncol - 1));
  const widths = Array.from({ length: ncol }, (_, i) => i === 0 ? first : rest);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const rows = [];
  if (block.heads.length) {
    rows.push(new TableRow({
      tableHeader: true,
      children: block.heads.map((h, i) => new TableCell({
        width: { size: widths[i], type: WidthType.DXA }, borders,
        shading: { type: ShadingType.CLEAR, fill: NAVY },
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        children: [para([{ text: h }], { after: 0, bold: true, color: "FFFFFF" })],
      })),
    }));
  }
  for (const row of block.rows) {
    rows.push(new TableRow({
      children: row.map((c, i) => new TableCell({
        width: { size: widths[i] || rest, type: WidthType.DXA }, borders,
        margins: { top: 40, bottom: 40, left: 80, right: 80 },
        children: [para([{ text: c }], { after: 0, bold: i === 0 })],
      })),
    }));
  }
  return new Table({ columnWidths: widths, width: { size: CONTENT_W, type: WidthType.DXA }, rows });
}

function imageBlock(ref) {
  const data = fs.readFileSync(ref);
  return new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { after: 160 },
    children: [new ImageRun({ type: "png", data, transformation: { width: 600, height: 338 } })],
  });
}

function listBlock(items, opts = {}) {
  return items.map(runs => new Paragraph({
    bullet: { level: 0 },
    spacing: { after: 60, line: 264 },
    children: runsToChildren(runs, opts),
  }));
}

// render scenario/solution/gee blocks
function renderBlocks(blocks, opts = {}) {
  const els = [];
  for (const b of blocks) {
    if (b.type === 'para') els.push(para(b.runs, opts));
    else if (b.type === 'list') listBlock(b.items, opts).forEach(p => els.push(p));
    else if (b.type === 'source') { els.push(para(b.runs, { size: 16, color: GREY, after: 160 })); }
    else if (b.type === 'table') { els.push(dataTable(b)); els.push(text("", { after: 80 })); }
    else if (b.type === 'image') els.push(imageBlock(b.ref));
  }
  return els;
}

// ---- shared styling ----
const styles = {
  default: { document: { run: { font: "Calibri", size: 22 } } },
  paragraphStyles: [
    { id: "H1", name: "H1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { size: 40, bold: true, color: NAVY }, paragraph: { spacing: { before: 120, after: 120 } } },
    { id: "H2", name: "H2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 30, bold: true, color: NAVY },
      paragraph: { spacing: { before: 260, after: 120 }, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 4 } } } },
    { id: "H3", name: "H3", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { size: 24, bold: true, color: ACCENT }, paragraph: { spacing: { before: 180, after: 80 } } },
  ],
};

function heading(str, style, bookmarkId) {
  const kids = bookmarkId
    ? [new Bookmark({ id: bookmarkId, children: [new TextRun({ text: str })] })]
    : [new TextRun({ text: str })];
  return new Paragraph({ style, children: kids });
}

function calloutTable(innerParas, fill) {
  const b = { style: BorderStyle.SINGLE, size: 4, color: fill };
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [CONTENT_W],
    rows: [new TableRow({ children: [new TableCell({
      width: { size: CONTENT_W, type: WidthType.DXA },
      borders: { top: b, bottom: b, left: { style: BorderStyle.SINGLE, size: 24, color: ACCENT }, right: b },
      shading: { type: ShadingType.CLEAR, fill: LIGHT },
      margins: { top: 120, bottom: 120, left: 160, right: 160 },
      children: innerParas,
    })] })],
  });
}

// ================= LESSON MAP (linked) =================
function lessonMap(instr) {
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const heads = instr ? ["#", "Lesson", "GAISE stage", "What the student does"] : ["#", "Lesson", "GAISE stage", "What you'll do"];
  const widths = instr ? [520, 1200, 2600, 5040] : [520, 1200, 2600, 5040];
  const rows = [new TableRow({ tableHeader: true, children: heads.map((h, i) =>
    new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders,
      shading: { type: ShadingType.CLEAR, fill: NAVY }, margins: { top: 40, bottom: 40, left: 80, right: 80 },
      children: [para([{ text: h }], { after: 0, bold: true, color: "FFFFFF" })] })) })];
  C.forEach((q, idx) => {
    const link = new Paragraph({ spacing: { after: 0 }, children: [
      new InternalHyperlink({ anchor: "lesson_" + q.key, children: [new TextRun({ text: q.lesson, style: "Hyperlink", bold: true })] })] });
    const desc = instr ? q.gaise_desc_i : q.gaise_desc;
    rows.push(new TableRow({ children: [
      new TableCell({ width: { size: widths[0], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [text(String(idx + 1), { after: 0 })] }),
      new TableCell({ width: { size: widths[1], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [link] }),
      new TableCell({ width: { size: widths[2], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [para([{ text: q.gaise }], { after: 0, bold: true })] }),
      new TableCell({ width: { size: widths[3], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [text(desc, { after: 0 })] }),
    ] }));
  });
  return new Table({ columnWidths: widths, width: { size: CONTENT_W, type: WidthType.DXA }, rows });
}

// ================= STUDENT GUIDE =================
function studentDoc() {
  const kids = [];
  // Title
  kids.push(new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: `BEG 4e · Real Data Thread ${TH}`, color: ACCENT, bold: true, size: 22 })] }));
  kids.push(heading(TITLE, "H1"));
  kids.push(new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: "A Statistical Investigation of U.S. City Temperatures", size: 28, italics: true, color: "333333" })] }));
  kids.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Student Thread Guide", size: 26, bold: true, color: NAVY })] }));

  // Investigation framing (verbatim statement, from lesson 1.1 scenario para 0)
  const oneOne = C.find(q => q.key === "1_1");
  kids.push(heading("The investigation", "H2"));
  kids.push(para([{ text: SOC }]));
  kids.push(para([{ text: "You will work through the question the way a data analyst would—following the four stages of a statistical investigation (Formulate → Collect → Analyze → Interpret)—and end by advising the board." }]));

  // Resources callout: dataset + tech QR
  kids.push(heading("Thread resources", "H3"));
  const qr = fs.readFileSync("qr_tech.png");
  const resTbl = new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [7160, 2200],
    rows: [new TableRow({ children: [
      new TableCell({ width: { size: 7160, type: WidthType.DXA },
        borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
        margins: { top: 60, bottom: 60, left: 40, right: 120 },
        children: [
          new Paragraph({ spacing: { after: 120 }, children: [
            new TextRun({ text: "Dataset: ", bold: true }),
            new ExternalHyperlink({ link: NOAA, children: [new TextRun({ text: "NOAA NCEI—Global Historical Climatology Network Daily (GHCN-Daily)", style: "Hyperlink" })] }),
          ] }),
          new Paragraph({ spacing: { after: 40 }, children: [
            new TextRun({ text: "Technology instructions: ", bold: true }),
            new ExternalHyperlink({ link: TECH_URL, children: [new TextRun({ text: "step-by-step tool guides (TI-84, Excel, Desmos, R, and more)", style: "Hyperlink" })] }),
          ] }),
          new Paragraph({ children: [new TextRun({ text: "Scan the code to open the technology instructions on your phone.", size: 18, color: GREY, italics: true })] }),
        ] }),
      new TableCell({ width: { size: 2200, type: WidthType.DXA },
        borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
        verticalAlign: "center",
        children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: qr, transformation: { width: 120, height: 120 } })] })] }),
    ] })],
  });
  kids.push(resTbl);
  kids.push(text("", { after: 80 }));

  // Lesson map
  kids.push(heading("Thread map", "H3"));
  kids.push(lessonMap(false));

  // Lessons
  C.forEach((q, idx) => {
    kids.push(new Paragraph({ children: [new PageBreak()] }));
    kids.push(heading(`Lesson ${q.lesson}—${q.gaise}`, "H2", "lesson_" + q.key));
    kids.push(para([{ text: q.gaise_desc, italic: true }], { color: GREY, after: 160 }));
    // scenario
    renderBlocks(q.scenario).forEach(e => kids.push(e));
    // tasks
    kids.push(heading("Your task", "H3"));
    // Show only the questions (essay-style)—no MC options, no answer blanks.
    // Use the essay-phrased stem where the QB version references choices.
    q.steps.forEach(st => {
      const label = q.steps.length > 1 ? `Step ${st.n}.  ` : "";
      const stmt = st.statement_essay && st.statement_essay.length ? st.statement_essay : st.statement;
      kids.push(para([{ text: label, bold: true }, ...stmt], { after: 160 }));
    });
  });

  // Final recommendation space
  kids.push(new Paragraph({ children: [new PageBreak()] }));
  kids.push(heading("Your recommendation to the board", "H2"));
  kids.push(para([{ text: "Using what your analysis established, write the recommendation you would give the regional planning board. State what the data show, how confident you are, and any limitations the board should keep in mind." }]));
  for (let i = 0; i < 8; i++) kids.push(new Paragraph({ spacing: { after: 160 }, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC", space: 6 } }, children: [new TextRun({ text: "" })] }));

  return new Document({ styles, sections: [{ properties: { page: { size: { width: 12240, height: 15840 } } }, children: kids }] });
}

// ================= INSTRUCTOR GUIDE =================
function backboneTable() {
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const heads = ["Analysis", "Result", "Conclusion"];
  const widths = [3000, 3360, 3000];
  const data = [
    ["New York alone (two-sample t, 1990s vs 2010s)", "Difference ≈ 0.9°F; 95% CI (−0.3, 2.1) includes 0", "Inconclusive—one station is too noisy"],
    ["Each city on its own", "9 of the 12 cities are individually inconclusive", "A single thermometer can't settle it"],
    ["All 12 cities pooled (paired t on the differences)", "Mean difference ≈ 1.05°F; t ≈ 8.08; p ≈ 0.0000", "Significant warming—the signal emerges"],
  ];
  const rows = [new TableRow({ tableHeader: true, children: heads.map((h, i) =>
    new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders, shading: { type: ShadingType.CLEAR, fill: NAVY },
      margins: { top: 40, bottom: 40, left: 80, right: 80 }, children: [para([{ text: h }], { after: 0, bold: true, color: "FFFFFF" })] })) })];
  data.forEach(r => rows.push(new TableRow({ children: r.map((c, i) =>
    new TableCell({ width: { size: widths[i], type: WidthType.DXA }, borders, margins: { top: 40, bottom: 40, left: 80, right: 80 },
      children: [para([{ text: c }], { after: 0, bold: i === 0 })] })) })));
  return new Table({ columnWidths: widths, width: { size: CONTENT_W, type: WidthType.DXA }, rows });
}

function instructorDoc() {
  const kids = [];
  kids.push(new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: `BEG 4e · Real Data Thread ${TH}`, color: ACCENT, bold: true, size: 22 })] }));
  kids.push(heading(TITLE, "H1"));
  kids.push(new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: "A Statistical Investigation of U.S. City Temperatures", size: 28, italics: true, color: "333333" })] }));
  kids.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Instructor Guide", size: 26, bold: true, color: NAVY })] }));

  kids.push(heading("The driving question", "H2"));
  kids.push(para([{ text: SOC }]));

  const autoBox = [
    para([{ text: "Auto-graded thread (Question Bank)", bold: true }], { after: 60 }),
    para([{ text: "Folder: ", bold: true }, { text: FOLDER }], { after: 80 }),
  ];
  C.forEach(q => {
    autoBox.push(new Paragraph({
      bullet: { level: 0 }, spacing: { after: 40 },
      children: [new TextRun({ text: q.name }), new TextRun({ text: " — " + q.gaise, color: GREY })],
    }));
  });
  kids.push(calloutTable(autoBox, ACCENT));
  kids.push(text("", { after: 100 }));

  // Thread resources (same links the students get, so the instructor can point them there)
  kids.push(heading("Thread resources", "H3"));
  const iqr = fs.readFileSync("qr_tech.png");
  kids.push(new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [7160, 2200],
    rows: [new TableRow({ children: [
      new TableCell({ width: { size: 7160, type: WidthType.DXA },
        borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
        margins: { top: 60, bottom: 60, left: 40, right: 120 },
        children: [
          new Paragraph({ spacing: { after: 120 }, children: [
            new TextRun({ text: "Dataset: ", bold: true }),
            new ExternalHyperlink({ link: NOAA, children: [new TextRun({ text: "NOAA NCEI—Global Historical Climatology Network Daily (GHCN-Daily)", style: "Hyperlink" })] }),
          ] }),
          new Paragraph({ spacing: { after: 40 }, children: [
            new TextRun({ text: "Technology instructions: ", bold: true }),
            new ExternalHyperlink({ link: TECH_URL, children: [new TextRun({ text: "step-by-step tool guides (TI-84, Excel, Desmos, R, and more)", style: "Hyperlink" })] }),
          ] }),
          new Paragraph({ children: [new TextRun({ text: "These are the same links given to students in the Student Thread Guide.", size: 18, color: GREY, italics: true })] }),
        ] }),
      new TableCell({ width: { size: 2200, type: WidthType.DXA },
        borders: { top: { style: BorderStyle.NONE }, bottom: { style: BorderStyle.NONE }, left: { style: BorderStyle.NONE }, right: { style: BorderStyle.NONE } },
        verticalAlign: "center",
        children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: iqr, transformation: { width: 120, height: 120 } })] })] }),
    ] })],
  }));
  kids.push(text("", { after: 100 }));

  kids.push(heading("Why inference is essential (the backbone)", "H2"));
  kids.push(para([{ text: "For a single city, year-to-year temperature swings (SD ≈ 1–2°F) are as large as the ≈ 1°F change between the 1990s and the 2010s, so warming is not statistically detectable from one station. The data cannot answer the question by inspection—that is what makes this a genuine investigation rather than a plug-in exercise. Pooling many cities cancels the shared year-to-year noise and the signal emerges cleanly." }]));
  kids.push(backboneTable());
  kids.push(text("", { after: 80 }));
  kids.push(para([{ text: "This is exactly why real climate science relies on thousands of stations: aggregation, not a single record, is what makes a small trend detectable. The arc of the thread is this discovery.", italic: true }], { color: GREY }));

  kids.push(heading("Pacing & GAISE map", "H2"));
  kids.push(para([{ text: "Run the seven lessons in order for the full investigative arc, or assign any one on its own—each is self-contained. A natural pace is one lesson per relevant chapter; the two data-heavy estimation lessons (9.2, 9.3) and the final test (11.3) each warrant a full class segment." }]));
  kids.push(lessonMap(true));

  // Per-lesson answer keys
  C.forEach((q) => {
    kids.push(new Paragraph({ children: [new PageBreak()] }));
    kids.push(heading(`Lesson ${q.lesson}—${q.gaise}`, "H2"));
    kids.push(para([
      { text: "Objective: ", bold: true }, { text: q.objective + "  " },
      { text: "Difficulty: ", bold: true }, { text: q.difficulty },
    ], { color: "333333", after: 160 }));

    // The full question the students see (scenario + data), so the prompts that
    // reference it ("the graph above", the tables, the 12 cities) make sense.
    renderBlocks(q.scenario).forEach(e => kids.push(e));

    // Each part: the statement, then the sample response for essay grading.
    // (Auto-graded correct options, worked solutions, and distractor rationales
    // live in the QB questions the instructor has.)
    kids.push(heading("Questions & sample responses", "H3"));
    q.steps.forEach(st => {
      const label = q.steps.length > 1 ? `Step ${st.n}.  ` : "";
      const stmt = st.statement_essay && st.statement_essay.length ? st.statement_essay : st.statement;
      kids.push(para([{ text: label, bold: true }, ...stmt], { after: 40 }));
      if (st.sample && st.sample.length) {
        kids.push(new Paragraph({
          spacing: { after: 140, before: 20 }, indent: { left: 200 },
          border: { left: { style: BorderStyle.SINGLE, size: 18, color: "1E7E34", space: 8 } },
          children: [new TextRun({ text: "Sample student response.  ", bold: true, color: "1E7E34" }), ...runsToChildren(st.sample, { italic: true })],
        }));
      }
    });
  });

  // Discussion
  kids.push(new Paragraph({ children: [new PageBreak()] }));
  kids.push(heading("Discussion prompts", "H2"));
  const prompts = [
    ["The board debrief", "After 11.3, ask students to state the recommendation in one sentence and defend it. Push on wording: the data establish that warming occurred on average across cities—not that every city changed identically, and not the cause. What exactly may the board conclude, and what may it not?"],
    ["Signal vs. noise", "Why did New York alone (9.2) come back inconclusive while the 12-city pool (9.3, 11.3) was decisive, even though both describe the same warming? Connect to why real climate monitoring uses thousands of stations."],
    ["One station's limits", "Nine of the twelve cities are individually inconclusive. What does that say about drawing climate conclusions from your own hometown's record?"],
    ["Limitations", "These are observational data (not an experiment), so the analysis establishes that warming occurred, not why. Decade averages smooth over within-decade variation, and 12 airport stations are not a random sample of all U.S. cities. How should each caveat temper the recommendation?"],
    ["Confidence, honestly", "A 95% confidence interval is about the long-run success rate of the procedure, not a probability about one interval. Have students restate 9.3's interval for the mean difference in plain language for the board."],
  ];
  prompts.forEach(([h, b]) => {
    kids.push(para([{ text: h + ". ", bold: true, color: ACCENT }, { text: b }]));
  });

  return new Document({ styles, sections: [{ properties: { page: { size: { width: 12240, height: 15840 } } }, children: kids }] });
}

(async () => {
  fs.writeFileSync(`BEG_4e_${TH}_Student_Thread_Guide.docx`, await Packer.toBuffer(studentDoc()));
  fs.writeFileSync(`BEG_4e_${TH}_Instructor_Guide.docx`, await Packer.toBuffer(instructorDoc()));
  console.log("wrote both guides");
})();
