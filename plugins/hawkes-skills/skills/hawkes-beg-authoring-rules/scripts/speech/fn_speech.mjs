// Function names Learn reads as multiplication: "q norm times open paren 1 minus ...".
// Learn (MathJax 4.1, ClearSpeak) reads a name followed by '(' as a product unless it recognises the
// name as a function -- and that depends on the argument, not only the name (pnorm, sqrt and RND read "of"
// in one formula and "times" in another). So this check asks the same speech engine, not a regex.
// Calibrated 2026-11-23: the engine's speech for BEG4 8.1.RD1 matched the Learn page word for word.
//
// stdin: one Format B question (JSON). stdout: JSON list of findings
//   {where, name, before, after}: inserting <mo>&#x2061;</mo> after `name` turns its "times open paren" into
//   "of open paren" and changes nothing else -- the fix validate_format_b asks for.
// Setup once: npm install (in this folder). Used by validate_format_b.check_function_speech.
import SREmod from 'speech-rule-engine';
const SRE = SREmod.default || SREmod;

const FA = '<mo>&#x2061;</mo>';
const NAME = /(?:<mrow\b[^>]*aria-label="[^"]*"[^>]*>\s*<mtext>[A-Za-z][A-Za-z0-9.]*<\/mtext>\s*<\/mrow>|<mi\b[^>]*>[A-Za-z]{2,}<\/mi>|<mtext\b[^>]*>[A-Za-z][A-Za-z0-9.]*<\/mtext>)/.source;
const TAIL1 = /(?:\s*<\/mrow>)*/.source;
const TAIL2 = /(\s*(?:<mrow\b[^>]*>\s*)?<mo\b[^>]*>\(<\/mo>)/.source;
const PAT = new RegExp('(' + NAME + TAIL1 + ')' + TAIL2, 'g');
const fill = s => s.replace(/@Variable\.\w+\[\w+\]/g, '0.25').replace(/@Expression\[\d+\]/g, '0.25');
const speak = s => { try { return SRE.toSpeech(fill(s)); } catch { return null; } };
const times = s => (s.match(/ times open paren/g) || []).length;
const ofs = s => (s.match(/ of open paren/g) || []).length;
const norm = s => s.replace(/ (?:times|of) open paren/g, ' X open paren');

function findings(math, where) {
  const out = [];
  const a = speak(math);
  if (!a || !times(a)) return out;
  for (const m of math.matchAll(PAT)) {
    const pos = m.index + m[1].length;
    const b = speak(math.slice(0, pos) + FA + math.slice(pos));
    if (b && times(b) < times(a) && norm(a) === norm(b) && ofs(b) - ofs(a) === times(a) - times(b)) {
      const lead = math.slice(0, m.index).match(/<mi\b[^>]*>([a-z])<\/mi>\s*$/);   // split R name: q + norm
      const name = (lead ? lead[1] + ' ' : '') + m[1].replace(/<[^>]+>/g, '').trim();
      out.push({ where, name, before: a.slice(0, 160), after: b.slice(0, 160) });
    }
  }
  return out;
}

let raw = '';
for await (const chunk of process.stdin) raw += chunk;
const d = JSON.parse(raw);
await SRE.setupEngine({ locale: 'en', domain: 'clearspeak', modality: 'speech', style: 'default' });
await SRE.engineReady();
const res = [];
for (const e of d.expressions || []) res.push(...findings(e.mathml || '', `expressions[${e.index}]`));
(d.variables || []).forEach((v, vi) => (v.set || []).forEach((row, ri) => (row || []).forEach((c, ci) => {
  if (typeof c !== 'string' || !c.includes('<math')) return;
  for (const mm of c.match(/<math\b[\s\S]*?<\/math>/g) || []) res.push(...findings(mm, `variables[${vi}].set[${ri}][${ci}]`));
})));
process.stdout.write(JSON.stringify(res));
