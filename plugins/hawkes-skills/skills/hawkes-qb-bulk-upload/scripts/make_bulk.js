// Bulk upload converter: Format B writer JSONs -> one JSON array for the QB "Bulk Upload" button.
// Usage: node make_bulk.js <folder or file> [more folders/files] [-o output.json]
// Uses the newest Hawkes_QB_Writer_v*.user.js so the payload matches what the Writer saves. It looks
// next to this script (the copy bundled in the hawkes-qb-bulk-upload skill) and one folder up (tools/
// in the QB-source repo), and takes the newest version found in either place.
// Bulk upload always CREATES new questions (it ignores IDs). To update existing questions, use the Writer.
const fs = require('fs'), path = require('path'), vm = require('vm'), crypto = require('crypto');

const ver = f => (f.match(/v(\d+)\.(\d+)\.(\d+)/) || []).slice(1).map(Number);
const WRITER_DIRS = [__dirname, path.resolve(__dirname, '..')];
const writers = WRITER_DIRS.flatMap(d => { try { return fs.readdirSync(d).map(f => ({ d, f })); } catch { return []; } })
  .filter(x => /^Hawkes_QB_Writer_v[\d.]+\.user\.js$/.test(x.f))
  .sort((a, b) => { const x = ver(a.f), y = ver(b.f); for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i]; return 0; });
if (!writers.length) throw new Error('No Hawkes_QB_Writer_v*.user.js found in ' + WRITER_DIRS.join(' or '));
const TOOLS = writers[writers.length - 1].d;
const writerFile = writers[writers.length - 1].f;

const win = {};
const ctx = {
  window: win, console: { log() {}, warn() {}, error: console.error },
  GM_getValue: (k, d) => d, GM_setValue: () => {}, location: { href: '' },
  XMLHttpRequest: function () {},
  document: { body: null, getElementById: () => null, querySelectorAll: () => [], addEventListener() {}, createElement: () => ({}) },
  setTimeout, crypto, URL, Blob: function () {},
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(TOOLS, writerFile), 'utf8'), ctx);
const W = ctx.window.__HQ_WRITER;
if (!W || !W.patchPayloadWith) throw new Error(writerFile + ' does not expose the writer engine (__HQ_WRITER)');

const stepTpl = JSON.parse(fs.readFileSync(path.join(__dirname, 'seed_step.json'), 'utf8'));
const clone = o => JSON.parse(JSON.stringify(o));
const U = () => crypto.randomUUID();

function seedFor(q) {
  const n = (q.steps || []).length || 1, steps = [];
  for (let i = 0; i < n; i++) {
    const s = clone(stepTpl);
    s.Id = U(); s.Order = i + 1; s.StepByStep = null; s.Statement = '';
    s.Hint = null; s.Solution = null; s.GeneralExplainError = null;
    const maxMC = Math.max(4, ((q.steps[i] || {}).answers || []).length);
    s.MultipleChoiceAnswers = Array.from({ length: maxMC }, (_, k) => ({
      Type: 'MultipleChoice', Value: '', Correct: k === 0, Id: U(), Explanation: null,
      CreditPercentage: k === 0 ? 100 : 0, Order: k + 1, ShowAsCorrectAnswer: false, OrderLocked: false }));
    s.FreeResponseAnswers = clone(stepTpl.FreeResponseAnswers);
    s.GraphingAnswers = []; s.DesmosGraphBuilderAnswers = [];
    steps.push(s);
  }
  return { Id: U(), Name: '', Description: '', Difficulty: 'Medium', Steps: steps,
           Variables: [], Expressions: [], Graphs: [], DesmosGraphs: [], Tags: [] };
}

// The bulk endpoint has no Folder field (the folder is picked in the upload dialog) and reads
// each step's answers from Steps[].Answers, so drop editor-only fields and mirror the answers.
function finish(p) {
  for (const k of ['Folder', 'FolderId', 'Permissions', 'Version', 'ProcessedId', 'ProcessStatus', 'IsAssigned',
                   'Shared', 'GraphsWithErrors', 'StepsHaveErrors', 'DateCreated', 'DateUpdated', 'Status', 'Details'])
    delete p[k];
  p.Id = U();
  // Measured by test uploads, 2026-11-06 (QB Collector 4.38.1 uses the same rules):
  //  - settings go as TEXT, the way the editor stores them: a JSON false is stored as "False",
  //    the text "false" is stored as "false" like a question saved in the editor;
  //  - each answer goes ONCE, in Answers: an upload with the typed list emptied stored every answer.
  const asText = md => { for (const k of Object.keys(md)) { const v = md[k]; if (typeof v === 'boolean') md[k] = v ? 'true' : 'false'; else if (typeof v === 'number') md[k] = String(v); } };
  const fixStep = st => {
    // CheckUnsimplifiedCoefficientInFractions (plural) is an old misspelling some questions still store
    // next to the right key; Bulk Upload rejects it ("Metadata key ... is not recognised", BEG 3e 2.R.1-2).
    if (st.Metadata) { delete st.Metadata.StartingGraph; delete st.Metadata.StartingDesmosGraph; delete st.Metadata.CheckUnsimplifiedCoefficientInFractions; asText(st.Metadata); }
    delete st.DesmosGraphBuilderAnswers;
    if (st.Type === 'MultipleChoice') { st.FreeResponseAnswers = []; st.Answers = clone(st.MultipleChoiceAnswers || []); st.MultipleChoiceAnswers = []; }
    else if (st.Type === 'FreeResponse') { st.MultipleChoiceAnswers = []; st.Answers = clone(st.FreeResponseAnswers || []); st.FreeResponseAnswers = []; }
    if (!st.GraphingAnswers || st.Type !== 'Graphing') st.GraphingAnswers = [];
    if (st.StepByStep && st.StepByStep.Steps) st.StepByStep.Steps.forEach(fixStep);
  };
  p.Steps.forEach(fixStep);
  fillSetMathML(p);
  return p;
}

// The QB editor fills Variables[].SetMathML when a question is SAVED; the Writer
// leaves it null because the editor's Save fills it. Bulk upload never goes
// through that Save, so with SetMathML null the answer boxes come in EMPTY until
// someone opens and saves each question (BEG 3e 9.2, 2026-10-24: the model dump
// of a saved question had SetMathML filled, an unsaved one had it null, and
// nothing else differed). Build it the way the editor does: a numeric cell in a
// column that an expression or an answer box uses becomes
// <mn data-latex="9">9</mn> (a negative one <mrow><mo data-latex="-">−</mo><mn ...>),
// every other cell is ''.
function fillSetMathML(p) {
  const used = new Set(), inAnswer = new Set();   // inAnswer: columns an answer box holds
  const scan = t => { for (const m of String(t || '').matchAll(/(?:\\variable\[|@Variable\.)(\w+)[\]\[]+(\w+)\]/g)) used.add(m[1] + '|' + m[2]); };
  for (const e of p.Expressions || []) { scan(e.Value); scan(e.MathML); }
  const scanStep = st => {
    for (const k of ['FreeResponseAnswers', 'MultipleChoiceAnswers', 'Answers'])
      for (const a of st[k] || []) for (const tb of a.TextBoxes || []) { scan(tb.Value); scan(tb.MathML);
        for (const m of `${tb.Value || ''} ${tb.MathML || ''}`.matchAll(/(?:\\variable\[|@Variable\.)(\w+)[\]\[]+(\w+)\]/g)) inAnswer.add(m[1] + '|' + m[2]); }
    if (st.StepByStep && st.StepByStep.Steps) st.StepByStep.Steps.forEach(scanStep);
  };
  p.Steps.forEach(scanStep);
  const colName = i => { let s = ''; i += 1; while (i) { const r = (i - 1) % 26; s = String.fromCharCode(65 + r) + s; i = Math.floor((i - 1) / 26); } return s; };
  const num = x => {
    const v = String(x);
    // Plain digits, decimals, and thousands with commas ("10,200": the house plain-comma
    // dialect pairs with <mn>). The comma form is not yet confirmed against a saved dump.
    if (!/^-?\d{1,3}(,\d{3})+(\.\d+)?$|^-?\d+(\.\d+)?$|^-?\.\d+$/.test(v)) return '';
    const a = v.replace(/^-/, '');
    const mn = `<mn data-latex="${a}">${a}</mn>`;
    return v.startsWith('-') ? `<mrow><mo data-latex="-">\u2212</mo>${mn}</mrow>` : mn;
  };
  // Learn shows an expression's <mtext>@Variable.X[C]</mtext> by putting that cell's SetMathML in its
  // place, NOT the cell text: with SetMathML '' the spot is BLANK (DIS 4e Arkansas Tech Bonus, Learn walk
  // 2026-11-18: "Of the 80 penalty kicks, [ ] were missed" for the word "eight"; "between [ ] pounds and
  // [ ] pounds" for 27{,}000; "28.4444 ÷ 2 [ ] 14.2222" for a sign cell; the empty numerator of a sum
  // cell, which in a bare mfrac showed MathJax's yellow "mfrac"). A cell in <mo>/<mi> or in prose shows
  // its text and is unaffected. So every non-empty cell of a column an expression holds in <mtext> gets
  // its MathML here; a cell the converter cannot read stops the build (cellMathMLErrors).
  const inMtext = new Set();
  const shownBlob = JSON.stringify([p.Header, p.QuestionHeader, p.Steps]);
  const shownExpr = new Set([...shownBlob.matchAll(/@Expression\[(\d+)\]/g)].map(m => +m[1]));
  // a cell written as \text{\variable[..][C]} is drawn from its text, upright, and needs nothing
  // (4.3.Bonus6 "East : 45 - 23 = 22", seen in Learn 2026-11-18 with SetMathML empty)
  const inText = new Set();
  for (const e of (p.Expressions || []).filter(e => shownExpr.has(+e.Index))) {
    for (const m of String(e.Value || '').matchAll(/\\text\{\s*\\variable\[(\w+)\]\[(\w+)\]\s*\}/g)) inText.add(m[1] + '|' + m[2]);
    for (const m of String(e.MathML || '').matchAll(/<mtext[^>]*>\s*@Variable\.(\w+)\[(\w+)\]\s*<\/mtext>/g)) inMtext.add(m[1] + '|' + m[2]);
  }
  // NOT always drawn: BEG 4e 8.5.RD2 (\text{\variable} in an \eqalign, SetMathML empty) showed its city names
  // BLANK in Learn on 2026-12-19. Say so, so the question is looked at in Learn or the word moved to prose.
  for (const k of inText) if (inMtext.has(k)) {
    const [vn, col] = k.split('|'), v = (p.Variables || []).find(x => x.Name === vn);
    const ci = [...col].reduce((a, ch) => a * 26 + ch.charCodeAt(0) - 64, 0) - 1;
    const word = v && Array.isArray(v.Set) && v.Set.map(r => String(r[ci] ?? '')).find(x => /[A-Za-z]{2}/.test(x));
    if (word) console.error(`WARNING  ${p.Name}: ${vn}[${col}] puts words (${JSON.stringify(word.slice(0, 40))}) inside an expression; Learn may show them BLANK (8.5.RD2, 2026-12-19). Keep the words in plain text.`);
  }
  for (const k of inText) inMtext.delete(k);
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const cellMML = x => {
    const v = String(x).trim();
    if (!v) return '';
    const n = num(v); if (n) return n;
    if (v === '=') return '<mo data-latex="=">=</mo>';
    if (v === '$') return '<mo data-latex="$">$</mo>';   // money sign column: QB's own stored form (BEG 4e 3.2.CQ1, read-back 2026-12-22, 26 versions)
    if (v === '\u2248' || v === '&#x2248;' || v === '\\approx') return '<mo data-latex="\\approx">\u2248</mo>';
    let m;
    if ((m = v.match(/^(-?)(\d{1,3}(?:\{,\}\d{3})+(?:\.\d+)?)$/))) {          // 27{,}000 (house thousands)
      const shown = m[2].replace(/\{,\}/g, ',');
      const mn = `<mn data-latex="${m[2]}">${shown}</mn>`;
      return m[1] ? `<mrow><mo data-latex="-">\u2212</mo>${mn}</mrow>` : mn;
    }
    if ((m = v.match(/^([A-Za-z])_\{?(\d+)\}?$/))) return `<msub data-latex="${esc(v)}"><mi>${m[1]}</mi><mn>${m[2]}</mn></msub>`;  // Q_{3}
    // A house-minus number ("\u22128") and a data list ("8.17, 8.02, \u22121.5": a comma AND a space after each
    // value, so a thousands comma is never read as a list) take the form QB's own editor stored for them (QB
    // read-back 2026-12-20: BEG 3e 3.2.PCN1, 8.5.PCN10, 8.5.PCN13, BEG 2e 8.5.24).
    const one = s => { const k = s.match(/^([-\u2212]?)(\d+(?:\.\d+)?|\.\d+)$/); if (!k) return null;
      const mn = `<mn data-latex="${k[2]}">${k[2]}</mn>`; return k[1] ? `<mo data-latex="${k[1]}">\u2212</mo>${mn}` : mn; };
    if ((m = v.match(/^\((\u2212\d+(?:\.\d+)?)\)$/)))                              // "(\u22128)", 3.2.PCN1
      return `<mrow><mo data-latex="(" stretchy="false">(</mo>${one(m[1])}<mo data-latex=")" stretchy="false">)</mo></mrow>`;
    const list = v.split(', ').map(one);
    if (list.every(Boolean)) return `<mrow>${list.join('<mo data-latex=",">,</mo>')}</mrow>`;
    // A WORD cannot go through an expression: Learn drew "eight" as five italic math letters (e·i·g·h·t,
    // read letter by letter) even with an <mtext> SetMathML (ATU 7.4.Bonus3, 2026-11-18). Keep word cells in
    // prose (@Variable outside any expression) and give number versions inline MathML in the cell.
    if (/^[A-Za-z][A-Za-z '\-]*$/.test(v)) return null;
    // Numbers separated only by spaces (a stem-and-leaf row "2 4 4 5 5") are not a sum: joining them wrote
    // <mn>24455</mn> (BEG 4e 9.1.TB5, 151 cells, multi-reviewer walk 2026-12-05). Refuse, so the build stops;
    // such a cell belongs in <mn>@Variable.X[C]</mn> (Learn shows <mn> cell text as typed, spaces kept; the
    // \text{} route still drew the leaves run together in Learn, 9.1.TB5 walk 2026-12-05).
    if (/\d\s+[\d.]/.test(v)) return null;
    if (/^[\d.+\-()\s]+$/.test(v) && /\d/.test(v)) {                         // a sum such as 3+(-2)+7
      const toks = v.replace(/\s+/g, '').match(/\d+(?:\.\d+)?|[+\-()]/g) || [];
      if (toks.join('') !== v.replace(/\s+/g, '')) return null;
      return '<mrow>' + toks.map(t => /\d/.test(t) ? `<mn>${t}</mn>` : `<mo>${t === '-' ? '\u2212' : t}</mo>`).join('') + '</mrow>';
    }
    return null;
  };
  for (const v of p.Variables || []) {
    if (!Array.isArray(v.Set)) continue;
    v.SetMathML = v.Set.map((row, r) => row.map((cell, c) => {
      const key = v.Name + '|' + colName(c);
      if (inMtext.has(key)) {
        const mml = cellMML(cell);
        if (mml === null) { cellMathMLErrors.push(`${p.Name}: ${v.Name}[${colName(c)}] version ${r + 1} = ${JSON.stringify(String(cell).slice(0, 60))} is shown through <mtext> in an expression but has no MathML form; Learn would show it blank`); return ''; }
        return mml;
      }
      // An answer box cell with house thousands (12{,}200.000) needs its form too: left '', Learn's Explain Error
      // failed (HTTP 500) on that wrong answer in 11 versions of BEG 4e 3.2.CQ1 (deploy + Learn, 2026-12-22).
      if (inAnswer.has(key) && /^-?\d{1,3}(?:\{,\}\d{3})+(?:\.\d+)?$/.test(String(cell).trim())) return cellMML(cell);
      return used.has(key) ? num(cell) : '';
    }));
  }
}
const cellMathMLErrors = [];

const DMAP = { low: 'Low', easy: 'Low', medium: 'Medium', high: 'High', hard: 'High' };
// QB Question Tags (released 2026-12-17; tools/bulk_upload/QB_Question_Tags.md). A writer file names its tags in
// qbTags (QB Collector 4.39.5+) and Test Only in _testOnly; the bulk file sends them as Tags [{Tag: N}]. Tested
// 2026-12-17: an upload with all 21 kept every one. A name not in this list stops the build (tagErrors).
const QB_TAGS = { 'Applications': 2, 'Agriculture and Horticulture': 3, 'Allied Health': 4, 'Automotive': 5, 'Aviation': 6,
  'Business': 7, 'CAD/Drafting': 8, 'Construction': 9, 'Culinary Arts': 10, 'Electronics': 11, 'Fire Fighting': 12, 'HVAC': 13,
  'Industrial Trades': 14, 'Interactive Graphing': 15, 'Lifestyle': 16, 'Landscaping': 17, 'Manufacturing': 18,
  'Online Only': 19, 'Personal Finance': 20, 'Welding': 21 };
const tagErrors = [];
function tagsFor(q, f) {
  const keys = [];
  if (q._testOnly === true || q.testOnly === true) keys.push(1);
  if (q.qbTags != null && !Array.isArray(q.qbTags)) { tagErrors.push(`${path.basename(f)} | ${q.name}: qbTags is not a list`); return []; }
  for (const name of q.qbTags || []) {
    const k = QB_TAGS[String(name).trim()];
    if (!k) tagErrors.push(`${path.basename(f)} | ${q.name}: "${name}" is not a QB tag (see QB_Question_Tags.md)`);
    else if (!keys.includes(k)) keys.push(k);
  }
  return keys.sort((a, b) => a - b).map(k => ({ Tag: k }));
}
const args = process.argv.slice(2); let out = null; const inputs = []; let gateOverride = null; let newQuestions = false;
for (let i = 0; i < args.length; i++) {
  if (args[i] === '-o') out = args[++i];
  else if (args[i] === '--gate-override') gateOverride = args[++i];
  else if (args[i] === '--new-questions') newQuestions = true;
  else inputs.push(args[i]);
}
if (!inputs.length) { console.error('Usage: node make_bulk.js <folder or file> [...] [-o output.json] [--new-questions | --gate-override "<reason>"]'); process.exit(1); }

// A sibling skill's script, found in this repo layout (skills side by side), the company
// marketplace layout (plugins/<plugin>/skills/...) or an installed plugin cache
// (<marketplace>/<plugin>/<version>/skills/...): the converter (hawkes-qb) and the gate and
// validator (hawkes-stat) can sit in different plugins.
function findSkillScript(envVar, skill, rel) {
  const hits = [process.env[envVar]];
  let dir = path.resolve(__dirname, '..');
  for (let up = 0; up < 7; up++) {
    dir = path.dirname(dir);
    hits.push(path.join(dir, skill, rel), path.join(dir, 'skills', skill, rel),
      path.join(dir, 'plugins', 'hawkes-skills', 'skills', skill, rel),
      path.join(dir, 'hawkes-skills', 'plugins', 'hawkes-skills', 'skills', skill, rel));
    let subs = [];
    try { subs = fs.readdirSync(dir, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name); } catch (e) { }
    for (const sub of subs) {
      hits.push(path.join(dir, sub, 'skills', skill, rel));
      let vers = [];
      try { vers = fs.readdirSync(path.join(dir, sub), { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name); } catch (e) { }
      for (const v of vers) hits.push(path.join(dir, sub, v, 'skills', skill, rel));
    }
  }
  return hits.find(g => g && fs.existsSync(g));
}

// NEW QUESTIONS (author, 2026-11-18): writers building new questions (not rebuilds of live
// ones) are not run through the rebuild content gate. Every writer file must still pass the
// house validator with 0 errors, or no file is written.
if (newQuestions) {
  if (gateOverride) { console.error('Use --new-questions or --gate-override, not both.'); process.exit(1); }
  const { spawnSync } = require('child_process');
  const validator = findSkillScript('HAWKES_VALIDATOR', 'hawkes-beg-authoring-rules', path.join('scripts', 'validate_format_b.py'));
  if (!validator) { console.error('REFUSED: the validator (hawkes-beg-authoring-rules/scripts/validate_format_b.py) was not found. Set HAWKES_VALIDATOR to its path. No file was written.'); process.exit(1); }
  const list = [];
  for (const a of inputs) {
    if (fs.statSync(a).isDirectory()) fs.readdirSync(a).filter(f => f.toLowerCase().endsWith('.json') && !f.startsWith('_')).forEach(f => list.push(path.join(a, f)));
    else list.push(a);
  }
  const bad = [];
  for (const f of list) {
    const r = spawnSync('python', [validator, f], { encoding: 'utf8' });
    if (r.status !== 0) bad.push(path.basename(f) + ':\n' + ((r.stdout || '') + (r.stderr || '')).split('\n').filter(l => /^ERROR|error/.test(l)).slice(0, 8).join('\n'));
  }
  if (bad.length) {
    console.error('\nREFUSED: these writer files do not pass the validator (0 errors needed):\n' + bad.join('\n\n') + '\nNo file was written.\n');
    process.exit(1);
  }
  console.log(`New questions: ${list.length} writer file(s) pass the validator (the rebuild content gate does not apply).`);
}

// CONTENT GATE (author, 2026-11-17): no upload file is built unless the content gate has
// checked EVERY version of EVERY question in the folder and passed, on these exact files
// (the report stores each file's SHA-256, so any later edit makes it stale). Run:
//   python <skills>/hawkes-qb-rebuild/scripts/content_gate/gate.py run <folder>
// The only way past is --gate-override "<reason>", which is printed and saved next to the output.
// New questions (--new-questions) skip it and pass the validator instead (above).
if (!newQuestions) {
  const { spawnSync } = require('child_process');
  const gate = findSkillScript('HAWKES_CONTENT_GATE', 'hawkes-qb-rebuild', path.join('scripts', 'content_gate', 'gate.py'));
  if (!gate && !gateOverride) { console.error('REFUSED: the content gate (gate.py) was not found. Set HAWKES_CONTENT_GATE to its path. No file was written.'); process.exit(1); }
  const folders = [...new Set(inputs.map(a => fs.statSync(a).isDirectory() ? a : path.dirname(a)))];
  const failed = [];
  for (const d of (gate ? folders : [])) {
    const r = spawnSync('python', [gate, 'verify', d], { encoding: 'utf8' });
    if (r.status !== 0) failed.push(d + ': ' + ((r.stdout || '') + (r.stderr || '')).trim());
  }
  if (failed.length && !gateOverride) {
    console.error('\nREFUSED: the content gate has not passed for these files.\n  ' + failed.join('\n  ') +
      '\nRun the gate (gate.py run <folder>), fix every FAIL or get each exception approved, then build again.\n' +
      'No file was written.\n');
    process.exit(1);
  }
  if (failed.length) console.error('\nWARNING: content gate OVERRIDDEN: ' + gateOverride + '\n  ' + failed.join('\n  ') + '\n');
}

const files = [];
for (const a of inputs) {
  if (fs.statSync(a).isDirectory())
    fs.readdirSync(a).filter(f => f.toLowerCase().endsWith('.json')).sort((x, y) => x.localeCompare(y, undefined, { numeric: true }))
      .forEach(f => files.push(path.join(a, f)));
  else files.push(a);
}
if (!out) { const first = inputs[0].replace(/[\\/]+$/, ''); out = path.join(path.dirname(first), path.basename(first, '.json') + '_bulk_upload.json'); }

// HARD ERROR (author, 2026-11-06): every free-response step must SET both
// DecimalAccuracy and ShowPreviousStepAnswer in its own metadata. Bulk upload
// does not apply QB's defaults the way the editor's Save does:
//  - no DecimalAccuracy: QB shows 6 but grades by whole numbers (proven 2026-11-05);
//  - no ShowPreviousStepAnswer: students see the previous step's answer although
//    Question Builder shows the setting as off (reported by Elite, 2026-11-06).
// The Writer would fill silent defaults ('6', false), so check the SOURCE, before
// the engine runs, and write nothing if any question fails.
const REQUIRED = ['DecimalAccuracy', 'ShowPreviousStepAnswer'];
function missingSettings(q) {
  const out = [];
  q.steps.forEach((s, i) => {
    if (String(s.answerType || '').toLowerCase() !== 'freeresponse') return;
    const m = s.metadata || {};
    const miss = REQUIRED.filter(k => m[k] === undefined || m[k] === null || m[k] === '');
    if (miss.length) out.push(`step ${i + 1}: ${miss.join(' and ')} not set`);
  });
  return out;
}
// Safety net on the finished payload: every free-response step and sub-step
// carries both keys in Metadata (guards against an engine change).
function payloadMissing(p) {
  const out = [];
  const walk = (st, label) => {
    if (st.Type === 'FreeResponse') {
      const miss = REQUIRED.filter(k => !st.Metadata || st.Metadata[k] === undefined || st.Metadata[k] === null || st.Metadata[k] === '');
      if (miss.length) out.push(`${label}: ${miss.join(' and ')} missing in the upload file`);
    }
    if (st.StepByStep && st.StepByStep.Steps) st.StepByStep.Steps.forEach((s, j) => walk(s, `${label} Step-By-Step ${j + 1}`));
  };
  p.Steps.forEach((st, i) => walk(st, `step ${i + 1}`));
  return out;
}

const result = [], skipped = [], errors = [], inherited = [];
for (const f of files) {
  let data;
  try { data = JSON.parse(fs.readFileSync(f, 'utf8').replace(/^﻿/, '')); } catch (e) { skipped.push([f, 'not valid JSON']); continue; }
  for (const q of (Array.isArray(data) ? data : [data])) {
    if (!q || !Array.isArray(q.steps) || !q.steps.length) { skipped.push([f, 'not a Format B writer question (no steps)']); continue; }
    const miss = missingSettings(q);
    if (miss.length) { errors.push([path.basename(f), q.name, miss]); continue; }
    q.steps.forEach((s, i) => (Array.isArray(s.stepByStep) ? s.stepByStep : []).forEach((sb, j) => {
      if (String(sb.answerType || 'freeResponse').toLowerCase() === 'freeresponse' && (sb.metadata || {}).DecimalAccuracy === undefined)
        inherited.push(`${q.name} step ${i + 1} Step-By-Step ${j + 1}`);
    }));
    const p = JSON.parse(W.patchPayloadWith(JSON.stringify(seedFor(q)), q));
    const pm = payloadMissing(p);
    if (pm.length) { errors.push([path.basename(f), q.name, pm]); continue; }
    const dl = String(q.difficulty || '').trim().toLowerCase();
    if (DMAP[dl]) p.Difficulty = DMAP[dl];
    p.Tags = tagsFor(q, f);
    result.push(finish(p));
    console.log('ok   ', path.basename(f), '|', q.name, '|', p.Steps.length, 'step(s) |', p.Difficulty);
  }
}
for (const [f, why] of skipped) console.log('skip ', path.basename(f), '|', why);
if (errors.length) {
  console.error(`\nERROR  ${errors.length} question(s) do not set Decimal Accuracy and Show Previous Step Answer on every free-response step.`);
  console.error('       Set both in each step\'s metadata (for example "DecimalAccuracy": "2", "ShowPreviousStepAnswer": false). No file was written.\n');
  for (const [f, name, miss] of errors) console.error(`ERROR  ${f} | ${name} | ${miss.join('; ')}`);
  process.exit(1);
}
if (cellMathMLErrors.length) {
  console.error(`\nERROR  ${cellMathMLErrors.length} cell(s) an expression shows through <mtext> have no MathML form, so Learn would show them blank. No file was written.`);
  for (const s of cellMathMLErrors.slice(0, 40)) console.error('ERROR  ' + s);
  process.exit(1);
}
if (inherited.length) {
  console.log(`\nNOTE  ${inherited.length} free-response Step-By-Step sub-step(s) take the main step's Decimal Accuracy (none of their own); check that is the right number of places:`);
  for (const s of inherited) console.log('      ' + s);
}
if (tagErrors.length) {
  console.error(`\nERROR  ${tagErrors.length} QB tag problem(s). Use the tag names exactly as QB_Question_Tags.md lists them. No file was written.\n`);
  for (const e of tagErrors) console.error('ERROR  ' + e);
  process.exit(1);
}
if (!result.length) { console.error('No questions converted.'); process.exit(1); }
// QB's Bulk Upload refuses a file over 5 MB (seen 2026-10-24 on BEG 3e 9.2:
// 18 questions, 7 MB pretty-printed). Write compact JSON, and when that is
// still too big, split into _part1, _part2, ... each under the limit, keeping
// the questions in name order. Upload every part once, into the same folder.
const LIMIT = 4.8e6;   // bytes, a margin under QB's 5 MB
const size = a => Buffer.byteLength(JSON.stringify(a));
const parts = [[]];
for (const q of result) {
  const cur = parts[parts.length - 1];
  if (cur.length && size(cur.concat([q])) > LIMIT) parts.push([q]); else cur.push(q);
}
for (const q of result) if (size([q]) > LIMIT) console.log('WARN  one question is over the 5 MB upload limit on its own:', q.Name);
const base = out.replace(/\.json$/i, '');
const outFiles = parts.length === 1 ? [out] : parts.map((_, i) => `${base}_part${i + 1}.json`);
parts.forEach((part, i) => {
  fs.writeFileSync(outFiles[i], JSON.stringify(part));
  console.log(`\n${part.length} question(s) -> ${outFiles[i]}  (${(size(part) / 1e6).toFixed(2)} MB)`);
});
console.log(`engine: ${writerFile}${parts.length > 1 ? `  |  ${parts.length} files: upload each once, same folder` : ''}`);
if (gateOverride) {
  fs.writeFileSync(base + '.GATE_OVERRIDE.txt', 'Built WITHOUT a passing content gate.\nReason given: ' + gateOverride +
    '\nDate: ' + new Date().toISOString() + '\n');
  console.log('GATE OVERRIDE recorded in ' + base + '.GATE_OVERRIDE.txt');
}
