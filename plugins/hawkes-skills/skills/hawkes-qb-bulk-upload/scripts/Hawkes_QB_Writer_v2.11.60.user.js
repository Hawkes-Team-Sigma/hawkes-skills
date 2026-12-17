// ==UserScript==
// @name         Hawkes QB Writer v2.0
// @namespace    http://tampermonkey.net/
// @version      2.11.60
// @description  v2.11.60: QB Question Tags (released 2026-12-17). A writer file's qbTags (tag names as QB shows them, e.g. ["Applications", "Business"]; QB Collector 4.39.5 scrapes them so) replace the question's Question Tags, and _testOnly true/false sets or clears Test Only, in the save and on the editor screen. A file with neither leaves the question's tags alone; a name QB does not have is left out with a warning. bulkReplace still keeps the question's own tags. PREVIOUS: v2.11.59: a free-response answer that is a NEGATIVE variable or table value (-\variable[Table][C]) now gets its MathML (<mo>&#x2212;</mo> then <mtext>@Variable.Table[C]</mtext>, the form QB's editor saves). It got none, because only a bare \variable[..][..] was recognised, so make_bulk and the deploy file sent the answer box without MathML (BEG 3e 11.3.2 copies, found 2026-12-16 by converting the fast Collector's writer files back and comparing with QB). PREVIOUS: v2.11.58: FIX an empty hint never reached QB. A writer file with "hint": "" (the house rule removes the hint where a step has a Step-By-Step) left QB's OLD Hint in place, because every hint writer skipped an empty value. When that old Hint used an expression the file had since deleted, QB saved with 'No expression[16] was found' and the question could not be previewed or assigned (BEG 4e 4.4.DIS4, 2026-12-04). An explicit empty hint now removes the Hint QB already holds (Hint set to null, as on a question with no hint; a question with no Hint, such as a bulk-upload seed, is left as it is) on every path; a file with no hint key still leaves QB's Hint alone. Solution and General Explain Error are unchanged. (2.11.57, built from 2.11.54 on 2026-12-04, is withdrawn: it lost the 2.11.56 minimize button and left an empty Hint object, which QB refused to save.) PREVIOUS: v2.11.56: a minimize button (−) folds the panel into a small HQ Writer button in its corner; remembered across pages; the panel stays on the page hidden so the batch runner still works. v2.11.55: NEW _writerMode "bulkReplace" updates an existing question in place from a fixed QB question in Bulk Upload shape, with nothing converted. File: {"name": "...", "_writerMode": "bulkReplace", "bulk": {<one Bulk Upload question>}}. On the armed save the Description, Header, QuestionHeader, Steps, Variables (Set and SetMathML) and Expressions of the question on screen are replaced by the file's, both in the editor scope (so the batch runner's second, disarmed save keeps them) and in the save payload. The question's own Id, Name, Difficulty, folder and tags are kept. Steps are matched by Id so the editor keeps its step objects; an answer list missing from the file (MultipleChoiceAnswers / FreeResponseAnswers) is filled from Answers. Built 2026-11-12 to update the Arkansas Tech DIS 4e Bonus folder with its fixed questions. PREVIOUS: v2.11.54: FIX difficulty Low and High were ignored. The writer only knew Easy / Medium / Hard, so a file marked Low or High (217 files in the library) left the question at its old level; tested 2026-10-22 with the batch runner on BEG 4e 1.1.TH1 (High) and 1.2.TH1 (Low), both stayed Medium while Easy and Hard changed. Low now maps to Low (0) and High to High (2). PREVIOUS: v2.11.53: FIX 400 "Unexpected character encountered while parsing value: {. Path 'Steps[0].StepByStep.Steps[0].Metadata.StartingDesmosGraph'" (DIS 4e 16.1.12, 2026-10-19). The server parses Metadata.StartingDesmosGraph as a STRING, exactly like StartingGraph (v2.11.47). Writer files exported by older collectors carry QB's in-memory Desmos object ({Width, Height, Options, Settings, Expressions, ...}) in every Step-By-Step sub-step's metadata, and Object.assign pushed it into subMetadata. The final clean-up pass, which runs on EVERY question save armed or not, now drops any non-string StartingGraph or StartingDesmosGraph from every step and sub-step Metadata; the sub-step builder drops them too. Nothing authored is lost: SBS graphing is unsupported (v2.11.35) and a string value is left alone. PREVIOUS: v2.11.52: FIX the same 400 "Metadata key 'TextBoxSize' is not recognised" still came back on saves the writer did not patch (BEG 4e 3.3.CQ1_Elite, 2026-10-07). The XHR interceptor only ran patchPayload while a question was ARMED, so any later save from the editor (a second save, an edit by hand, a question saved by an older writer whose stored Metadata still carries TextBoxSize) went out untouched. The rejected-key clean-up now runs on EVERY question save, armed or not; nothing else in an unarmed save is changed. PREVIOUS: v2.11.51: FIX 400 "Metadata key 'X' is not recognised". The QB server now rejects Metadata.TextBoxSize, Metadata.Separator and Metadata.MCAnswersPerLine on a free-response step (measured on BEG 4e 2.2.TH7, 2026-10-02: question.Steps[1].Separator / .TextBoxSize / .MCAnswersPerLine). TextBoxSize is already mirrored onto the step field (v2.11.43), so the Metadata copy carried nothing; Separator and MCAnswersPerLine were writer defaults. A final pass now removes TextBoxSize from every step's Metadata and removes Separator and MCAnswersPerLine from free-response steps and sub-steps. Multiple-choice Metadata is untouched. PREVIOUS: v2.11.50: FIX the answer-order lock still never reached the ANSWER field on a COLLAPSED multi-box step. v2.11.49 fixed the four `multipleAnswers` FR branches and left the four `multipleTextBoxes` COLLAPSE branches (scope + payload, nativeSynthesis + multiStepMixed) -- which is the DEFAULT path for multiStepMixed (qStep.frPattern || 'multipleTextBoxes'), so the shape that needs the lock most never got it. Each collapse branch trims FreeResponseAnswers to one entry, sets the STEP field (AllAnswersAreLocked) and then fills that answer's Value/Credit/Order/TextBoxes -- never OrderLocked. The literal in the push() is not enough on its own: the trim REUSES the editor's existing answer object when there is one, so the push only runs on an empty array. Measured on BEG 4e 5.4.RD2 (2026-09-20): edit screen Locked, /questions/preview/{id} returned orderLocked:false, a swap between the Spring and Summer boxes still scored. All four now assign fr.OrderLocked explicitly AFTER the TextBoxes are built and BEFORE the Answers[] mirror, honouring an authored qa.orderLocked on any of the collapsed answers and otherwise deriving it from TextBoxes.length > 1 -- the same trigger the step field uses, so the two can no longer disagree. The collapsed answer is what survives the fold, so an authored orderLocked on the source answers reaches QB for the first time. Same 'fixed one half' pattern as v2.11.43, v2.11.46, v2.11.48 and v2.11.49. PREVIOUS: v2.11.49: FIX the answer-order lock never reached the ANSWER field on a main step. The four `multipleAnswers` FR branches (scope + payload, nativeSynthesis + multiStepMixed) create each FreeResponseAnswer with OrderLocked:false and never revisit it; only the STEP field was set, via anyAnswerHasMultiBox(). QB reads the two independently -- the EDIT SCREEN reads Steps[i].AllAnswersAreLocked and the PREVIEW reads Answers[j].OrderLocked (confirmed 2026-09-04 on 3.2.RD1: edit said Locked, the /questions/preview/{id} GET returned orderLocked:false, and a pasted question kept a swappable answer order). v2.11.48 fixed exactly this for the SBS builders and left the main-step twins; each now uses the same expression, honouring an authored qa.orderLocked and otherwise deriving it from qa.textBoxes.length > 1 -- the same trigger the step field uses, so the two can no longer disagree. PREVIOUS: v2.11.48: SBS sub-step text boxes never got preview dimensions, so an authored Step-By-Step Text Box Size still rendered as 'Auto'. v2.11.43 established that the editor derives the size it DISPLAYS from each TextBox's PreviewWidthPx/PreviewHeightPx and that a save carrying TextBoxSize 'Small' with null dims makes the server store 'Auto' -- but snapshotPreviewDims/restorePreviewDims walked payload.Steps[] ONLY and never descended into st.StepByStep.Steps[], while every SBS TextBox builder writes PreviewHeightPx/PreviewWidthPx null. So v2.11.46 fixed one half (the sub-step now carries TextBoxSize 'Small' in the model, which collector v4.25 faithfully scrapes) and the other half still reverted: 6.2.CQ2's z-score sub-step scrapes as 'Small' and the QB editor shows 'Text Box Size: Auto' on the same step. That divergence is why a scrape could not be used to verify the setting -- the model field and the rendered size disagreed. Both passes now share allSizableSteps(), which flattens each step followed by its SBS sub-steps in a stable order, so a sub-step whose TextBoxSize we set gets that size's dims (Small 100x30, Medium 200x60, Large 300x90) exactly like a question step. No other behaviour changes; the ordering is identical between snapshot and restore. PREVIOUS: v2.11.47: guards Metadata.StartingGraph on SBS sub-steps. The server parses it as a STRING; collector v4.25 briefly scraped QB's in-memory object ({Xml, Json, PreviewXml, errors}) and Object.assign pushed it into subMetadata, producing a 400 "Unexpected character encountered while parsing value: {" against Steps[0].StepByStep.Steps[0].Metadata.StartingGraph. Collector v4.26 no longer emits it; this drops any non-string value so an older collector cannot reproduce the failure. SBS graphing is unsupported (v2.11.35), so nothing is lost. PREVIOUS: v2.11.46: SBS sub-steps honour an authored TextBoxSize instead of hardcoding it. All four sub-step builders emitted TextBoxSize 'Auto' (FR) or null (MC) regardless of input, so a step-by-step sub-step could never carry a size -- and 'Auto' is a hard ERROR under ANATOMY #10, meaning every round-tripped sub-step was written back non-compliant. Now reads sbs.textBoxSize, which collector v4.25 scrapes. sbs.metadata was already honoured (v2.11.40) but nothing produced it until v4.25, so the inherit-from-main-step fallback was silently applying the MAIN step's Tolerance/DecimalAccuracy to every sub-step: 6.2.CQ2's z-score step is 2 dp in QB and came back at the main step's 4 dp. PREVIOUS: v2.11.45: TextBoxSize Medium and Large now write the preview dimensions QB expects (Medium 200x60, Large 300x90), alongside the already-confirmed Small 100x30. v2.11.43 established that the editor derives the size it DISPLAYS from each TextBox's PreviewWidthPx/PreviewHeightPx, not from the step's TextBoxSize field, so the writer has to send matching dims; only Small had been measured, and TEXTBOX_SIZE_DIMS carried Small alone. Medium and Large therefore fell through to the incoming dims, meaning an authored Medium or Large saved the correct step-level TextBoxSize but rendered at whatever size the box had before -- the same silent-revert class of bug v2.11.43 fixed for Small. Dimensions come from Hawkes engineering's "Bulk Upload Field Reference" (2026-08-12); its Small row (100x30) matches the value measured independently from a QB model dump, which corroborates the other two. Data-only change: one object literal, no logic touched, Small behaviour identical. PREVIOUS: v2.11.44: ADDITIVE ONLY — no behaviour change to the interactive flow. (a) patchPayload() takes an optional second argument, a question object, so a caller can patch an arbitrary payload without arming GM storage first; when omitted it reads the single armed question exactly as before. (b) Exposes window.__HQ_WRITER = { patchPayloadWith, detectWriterMode, limits, WRITER_KEY, version } so the batch runner reuses this engine instead of forking it. Rationale: the patch logic below carries 43 revisions of server-rejection fixes; a second copy would diverge within a release. PREVIOUS: v2.11.43: FIX authored Text Box Size was silently ignored. TextBoxSize is a STEP-level field in QB's model (a sibling of Metadata, as the SBS sub-step builders already show), not a Metadata key. v2.11.39 copied writer-input qStep.metadata into pStep.Metadata, so metadata.TextBoxSize landed in Metadata.TextBoxSize where QB never reads it, and the step field kept the editor default 'Auto' — every question that set a text box size lost it on load, and any question round-tripped through the collector (which does not scrape step Metadata at all) silently reverted to Auto. Now mirrored onto pStep.TextBoxSize / step.TextBoxSize in both payload paths. CRUCIALLY the step field alone is NOT enough: the editor derives the size it DISPLAYS from each TextBox's PreviewWidthPx/PreviewHeightPx, and every TextBox builder in this script nulls those on rebuild. A save carrying TextBoxSize='Small' with null (or stale Auto-sized) dims still renders as 'Auto'. So the dispatcher now snapshots the incoming preview dims and, for a step whose TextBoxSize we set, writes that size's dimensions instead (Small = 100x30, measured from a saved QB model dump); steps we do not size keep whatever dims the payload already carried rather than being nulled. Medium/Large dimensions are not yet measured and fall back to the incoming values. v2.11.42: FIX ReferenceError 'mainAnswers is not defined' in patchPayloadNativeSynthesis. v2.11.41 added a Mode=Checkbox derivation to every MC path, but the nativeSynthesis main step passed a variable name that does not exist in that scope; the correct local, qAnswers, is declared three lines above. The throw aborted patchPayloadNativeSynthesis mid-run, so the PUT went out only partly patched - Name, Statement and answers kept whatever the editor already had, which looked like 'the question name will not paste'. Single-line fix; no other behaviour changed. PREVIOUS: v2.11.41: MC steps now emit Mode='Checkbox' when more than one answer is correct (select-all-that-apply), instead of leaving the editor's Radio default and getting a 400 "Only one answer can be marked correct in Radio mode". Applies to all four patch paths (synthesis, multiStep, multiStepMixed, nativeSynthesis) and to MC step-by-step sub-steps. Single-correct MC and all FR behaviour unchanged. v2.11.40: (a) SBS sub-steps now honour qa.textBoxes[] -- buildSBSSubSteps and the nativeSynthesis payload-path SBS builder both delegate to buildTextBoxesForAnswer, enabling the N FRAnswers x M TextBoxes pattern for step-by-step (previously main-step only, v2.11.38); required for multi-box SBS answers with rotating distractors. (b) SBS subMetadata no longer hardcodes Tolerance 0 / DecimalAccuracy '6' -- it inherits the main step's Tolerance and DecimalAccuracy, and an explicit sbs.metadata object overrides both. (c) generateMathMLForFRValue handles a trailing \percent (emits the base value followed by <mo>%</mo>) instead of returning null, and buildTextBoxesForAnswer honours an explicit tb.mathml override; both fix the server rejecting percent-suffixed FR values with "Text Box[N] MathML is required". All v2.11.39 behaviour preserved when the new inputs are absent. v2.11.39: copies writer-input qStep.metadata into pStep.Metadata BEFORE applying defaults — preserves source's Tolerance, DecimalAccuracy, EvaluateAs, Evaluation, RequireUnsimplifiedCheck, AnswersPerLine, AnswerOrder, TextBoxSize, ShuffleSetOfValues, Separator, CaseSensitive, ShowPreviousStepAnswer settings instead of always overwriting with writer defaults. Both code paths (multiStepMixed + nativeSynthesis). Combined with scraper v4.16 which now captures these fields, this enables full round-trip preservation. v2.11.38: per-answer textBoxes[] array support — when qa.textBoxes is an array, the writer builds FreeResponseAnswers with that many TextBoxes (each with its own prefix/suffix/value). Enables N FRAnswers × M TextBoxes pattern (smart EE with multi-box answers) — required for two-endpoint CI questions with rotating distractors (Step1: Lower|Upper boxes per answer template). Backward compatible: when qa.textBoxes is absent, falls back to single-textbox behavior using qa.value/qa.prefix. Applied to all 4 FR code paths: nativeSynthesis scope + payload, multiStepMixed scope + payload. v2.11.37: Adds nativeSynthesis main-step frPattern="multipleTextBoxes" support — when qStep.frPattern==='multipleTextBoxes' and there are >1 answers, both scope-side (expandVariableColumnsNativeSynthesis) and payload-side (patchPayloadNativeSynthesis) collapse N qAnswers into 1 FreeResponseAnswer with N TextBoxes (matching v2.11.33 multiStepMixed behavior). Default for nativeSynthesis main step remains 'multipleAnswers' (existing N separate FRAnswers behavior preserved verbatim) for backward compatibility with already-built CLC/vlm questions. AllAnswersAreLocked=true on collapsed multi-box main steps. v2.11.40: Adds sbs.frPattern="multipleTextBoxes" support to buildSBSSubSteps → 1 FRAnswer with N TextBoxes (distinct prefixes preserved). Default behavior (multipleAnswers/N answers) unchanged. AllAnswersAreLocked=true when SBS sub-step has multiple TextBoxes. All other v2.11.35 behaviors preserved verbatim. v2.11.35: Graphing answer-type support (synthesis path). Adds `graphing: 'Graphing'` to typeMap and a new post-MC-build branch in patchPayloadSynthesis that, when q.answerType === 'graphing', (a) writes startingGraphXml into Steps[0].Metadata.StartingGraph, (b) builds Steps[0].GraphingAnswers[] from q.steps[0].answers[i].graphXml (each entry includes Value, full Graph={Xml,Json:xmlToHawkesJson(xml),PreviewXml,errors:[]}, CreditPercentage, Order, ShowAsCorrectAnswer), (c) mirrors to step.Answers[], (d) clears MultipleChoiceAnswers/FreeResponseAnswers/ClickInsert/ClickSelect, (e) forces step.Type='Graphing'. Writer-JSON shape: top-level or per-step `startingGraphXml`, and per-answer `graphXml` (parallel to MC `text` and FR `value`). SBS sub-steps not yet supported — single-step graphing only. v2.11.34: Two multiStepMixed fixes. (a) SBS bug — payload now mirrors the scope SBS write (line ~1394) instead of just clearing pStep.StepByStep on save; SBS sub-steps now persist to the server. (b) Per-FR-step opt-out of v2.11.33 collapse via step.frPattern='multipleAnswers' — restores v2.11.22 pattern (N separate FreeResponseAnswers with per-distractor Explanation/explainError) for CLC-style questions; default behavior (collapse to 1 FRAnswer with N TextBoxes) preserved when flag absent or set to 'multipleTextBoxes'. v2.11.33: Multi-FR answers now emit ONE FreeResponseAnswer with N TextBoxes ("Add Another Text Box" pattern) instead of N FreeResponseAnswers ("Add Another Answer" pattern). Per AI feedback doc — multi-FR steps means multiple answer BOXES in one answer, not multiple alternate answers. Sets AllAnswersAreLocked=true on multi-box steps. v2.11.32: generateMathMLForFRValue handles LaTeX comma-grouping (e.g. '31{,}536{,}000') — strips {,} curly braces and emits clean <mn>digits</mn>. Matches Hawkes Expression Builder native input format for large numbers per AI feedback doc rule 2. v2.11.31: OpenEnded step Type support — read step.answerType === 'openEnded' and emit Type='OpenEnded' with empty answer arrays. v2.11.28: Ungate fr.ShowAsCorrectAnswer for every correct FR answer (was only Answer 1 when ai===0; later answers were forced false, which Hawkes UI treats as "inherit prefix from prior" causing duplicate prefix display in multi-FR-box steps). Affects 4 forEach assignments + 2 builder-pattern defaults. v2.11.27: Replace fr.TextBoxes array with a fresh object on each multiStepMixed FR iteration (both expand and patchPayload) to defeat shared-reference between answer slots that Hawkes leaves when user clicks "+Add Another Answer". This was making different qa.prefix values collapse to the last-written one. v2.11.23: Add qa.prefix/qa.suffix writes to multiStepMixed FR scope and payload (so per-answer prefix in JSON propagates to QB UI prefix field, matching nativeSynthesis SBS behavior). v2.11.22: Add expandVariableColumnsMultiStepMixed — populates Angular scope (header, variables, expressions, per-step content) before save so QB UI reflects the variant immediately. Hedge header field names (Header/QuestionHeader/Description/Scenario). v2.11.21: multiStepMixed clears leftover placeholder SBS. v2.11.20: Add multiStepMixed mode. v2.11.19: Write fr.Explanation from qa.explainError on FR top-level answers in nativeSynthesis. v2.11.18: Mirror multiStepMixed questionHeader handling into nativeSynthesis. Add stepByStepHeader -> StepByStep.Description support.
// @author       Hawkes AI Reviewer
// @match        https://teach.hawkeslearning.com/questionbuilder*
// @grant        GM_setValue
// @grant        GM_getValue
// @run-at       document-idle
// ==/UserScript==

(function () {
  'use strict';

  const W = (typeof unsafeWindow !== 'undefined') ? unsafeWindow : window;
  const WRITER_KEY = 'hq_writer_v1_pending';
  // v2.11.58: one version for the panel title and the batch surface, read from the @version line
  const WRITER_VERSION = (typeof GM_info !== 'undefined' && GM_info.script && GM_info.script.version) || '2.11.60';
  const MIN_KEY = 'hq_writer_minimized';   // v2.11.56: panel minimized to its button
  const load = (k, d) => { try { return JSON.parse(GM_getValue(k, JSON.stringify(d))); } catch { return d; } };
  const save = (k, v) => GM_setValue(k, JSON.stringify(v));
  const isEdit = () => /\/questionbuilder\/question\/(edit|new|add)/.test(location.href);

  // ─────────────────────────────────────────────────────────────────────────
  // MODE DETECTION
  // ─────────────────────────────────────────────────────────────────────────
  // "synthesis" mode (v1.2 behavior): build 7-col variable set from iterations[]
  //   for 4-answer MCQ questions with per-iter EEs.
  //
  // "minimalEdit" mode (v2.0 new): question already exists in QB (typically via
  //   clone). Writer only swaps the Name and Variables[0].Set. Everything else
  //   (answers, expressions, TextBoxes, tutor components) stays from the cloned
  //   question. Used for FR questions where the scrape is lossy.
  //
  //   JSON shape:
  //   {
  //     "_writerMode": "minimalEdit",
  //     "name": "New Question Name",
  //     "variables": [{ "name": "VAR", "set": [[...], [...], ...] }]
  //   }
  //
  // "nativeSynthesis" mode (v2.7+): single-step MC, AC tool has composed
  //   stem/answers/EEs as literal strings with @Variable refs. Writer trusts
  //   them verbatim.
  //
  // "multiStep" mode (v2.3+): 2+ steps, all MC, consistent structure.
  //
  // "multiStepMixed" mode (v2.11.20+): 2+ steps where each step can be MC or FR.
  //   Per-step answer-type branching. Used for questions like BEG 4e 7.2.TH2 that
  //   pair an FR computation with an MC interpretation.
  //
  // v2.10 — native-synthesis now also handles q.visuals (graphs/images).
  //
  function detectWriterMode(q) {
    if (!q) return 'synthesis';
    if (q._writerMode === 'bulkReplace' && q.bulk) return 'bulkReplace';   // v2.11.55
    if (q._writerMode === 'minimalEdit') return 'minimalEdit';
    if (q._writerMode === 'multiStep') return 'multiStep';
    if (q._writerMode === 'multiStepMixed') return 'multiStepMixed';
    if (q._writerMode === 'nativeSynthesis') return 'nativeSynthesis';

    // Multi-step MC auto-detection: 2+ steps, all MC, all with consistent answer count
    if (q.steps && q.steps.length > 1) {
      const allMC = q.steps.every(s => s.answerType === 'multipleChoice');
      if (allMC) {
        // Any step with 2+ correct answers or FR is still not supported in multi-step
        const anyBadStep = q.steps.some(s => {
          const anss = s.answers || [];
          return anss.filter(a => a.isCorrect).length > 1;
        });
        if (!anyBadStep) return 'multiStep';
      }
    }

    // Heuristic fallback: if the JSON looks like a full scraped question with FR answers
    // or 2+ correct answers, require explicit minimalEdit mode
    const answers = (q.steps && q.steps[0] && q.steps[0].answers) || [];
    const isFR = (q.answerType === 'freeResponse') || (q.steps && q.steps[0] && q.steps[0].answerType === 'freeResponse');
    const correctCount = answers.filter(a => a.isCorrect).length;
    if (isFR || correctCount > 1) {
      // Don't silently handle — require explicit mode
      return '_unsupported';
    }
    return 'synthesis';
  }

  // ─────────────────────────────────────────────────────────────────────────
  // Angular scope helper — expand variable columns before save
  // ─────────────────────────────────────────────────────────────────────────
  function getNcScope() {
    const seen = new Set();
    for (const el of document.querySelectorAll('*')) {
      try {
        const s = angular.element(el).scope();
        if (!s || seen.has(s.$id)) continue;
        seen.add(s.$id);
        if (s.nc?.Question?.Steps?.length) return s.nc;
      } catch {}
    }
    return null;
  }

  // Passthrough expander: write full variable set + expressions + templates directly to scope
  async function expandVariableColumnsPassthrough(q) {
    try {
      const nc = getNcScope();
      if (!nc?.Question?.Variables?.length) return;

      const pv = nc.Question.Variables[0];
      const varName = (q.variables && q.variables[0] && q.variables[0].name) || 'VAR';
      const set = q.variables[0].set;

      pv.Name = varName;
      pv.Type = 'Set';
      pv.Set = set;
      if (pv.SetMathML !== undefined) pv.SetMathML = null;

      console.log('[HQ Writer v2] Passthrough: wrote', set.length, 'rows ×', set[0].length, 'cols to scope');

      if (q.expressions && q.expressions.length && nc.Question.Expressions !== undefined) {
        nc.Question.Expressions = q.expressions.map(e => ({
          Id: e.id || '',
          Index: e.index,
          Value: e.value || '',
          MathML: e.mathml || ''
        }));
        console.log('[HQ Writer v2] Passthrough: wrote', nc.Question.Expressions.length, 'expressions to scope');
      }

      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}

      await new Promise(r => setTimeout(r, 500));
    } catch (e) {
      console.warn('[HQ Writer v2] expandVariableColumnsPassthrough error:', e.message);
    }
  }

  // Synthesis expander (from v1.2): build 7-col rows from iterations
  async function expandVariableColumnsSynthesis(q) {
    const iterations = q.iterations || [];
    if (!iterations.length) return;

    try {
      const nc = getNcScope();
      if (!nc?.Question?.Variables?.length) return;

      const pv = nc.Question.Variables[0];
      const varName = (q.variables && q.variables[0] && q.variables[0].name) || 'BEG4e';

      const rows = iterations.map((it, idx) => {
        const allAns = it._allAnswers || [];
        const correct = (it.correctAnswers && it.correctAnswers[0]?.text) || allAns[0] || '';
        const wrong1 = allAns[1] || it.wrong1Text || '';
        const wrong2 = allAns[2] || it.wrong2Text || '';
        const wrong3 = allAns[3] || it.wrong3Text || '';
        const varRows = q.variables && q.variables[0] && q.variables[0].set;
        const vRow = varRows && varRows[idx];
        const ee1 = (Array.isArray(vRow) && vRow[5]) || it.ee1Text || '';
        const ee2 = (Array.isArray(vRow) && vRow[6]) || it.ee2Text || '';
        return [it.questionStatement || '', correct, wrong1, wrong2, wrong3, ee1, ee2];
      });

      console.log('[HQ Writer v2] Synthesis: writing', rows.length, 'rows ×', rows[0]?.length, 'cols to scope');

      pv.Name = varName;
      pv.Type = 'Set';
      pv.Set = rows;
      if (pv.SetMathML !== undefined) pv.SetMathML = null;

      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}

      await new Promise(r => setTimeout(r, 500));
      console.log('[HQ Writer v2] Synthesis: Variable scope updated — rows[0]:', JSON.stringify(rows[0]).slice(0, 100));

      if (q.expressions && q.expressions.length && nc.Question.Expressions !== undefined) {
        nc.Question.Expressions = q.expressions.map(e => ({
          Id: e.id || '',
          Index: e.index,
          Value: e.value || '',
          MathML: e.mathml || ''
        }));
        console.log('[HQ Writer v2] Synthesis: Restored', nc.Question.Expressions.length, 'expressions to scope');
      }

      // Resolve tutor headers/bodies via @Variable[A] split (synthesis-mode only)
      const qStep0 = q.steps && q.steps[0];
      const exprMapLocal = {};
      (q.expressions || []).forEach(e => {
        if (e.index !== undefined) {
          const val = e.value || '';
          exprMapLocal[e.index] = val === '0' ? '<math><mn>0</mn></math>' : (val ? '<math><mrow>' + val + '</mrow></math>' : '');
        }
      });
      const resolveExp = t => t ? t.replace(/@Expression\[(\d+)\]/g, (m, n) => exprMapLocal[parseInt(n)] || '') : t;
      const ncStep = nc.Question.Steps && nc.Question.Steps[0];
      if (ncStep) {
        const hc = resolveExp(qStep0?.hint || q.hint || '');
        const sc = resolveExp(qStep0?.solution || q.solution || '');
        const gc = resolveExp(qStep0?.explainError || q.generalExplainError || '');
        const varN = varName;
        const splitAtVar2 = (text, vN) => {
          if (!text) return { h: '', c: '' };
          const tag = '@Variable.' + vN + '[A]';
          const i = text.indexOf(tag);
          if (i === -1) {
            const p = text.split('<br />\n<br />\n');
            return p.length > 1 ? { h: p[0].trim(), c: p.slice(1).join('<br />\n<br />\n').trim() } : { h: '', c: text.trim() };
          }
          return { h: text.slice(0, i + tag.length).trim(), c: text.slice(i + tag.length).replace(/^\n\n/, '').trim() };
        };
        const hs2 = splitAtVar2(hc, varN), ss2 = splitAtVar2(sc, varN), gs2 = splitAtVar2(gc, varN);
        if (hc && ncStep.Hint !== undefined)                 ncStep.Hint                 = { ...(ncStep.Hint || {}),                 Header: hs2.h, Content: hs2.c };
        if (sc && ncStep.Solution !== undefined)             ncStep.Solution             = { ...(ncStep.Solution || {}),             Header: ss2.h, Content: ss2.c };
        if (gc && ncStep.GeneralExplainError !== undefined)  ncStep.GeneralExplainError  = { ...(ncStep.GeneralExplainError || {}),  Header: gs2.h, Content: gs2.c };
      }
    } catch (e) {
      console.warn('[HQ Writer v2] expandVariableColumnsSynthesis error:', e.message);
    }
  }

  // ─────────────────────────────────────────────────────────────────────────
  // NATIVE-SYNTHESIS EXPANDER (v2.10) — also pushes visuals (graphs) to scope
  // ─────────────────────────────────────────────────────────────────────────
  async function expandVariableColumnsNativeSynthesis(q) {
    try {
      const nc = getNcScope();
      if (!nc?.Question) return;

      // Diagnostic: dump what's in the scope so we can see the field layout
      console.log('[HQ Writer v2] Native scope keys:', Object.keys(nc.Question).sort());
      if (nc.Question.Graphs !== undefined) {
        console.log('[HQ Writer v2] nc.Question.Graphs exists, length=', nc.Question.Graphs?.length);
      } else {
        console.log('[HQ Writer v2] nc.Question.Graphs is UNDEFINED — will create fresh');
      }

      // Variables — create entries if none exist on a fresh question.
      if (q.variables && q.variables.length) {
        if (!nc.Question.Variables) nc.Question.Variables = [];
        q.variables.forEach((qv, i) => {
          let pv = nc.Question.Variables.find(v => v.Name === qv.name) || nc.Question.Variables[i];
          if (!pv) {
            pv = {
              Id: generateUUID(),
              Name: qv.name || 'var',
              Type: qv.type || 'Set',
              Set: qv.set || [],
              SetMathML: null
            };
            nc.Question.Variables.push(pv);
          } else {
            if (qv.name) pv.Name = qv.name;
            if (qv.type) pv.Type = qv.type;
            if (qv.set) {
              pv.Set = qv.set;
              if (pv.SetMathML !== undefined) pv.SetMathML = null;
            }
          }
        });
        console.log('[HQ Writer v2] Native: scope now has',
                    nc.Question.Variables.length, 'variable(s); first:',
                    nc.Question.Variables[0]?.Name,
                    nc.Question.Variables[0]?.Set?.length, 'rows ×',
                    nc.Question.Variables[0]?.Set?.[0]?.length, 'cols');
      }

      // Expressions
      if (q.expressions && q.expressions.length && nc.Question.Expressions !== undefined) {
        nc.Question.Expressions = q.expressions.map(e => ({
          Id: e.id || '',
          Index: e.index,
          Value: e.value || '',
          MathML: e.mathml || ''
        }));
        console.log('[HQ Writer v2] Native: wrote', nc.Question.Expressions.length, 'expressions to scope');
      }

      // Graphs — v2.10. Schema: { Id, Index, Xml, Json, PreviewXml, errors }
      if (q.visuals && q.visuals.length) {
        nc.Question.Graphs = q.visuals.map(v => {
          const xml = minifyXml(v.xml || '');
          return {
            Id: v.graphId || v.id || '',
            Index: v.index !== undefined ? v.index : 0,
            Xml: xml,
            Json: xmlToHawkesJson(xml),
            PreviewXml: xml,
            errors: []
          };
        });
        nc.Question.GraphsWithErrors = [];
        console.log('[HQ Writer v2] Native: wrote', nc.Question.Graphs.length, 'graph(s) to scope');
        console.log('[HQ Writer v2] First graph fields:', Object.keys(nc.Question.Graphs[0]));
      }

      // Main step content
      const qStep = q.steps?.[0];
      const ncStep = nc.Question.Steps?.[0];
      if (qStep && ncStep) {
        const stmt = qStep.questionStatement || qStep.questionTemplate;
        if (stmt) ncStep.Statement = stmt;

        const mainAT = (qStep.answerType || 'multipleChoice').toLowerCase();
        const isMainMC = mainAT === 'multiplechoice' || mainAT === 'mc';

        // MC answers on main step
        if (qStep.answers && isMainMC && ncStep.MultipleChoiceAnswers) {
          const qAnswers = qStep.answers;
          while (ncStep.MultipleChoiceAnswers.length > qAnswers.length) {
            ncStep.MultipleChoiceAnswers.pop();
          }
          while (ncStep.MultipleChoiceAnswers.length < qAnswers.length) {
            const templ = ncStep.MultipleChoiceAnswers[0] || {};
            ncStep.MultipleChoiceAnswers.push({
              Id: generateUUID(),
              Type: 'MultipleChoice',
              Value: '',
              Correct: false,
              Explanation: null,
              CreditPercentage: 0,
              Order: ncStep.MultipleChoiceAnswers.length + 1,
              ShowAsCorrectAnswer: false,
              OrderLocked: false,
            });
          }
          qAnswers.forEach((qa, ai) => {
            const mc = ncStep.MultipleChoiceAnswers[ai];
            mc.Value = qa.text || '';
            mc.Correct = !!qa.isCorrect;
            mc.ShowAsCorrectAnswer = !!qa.isCorrect;
            mc.CreditPercentage = qa.credit !== undefined ? qa.credit : (qa.isCorrect ? 100 : 0);
            mc.Explanation = qa.isCorrect ? null : (qa.explainError || null);
            mc.Order = ai + 1;
          });
        }

        // FR answers on main step
        if (qStep.answers && !isMainMC && ncStep.FreeResponseAnswers) {
          const qAnswers = qStep.answers;
          // v2.11.37: opt-in collapse — qStep.frPattern==='multipleTextBoxes' → 1 FRAnswer with N TextBoxes
          const frPattern = qStep.frPattern || 'multipleAnswers';

          if (frPattern === 'multipleTextBoxes' && qAnswers.length > 1) {
            // ─── 1 FRAnswer with N TextBoxes (scope) ───
            while (ncStep.FreeResponseAnswers.length > 1) ncStep.FreeResponseAnswers.pop();
            while (ncStep.FreeResponseAnswers.length < 1) {
              ncStep.FreeResponseAnswers.push({
                Id: generateUUID(), Type: 'FreeResponse',
                Value: null, Correct: true, Explanation: null,
                CreditPercentage: 100, Order: 1,
                ShowAsCorrectAnswer: false, OrderLocked: false,
                TextBoxes: [],
              });
            }
            if ('AllAnswersAreLocked' in ncStep) ncStep.AllAnswersAreLocked = true;
            const fr0 = ncStep.FreeResponseAnswers[0];
            const qa0 = qAnswers[0] || {};
            fr0.Value = null;
            fr0.Correct = qa0.isCorrect !== false;
            fr0.CreditPercentage = qa0.credit !== undefined ? qa0.credit : 100;
            fr0.ShowAsCorrectAnswer = !!fr0.Correct;
            fr0.Order = 1;
            fr0.Explanation = null;
            if (!fr0.Id || fr0.Id === '00000000-0000-0000-0000-000000000000') {
              fr0.Id = generateUUID();
            }
            fr0.TextBoxes = qAnswers.map((qa, tbi) => ({
              Id: generateUUID(),
              Prefix: qa.prefix !== undefined ? qa.prefix : null,
              Suffix: qa.suffix !== undefined ? qa.suffix : null,
              Value: qa.value !== undefined ? qa.value : (qa.text || null),
              MathML: null,
              Order: tbi + 1,
              PreviewHeightPx: null, PreviewWidthPx: null,
            }));
            // v2.11.50: the collapsed answer carries the lock too. The step field alone
            // satisfies the EDIT screen; the PREVIEW reads Answers[j].OrderLocked.
            fr0.OrderLocked = (qAnswers.some(a => a && a.orderLocked !== undefined)
              ? qAnswers.some(a => a && !!a.orderLocked)
              : !!(fr0.TextBoxes && fr0.TextBoxes.length > 1));
            if (ncStep.MultipleChoiceAnswers) ncStep.MultipleChoiceAnswers.length = 0;
            console.log('[HQ Writer v2] Native FR (multipleTextBoxes): 1 FRAnswer with',
                        qAnswers.length, 'text box(es)');
          } else {
            // ─── multipleAnswers: existing behavior (N separate FRAnswers) ───
            while (ncStep.FreeResponseAnswers.length > qAnswers.length) {
              ncStep.FreeResponseAnswers.pop();
            }
            while (ncStep.FreeResponseAnswers.length < qAnswers.length) {
              ncStep.FreeResponseAnswers.push({
                Id: generateUUID(),
                Type: 'FreeResponse',
                Value: null, Correct: true, Explanation: null,
                CreditPercentage: 100,
                Order: ncStep.FreeResponseAnswers.length + 1,
                ShowAsCorrectAnswer: false, OrderLocked: false,
                TextBoxes: [{
                  Id: '00000000-0000-0000-0000-000000000000',
                  Prefix: null, Suffix: null, Value: null, MathML: null,
                  Order: 1, PreviewHeightPx: null, PreviewWidthPx: null,
                }],
              });
            }
            qAnswers.forEach((qa, ai) => {
              const fr = ncStep.FreeResponseAnswers[ai];
              const val = qa.value !== undefined ? qa.value : (qa.text || null);
              fr.Value = null;
              fr.Correct = qa.isCorrect !== false;
              fr.CreditPercentage = qa.credit !== undefined ? qa.credit
                : (qa.isCorrect === false ? 0 : 100);
              fr.ShowAsCorrectAnswer = !!fr.Correct;
              fr.Order = ai + 1;
              fr.Explanation = qa.isCorrect ? null : (qa.explainError || null);
              if (!fr.Id || fr.Id === '00000000-0000-0000-0000-000000000000') {
                fr.Id = generateUUID();
              }
              // v2.11.38: support multi-box per answer via qa.textBoxes[]
              fr.TextBoxes = buildTextBoxesForAnswer(qa);
              // v2.11.49: lock the ANSWER field too. anyAnswerHasMultiBox() below sets
              // the STEP field (AllAnswersAreLocked) but every fr here was created with
              // OrderLocked:false and nothing reset it -- so the edit screen (step field)
              // read Locked while the preview (answer field) read Not Locked, and a swap
              // still scored. Same expression the SBS builders already use.
              fr.OrderLocked = (qa.orderLocked !== undefined ? !!qa.orderLocked
                                 : !!(Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1));
            });
            // v2.11.38: lock order when any answer has multi-box
            if (anyAnswerHasMultiBox(qAnswers) && 'AllAnswersAreLocked' in ncStep) {
              ncStep.AllAnswersAreLocked = true;
            }
            if (ncStep.MultipleChoiceAnswers) {
              ncStep.MultipleChoiceAnswers.length = 0;
            }
            console.log('[HQ Writer v2] Native FR: populated', qAnswers.length,
                        'FR answer(s) on main step; cleared MC slots from scope');
          }
        }

        // Hint / Solution / GeneralExplainError
        const writeScopeField = (qField, pFieldName) => {
          if (!qField) { if (qField === '' && pFieldName === 'Hint' && ncStep.Hint) ncStep.Hint = null; return; }
          const existing = ncStep[pFieldName] || {};
          const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
          let header = '', content = qField;
          if (parts.length > 1) {
            header = parts[0].trim();
            content = parts.slice(1).join('<br />\n<br />\n').trim();
          }
          ncStep[pFieldName] = { ...(existing || {}), Header: header, Content: content };
        };
        writeScopeField(qStep.hint, 'Hint');
        writeScopeField(qStep.solution, 'Solution');
        writeScopeField(qStep.explainError, 'GeneralExplainError');

        console.log('[HQ Writer v2] Native: updated main step scope (statement, answers, hint/solution/GEE)');
      }

      // StepByStep — v2.11 (v2.11.34: builder factored to buildSBSSubSteps)
      if (qStep?.stepByStep && qStep.stepByStep.length && ncStep) {
        const subSteps = buildSBSSubSteps(qStep.stepByStep, ncStep);
        const existing = ncStep.StepByStep;
        ncStep.StepByStep = {
          Id: (existing && existing.Id) || generateUUID(),
          Description: qStep.stepByStepHeader || (existing && existing.Description) || null,
          Steps: subSteps,
        };
        console.log('[HQ Writer v2] Native SBS scope: wrote', subSteps.length, 'sub-steps');
      }

      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}

      await new Promise(r => setTimeout(r, 500));

    } catch (e) {
      console.warn('[HQ Writer v2] expandVariableColumnsNativeSynthesis error:', e.message);
    }
  }

  async function expandVariableColumns(q) {
    const mode = detectWriterMode(q);
    if (mode === 'bulkReplace') return expandBulkReplace(q);   // v2.11.55
    if (tagKeysFor(q)) { try { const nc = getNcScope(); if (nc && nc.Question) applyTags(nc.Question, q); } catch (e) { console.warn('[HQ Writer v2.11.60] tags:', e.message); } }
    if (mode === 'minimalEdit') return expandVariableColumnsMinimalEdit(q);
    if (mode === 'nativeSynthesis') return expandVariableColumnsNativeSynthesis(q);
    if (mode === 'multiStepMixed') return expandVariableColumnsMultiStepMixed(q);
    if (mode === '_unsupported') {
      setStatus('⚠ Unsupported question type for synthesis mode. Use _writerMode: "minimalEdit".');
      return;
    }
    // multiStep: payload-only patching, no scope expansion needed
    return expandVariableColumnsSynthesis(q);
  }

  // ─────────────────────────────────────────────────────────────────────────
  // MULTI-STEP MIXED EXPANDER (v2.11.22) — populate scope so UI reflects
  // header / variables / expressions BEFORE save. Without this the UI shows
  // the blank placeholder until after save + reload.
  // ─────────────────────────────────────────────────────────────────────────
  // v2.11.34: Shared SBS sub-steps builder. Returns array of fully-populated
  // sub-step objects suitable for assignment to ncStep.StepByStep.Steps OR
  // pStep.StepByStep.Steps. Pull "main" FR/ESO options off whatever step
  // context (scope or payload) the caller hands in.
  function buildSBSSubSteps(stepByStepArr, mainStepCtx) {
    const mainFRTextBoxOptions = (mainStepCtx && mainStepCtx.FreeResponseTextBoxOptions) || null;
    const mainFRMathTextBoxOptions = (mainStepCtx && mainStepCtx.FreeResponseMathTextBoxOptions) || null;
    const mainESO = (mainStepCtx && mainStepCtx.ExpressionServerOptions) || null;

    return stepByStepArr.map((sbs, idx) => {
      const at = (sbs.answerType || 'multipleChoice').toLowerCase();
      const isMC = (at === 'multiplechoice' || at === 'mc');
      const mcAnswers = isMC ? (sbs.answers || []).map((a, ai) => ({
        Id: generateUUID(),
        Type: 'MultipleChoice',
        Value: a.text || '',
        Correct: !!a.isCorrect,
        Explanation: a.isCorrect ? null : (a.explainError || null),
        CreditPercentage: a.credit !== undefined ? a.credit : (a.isCorrect ? 100 : 0),
        Order: ai + 1,
        ShowAsCorrectAnswer: !!a.isCorrect,
        OrderLocked: false,
      })) : [];
      // v2.11.40: SBS sub-step frPattern support.
      //   sbs.frPattern === 'multipleTextBoxes' → 1 FRAnswer with N TextBoxes
      //   sbs.frPattern === 'multipleAnswers' (default) → N FRAnswers with 1 TextBox each (legacy)
      const sbsFrPattern = sbs.frPattern || 'multipleAnswers';
      let frAnswers;
      if (isMC) {
        frAnswers = [];
      } else if (sbsFrPattern === 'multipleTextBoxes' && (sbs.answers || []).length > 1) {
        const qAnswers = sbs.answers || [];
        frAnswers = [{
          Id: generateUUID(),
          Type: 'FreeResponse',
          Value: null,
          Correct: true,
          Explanation: null,
          CreditPercentage: 100,
          Order: 1,
          ShowAsCorrectAnswer: true,
          OrderLocked: true,
          TextBoxes: clampTextBoxes(qAnswers, 'SBS sub-step').map((a, tbi) => {
            const val = a.value || a.text || null;
            return {
              Id: generateUUID(),
              Prefix: a.prefix || null,
              Suffix: a.suffix || null,
              Value: val,
              MathML: generateMathMLForFRValue(val),
              Order: tbi + 1,
              PreviewHeightPx: null, PreviewWidthPx: null,
            };
          }),
        }];
      } else {
        frAnswers = clampAnswers(sbs.answers || [], 'SBS sub-step').map((a, ai) => {
          const val = a.value || a.text || null;
          return {
            Id: generateUUID(),
            Type: 'FreeResponse',
            Value: null,
            Correct: true,
            Explanation: null,
            CreditPercentage: 100,
            Order: ai + 1,
            ShowAsCorrectAnswer: !!a.isCorrect,
            // v2.11.48: see the payload-path twin below -- hardcoded false meant a
            // one-answer/two-box step never locked at the ANSWER level.
            OrderLocked: (a.orderLocked !== undefined ? !!a.orderLocked
                           : !!(Array.isArray(a.textBoxes) && a.textBoxes.length > 1)),
            // v2.11.40: honour a.textBoxes[] so an SBS answer can carry N boxes
            TextBoxes: buildTextBoxesForAnswer(a),
          };
        });
      }

      // v2.11.40: inherit the main step's grading settings instead of hardcoding
      const mainMeta = (mainStepCtx && mainStepCtx.Metadata) || {};
      const pick = (k, dflt) =>
        (mainMeta[k] !== undefined && mainMeta[k] !== null) ? mainMeta[k] : dflt;
      const subMetadata = {
        ShuffleSetOfValues: true,
        ShowPreviousStepAnswer: false,
        Tolerance: pick('Tolerance', 0),
        EvaluateAs: 'CompareExpression',
        CaseSensitive: false,
        DecimalAccuracy: pick('DecimalAccuracy', '6'),
        CheckAdditionalUnsimplifiedForms: false,
        CheckUnsimplifiedCoefficientInFraction: false,
        FRAnswersPerLine: 1,
        Evaluation: 'Math',
        RequireUnsimplifiedCheck: true,
        AnswersPerLine: 1,
      };
      if (isMC) {
        subMetadata.MCAnswersPerLine = 1;
        subMetadata.Separator = ',';
      }
      // v2.11.40: an explicit per-sub-step metadata object wins over everything above
      if (sbs.metadata && typeof sbs.metadata === 'object') {
        Object.assign(subMetadata, sbs.metadata);
        // v2.11.47: the server parses Metadata.StartingGraph as a STRING. A
        // collector that scraped it as QB's in-memory object ({Xml, Json, ...})
        // produces a 400: "Unexpected character encountered while parsing
        // value: {  Path 'Steps[0].StepByStep.Steps[0].Metadata.StartingGraph'".
        // Collector v4.26 stops emitting it; this guard means an older
        // collector cannot resurrect the failure. SBS graphing is unsupported
        // anyway (v2.11.35), so dropping a non-string here loses nothing.
        if (subMetadata.StartingGraph && typeof subMetadata.StartingGraph !== 'string') {
          delete subMetadata.StartingGraph;
        }
        // v2.11.53: the same for the Desmos starting graph.
        if (subMetadata.StartingDesmosGraph && typeof subMetadata.StartingDesmosGraph !== 'string') {
          delete subMetadata.StartingDesmosGraph;
        }
      }

      const subESO = mainESO
        ? JSON.parse(JSON.stringify(mainESO))
        : {
            CheckDivisionByZero: false,
            CheckEquationFormatAllowedDecimals: 5,
            CheckEquationCheckForExactFormat: false,
            CheckEquationSupportCommutativeLawForExactFormat: true,
            CheckEquationExactFormatAllowBothSidesMultipliedByANumericValue: false,
            CheckForPlusZeroAndMinusZero: true,
            CompExprAllowedPrecision: '0.00000005',
            EqUnSimpAllowSomethingAddedOnBothSides: false,
            EvalExprUseNegativeValueForEvenRadicals: false,
            UnSimpAllowExponentsToNumericValues: false,
            UnSimpAllowMinusOneInExponents: false,
            UnSimpAllowOneAsFactor: false,
            UnSimpTermsConsiderExpInParenthesisAsSingleTerm: false,
            UseCaseSensitiveExpressions: false,
            UnSimplifiedAllowBracesToValues: false,
            UseDegreeSymbolForAnswerValidation: false,
            UseLogarithmicExponentialRule: true,
            UsePositiveValuesForCompareExpressions: false,
            UsePositiveNumbersForCompareExpressionsWithLog: false,
            UseSmallValuesForVariables: false,
            UseDecimalValuesForVariables: false,
            ExpressionIsMixedFraction: false,
            CheckForOneInDenominatorAsNotUnSimplified: false,
            CheckForLargeFractionalExponentInExpressions: false,
            DoNotCheckForCompExprHighPrecision: false,
            EvaluateExpressionWithDiffVariableValues: false,
            UnSimpAllowZeroAsFactor: false,
            UseTrignometricUnits: 'Radians',
            CheckAsNotAMixedNumber: false,
            CheckFor1InLogLnAsUnsimplified: false,
            UseNegativeValuesForCompareExpressions: false,
            DoNotCheckForUnsimplifiedRadical: false,
            UseeAsLogarithimicMathematicalConstant: false,
            UseSeedForGeneratingValuesForEvaluationAndComparison: false,
          };

      if (isMC) {
        return {
          Id: generateUUID(),
          Statement: sbs.instruction || sbs.text || '',
          Type: 'MultipleChoice',
          Mode: modeForAnswers(sbs.answers || []),   // v2.11.41
          Order: sbs.sbsStep !== undefined ? sbs.sbsStep : (idx + 1),
          StepByStep: null,
          Hint: sbs.hint || null,
          Solution: sbs.solution || null,
          GeneralExplainError: sbs.explainError || null,
          HasErrors: false,
          Open: false,
          AllAnswersAreLocked: false,
          ClickInsertAnswers: [],
          ClickSelectAnswers: [],
          TextBoxSize: sbs.textBoxSize || null,   // v2.11.46
          MultipleChoiceAnswers: mcAnswers,
          FreeResponseAnswers: [],
          GraphingAnswers: [],
          FreeResponseTextBoxOptions: null,
          Metadata: subMetadata,
          ExpressionServerOptions: subESO,
          Answers: mcAnswers.map(mc => JSON.parse(JSON.stringify(mc))),
        };
      } else {
        return {
          Id: generateUUID(),
          Statement: sbs.instruction || sbs.text || '',
          Type: 'FreeResponse',
          Mode: 'Radio',
          Order: sbs.sbsStep !== undefined ? sbs.sbsStep : (idx + 1),
          Hint: sbs.hint || null,
          Solution: sbs.solution || null,
          GeneralExplainError: sbs.explainError || null,
          Metadata: subMetadata,
          ExpressionServerOptions: subESO,
          FreeResponseTextBoxOptions: mainFRTextBoxOptions
            ? JSON.parse(JSON.stringify(mainFRTextBoxOptions)) : null,
          Open: true,
          FreeResponseAnswers: frAnswers,
          // v2.11.46: honour an authored SBS text box size. This was hardcoded
          // 'Auto', so every round-tripped sub-step came back non-compliant --
          // 'Auto' is a hard ERROR under ANATOMY #10. Collector v4.25 now
          // scrapes ss.TextBoxSize, so the value survives the trip.
          TextBoxSize: sbs.textBoxSize || 'Auto',
          FreeResponseMathTextBoxOptions: mainFRMathTextBoxOptions
            ? JSON.parse(JSON.stringify(mainFRMathTextBoxOptions)) : null,
          HasErrors: false,
          AllAnswersAreLocked: (sbs.allAnswersAreLocked !== undefined ? !!sbs.allAnswersAreLocked
                                   : !!(frAnswers.length === 1 && frAnswers[0].TextBoxes && frAnswers[0].TextBoxes.length > 1)),
          Answers: frAnswers.map(fr => JSON.parse(JSON.stringify(fr))),
        };
      }
    });
  }

  async function expandVariableColumnsMultiStepMixed(q) {
    try {
      const nc = getNcScope();
      if (!nc?.Question) return;

      console.log('[HQ Writer v2] MultiStepMixed scope keys:', Object.keys(nc.Question).sort());

      // Question Header — hedge across plausible field names. Hawkes may use
      // Header, QuestionHeader, Description, or Scenario depending on version.
      if (q.questionHeader !== undefined) {
        const hdr = q.questionHeader || '';
        const candidates = ['Header', 'QuestionHeader', 'Description', 'Scenario'];
        let written = [];
        for (const f of candidates) {
          if (f in nc.Question) {
            nc.Question[f] = hdr;
            written.push(f);
          }
        }
        // Also force-set the most likely fields even if not previously present
        nc.Question.Header = hdr;
        nc.Question.QuestionHeader = hdr;
        console.log('[HQ Writer v2] MultiStepMixed: wrote header (', hdr.length,
                    'chars) to scope fields:', written.join(', ') || '(forced Header+QuestionHeader)');
      }

      // Variables
      if (q.variables && q.variables.length) {
        if (!nc.Question.Variables) nc.Question.Variables = [];
        q.variables.forEach((qv, i) => {
          let pv = nc.Question.Variables.find(v => v.Name === qv.name) || nc.Question.Variables[i];
          if (!pv) {
            pv = {
              Id: generateUUID(),
              Name: qv.name || 'var',
              Type: qv.type || 'Set',
              Set: qv.set || [],
              SetMathML: null
            };
            nc.Question.Variables.push(pv);
          } else {
            if (qv.name) pv.Name = qv.name;
            if (qv.type) pv.Type = qv.type;
            if (qv.set) {
              pv.Set = qv.set;
              if (pv.SetMathML !== undefined) pv.SetMathML = null;
            }
          }
        });
      }

      // Expressions
      if (q.expressions && q.expressions.length && nc.Question.Expressions !== undefined) {
        nc.Question.Expressions = q.expressions.map(e => ({
          Id: e.id || '',
          Index: e.index,
          Value: e.value || '',
          MathML: e.mathml || ''
        }));
        console.log('[HQ Writer v2] MultiStepMixed: wrote', nc.Question.Expressions.length, 'expressions to scope');
      }

      // Per-step content — Statement, Type, answer arrays, Hint/Solution/GEE
      const qSteps = q.steps || [];
      const ncSteps = nc.Question.Steps || [];
      const nSteps = Math.min(qSteps.length, ncSteps.length);

      for (let si = 0; si < nSteps; si++) {
        const qStep = qSteps[si];
        const ncStep = ncSteps[si];
        const at = (qStep.answerType || 'multipleChoice').toLowerCase();
        const isMC = (at === 'multiplechoice' || at === 'mc');
        const isOE = (at === 'openended' || at === 'open' || at === 'essay');

        if (qStep.questionStatement) ncStep.Statement = qStep.questionStatement;
        ncStep.Type = isMC ? 'MultipleChoice' : isOE ? 'OpenEnded' : 'FreeResponse';
        if (isOE) {
          if (ncStep.MultipleChoiceAnswers) ncStep.MultipleChoiceAnswers.length = 0;
          if (ncStep.FreeResponseAnswers)   ncStep.FreeResponseAnswers.length = 0;
          if (ncStep.Answers)               ncStep.Answers.length = 0;
        }

        // v2.11.34: build SBS into scope so QB UI reflects sub-steps; mirrors payload write.
        if (qStep.stepByStep && qStep.stepByStep.length) {
          const subSteps = buildSBSSubSteps(qStep.stepByStep, ncStep);
          const existing = ncStep.StepByStep;
          ncStep.StepByStep = {
            Id: (existing && existing.Id) || generateUUID(),
            Description: qStep.stepByStepHeader || (existing && existing.Description) || null,
            Steps: subSteps,
          };
          console.log('[HQ Writer v2] MultiStepMixed step', si + 1, ': wrote SBS scope (', subSteps.length, 'sub-steps)');
        } else if (ncStep.StepByStep !== undefined) {
          ncStep.StepByStep = null;
        }

        const qAnswers = qStep.answers || [];
        if (isMC && ncStep.MultipleChoiceAnswers) {
          while (ncStep.MultipleChoiceAnswers.length > qAnswers.length) ncStep.MultipleChoiceAnswers.pop();
          while (ncStep.MultipleChoiceAnswers.length < qAnswers.length) {
            ncStep.MultipleChoiceAnswers.push({
              Id: generateUUID(),
              Type: 'MultipleChoice',
              Value: '', Correct: false, Explanation: null,
              CreditPercentage: 0,
              Order: ncStep.MultipleChoiceAnswers.length + 1,
              ShowAsCorrectAnswer: false, OrderLocked: false,
            });
          }
          qAnswers.forEach((qa, ai) => {
            const mc = ncStep.MultipleChoiceAnswers[ai];
            mc.Value = qa.text || '';
            mc.Correct = !!qa.isCorrect;
            mc.ShowAsCorrectAnswer = !!qa.isCorrect;
            mc.CreditPercentage = qa.credit !== undefined ? qa.credit : (qa.isCorrect ? 100 : 0);
            mc.Explanation = qa.isCorrect ? null : (qa.explainError || null);
            mc.Order = ai + 1;
          });
        } else if (!isMC && ncStep.FreeResponseAnswers) {
          // v2.11.34: per-step opt-out of v2.11.33 collapse (same flag as payload side)
          const frPattern = qStep.frPattern || 'multipleTextBoxes';

          if (frPattern === 'multipleAnswers') {
            // v2.11.22 scope behavior: each qAnswer → its own FreeResponseAnswer with one TextBox
            while (ncStep.FreeResponseAnswers.length > qAnswers.length) ncStep.FreeResponseAnswers.pop();
            while (ncStep.FreeResponseAnswers.length < qAnswers.length) {
              ncStep.FreeResponseAnswers.push({
                Id: generateUUID(),
                Type: 'FreeResponse',
                Value: null, Correct: true, Explanation: null,
                CreditPercentage: 100,
                Order: ncStep.FreeResponseAnswers.length + 1,
                ShowAsCorrectAnswer: false, OrderLocked: false,
                TextBoxes: [{
                  Id: generateUUID(),
                  Prefix: null, Suffix: null, Value: null, MathML: null,
                  Order: 1, PreviewHeightPx: null, PreviewWidthPx: null,
                }],
              });
            }
            if ('AllAnswersAreLocked' in ncStep) ncStep.AllAnswersAreLocked = false;
            qAnswers.forEach((qa, ai) => {
              const fr = ncStep.FreeResponseAnswers[ai];
              const val = qa.value !== undefined ? qa.value : (qa.text || null);
              fr.Value = null;
              fr.Correct = qa.isCorrect !== false;
              fr.CreditPercentage = qa.credit !== undefined ? qa.credit
                : (qa.isCorrect === false ? 0 : 100);
              fr.ShowAsCorrectAnswer = !!fr.Correct;
              fr.Order = ai + 1;
              fr.Explanation = qa.isCorrect ? null : (qa.explainError || null);
              if (!fr.Id || fr.Id === '00000000-0000-0000-0000-000000000000') fr.Id = generateUUID();
              // v2.11.38: support multi-box per answer via qa.textBoxes[]
              fr.TextBoxes = buildTextBoxesForAnswer(qa);
              // v2.11.49: lock the ANSWER field too. anyAnswerHasMultiBox() below sets
              // the STEP field (AllAnswersAreLocked) but every fr here was created with
              // OrderLocked:false and nothing reset it -- so the edit screen (step field)
              // read Locked while the preview (answer field) read Not Locked, and a swap
              // still scored. Same expression the SBS builders already use.
              fr.OrderLocked = (qa.orderLocked !== undefined ? !!qa.orderLocked
                                 : !!(Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1));
            });
            // v2.11.38: lock order when any answer has multi-box (prefix order matters)
            if (anyAnswerHasMultiBox(qAnswers) && 'AllAnswersAreLocked' in ncStep) {
              ncStep.AllAnswersAreLocked = true;
            }
            if (ncStep.MultipleChoiceAnswers) ncStep.MultipleChoiceAnswers.length = 0;
          } else {
            // v2.11.33 default: Multi-FR = ONE FreeResponseAnswer with N TextBoxes (Add Another Text Box pattern)
            // Trim to exactly 1 FreeResponseAnswer
            while (ncStep.FreeResponseAnswers.length > 1) ncStep.FreeResponseAnswers.pop();
            while (ncStep.FreeResponseAnswers.length < 1) {
              ncStep.FreeResponseAnswers.push({
                Id: generateUUID(),
                Type: 'FreeResponse',
                Value: null, Correct: true, Explanation: null,
                CreditPercentage: 100,
                Order: 1,
                ShowAsCorrectAnswer: false, OrderLocked: false,
                TextBoxes: [],
              });
            }
            // Lock order when there are multiple boxes (different prefixes, order matters)
            if (qAnswers.length > 1 && 'AllAnswersAreLocked' in ncStep) {
              ncStep.AllAnswersAreLocked = true;
            }
            const fr = ncStep.FreeResponseAnswers[0];
            {
              const qa0 = qAnswers[0] || {};
              fr.Value = null;
              fr.Correct = qa0.isCorrect !== false;
              fr.CreditPercentage = qa0.credit !== undefined ? qa0.credit : (qa0.isCorrect === false ? 0 : 100);
              fr.ShowAsCorrectAnswer = !!fr.Correct;
              fr.Order = 1;
              fr.Explanation = qa0.isCorrect ? null : (qa0.explainError || null);
              if (!fr.Id || fr.Id === '00000000-0000-0000-0000-000000000000') fr.Id = generateUUID();
            }
            // Build N TextBoxes from N qAnswers
            fr.TextBoxes = qAnswers.map((qa, tbi) => {
              const val = qa.value !== undefined ? qa.value : (qa.text || null);
              return {
                Id: generateUUID(),
                Prefix: qa.prefix !== undefined ? qa.prefix : null,
                Suffix: qa.suffix !== undefined ? qa.suffix : null,
                Value: val,
                MathML: generateMathMLForFRValue(val),
                Order: tbi + 1,
                PreviewHeightPx: null,
                PreviewWidthPx: null,
              };
            });
            // v2.11.50: the collapsed answer carries the lock too. The step field alone
            // satisfies the EDIT screen; the PREVIEW reads Answers[j].OrderLocked.
            fr.OrderLocked = (qAnswers.some(a => a && a.orderLocked !== undefined)
              ? qAnswers.some(a => a && !!a.orderLocked)
              : !!(fr.TextBoxes && fr.TextBoxes.length > 1));
            // No-op wrapper to maintain forEach structure of the legacy code path
            qAnswers.forEach((qa, ai) => {
              if (false) {  // disabled legacy per-answer logic
                const dummy = null;
              }
            }); // end no-op forEach (legacy structure preserved, body disabled)
            if (ncStep.MultipleChoiceAnswers) ncStep.MultipleChoiceAnswers.length = 0;
          }
        }

        // Hint/Solution/GEE
        const writeScopeField = (qField, pFieldName) => {
          if (!qField) { if (qField === '' && pFieldName === 'Hint' && ncStep.Hint) ncStep.Hint = null; return; }
          const existing = ncStep[pFieldName] || {};
          const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
          let header = '', content = qField;
          if (parts.length > 1) {
            header = parts[0].trim();
            content = parts.slice(1).join('<br />\n<br />\n').trim();
          }
          ncStep[pFieldName] = { ...(existing || {}), Header: header, Content: content };
        };
        writeScopeField(qStep.hint, 'Hint');
        writeScopeField(qStep.solution, 'Solution');
        writeScopeField(qStep.explainError, 'GeneralExplainError');
      }

      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}

      await new Promise(r => setTimeout(r, 500));

    } catch (e) {
      console.warn('[HQ Writer v2] expandVariableColumnsMultiStepMixed error:', e.message);
    }
  }

  // ─────────────────────────────────────────────────────────────────────────
  // XML → Hawkes-flavored JSON tree converter (v2.10+).
  // ─────────────────────────────────────────────────────────────────────────

  const GRAPH_ARRAY_TAGS = new Set([
    'curve', 'parabola', 'point', 'line', 'segment', 'ray',
    'circle', 'ellipse', 'polygon', 'vector'
  ]);

  const GRAPH_TAG_RENAME = { 'n': 'name' };

  function _elementToJson(el) {
    const result = {};
    for (const attr of el.attributes) {
      result['_' + attr.name] = attr.value;
    }
    const hasAttrs = Object.keys(result).length > 0;
    const children = Array.from(el.children);

    if (children.length === 0) {
      const text = el.textContent;
      if (!hasAttrs) return text;
      if (text) result['#text'] = text;
      return result;
    }

    const byTag = {};
    for (const child of children) {
      const tag = GRAPH_TAG_RENAME[child.tagName] || child.tagName;
      if (!byTag[tag]) byTag[tag] = [];
      byTag[tag].push(child);
    }

    for (const [tag, tagChildren] of Object.entries(byTag)) {
      const converted = tagChildren.map(_elementToJson);
      const origTag = tagChildren[0].tagName;
      if (GRAPH_ARRAY_TAGS.has(origTag) || tagChildren.length > 1) {
        result[tag] = converted;
      } else {
        result[tag] = converted[0];
      }
    }

    return result;
  }

  function minifyXml(xmlStr) {
    if (!xmlStr) return '';
    return xmlStr.replace(/>\s+</g, '><').trim();
  }

  function xmlToHawkesJson(xmlString) {
    try {
      const parser = new DOMParser();
      const cleanXml = minifyXml(xmlString);
      const doc = parser.parseFromString(cleanXml, 'text/xml');
      const err = doc.querySelector('parsererror');
      if (err) {
        console.warn('[HQ Writer v2] XML parse error:', err.textContent);
        return {};
      }
      const root = doc.documentElement;
      if (!root) return {};
      const key = GRAPH_TAG_RENAME[root.tagName] || root.tagName;
      return { [key]: _elementToJson(root) };
    } catch (e) {
      console.warn('[HQ Writer v2] xmlToHawkesJson error:', e.message);
      return {};
    }
  }

  // ─────────────────────────────────────────────────────────────────────────
  // PAYLOAD PATCHING — runs inside XHR POST intercept
  // ─────────────────────────────────────────────────────────────────────────
  const OrigXHR = XMLHttpRequest;

  function cleanForQB(text) {
    if (!text) return '';
    return text
      .replace(/@Variable\.[A-Za-z0-9_]+\[[A-Z]+\]/g, '')
      .replace(/@Expression\[\d+\]/g, '')
      .replace(/\\variable\[[^\]]+\]\[[A-Z]+\]/g, '')
      .replace(/[A-Za-z0-9_]+\[[A-Z]\]/g, '')
      .replace(/\s{2,}/g, ' ')
      .trim();
  }
  function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
      const r = Math.random() * 16 | 0;
      return (c === 'x' ? r : (r & 0x3 | 0x8)).toString(16);
    });
  }
  function cleanNameForQB(raw) {
    return (raw || '').replace(/[^\w\s~!?$%^&*+\-_=`.,;:/|'"(){}[\]]/g, '-').trim();
  }

  function generateMathMLForFRValue(v) {
    if (!v && v !== 0) return null;
    const s = String(v).trim();
    if (!s) return null;
    const varRef = s.match(/^\\variable\[([^\]]+)\]\[([^\]]+)\]$/i);
    if (varRef) {
      return '<math xmlns="http://www.w3.org/1998/Math/MathML">\n  <mtext>@Variable.'
             + varRef[1] + '[' + varRef[2] + ']</mtext>\n</math>';
    }
    // v2.11.59: a negative variable or table value, "-\\variable[Table][C]": the minus sign in <mo>, then the
    // value, as QB's editor saves it. Before, the guard below let it through to "return null".
    const negRef = s.match(/^[-\u2212]\s*\\variable\[([^\]]+)\]\[([^\]]+)\]$/i);
    if (negRef) {
      return '<math xmlns="http://www.w3.org/1998/Math/MathML">\n  <mo>&#x2212;</mo>\n  <mtext>@Variable.'
             + negRef[1] + '[' + negRef[2] + ']</mtext>\n</math>';
    }
    // v2.11.40: trailing \percent — emit the base value followed by <mo>%</mo>.
    // Without this the \\(?!variable) guard below returns null and the server
    // rejects the answer with "Text Box[N] MathML is required".
    const pctMatch = s.match(/^(.+?)\s*\\percent$/i);
    if (pctMatch) {
      const base = generateMathMLForFRValue(pctMatch[1]);
      return base ? base.replace(/\s*<\/math>\s*$/, '\n  <mo>%</mo>\n</math>') : null;
    }
    // v2.11.32: LaTeX comma-grouping (e.g. '31{,}536{,}000' or '-1{,}000') → clean <mn>digits</mn>
    if (/^-?\d+(?:\{,\}\d{3})+(?:\.\d+)?$/.test(s)) {
      const clean = s.replace(/\{,\}/g, '');
      return '<math xmlns="http://www.w3.org/1998/Math/MathML">\n  <mn>' + clean + '</mn>\n</math>';
    }
    if (/\\(?!variable)/.test(s)) return null;
    if (/^-?\d+(?:\.\d+)?$/.test(s)) {
      return '<math xmlns="http://www.w3.org/1998/Math/MathML">\n  <mn>' + s + '</mn>\n</math>';
    }
    if (/^[a-zA-Z]$/.test(s)) {
      return '<math xmlns="http://www.w3.org/1998/Math/MathML">\n  <mi>' + s + '</mi>\n</math>';
    }
    return null;
  }

  function normalizeDifficulty(v) {
    if (v === undefined || v === null || v === '') return undefined;
    if (typeof v === 'number') return v;
    const s = String(v).trim().toLowerCase();
    // v2.11.54: QB's own names are Low / Medium / High. Low and High were not
    // in this map, so a file marked Low or High left the difficulty unchanged.
    const map = { easy: 0, low: 0, medium: 1, hard: 2, high: 2 };
    if (s in map) return map[s];
    const n = parseInt(s, 10);
    return isNaN(n) ? undefined : n;
  }

  // v2.11.38: build TextBoxes array for one FR answer from qa.textBoxes[] (multi-box)
  // or fall back to a single TextBox using qa.value/qa.prefix/qa.suffix.
  function buildTextBoxesForAnswer(qa) {
    if (Array.isArray(qa.textBoxes) && qa.textBoxes.length > 0) {
      return clampTextBoxes(qa.textBoxes, 'answer').map((tb, tbi) => {
        const val = tb.value !== undefined ? tb.value : (tb.text || null);
        return {
          Id: generateUUID(),
          Prefix: tb.prefix !== undefined ? tb.prefix : null,
          Suffix: tb.suffix !== undefined ? tb.suffix : null,
          Value: val,
          // v2.11.40: explicit per-textbox MathML override wins over auto-generation
          MathML: (tb.mathml !== undefined && tb.mathml !== null)
                    ? tb.mathml : generateMathMLForFRValue(val),
          Order: tbi + 1,
          PreviewHeightPx: null,
          PreviewWidthPx: null,
        };
      });
    }
    const val = qa.value !== undefined ? qa.value : (qa.text || null);
    return [{
      Id: generateUUID(),
      Prefix: qa.prefix !== undefined ? qa.prefix : null,
      Suffix: qa.suffix !== undefined ? qa.suffix : null,
      Value: val,
      MathML: generateMathMLForFRValue(val),
      Order: 1,
      PreviewHeightPx: null,
      PreviewWidthPx: null,
    }];
  }

  // v2.11.40: QB hard limits — 6 TextBoxes per answer, 10 answers per step.
  // Exceeding either is rejected server-side, so clamp loudly rather than
  // shipping a payload that cannot save.
  const QB_MAX_TEXTBOXES = 6;
  const QB_MAX_ANSWERS = 10;
  function clampTextBoxes(boxes, ctx) {
    if (Array.isArray(boxes) && boxes.length > QB_MAX_TEXTBOXES) {
      console.error('[HQ Writer v2] QB LIMIT: ' + (ctx || 'answer') + ' declares ' +
                    boxes.length + ' text boxes; QB allows ' + QB_MAX_TEXTBOXES +
                    '. Truncating — fix the source JSON.');
      return boxes.slice(0, QB_MAX_TEXTBOXES);
    }
    return boxes;
  }
  function clampAnswers(answers, ctx) {
    if (Array.isArray(answers) && answers.length > QB_MAX_ANSWERS) {
      console.error('[HQ Writer v2] QB LIMIT: ' + (ctx || 'step') + ' declares ' +
                    answers.length + ' answers; QB allows ' + QB_MAX_ANSWERS +
                    '. Truncating — fix the source JSON.');
      return answers.slice(0, QB_MAX_ANSWERS);
    }
    return answers;
  }

  // v2.11.38: detect if any answer needs multi-box treatment
  function anyAnswerHasMultiBox(qAnswers) {
    return (qAnswers || []).some(qa => Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1);
  }

  // ─────────────────────────────────────────────────────────────────────────
  // MINIMAL EDIT MODE
  // ─────────────────────────────────────────────────────────────────────────
  function patchPayloadMinimalEdit(payload, q) {
    console.log('[HQ Writer v2] Using MINIMAL EDIT mode');

    if (q.name) {
      payload.Name = cleanNameForQB(q.name);
      console.log('[HQ Writer v2] MinimalEdit: set Name =', payload.Name);
    }

    if (q.variables && q.variables.length && payload.Variables && payload.Variables.length) {
      q.variables.forEach((qv, i) => {
        const pv = payload.Variables.find(v => v.Name === qv.name) || payload.Variables[i] || payload.Variables[0];
        if (!pv) return;
        if (qv.name) pv.Name = qv.name;
        if (qv.set) {
          pv.Set = qv.set;
          pv.SetMathML = null;
          console.log('[HQ Writer v2] MinimalEdit: replaced Variables[' + i + '].Set with ' + qv.set.length + ' rows × ' + (qv.set[0]?.length || 0) + ' cols');
        }
      });
    }

    setStatus('✅ Payload patched (minimal edit) — saving…');
    return payload;
  }

  async function expandVariableColumnsMinimalEdit(q) {
    try {
      const nc = getNcScope();
      if (!nc?.Question?.Variables?.length) return;

      if (q.variables && q.variables.length) {
        q.variables.forEach((qv, i) => {
          const pv = nc.Question.Variables.find(v => v.Name === qv.name) || nc.Question.Variables[i] || nc.Question.Variables[0];
          if (!pv) return;
          if (qv.name) pv.Name = qv.name;
          if (qv.set) {
            pv.Set = qv.set;
            if (pv.SetMathML !== undefined) pv.SetMathML = null;
          }
        });
        console.log('[HQ Writer v2] MinimalEdit expander: updated variable scope');
      }

      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}

      await new Promise(r => setTimeout(r, 500));
    } catch (e) {
      console.warn('[HQ Writer v2] expandVariableColumnsMinimalEdit error:', e.message);
    }
  }

  // ─────────────────────────────────────────────────────────────────────────
  // SYNTHESIS MODE
  // ─────────────────────────────────────────────────────────────────────────

  // ── v2.11.41 ────────────────────────────────────────────────────────────────
  // Radio vs Checkbox. The QB rejects a step that has more than one correct
  // answer while Mode is 'Radio':
  //     400 { "question.Steps[N].Mode":
  //           ["Only one answer can be marked correct in Radio mode."] }
  // Through v2.11.40 no patch function ever wrote Mode, so a select-all-that-apply
  // step kept whatever the editor had (Radio by default) and had to be flipped by
  // hand after every paste. Derive it from the answers instead.
  // Mode is a MULTIPLE-CHOICE concept: FR steps with several 100-credit answers
  // are unaffected and keep 'Radio'.
  function modeForAnswers(answers) {
    const n = (answers || []).filter(a => a && (a.isCorrect || a.Correct)).length;
    return n > 1 ? 'Checkbox' : 'Radio';
  }

  function patchPayloadSynthesis(payload, q) {
    console.log('[HQ Writer v2] Using SYNTHESIS mode');

    const step = payload.Steps && payload.Steps[0];
    if (!step) return payload;

    payload.Name = cleanNameForQB(q.name || payload.Name || '');
    { const _d = normalizeDifficulty(q.difficulty); if (_d !== undefined) payload.Difficulty = _d; }

    const stmt = cleanForQB(q.questionStatement || q.questionTemplate || '');
    if (stmt) step.Statement = stmt;

    const typeMap = { multipleChoice: 'MultipleChoice', freeResponse: 'FreeResponse', graphing: 'Graphing' };
    const qbType = typeMap[q.answerType] || 'MultipleChoice';
    step.Type = qbType;
    if (qbType === 'MultipleChoice') step.Mode = modeForAnswers((q.steps && q.steps[0] && q.steps[0].answers) || q.answers || []);  // v2.11.41

    const iterations = q.iterations || [];
    const varName = (q.variables && q.variables[0] && q.variables[0].name) || 'BEG4e';

    const exprMap = {};
    (q.expressions || []).forEach(e => {
      if (e.index !== undefined) {
        const val = e.value || '';
        exprMap[e.index] = val === '0' ? '<math><mn>0</mn></math>'
          : val ? `<math><mrow>${val}</mrow></math>`
          : '';
      }
    });
    function resolveExpressions(text) {
      if (!text) return text;
      return text.replace(/@Expression\[(\d+)\]/g, (m, n) => exprMap[parseInt(n)] || '');
    }

    if (iterations.length && payload.Variables) {
      const rows = iterations.map(it => {
        const allAns = it._allAnswers || [];
        const correct = (it.correctAnswers && it.correctAnswers[0] && it.correctAnswers[0].text) || allAns[0] || '';
        const wrong1 = allAns[1] || it.wrong1Text || '';
        const wrong2 = allAns[2] || it.wrong2Text || '';
        const wrong3 = allAns[3] || it.wrong3Text || '';
        const varRows = q.variables && q.variables[0] && q.variables[0].set;
        const vRow = varRows && varRows[iterations.indexOf(it)];
        const ee1 = (Array.isArray(vRow) && vRow[5]) || it.ee1Text || '';
        const ee2 = (Array.isArray(vRow) && vRow[6]) || it.ee2Text || '';
        const extraCols = Array.isArray(vRow) ? vRow.slice(7) : [];
        return [it.questionStatement || '', correct, wrong1, wrong2, wrong3, ee1, ee2, ...extraCols];
      });

      let pv = payload.Variables.find(v => v.Name === varName) || payload.Variables[0];
      if (!pv) { pv = { Id: generateUUID() }; payload.Variables.push(pv); }
      pv.Name = varName;
      pv.Type = 'Set';
      pv.Set = rows;
      pv.SetMathML = null;

      step.Statement = q._stemTemplate
        ? q._stemTemplate
        : `@Variable.${varName}[A]<br />`;

      const cols = ['B', 'C', 'D', 'E'];
      const credits = [100, 0, 0, 0];
      if (step.MultipleChoiceAnswers) {
        step.MultipleChoiceAnswers.forEach((slot, i) => {
          if (i >= 4) return;
          const ref = `@Variable.${varName}[${cols[i]}]`;
          slot.Value = ref; slot.Text = ref;
          slot.CreditPercentage = credits[i]; slot.Credit = credits[i];
          slot.Correct = i === 0;
          let eeContent = '';
          if (i === 1) {
            eeContent = `The answer you submitted is incorrect.<br />\n<br />\nIt appears you chose @Variable.${varName}[F]<br />\n<br />\nYou may want to check your work and try again.`;
          } else if (i === 2) {
            eeContent = `The answer you submitted is incorrect.<br />\n<br />\nIt appears you @Variable.${varName}[G]<br />\n<br />\nYou may want to check your work and try again.`;
          } else if (i === 3) {
            const seedStepAnswers = (q.steps && q.steps[0] && q.steps[0].answers) || [];
            const seedA4EE = seedStepAnswers[3]?.explainError || (q.answers && q.answers[3]?.explainError) || '';
            eeContent = resolveExpressions(seedA4EE) || `The answer you submitted is incorrect.<br />\n<br />\nIt appears you made a different error.<br />\n<br />\nYou may want to check your work and try again.`;
          }
          slot.Explanation = i === 0 ? '' : eeContent;
          slot.ExplainError = { ...(slot.ExplainError || {}), Header: '', Content: i === 0 ? '' : eeContent };
          if (slot.TextBoxes && slot.TextBoxes[0]) slot.TextBoxes[0].Value = ref;
        });
        if (step.Answers) {
          step.Answers.forEach((a, i) => {
            const mc = step.MultipleChoiceAnswers[i]; if (!mc) return;
            a.Value = mc.Value; a.Text = mc.Text;
            a.CreditPercentage = mc.CreditPercentage; a.Credit = mc.Credit;
            a.Correct = mc.Correct;
            a.Explanation = mc.Correct ? null : mc.Explanation;
            a.ExplainError = mc.ExplainError;
            if (a.TextBoxes && a.TextBoxes[0]) a.TextBoxes[0].Value = mc.Value;
          });
        }
      }

      const qStep0 = q.steps && q.steps[0];
      const hintRaw = resolveExpressions(qStep0?.hint || q.hint || '');
      const solRaw = resolveExpressions(qStep0?.solution || q.solution || '');
      const geeRaw = resolveExpressions(qStep0?.explainError || q.generalExplainError || '');

      const splitAtVar = (text, vName) => {
        if (!text) return { h: '', c: '' };
        const varTag = '@Variable.' + vName + '[A]';
        const idx = text.indexOf(varTag);
        if (idx === -1) {
          const parts = text.split('<br />\n<br />\n');
          return parts.length > 1 ? { h: parts[0].trim(), c: parts.slice(1).join('<br />\n<br />\n').trim() } : { h: '', c: text.trim() };
        }
        const header = text.slice(0, idx + varTag.length).trim();
        const body = text.slice(idx + varTag.length).replace(/^\n\n/, '').trim();
        return { h: header, c: body };
      };
      const hs = splitAtVar(hintRaw, varName), ss = splitAtVar(solRaw, varName), gs = splitAtVar(geeRaw, varName);
      if (hintRaw) step.Hint                = { ...(step.Hint || {}),                 Header: hs.h, Content: hs.c };
      else if ((qStep0 ? qStep0.hint : q.hint) === '' && step.Hint) step.Hint = null; // v2.11.58
      if (solRaw)  step.Solution             = { ...(step.Solution || {}),             Header: ss.h, Content: ss.c };
      if (geeRaw)  step.GeneralExplainError  = { ...(step.GeneralExplainError || {}),  Header: gs.h, Content: gs.c };
    } else {
      if (q.variables && q.variables.length && payload.Variables && payload.Variables.length) {
        q.variables.forEach((qv, i) => {
          const pv = payload.Variables[i] || payload.Variables[0];
          if (!pv) return;
          pv.Name = qv.name;
          const rows = (qv.set || []).map(val => Array.isArray(val) ? val : [String(val)]);
          pv.Set = rows;
          pv.SetMathML = rows.map(row => row.map(v => `<mn>${String(v).replace(/[+-]/g, '')}</mn>`));
        });
      }
      const sol = cleanForQB(q.solutionObj?.Content || q.solution || '');
      const solHdr = cleanForQB(q.solutionObj?.Header || q.solutionHeader || '');
      const gee = q.generalExplainErrorObj?.Content || q.generalExplainError || '';
      const geeHdr = q.generalExplainErrorObj?.Header || q.generalExplainErrorHeader || '';
      const hint = q.hintObj?.Content || q.hint || '';
      const hintHdr = q.hintObj?.Header || q.hintHeader || '';
      if (sol || solHdr) step.Solution = { ...(step.Solution || {}), Header: solHdr, Content: sol };
      if (gee || geeHdr) step.GeneralExplainError = { ...(step.GeneralExplainError || {}), Header: geeHdr, Content: gee };
      if (hint || hintHdr) step.Hint = { ...(step.Hint || {}), Header: hintHdr, Content: hint };
      else if (q.hint === '' && !q.hintObj && step.Hint) step.Hint = null; // v2.11.58
    }

    if (q.expressions && q.expressions.length && payload.Expressions !== undefined) {
      payload.Expressions = q.expressions.map(e => ({
        Id: e.id || generateUUID(),
        Index: e.index,
        Value: e.value || '',
        MathML: e.mathml || ''
      }));
      console.log('[HQ Writer v2] Synthesis: Carried', payload.Expressions.length, 'expressions from seed');
    }
    // ─────────────────────────────────────────────────────────────────────────
    // v2.11.35: Graphing answer-type — populate StartingGraph + GraphingAnswers
    // Runs regardless of iteration count. Single-step only (no SBS).
    // ─────────────────────────────────────────────────────────────────────────
    if (q.answerType === 'graphing') {
      const qStep1 = q.steps && q.steps[0];
      const startingXml = (qStep1 && qStep1.startingGraphXml) || q.startingGraphXml || '';
      if (startingXml) {
        step.Metadata = step.Metadata || {};
        step.Metadata.StartingGraph = startingXml;
      }
      const gAnswers = (qStep1 && qStep1.answers) || q.answers || [];
      step.GraphingAnswers = gAnswers.map((a, i) => {
        const xml = a.graphXml || a.value || '';
        return {
          Id: a.id || generateUUID(),
          Type: 'Graphing',
          Correct: !!a.isCorrect,
          CreditPercentage: (a.credit !== undefined ? a.credit : (a.isCorrect ? 100 : 0)),
          Order: i + 1,
          ShowAsCorrectAnswer: !!a.isCorrect,
          OrderLocked: false,
          Value: xml,
          Explanation: a.explainError || null,
          Graph: {
            Xml: xml,
            Json: xmlToHawkesJson(xml),
            PreviewXml: xml,
            errors: []
          }
        };
      });
      step.Answers = step.GraphingAnswers.map(g => JSON.parse(JSON.stringify(g)));
      if (Array.isArray(step.MultipleChoiceAnswers)) step.MultipleChoiceAnswers = [];
      if (Array.isArray(step.FreeResponseAnswers))   step.FreeResponseAnswers   = [];
      if (Array.isArray(step.ClickInsertAnswers))    step.ClickInsertAnswers    = [];
      if (Array.isArray(step.ClickSelectAnswers))    step.ClickSelectAnswers    = [];
      step.Type = 'Graphing';
      console.log('[HQ Writer v2.11.35] Graphing: wrote StartingGraph + ' + step.GraphingAnswers.length + ' GraphingAnswers');
    }

    setStatus('✅ Payload patched (synthesis) — saving…');
    return payload;
  }

  // ─────────────────────────────────────────────────────────────────────────
  // MULTI-STEP MODE: v2.3 — multi-step MCQ with consistent per-step structure.
  // All steps must be MC. For mixed FR/MC steps, use multiStepMixed mode.
  // ─────────────────────────────────────────────────────────────────────────
  function patchPayloadMultiStep(payload, q) {
    console.log('[HQ Writer v2] Using MULTI-STEP mode');

    payload.Name = cleanNameForQB(q.name || payload.Name || '');
    { const _d = normalizeDifficulty(q.difficulty); if (_d !== undefined) payload.Difficulty = _d; }

    if (q.questionHeader !== undefined) {
      const hdr = q.questionHeader || '';
      if ('Header' in payload) payload.Header = hdr;
      if ('QuestionHeader' in payload) payload.QuestionHeader = hdr;
      if ('Scenario' in payload) payload.Scenario = hdr;
      payload.Header = hdr;
      payload.QuestionHeader = hdr;
      console.log('[HQ Writer v2] MultiStep: Set question header (', hdr.length, 'chars)');
    }

    if (q.variables && q.variables.length) {
      if (!payload.Variables) payload.Variables = [];
      q.variables.forEach((qv, i) => {
        let pv = payload.Variables.find(v => v.Name === qv.name) || payload.Variables[i];
        if (!pv) {
          pv = { Id: generateUUID() };
          payload.Variables.push(pv);
        }
        pv.Name = qv.name || pv.Name;
        pv.Type = qv.type || pv.Type || 'Set';
        pv.Set = qv.set || pv.Set || [];
        pv.SetMathML = null;
        if (!pv.Id) pv.Id = generateUUID();
      });
      console.log('[HQ Writer v2] MultiStep: Wrote', q.variables.length, 'variable(s),',
                  q.variables[0].set?.length || 0, 'iters each');
    }

    if (q.expressions && q.expressions.length && payload.Expressions !== undefined) {
      payload.Expressions = q.expressions.map(e => ({
        Id: e.id || generateUUID(),
        Index: e.index,
        Value: e.value || '',
        MathML: e.mathml || ''
      }));
      console.log('[HQ Writer v2] MultiStep: Wrote', payload.Expressions.length, 'expressions');
    }

    if (q.visuals && q.visuals.length) {
      payload.Graphs = q.visuals.map(v => {
        const xml = minifyXml(v.xml || '');
        return {
          Id: v.graphId || v.id || generateUUID(),
          Index: v.index !== undefined ? v.index : 0,
          Xml: xml,
          Json: xmlToHawkesJson(xml),
          PreviewXml: xml,
          errors: []
        };
      });
      payload.GraphsWithErrors = [];
      console.log('[HQ Writer v2] MultiStep: Wrote', payload.Graphs.length, 'graph(s)');
    }

    const qSteps = q.steps || [];
    const pSteps = payload.Steps || [];
    if (qSteps.length !== pSteps.length) {
      console.warn('[HQ Writer v2] MultiStep: step count mismatch — variant has', qSteps.length,
                   'but placeholder has', pSteps.length, '. Will patch min(both).');
    }
    const nSteps = Math.min(qSteps.length, pSteps.length);

    for (let si = 0; si < nSteps; si++) {
      const qStep = qSteps[si];
      const pStep = pSteps[si];

      if (qStep.questionStatement) pStep.Statement = qStep.questionStatement;
      pStep.Type = 'MultipleChoice';
      pStep.Mode = modeForAnswers(qStep.answers || []);   // v2.11.41

      const qAnswers = qStep.answers || [];
      if (pStep.MultipleChoiceAnswers) {
        if (si === 0 && pStep.MultipleChoiceAnswers[0]) {
          const shape = Object.keys(pStep.MultipleChoiceAnswers[0]).sort();
          console.log('[HQ Writer v2] MultiStep: MC answer slot fields in placeholder:', shape);
        }

        const n = Math.min(qAnswers.length, pStep.MultipleChoiceAnswers.length);
        for (let ai = 0; ai < n; ai++) {
          const qa = qAnswers[ai];
          const ps = pStep.MultipleChoiceAnswers[ai];
          const text = qa.text || qa._template || '';
          ps.Value = text;
          ps.Text = text;
          if ('ValueMathML' in ps) ps.ValueMathML = null;
          if ('TextMathML' in ps) ps.TextMathML = null;
          if ('MathML' in ps) ps.MathML = null;
          ps.CreditPercentage = qa.credit || 0;
          ps.Credit = qa.credit || 0;
          ps.Correct = !!qa.isCorrect;
          const ee = qa.explainError || '';
          ps.Explanation = qa.isCorrect ? '' : ee;
          ps.ExplainError = { ...(ps.ExplainError || {}), Header: '', Content: qa.isCorrect ? '' : ee };
          if (ps.TextBoxes && ps.TextBoxes[0]) {
            ps.TextBoxes[0].Value = text;
            if ('ValueMathML' in ps.TextBoxes[0]) ps.TextBoxes[0].ValueMathML = null;
            if ('MathML' in ps.TextBoxes[0]) ps.TextBoxes[0].MathML = null;
          }
        }
        for (let ai = n; ai < pStep.MultipleChoiceAnswers.length; ai++) {
          const ps = pStep.MultipleChoiceAnswers[ai];
          ps.Value = ''; ps.Text = ''; ps.Credit = 0; ps.CreditPercentage = 0;
          ps.Correct = false;
          if ('ValueMathML' in ps) ps.ValueMathML = null;
          if ('TextMathML' in ps) ps.TextMathML = null;
          if (ps.TextBoxes && ps.TextBoxes[0]) ps.TextBoxes[0].Value = '';
        }

        if (pStep.Answers) {
          pStep.Answers.forEach((a, i) => {
            const mc = pStep.MultipleChoiceAnswers[i]; if (!mc) return;
            a.Value = mc.Value; a.Text = mc.Text;
            if ('ValueMathML' in a) a.ValueMathML = null;
            if ('TextMathML' in a) a.TextMathML = null;
            if ('MathML' in a) a.MathML = null;
            a.CreditPercentage = mc.CreditPercentage; a.Credit = mc.Credit;
            a.Correct = mc.Correct;
            a.Explanation = mc.Correct ? null : mc.Explanation;
            a.ExplainError = mc.ExplainError;
            if (a.TextBoxes && a.TextBoxes[0]) {
              a.TextBoxes[0].Value = mc.Value;
              if ('ValueMathML' in a.TextBoxes[0]) a.TextBoxes[0].ValueMathML = null;
            }
          });
        }
      }

      const writeField = (qField, pFieldName) => {
        if (!qField) { if (qField === '' && pFieldName === 'Hint' && pStep.Hint) pStep.Hint = null; return; }
        const existing = pStep[pFieldName] || {};
        const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
        let header = '', content = qField;
        if (parts.length > 1) {
          header = parts[0].trim();
          content = parts.slice(1).join('<br />\n<br />\n').trim();
        }
        pStep[pFieldName] = { ...existing, Header: header, Content: content };
      };

      writeField(qStep.hint, 'Hint');
      writeField(qStep.solution, 'Solution');
      writeField(qStep.explainError, 'GeneralExplainError');
    }

    setStatus('✅ Payload patched (multi-step) — saving…');
    return payload;
  }

  // ─────────────────────────────────────────────────────────────────────────
  // MULTI-STEP MIXED MODE: v2.11.20 — multi-step where each step can be MC OR FR.
  // Branches per step on qStep.answerType. MC branch mirrors patchPayloadMultiStep;
  // FR branch mirrors the FR section of patchPayloadNativeSynthesis (v2.11.7+).
  // Used for questions like BEG 4e 7.2.TH2 that pair an FR computation step with
  // an MC interpretation step.
  // ─────────────────────────────────────────────────────────────────────────
  function patchPayloadMultiStepMixed(payload, q) {
    console.log('[HQ Writer v2] Using MULTI-STEP MIXED mode');

    // 1. Identity
    payload.Name = cleanNameForQB(q.name || payload.Name || '');
    { const _d = normalizeDifficulty(q.difficulty); if (_d !== undefined) payload.Difficulty = _d; }

    // 1.5. Question Header — hedge across plausible field names. Hawkes may
    // use Header, QuestionHeader, Description, or Scenario depending on version.
    if (q.questionHeader !== undefined) {
      const hdr = q.questionHeader || '';
      const candidates = ['Header', 'QuestionHeader', 'Description', 'Scenario'];
      let written = [];
      for (const f of candidates) {
        if (f in payload) {
          payload[f] = hdr;
          written.push(f);
        }
      }
      // Force-set the most likely fields even if not previously present
      payload.Header = hdr;
      payload.QuestionHeader = hdr;
      console.log('[HQ Writer v2] MultiStepMixed: Set question header (', hdr.length,
                  'chars) in payload fields:', written.join(', ') || '(forced Header+QuestionHeader)');
    }

    // 2. Variables
    if (q.variables && q.variables.length) {
      if (!payload.Variables) payload.Variables = [];
      q.variables.forEach((qv, i) => {
        let pv = payload.Variables.find(v => v.Name === qv.name) || payload.Variables[i];
        if (!pv) {
          pv = { Id: generateUUID() };
          payload.Variables.push(pv);
        }
        pv.Name = qv.name || pv.Name;
        pv.Type = qv.type || pv.Type || 'Set';
        pv.Set = qv.set || pv.Set || [];
        pv.SetMathML = null;
        if (!pv.Id) pv.Id = generateUUID();
      });
      console.log('[HQ Writer v2] MultiStepMixed: Wrote', q.variables.length, 'variable(s),',
                  q.variables[0].set?.length || 0, 'iters each');
    }

    // 3. Expressions
    if (q.expressions && q.expressions.length && payload.Expressions !== undefined) {
      payload.Expressions = q.expressions.map(e => ({
        Id: e.id || generateUUID(),
        Index: e.index,
        Value: e.value || '',
        MathML: e.mathml || ''
      }));
    }

    // 3.5. Graphs
    if (q.visuals && q.visuals.length) {
      payload.Graphs = q.visuals.map(v => {
        const xml = minifyXml(v.xml || '');
        return {
          Id: v.graphId || v.id || generateUUID(),
          Index: v.index !== undefined ? v.index : 0,
          Xml: xml,
          Json: xmlToHawkesJson(xml),
          PreviewXml: xml,
          errors: []
        };
      });
      payload.GraphsWithErrors = [];
    }

    // 4. Per-step patching with FR/MC branching
    const qSteps = q.steps || [];
    const pSteps = payload.Steps || [];
    if (qSteps.length !== pSteps.length) {
      console.warn('[HQ Writer v2] MultiStepMixed: step count mismatch — variant has', qSteps.length,
                   'but placeholder has', pSteps.length, '. Will patch min(both).');
    }
    const nSteps = Math.min(qSteps.length, pSteps.length);

    for (let si = 0; si < nSteps; si++) {
      const qStep = qSteps[si];
      const pStep = pSteps[si];
      const at = (qStep.answerType || 'multipleChoice').toLowerCase();
      const isMC = (at === 'multiplechoice' || at === 'mc');
      const isOE = (at === 'openended' || at === 'open' || at === 'essay');
      const qAnswers = qStep.answers || [];

      // Statement + Type
      if (qStep.questionStatement) pStep.Statement = qStep.questionStatement;
      pStep.Type = isMC ? 'MultipleChoice' : isOE ? 'OpenEnded' : 'FreeResponse';
      if (isMC) pStep.Mode = modeForAnswers(qAnswers);   // v2.11.41

      // v2.11.34: Write SBS to payload (was missing — only ncStep was updated).
      // v2.11.21: clear placeholder's leftover SBS when source JSON doesn't define one.
      if (qStep.stepByStep && qStep.stepByStep.length) {
        const subSteps = buildSBSSubSteps(qStep.stepByStep, pStep);
        const existing = pStep.StepByStep;
        pStep.StepByStep = {
          Id: (existing && existing.Id) || generateUUID(),
          Description: qStep.stepByStepHeader || (existing && existing.Description) || null,
          Steps: subSteps,
        };
        console.log('[HQ Writer v2] MultiStepMixed step', si + 1, ': wrote SBS payload (', subSteps.length, 'sub-steps)');
      } else if (pStep.StepByStep !== undefined) {
        pStep.StepByStep = null;
        console.log('[HQ Writer v2] MultiStepMixed step', si + 1, ': cleared leftover placeholder SBS');
      }

      if (isOE) {
        if (pStep.MultipleChoiceAnswers) pStep.MultipleChoiceAnswers.length = 0;
        if (pStep.FreeResponseAnswers)   pStep.FreeResponseAnswers.length = 0;
        if (pStep.Answers)               pStep.Answers.length = 0;
        console.log('[HQ Writer v2] MultiStepMixed step', si + 1, '(OpenEnded): no answers');
      } else if (isMC) {
        // ─── MC step ───
        if (!pStep.MultipleChoiceAnswers) pStep.MultipleChoiceAnswers = [];
        while (pStep.MultipleChoiceAnswers.length > qAnswers.length) {
          pStep.MultipleChoiceAnswers.pop();
        }
        while (pStep.MultipleChoiceAnswers.length < qAnswers.length) {
          pStep.MultipleChoiceAnswers.push({
            Id: generateUUID(),
            Type: 'MultipleChoice',
            Value: '', Text: '',
            Correct: false,
            Explanation: '',
            CreditPercentage: 0, Credit: 0,
            Order: pStep.MultipleChoiceAnswers.length + 1,
            ShowAsCorrectAnswer: false, OrderLocked: false,
            ExplainError: { Header: '', Content: '' },
          });
        }
        qAnswers.forEach((qa, ai) => {
          const ps = pStep.MultipleChoiceAnswers[ai];
          const text = qa.text || '';
          ps.Value = text; ps.Text = text;
          if ('ValueMathML' in ps) ps.ValueMathML = null;
          if ('TextMathML' in ps) ps.TextMathML = null;
          if ('MathML' in ps) ps.MathML = null;
          ps.CreditPercentage = qa.credit || 0;
          ps.Credit = qa.credit || 0;
          ps.Correct = !!qa.isCorrect;
          ps.ShowAsCorrectAnswer = !!qa.isCorrect;
          ps.Order = ai + 1;
          const ee = qa.explainError || '';
          ps.Explanation = qa.isCorrect ? '' : ee;
          ps.ExplainError = { ...(ps.ExplainError || {}), Header: '', Content: qa.isCorrect ? '' : ee };
          if (ps.TextBoxes && ps.TextBoxes[0]) {
            ps.TextBoxes[0].Value = text;
            if ('ValueMathML' in ps.TextBoxes[0]) ps.TextBoxes[0].ValueMathML = null;
            if ('MathML' in ps.TextBoxes[0]) ps.TextBoxes[0].MathML = null;
          }
        });
        if (pStep.FreeResponseAnswers) pStep.FreeResponseAnswers.length = 0;
        if (pStep.Answers) {
          pStep.Answers.length = 0;
          pStep.MultipleChoiceAnswers.forEach(mc => {
            pStep.Answers.push(JSON.parse(JSON.stringify(mc)));
          });
        }
        console.log('[HQ Writer v2] MultiStepMixed step', si + 1, '(MC):', qAnswers.length, 'answer(s)');
      } else {
        // ─── FR step ───
        // v2.11.34: per-step opt-out of v2.11.33 collapse.
        //   qStep.frPattern === 'multipleAnswers'    → N separate FRAnswers (v2.11.22 pattern, CLC use case)
        //   qStep.frPattern === 'multipleTextBoxes'  → 1 FRAnswer with N TextBoxes (v2.11.33 default, BEG/STATS multi-part)
        //   qStep.frPattern undefined                → defaults to 'multipleTextBoxes' (preserves v2.11.33 behavior)
        const frPattern = qStep.frPattern || 'multipleTextBoxes';

        if (frPattern === 'multipleAnswers') {
          // v2.11.22-style: each qAnswer becomes its own FreeResponseAnswer with one TextBox.
          // Each gets its own Correct / Explanation / Credit so per-distractor explainError is preserved.
          if (!pStep.FreeResponseAnswers) pStep.FreeResponseAnswers = [];
          while (pStep.FreeResponseAnswers.length > qAnswers.length) pStep.FreeResponseAnswers.pop();
          while (pStep.FreeResponseAnswers.length < qAnswers.length) {
            pStep.FreeResponseAnswers.push({
              Id: generateUUID(),
              Type: 'FreeResponse',
              Value: null, Correct: true, Explanation: null,
              CreditPercentage: 100,
              Order: pStep.FreeResponseAnswers.length + 1,
              ShowAsCorrectAnswer: false, OrderLocked: false,
              TextBoxes: [{
                Id: generateUUID(),
                Prefix: null, Suffix: null, Value: null, MathML: null,
                Order: 1, PreviewHeightPx: null, PreviewWidthPx: null,
              }],
            });
          }
          if ('AllAnswersAreLocked' in pStep) pStep.AllAnswersAreLocked = false;
          qAnswers.forEach((qa, ai) => {
            const fr = pStep.FreeResponseAnswers[ai];
            const val = qa.value !== undefined ? qa.value : (qa.text || null);
            fr.Value = null;
            fr.Correct = qa.isCorrect !== false;
            fr.CreditPercentage = qa.credit !== undefined ? qa.credit
              : (qa.isCorrect === false ? 0 : 100);
            fr.ShowAsCorrectAnswer = !!fr.Correct;
            fr.Order = ai + 1;
            fr.Explanation = qa.isCorrect ? null : (qa.explainError || null);
            if (!fr.Id || fr.Id === '00000000-0000-0000-0000-000000000000') fr.Id = generateUUID();
            // v2.11.38: support multi-box per answer via qa.textBoxes[]; fresh objects each time (v2.11.27)
            fr.TextBoxes = buildTextBoxesForAnswer(qa);
            // v2.11.49: lock the ANSWER field too. anyAnswerHasMultiBox() below sets
            // the STEP field (AllAnswersAreLocked) but every fr here was created with
            // OrderLocked:false and nothing reset it -- so the edit screen (step field)
            // read Locked while the preview (answer field) read Not Locked, and a swap
            // still scored. Same expression the SBS builders already use.
            fr.OrderLocked = (qa.orderLocked !== undefined ? !!qa.orderLocked
                               : !!(Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1));
          });
          // v2.11.38: lock order when any answer has multi-box
          if (anyAnswerHasMultiBox(qAnswers) && 'AllAnswersAreLocked' in pStep) {
            pStep.AllAnswersAreLocked = true;
          }
          if (pStep.MultipleChoiceAnswers) pStep.MultipleChoiceAnswers.length = 0;
          if (pStep.Answers) {
            pStep.Answers.length = 0;
            pStep.FreeResponseAnswers.forEach(fr => {
              pStep.Answers.push(JSON.parse(JSON.stringify(fr)));
            });
          }
          console.log('[HQ Writer v2] MultiStepMixed step', si + 1,
                      '(FR, multipleAnswers):', qAnswers.length, 'separate answer(s)');
        } else {
          // ─── FR step (v2.11.33 default: multi-FR = one answer with N text boxes) ───
          if (!pStep.FreeResponseAnswers) pStep.FreeResponseAnswers = [];
          while (pStep.FreeResponseAnswers.length > 1) pStep.FreeResponseAnswers.pop();
          while (pStep.FreeResponseAnswers.length < 1) {
            pStep.FreeResponseAnswers.push({
              Id: generateUUID(),
              Type: 'FreeResponse',
              Value: null, Correct: true, Explanation: null,
              CreditPercentage: 100,
              Order: 1,
              ShowAsCorrectAnswer: false, OrderLocked: false,
              TextBoxes: [],
            });
          }
          if (qAnswers.length > 1 && 'AllAnswersAreLocked' in pStep) {
            pStep.AllAnswersAreLocked = true;
          }
          // Set FR answer-level props from first qAnswer
          {
            const fr0 = pStep.FreeResponseAnswers[0];
            const qa0 = qAnswers[0] || {};
            fr0.Value = null;
            fr0.Correct = qa0.isCorrect !== false;
            fr0.CreditPercentage = qa0.credit !== undefined ? qa0.credit : (qa0.isCorrect === false ? 0 : 100);
            fr0.ShowAsCorrectAnswer = !!fr0.Correct;
            fr0.Order = 1;
            fr0.Explanation = qa0.isCorrect ? null : (qa0.explainError || null);
            if (!fr0.Id || fr0.Id === '00000000-0000-0000-0000-000000000000') fr0.Id = generateUUID();
            fr0.TextBoxes = clampTextBoxes(qAnswers, 'FR step').map((qa, tbi) => {
              const val = qa.value !== undefined ? qa.value : (qa.text || null);
              return {
                Id: generateUUID(),
                Prefix: qa.prefix !== undefined ? qa.prefix : null,
                Suffix: qa.suffix !== undefined ? qa.suffix : null,
                Value: val,
                MathML: generateMathMLForFRValue(val),
                Order: tbi + 1,
                PreviewHeightPx: null,
                PreviewWidthPx: null,
              };
            });
            // v2.11.50: the collapsed answer carries the lock too. The step field alone
            // satisfies the EDIT screen; the PREVIEW reads Answers[j].OrderLocked.
            fr0.OrderLocked = (qAnswers.some(a => a && a.orderLocked !== undefined)
              ? qAnswers.some(a => a && !!a.orderLocked)
              : !!(fr0.TextBoxes && fr0.TextBoxes.length > 1));
          }
          qAnswers.forEach((qa, ai) => {
            if (false) {  // v2.11.33: disabled per-answer legacy body
              const dummy = null;
            }
          });
          if (pStep.MultipleChoiceAnswers) pStep.MultipleChoiceAnswers.length = 0;
          if (pStep.Answers) {
            pStep.Answers.length = 0;
            pStep.FreeResponseAnswers.forEach(fr => {
              pStep.Answers.push(JSON.parse(JSON.stringify(fr)));
            });
          }
          console.log('[HQ Writer v2] MultiStepMixed step', si + 1,
                      '(FR, multipleTextBoxes):', qAnswers.length, 'text box(es)');
        }
      }

      // Hint / Solution / GEE
      const writeField = (qField, pFieldName) => {
        if (!qField) { if (qField === '' && pFieldName === 'Hint' && pStep.Hint) pStep.Hint = null; return; }
        const existing = pStep[pFieldName] || {};
        const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
        let header = '', content = qField;
        if (parts.length > 1) {
          header = parts[0].trim();
          content = parts.slice(1).join('<br />\n<br />\n').trim();
        }
        pStep[pFieldName] = { ...existing, Header: header, Content: content };
      };
      writeField(qStep.hint, 'Hint');
      writeField(qStep.solution, 'Solution');
      writeField(qStep.explainError, 'GeneralExplainError');

      // Per-step Metadata normalization
      // v2.11.43: create Metadata when the writer JSON supplies some. On a FIRST
      // save the payload has no Metadata object yet, so this whole block (and the
      // TextBoxSize mirror below) was skipped — the authored size only took effect
      // on a SECOND save, once QB had populated Metadata itself.
      if (qStep && qStep.metadata && !pStep.Metadata) pStep.Metadata = {};
      if (pStep.Metadata) {
        const m = pStep.Metadata;
        // v2.11.39: if writer-input JSON provides per-step metadata, copy it in
        // BEFORE applying defaults — preserves source's tolerance/decimal/evaluation settings.
        if (qStep.metadata && typeof qStep.metadata === 'object') {
          for (const k of Object.keys(qStep.metadata)) {
            const v = qStep.metadata[k];
            if (v !== null && v !== undefined) m[k] = v;
          }
        }
        // v2.11.43: TextBoxSize is a STEP-level field in QB's model, a SIBLING of
        // Metadata — not a Metadata key. Copying it into Metadata (v2.11.39) left
        // the step field at the editor default 'Auto', so an authored size was
        // silently dropped on every load. Mirror it onto the step.
        if (m.TextBoxSize !== undefined && m.TextBoxSize !== null) {
          pStep.TextBoxSize = m.TextBoxSize;
        }
        const coerceNum = (k, defaultVal) => {
          if (m[k] === undefined) { m[k] = defaultVal; return; }
          if (typeof m[k] === 'string') {
            const n = Number(m[k]);
            m[k] = isNaN(n) ? defaultVal : n;
          }
        };
        coerceNum('AnswersPerLine', 1);
        coerceNum('MCAnswersPerLine', 1);
        coerceNum('FRAnswersPerLine', 1);
        m.Tolerance = (m.Tolerance === undefined || m.Tolerance === null) ? "0" : String(m.Tolerance);
        if (m.Separator === undefined) m.Separator = ',';
        if (m.DecimalAccuracy === undefined) m.DecimalAccuracy = '6';
        if (m.EvaluateAs === undefined) m.EvaluateAs = 'CompareExpression';
        if (m.Evaluation === undefined) m.Evaluation = 'Math';
        if (m.RequireUnsimplifiedCheck === undefined) m.RequireUnsimplifiedCheck = true;
        if (m.ShuffleSetOfValues === undefined) m.ShuffleSetOfValues = true;
        if (m.CaseSensitive === undefined) m.CaseSensitive = false;
      }
      if ('HasErrors' in pStep) pStep.HasErrors = false;
    }

    setStatus('✅ Payload patched (multi-step mixed) — saving…');
    return payload;
  }

  // ─────────────────────────────────────────────────────────────────────────
  // NATIVE SYNTHESIS MODE: v2.7 — single-step where the AC tool has already
  // composed the stem template with @Variable.VAR[X] refs.
  // ─────────────────────────────────────────────────────────────────────────
  // v2.11.43: preserve the TextBox preview dimensions.
  //
  // Every TextBox builder in this script sets PreviewHeightPx/PreviewWidthPx to
  // null. That is the difference between a save that keeps the authored
  // TextBoxSize and one that silently reverts to 'Auto':
  //
  //   manual dropdown save -> TextBoxSize 'Small', dims 136x24  => server stores
  //                           'Small' and recomputes the dims to 100x30
  //   writer save          -> TextBoxSize 'Small', dims null    => server stores 'Auto'
  //
  // (Established from three QB model dumps plus the save request/response.) So
  // keep whatever dims the payload already carried instead of nulling them.
  // v2.11.48: a step and every one of its step-by-step sub-steps, flattened in a
  // stable order. v2.11.43 walked payload.Steps[] ONLY, so no SBS sub-step text
  // box ever received preview dimensions -- see the comment above for why that
  // silently means 'Auto'. Both passes must agree on this ordering.
  function allSizableSteps(payload) {
    const out = [];
    (payload.Steps || []).forEach(st => {
      out.push(st);
      const sub = st && st.StepByStep && st.StepByStep.Steps;
      if (Array.isArray(sub)) sub.forEach(ss => out.push(ss));
    });
    return out;
  }

  function snapshotPreviewDims(payload) {
    const byStep = [];
    allSizableSteps(payload).forEach((st, si) => {
      const dims = [];
      const collect = (arr) => (arr || []).forEach(a => (a.TextBoxes || []).forEach(tb => {
        if (tb.PreviewWidthPx != null || tb.PreviewHeightPx != null) {
          dims.push({ w: tb.PreviewWidthPx, h: tb.PreviewHeightPx });
        }
      }));
      collect(st.FreeResponseAnswers); collect(st.Answers);
      byStep[si] = dims;
    });
    return byStep;
  }

  // Dimensions QB itself writes for each TextBoxSize. 'Small' was confirmed from a
  // saved QB model dump (PreviewWidthPx 136 -> 100, PreviewHeightPx 24 -> 30 when
  // the size changed Auto -> Small). Medium and Large come from Hawkes engineering's
  // "Bulk Upload Field Reference" (2026-08-12), whose Small row matches the value
  // measured here independently -- good evidence the other two are right. Before
  // this, Medium/Large fell back to the incoming dims, so an authored Medium or
  // Large silently rendered at whatever size the box had before.
  // See hawkes-qb-authoring/references/SERVER_FIELD_REFERENCE.md section 1.
  const TEXTBOX_SIZE_DIMS = {
    Small:  { w: 100, h: 30 },
    Medium: { w: 200, h: 60 },
    Large:  { w: 300, h: 90 },
  };

  function restorePreviewDims(payload, byStep) {
    let n = 0, sized = 0;
    allSizableSteps(payload).forEach((st, si) => {
      // The editor derives the size it DISPLAYS from the box dimensions, so a
      // step whose TextBoxSize we set must carry that size's dimensions -- the
      // step-level field alone is not enough, and the incoming (old) dims would
      // make it render the OLD size.
      const want = st.TextBoxSize && TEXTBOX_SIZE_DIMS[st.TextBoxSize];
      const dims = (byStep && byStep[si]) || [];
      if (!want && !dims.length) return;
      const apply = (arr) => (arr || []).forEach(a => (a.TextBoxes || []).forEach((tb, i) => {
        if (want) {
          tb.PreviewWidthPx = want.w; tb.PreviewHeightPx = want.h; sized++;
        } else if (tb.PreviewWidthPx == null && tb.PreviewHeightPx == null) {
          const d = dims[i] || dims[0];
          tb.PreviewWidthPx = d.w; tb.PreviewHeightPx = d.h; n++;
        }
      }));
      apply(st.FreeResponseAnswers); apply(st.Answers);
      if (want) console.log('[HQ Writer v2.11.43] set preview dims for', st.TextBoxSize,
                            '->', want.w + 'x' + want.h, 'on', sized, 'text box(es)');
    });
    if (n) console.log('[HQ Writer v2.11.43] preserved incoming preview dims on', n, 'text box(es)');
    return payload;
  }


  function patchPayloadNativeSynthesis(payload, q) {
    console.log('[HQ Writer v2] Using NATIVE-SYNTHESIS mode');

    payload.Name = cleanNameForQB(q.name || payload.Name || '');
    { const _d = normalizeDifficulty(q.difficulty); if (_d !== undefined) payload.Difficulty = _d; }

    if (q.questionHeader !== undefined) {
      const hdr = q.questionHeader || '';
      if ('Header' in payload) payload.Header = hdr;
      if ('QuestionHeader' in payload) payload.QuestionHeader = hdr;
      if ('Scenario' in payload) payload.Scenario = hdr;
      payload.Header = hdr;
      payload.QuestionHeader = hdr;
      console.log('[HQ Writer v2] Native: Set question header (', hdr.length, 'chars)');
    }

    const step = payload.Steps && payload.Steps[0];
    if (!step) return payload;

    const qStep = q.steps && q.steps[0];
    if (!qStep) return payload;

    if (q.variables && q.variables.length) {
      if (!payload.Variables) payload.Variables = [];
      q.variables.forEach((qv, i) => {
        let pv = payload.Variables.find(v => v.Name === qv.name) || payload.Variables[i];
        if (!pv) {
          pv = { Id: generateUUID() };
          payload.Variables.push(pv);
        }
        pv.Name = qv.name || pv.Name;
        pv.Type = qv.type || pv.Type || 'Set';
        pv.Set = qv.set || pv.Set || [];
        pv.SetMathML = null;
        if (!pv.Id) pv.Id = generateUUID();
      });
      console.log('[HQ Writer v2] Native: Wrote', q.variables.length, 'variable(s),',
                  q.variables[0].set?.length || 0, 'iters,',
                  q.variables[0].set?.[0]?.length || 0, 'cols');
    }

    if (q.expressions && q.expressions.length && payload.Expressions !== undefined) {
      payload.Expressions = q.expressions.map(e => ({
        Id: e.id || generateUUID(),
        Index: e.index,
        Value: e.value || '',
        MathML: e.mathml || ''
      }));
    }

    console.log('[HQ Writer v2] Native: payload top-level keys:', Object.keys(payload).sort());
    if (q.visuals && q.visuals.length) {
      payload.Graphs = q.visuals.map(v => {
        const xml = minifyXml(v.xml || '');
        return {
          Id: v.graphId || v.id || generateUUID(),
          Index: v.index !== undefined ? v.index : 0,
          Xml: xml,
          Json: xmlToHawkesJson(xml),
          PreviewXml: xml,
          errors: []
        };
      });
      payload.GraphsWithErrors = [];
      console.log('[HQ Writer v2] Native: Wrote', payload.Graphs.length, 'graph(s)');
    }

    const stmt = qStep.questionStatement || qStep.questionTemplate || '';
    if (stmt) step.Statement = stmt;

    const mainAT = (qStep.answerType || 'multipleChoice').toLowerCase();
    const isMainMC = mainAT === 'multiplechoice' || mainAT === 'mc';
    const isMainGraphing = mainAT === 'graphing';
    const qAnswers = qStep.answers || [];

    step.Type = isMainMC ? 'MultipleChoice' : (isMainGraphing ? 'Graphing' : 'FreeResponse');
    if (isMainMC) step.Mode = modeForAnswers(qAnswers || []);   // v2.11.42 (was mainAnswers: undefined -> ReferenceError)

    if (isMainMC && step.MultipleChoiceAnswers) {
      const n = Math.min(qAnswers.length, step.MultipleChoiceAnswers.length);
      for (let ai = 0; ai < n; ai++) {
        const qa = qAnswers[ai];
        const ps = step.MultipleChoiceAnswers[ai];
        const text = qa.text || '';
        ps.Value = text;
        ps.Text = text;
        if ('ValueMathML' in ps) ps.ValueMathML = null;
        if ('TextMathML' in ps) ps.TextMathML = null;
        if ('MathML' in ps) ps.MathML = null;
        ps.CreditPercentage = qa.credit || 0;
        ps.Credit = qa.credit || 0;
        ps.Correct = !!qa.isCorrect;
        const ee = qa.explainError || '';
        ps.Explanation = qa.isCorrect ? '' : ee;
        ps.ExplainError = { ...(ps.ExplainError || {}), Header: '', Content: qa.isCorrect ? '' : ee };
        if (ps.TextBoxes && ps.TextBoxes[0]) {
          ps.TextBoxes[0].Value = text;
          if ('ValueMathML' in ps.TextBoxes[0]) ps.TextBoxes[0].ValueMathML = null;
        }
      }
      if (n < step.MultipleChoiceAnswers.length) {
        step.MultipleChoiceAnswers.length = n;
      }
      if (step.Answers) {
        if (n < step.Answers.length) {
          step.Answers.length = n;
        }
        step.Answers.forEach((a, i) => {
          const mc = step.MultipleChoiceAnswers[i]; if (!mc) return;
          a.Value = mc.Value; a.Text = mc.Text;
          a.CreditPercentage = mc.CreditPercentage; a.Credit = mc.Credit;
          a.Correct = mc.Correct;
          a.Explanation = mc.Correct ? null : mc.Explanation;
          a.ExplainError = mc.ExplainError;
          if (a.TextBoxes && a.TextBoxes[0]) a.TextBoxes[0].Value = mc.Value;
        });
      }
    }

    if (!isMainMC && !isMainGraphing && step.FreeResponseAnswers) {
      // v2.11.37: opt-in collapse — qStep.frPattern==='multipleTextBoxes' → 1 FRAnswer with N TextBoxes
      const frPattern = qStep.frPattern || 'multipleAnswers';

      if (frPattern === 'multipleTextBoxes' && qAnswers.length > 1) {
        // ─── 1 FRAnswer with N TextBoxes (payload) ───
        while (step.FreeResponseAnswers.length > 1) step.FreeResponseAnswers.pop();
        while (step.FreeResponseAnswers.length < 1) {
          step.FreeResponseAnswers.push({
            Id: generateUUID(), Type: 'FreeResponse',
            Value: null, Correct: true, Explanation: null,
            CreditPercentage: 100, Order: 1,
            ShowAsCorrectAnswer: false, OrderLocked: false,
            TextBoxes: [],
          });
        }
        if ('AllAnswersAreLocked' in step) step.AllAnswersAreLocked = true;
        const fr0 = step.FreeResponseAnswers[0];
        const qa0 = qAnswers[0] || {};
        fr0.Value = null;
        fr0.Correct = qa0.isCorrect !== false;
        fr0.CreditPercentage = qa0.credit !== undefined ? qa0.credit : 100;
        fr0.ShowAsCorrectAnswer = !!fr0.Correct;
        fr0.Order = 1;
        fr0.Explanation = null;
        if (!fr0.Id || fr0.Id === '00000000-0000-0000-0000-000000000000') {
          fr0.Id = generateUUID();
        }
        fr0.TextBoxes = qAnswers.map((qa, tbi) => {
          const val = qa.value !== undefined ? qa.value : (qa.text || null);
          return {
            Id: generateUUID(),
            Prefix: qa.prefix !== undefined ? qa.prefix : null,
            Suffix: qa.suffix !== undefined ? qa.suffix : null,
            Value: val,
            MathML: generateMathMLForFRValue(val),
            Order: tbi + 1,
            PreviewHeightPx: null, PreviewWidthPx: null,
          };
        });
        // v2.11.50: the collapsed answer carries the lock too. The step field alone
        // satisfies the EDIT screen; the PREVIEW reads Answers[j].OrderLocked.
        fr0.OrderLocked = (qAnswers.some(a => a && a.orderLocked !== undefined)
          ? qAnswers.some(a => a && !!a.orderLocked)
          : !!(fr0.TextBoxes && fr0.TextBoxes.length > 1));
        if (step.MultipleChoiceAnswers) step.MultipleChoiceAnswers.length = 0;
        if (step.Answers) {
          step.Answers.length = 0;
          step.FreeResponseAnswers.forEach(fr => {
            step.Answers.push(JSON.parse(JSON.stringify(fr)));
          });
        }
        console.log('[HQ Writer v2] Native FR (multipleTextBoxes): 1 FRAnswer with',
                    qAnswers.length, 'text box(es) in payload');
      } else {
        // ─── multipleAnswers: existing behavior (N separate FRAnswers) ───
        while (step.FreeResponseAnswers.length > qAnswers.length) {
          step.FreeResponseAnswers.pop();
        }
        while (step.FreeResponseAnswers.length < qAnswers.length) {
          step.FreeResponseAnswers.push({
            Id: generateUUID(),
            Type: 'FreeResponse',
            Value: null, Correct: true, Explanation: null,
            CreditPercentage: 100,
            Order: step.FreeResponseAnswers.length + 1,
            ShowAsCorrectAnswer: false, OrderLocked: false,
            TextBoxes: [{
              Id: generateUUID(),
              Prefix: null, Suffix: null, Value: null, MathML: null,
              Order: 1, PreviewHeightPx: null, PreviewWidthPx: null,
            }],
          });
        }
        qAnswers.forEach((qa, ai) => {
          const fr = step.FreeResponseAnswers[ai];
          const val = qa.value !== undefined ? qa.value : (qa.text || null);
          fr.Value = null;
          fr.Correct = qa.isCorrect !== false;
          fr.CreditPercentage = qa.credit !== undefined ? qa.credit
            : (qa.isCorrect === false ? 0 : 100);
          fr.ShowAsCorrectAnswer = !!fr.Correct;
          fr.Order = ai + 1;
          fr.Explanation = qa.isCorrect ? null : (qa.explainError || null);
          if (!fr.Id || fr.Id === '00000000-0000-0000-0000-000000000000') {
            fr.Id = generateUUID();
          }
          // v2.11.38: support multi-box per answer via qa.textBoxes[]
          fr.TextBoxes = buildTextBoxesForAnswer(qa);
          // v2.11.49: lock the ANSWER field too. anyAnswerHasMultiBox() below sets
          // the STEP field (AllAnswersAreLocked) but every fr here was created with
          // OrderLocked:false and nothing reset it -- so the edit screen (step field)
          // read Locked while the preview (answer field) read Not Locked, and a swap
          // still scored. Same expression the SBS builders already use.
          fr.OrderLocked = (qa.orderLocked !== undefined ? !!qa.orderLocked
                             : !!(Array.isArray(qa.textBoxes) && qa.textBoxes.length > 1));
        });
        // v2.11.38: lock order when any answer has multi-box
        if (anyAnswerHasMultiBox(qAnswers) && 'AllAnswersAreLocked' in step) {
          step.AllAnswersAreLocked = true;
        }
        if (step.MultipleChoiceAnswers) step.MultipleChoiceAnswers.length = 0;
        if (step.Answers) {
          step.Answers.length = 0;
          step.FreeResponseAnswers.forEach(fr => {
            step.Answers.push(JSON.parse(JSON.stringify(fr)));
          });
        }
        console.log('[HQ Writer v2] Native FR: patched', qAnswers.length, 'FR answer(s)');
      }
    }

    // ─────────────────────────────────────────────────────────────────────────
    // v2.11.35: Graphing answer-type branch — populate StartingGraph + GraphingAnswers
    // ─────────────────────────────────────────────────────────────────────────
    if (isMainGraphing) {
      const startingXml = qStep.startingGraphXml || q.startingGraphXml || '';
      if (startingXml) {
        step.Metadata = step.Metadata || {};
        step.Metadata.StartingGraph = startingXml;
      }
      step.GraphingAnswers = qAnswers.map((a, i) => {
        const xml = a.graphXml || a.value || '';
        return {
          Id: a.id || generateUUID(),
          Type: 'Graphing',
          Correct: !!a.isCorrect,
          CreditPercentage: (a.credit !== undefined ? a.credit : (a.isCorrect ? 100 : 0)),
          Order: i + 1,
          ShowAsCorrectAnswer: !!a.isCorrect,
          OrderLocked: false,
          Value: xml,
          Explanation: a.explainError || null,
          Graph: {
            Xml: xml,
            Json: xmlToHawkesJson(xml),
            PreviewXml: xml,
            errors: []
          }
        };
      });
      if (step.Answers) {
        step.Answers.length = 0;
        step.GraphingAnswers.forEach(g => {
          step.Answers.push(JSON.parse(JSON.stringify(g)));
        });
      } else {
        step.Answers = step.GraphingAnswers.map(g => JSON.parse(JSON.stringify(g)));
      }
      if (Array.isArray(step.MultipleChoiceAnswers)) step.MultipleChoiceAnswers.length = 0;
      if (Array.isArray(step.FreeResponseAnswers))   step.FreeResponseAnswers.length   = 0;
      if (Array.isArray(step.ClickInsertAnswers))    step.ClickInsertAnswers.length    = 0;
      if (Array.isArray(step.ClickSelectAnswers))    step.ClickSelectAnswers.length    = 0;
      console.log('[HQ Writer v2.11.35] Native Graphing: wrote StartingGraph (' + startingXml.length + ' chars) + ' + step.GraphingAnswers.length + ' GraphingAnswers');
    }

    const writeField = (qField, pFieldName) => {
      if (!qField) { if (qField === '' && pFieldName === 'Hint' && step.Hint) step.Hint = null; return; }
      const existing = step[pFieldName] || {};
      const parts = qField.split(/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/);
      let header = '', content = qField;
      if (parts.length > 1) {
        header = parts[0].trim();
        content = parts.slice(1).join('<br />\n<br />\n').trim();
      }
      step[pFieldName] = { ...existing, Header: header, Content: content };
    };
    writeField(qStep.hint, 'Hint');
    writeField(qStep.solution, 'Solution');
    writeField(qStep.explainError, 'GeneralExplainError');

    // v2.11.43: see note in patchPayloadMultiStepMixed — create Metadata when the
    // writer JSON supplies some, so a FIRST save is patched too.
    if (qStep && qStep.metadata && !step.Metadata) step.Metadata = {};
    if (step.Metadata) {
      const m = step.Metadata;
      // v2.11.39: copy in writer-input metadata BEFORE defaulting
      if (qStep.metadata && typeof qStep.metadata === 'object') {
        for (const k of Object.keys(qStep.metadata)) {
          const v = qStep.metadata[k];
          if (v !== null && v !== undefined) m[k] = v;
        }
      }
      // v2.11.43: mirror TextBoxSize onto the step (see note in
      // patchPayloadMultiStepMixed) — it is a step field, not a Metadata key.
      if (m.TextBoxSize !== undefined && m.TextBoxSize !== null) {
        step.TextBoxSize = m.TextBoxSize;
        console.log('[HQ Writer v2.11.43] payload TextBoxSize ->', m.TextBoxSize);
      }
      const coerceNum = (k, defaultVal) => {
        if (m[k] === undefined) { m[k] = defaultVal; return; }
        if (typeof m[k] === 'string') {
          const n = Number(m[k]);
          m[k] = isNaN(n) ? defaultVal : n;
        }
      };
      coerceNum('AnswersPerLine', 1);
      coerceNum('MCAnswersPerLine', 1);
      coerceNum('FRAnswersPerLine', 1);
      m.Tolerance = (m.Tolerance === undefined || m.Tolerance === null) ? "0" : String(m.Tolerance);
      if (m.Separator === undefined) m.Separator = ',';
      if (m.DecimalAccuracy === undefined) m.DecimalAccuracy = '6';
      if (m.EvaluateAs === undefined) m.EvaluateAs = 'CompareExpression';
      if (m.Evaluation === undefined) m.Evaluation = 'Math';
      if (m.RequireUnsimplifiedCheck === undefined) m.RequireUnsimplifiedCheck = true;
      if (m.ShuffleSetOfValues === undefined) m.ShuffleSetOfValues = true;
      if (m.CaseSensitive === undefined) m.CaseSensitive = false;
      if (m.ShowPreviousStepAnswer === undefined) m.ShowPreviousStepAnswer = false;
      if (m.CheckAdditionalUnsimplifiedForms === undefined) m.CheckAdditionalUnsimplifiedForms = false;
      if (m.CheckUnsimplifiedCoefficientInFraction === undefined) m.CheckUnsimplifiedCoefficientInFraction = false;
    }
    if ('HasErrors' in step) step.HasErrors = false;

    // StepByStep sub-steps (v2.11.8)
    if (qStep.stepByStep && qStep.stepByStep.length) {
      const mainFRTextBoxOptions = step.FreeResponseTextBoxOptions || null;
      const mainFRMathTextBoxOptions = step.FreeResponseMathTextBoxOptions || null;
      const mainExpressionServerOptions = step.ExpressionServerOptions || null;

      const subSteps = qStep.stepByStep.map((sbs, idx) => {
        const at = (sbs.answerType || 'multipleChoice').toLowerCase();
        const isMC = (at === 'multiplechoice' || at === 'mc');
        const mcAnswers = isMC ? (sbs.answers || []).map((a, ai) => ({
          Id: generateUUID(),
          Type: 'MultipleChoice',
          Value: a.text || '',
          Correct: !!a.isCorrect,
          Explanation: a.isCorrect ? null : (a.explainError || null),
          CreditPercentage: a.credit !== undefined ? a.credit : (a.isCorrect ? 100 : 0),
          Order: ai + 1,
          ShowAsCorrectAnswer: !!a.isCorrect,
          OrderLocked: false,
        })) : [];
        // v2.11.40: payload-path SBS sub-step frPattern support (mirrors buildSBSSubSteps).
        const sbsFrPattern = sbs.frPattern || 'multipleAnswers';
        let frAnswers;
        if (isMC) {
          frAnswers = [];
        } else if (sbsFrPattern === 'multipleTextBoxes' && (sbs.answers || []).length > 1) {
          const qAns = sbs.answers || [];
          frAnswers = [{
            Id: generateUUID(),
            Type: 'FreeResponse',
            Value: null,
            Correct: true,
            Explanation: null,
            CreditPercentage: 100,
            Order: 1,
            ShowAsCorrectAnswer: true,
            OrderLocked: true,
            TextBoxes: clampTextBoxes(qAns, 'SBS sub-step').map((a, tbi) => {
              const val = a.value || a.text || null;
              return {
                Id: generateUUID(),
                Prefix: a.prefix || null,
                Suffix: a.suffix || null,
                Value: val,
                MathML: generateMathMLForFRValue(val),
                Order: tbi + 1,
                PreviewHeightPx: null, PreviewWidthPx: null,
              };
            }),
          }];
        } else {
          frAnswers = clampAnswers(sbs.answers || [], 'SBS sub-step').map((a, ai) => {
            const val = a.value || a.text || null;
            return {
              Id: generateUUID(),
              Type: 'FreeResponse',
              Value: null,
              Correct: true,
              Explanation: null,
              CreditPercentage: 100,
              Order: ai + 1,
              ShowAsCorrectAnswer: !!a.isCorrect,
              // v2.11.48: was hardcoded false. The collapse branch above sets
              // OrderLocked true, but it only runs when sbs.answers.length > 1 --
              // the house shape is ONE answer carrying textBoxes[], which lands
              // HERE. So a two-box step persisted with the STEP locked and the
              // ANSWER unlocked: the edit screen read locked, the preview read
              // unlocked, and a hard refresh reverted the display to Not Locked.
              OrderLocked: (a.orderLocked !== undefined ? !!a.orderLocked
                             : !!(Array.isArray(a.textBoxes) && a.textBoxes.length > 1)),
              // v2.11.40: honour a.textBoxes[] so an SBS answer can carry N boxes
              TextBoxes: buildTextBoxesForAnswer(a),
            };
          });
        }

        // v2.11.40: inherit the main step's grading settings instead of hardcoding
        const mainMeta2 = (step && step.Metadata) || {};
        const pick2 = (k, dflt) =>
          (mainMeta2[k] !== undefined && mainMeta2[k] !== null) ? mainMeta2[k] : dflt;
        const subMetadata = {
          ShuffleSetOfValues: true,
          ShowPreviousStepAnswer: false,
          Tolerance: pick2('Tolerance', "0"),
          EvaluateAs: 'CompareExpression',
          CaseSensitive: false,
          DecimalAccuracy: pick2('DecimalAccuracy', '6'),
          CheckAdditionalUnsimplifiedForms: false,
          CheckUnsimplifiedCoefficientInFraction: false,
          FRAnswersPerLine: 1,
          Evaluation: 'Math',
          RequireUnsimplifiedCheck: true,
          AnswersPerLine: 1,
        };
        if (isMC) {
          subMetadata.MCAnswersPerLine = 1;
          subMetadata.Separator = ',';
        }
        // v2.11.40: an explicit per-sub-step metadata object wins over everything above
        if (sbs.metadata && typeof sbs.metadata === 'object') {
          Object.assign(subMetadata, sbs.metadata);
          if (subMetadata.StartingGraph && typeof subMetadata.StartingGraph !== 'string') {
            delete subMetadata.StartingGraph;   // v2.11.47 — see note above
          }
        }

        const subESO = mainExpressionServerOptions
          ? JSON.parse(JSON.stringify(mainExpressionServerOptions))
          : {
              CheckDivisionByZero: false,
              CheckEquationFormatAllowedDecimals: 5,
              CheckEquationCheckForExactFormat: false,
              CheckEquationSupportCommutativeLawForExactFormat: true,
              CheckEquationExactFormatAllowBothSidesMultipliedByANumericValue: false,
              CheckForPlusZeroAndMinusZero: true,
              CompExprAllowedPrecision: '0.00000005',
              EqUnSimpAllowSomethingAddedOnBothSides: false,
              EvalExprUseNegativeValueForEvenRadicals: false,
              UnSimpAllowExponentsToNumericValues: false,
              UnSimpAllowMinusOneInExponents: false,
              UnSimpAllowOneAsFactor: false,
              UnSimpTermsConsiderExpInParenthesisAsSingleTerm: false,
              UseCaseSensitiveExpressions: false,
              UnSimplifiedAllowBracesToValues: false,
              UseDegreeSymbolForAnswerValidation: false,
              UseLogarithmicExponentialRule: true,
              UsePositiveValuesForCompareExpressions: false,
              UsePositiveNumbersForCompareExpressionsWithLog: false,
              UseSmallValuesForVariables: false,
              UseDecimalValuesForVariables: false,
              ExpressionIsMixedFraction: false,
              CheckForOneInDenominatorAsNotUnSimplified: false,
              CheckForLargeFractionalExponentInExpressions: false,
              DoNotCheckForCompExprHighPrecision: false,
              EvaluateExpressionWithDiffVariableValues: false,
              UnSimpAllowZeroAsFactor: false,
              UseTrignometricUnits: 'Radians',
              CheckAsNotAMixedNumber: false,
              CheckFor1InLogLnAsUnsimplified: false,
              UseNegativeValuesForCompareExpressions: false,
              DoNotCheckForUnsimplifiedRadical: false,
              UseeAsLogarithimicMathematicalConstant: false,
              UseSeedForGeneratingValuesForEvaluationAndComparison: false,
            };

        if (isMC) {
          return {
            Id: generateUUID(),
            Statement: sbs.instruction || sbs.text || '',
            Type: 'MultipleChoice',
            Mode: modeForAnswers(sbs.answers || []),   // v2.11.41
            Order: sbs.sbsStep !== undefined ? sbs.sbsStep : (idx + 1),
            StepByStep: null,
            Hint: sbs.hint || null,
            Solution: sbs.solution || null,
            GeneralExplainError: sbs.explainError || null,
            HasErrors: false,
            Open: false,
            AllAnswersAreLocked: false,
            ClickInsertAnswers: [],
            ClickSelectAnswers: [],
            TextBoxSize: sbs.textBoxSize || null,   // v2.11.46
            MultipleChoiceAnswers: mcAnswers,
            FreeResponseAnswers: [],
            GraphingAnswers: [],
            FreeResponseTextBoxOptions: null,
            Metadata: subMetadata,
            ExpressionServerOptions: subESO,
            Answers: mcAnswers.map(mc => JSON.parse(JSON.stringify(mc))),
          };
        } else {
          return {
            Id: generateUUID(),
            Statement: sbs.instruction || sbs.text || '',
            Type: 'FreeResponse',
            Mode: 'Radio',
            Order: sbs.sbsStep !== undefined ? sbs.sbsStep : (idx + 1),
            Hint: sbs.hint || null,
            Solution: sbs.solution || null,
            GeneralExplainError: sbs.explainError || null,
            Metadata: subMetadata,
            ExpressionServerOptions: subESO,
            FreeResponseTextBoxOptions: mainFRTextBoxOptions
              ? JSON.parse(JSON.stringify(mainFRTextBoxOptions)) : null,
            Open: true,
            FreeResponseAnswers: frAnswers,
            TextBoxSize: sbs.textBoxSize || 'Auto',   // v2.11.46
            FreeResponseMathTextBoxOptions: mainFRMathTextBoxOptions
              ? JSON.parse(JSON.stringify(mainFRMathTextBoxOptions)) : null,
            HasErrors: false,
            // v2.11.48: was hardcoded false, so the PAYLOAD path unlocked every
            // multi-box SBS sub-step even though buildSBSSubSteps (the scope path)
            // computed it correctly. The payload is what is PUT, so false won: an
            // SME's hand-set "Answer Order: Locked" survived until the next writer
            // save and then read "Not Locked", with the two boxes swappable for
            // full credit. Same computation as the scope path now.
            AllAnswersAreLocked: (sbs.allAnswersAreLocked !== undefined ? !!sbs.allAnswersAreLocked
                                   : !!(frAnswers.length === 1 && frAnswers[0].TextBoxes && frAnswers[0].TextBoxes.length > 1)),
            Answers: frAnswers.map(fr => JSON.parse(JSON.stringify(fr))),
          };
        }
      });
      const existing = step.StepByStep;
      step.StepByStep = {
        Id: (existing && existing.Id) || generateUUID(),
        Description: qStep.stepByStepHeader || (existing && existing.Description) || null,
        Steps: subSteps,
      };
      console.log('[HQ Writer v2] Native SBS payload: wrote', subSteps.length, 'sub-steps');

      // Defensive sweep
      function coerceTree(obj) {
        if (!obj || typeof obj !== 'object') return;
        if (Array.isArray(obj)) { obj.forEach(coerceTree); return; }
        for (const k of Object.keys(obj)) {
          const v = obj[k];
          if (k === 'AnswersPerLine' || k === 'MCAnswersPerLine' || k === 'FRAnswersPerLine') {
            if (typeof v === 'string') {
              const n = parseInt(v, 10);
              obj[k] = isNaN(n) ? 1 : n;
            } else if (typeof v !== 'number') {
              obj[k] = 1;
            }
          } else if (k === 'HasErrors') {
            obj[k] = false;
          } else if (typeof v === 'object' && v !== null) {
            coerceTree(v);
          }
        }
      }
      coerceTree(payload);
    }

    setStatus('✅ Payload patched (native-synthesis) — saving…');
    return payload;
  }

  // v2.11.44: `qOverride` lets a caller (the batch runner) patch an arbitrary
  // payload against an arbitrary question WITHOUT arming GM storage first.
  // When omitted the behaviour is identical to v2.11.43 — the XHR interceptor
  // still calls patchPayload(body) with one argument and still reads the single
  // armed question from GM storage. No existing code path changes.
  // v2.11.51: the server rejects these Metadata keys (400 "Metadata key 'X' is
  // not recognised"). TextBoxSize is a STEP field (mirrored in v2.11.43), so it
  // never belongs in Metadata; Separator and MCAnswersPerLine are rejected on
  // free-response steps. Runs last, over main steps and Step-By-Step sub-steps.
  // v2.11.60: QB Question Tags (released 2026-12-17; tools/bulk_upload/QB_Question_Tags.md). QB keeps them in
  // question.Tags as {Tag: N}: 1 is Test Only, 2-21 the Question Tags. A writer file names them in qbTags (the
  // names QB shows; QB Collector 4.39.5 scrapes them so) and Test Only in _testOnly. A file with neither leaves the
  // question's tags as they are. qbTags replaces the Question Tags (2-21) and keeps Test Only; _testOnly true/false
  // sets or clears Test Only. A tag QB already holds keeps its own object, as QB's editor does.
  const QB_TAGS = { 'Applications': 2, 'Agriculture and Horticulture': 3, 'Allied Health': 4, 'Automotive': 5, 'Aviation': 6,
    'Business': 7, 'CAD/Drafting': 8, 'Construction': 9, 'Culinary Arts': 10, 'Electronics': 11, 'Fire Fighting': 12, 'HVAC': 13,
    'Industrial Trades': 14, 'Interactive Graphing': 15, 'Lifestyle': 16, 'Landscaping': 17, 'Manufacturing': 18,
    'Online Only': 19, 'Personal Finance': 20, 'Welding': 21 };
  function tagKeysFor(q) {
    const hasTags = Array.isArray(q && q.qbTags), hasTO = q && typeof q._testOnly === 'boolean';
    if (!hasTags && !hasTO) return null;
    const unknown = [], keys = [];
    for (const n of (hasTags ? q.qbTags : [])) {
      const k = QB_TAGS[String(n).trim()];
      if (!k) unknown.push(n); else if (!keys.includes(k)) keys.push(k);
    }
    return { hasTags, hasTO, testOnly: hasTO ? q._testOnly : null, keys, unknown };
  }
  function applyTags(target, q) {
    const t = tagKeysFor(q);
    if (!t || !target) return target;
    if (t.unknown.length) setStatus('⚠ Not QB tags, left out: ' + t.unknown.join(', ') + ' (see QB_Question_Tags.md)');
    const cur = Array.isArray(target.Tags) ? target.Tags : [];
    const num = x => Number(x && x.Tag !== undefined ? x.Tag : x);
    const keepTO = t.hasTO ? t.testOnly : cur.some(x => num(x) === 1);
    const want = (keepTO ? [1] : []).concat(t.hasTags ? t.keys : cur.map(num).filter(k => k !== 1));
    const other = cur.filter(x => { const k = num(x); return !(k >= 1 && k <= 21) && !want.includes(k); });
    target.Tags = other.concat([...new Set(want)].sort((a, b) => a - b).map(k => cur.find(x => num(x) === k) || { Tag: k }));
    return target;
  }

  function stripRejectedMetadata(payload) {
    const clean = (st) => {
      if (!st || !st.Metadata || typeof st.Metadata !== 'object') return;
      delete st.Metadata.TextBoxSize;
      // v2.11.53: the server parses these two as STRINGS; an object (QB's
      // in-memory form, carried in by an older scrape) is a 400.
      ['StartingGraph', 'StartingDesmosGraph'].forEach(k => {
        const v = st.Metadata[k];
        if (v !== undefined && v !== null && typeof v !== 'string') delete st.Metadata[k];
      });
      if (st.Type === 'FreeResponse') {
        delete st.Metadata.Separator;
        delete st.Metadata.MCAnswersPerLine;
      }
    };
    (payload && payload.Steps || []).forEach(st => {
      clean(st);
      const subs = st && st.StepByStep && st.StepByStep.Steps;
      if (Array.isArray(subs)) subs.forEach(clean);
    });
    return payload;
  }

  // ─────────────────────────────────────────────────────────────────────────
  // BULK REPLACE (v2.11.55) — apply a fixed question in Bulk Upload shape
  // ─────────────────────────────────────────────────────────────────────────
  const BULK_REPLACE_KEYS = ['Description', 'Header', 'QuestionHeader'];
  const bulkClone = o => JSON.parse(JSON.stringify(o));
  function bulkStepForEditor(st0) {
    const st = bulkClone(st0);
    const fill = x => {
      if (x.Type === 'MultipleChoice' && !(x.MultipleChoiceAnswers || []).length) x.MultipleChoiceAnswers = bulkClone(x.Answers || []);
      if (x.Type === 'FreeResponse' && !(x.FreeResponseAnswers || []).length) x.FreeResponseAnswers = bulkClone(x.Answers || []);
    };
    fill(st);
    ((st.StepByStep || {}).Steps || []).forEach(fill);
    return st;
  }
  function bulkVariables(curVars, newVars) {
    return (newVars || []).map((nv, i) => {
      const cur = (curVars || []).find(v => v && v.Id === nv.Id) || (curVars || [])[i];
      const v = bulkClone(nv);
      if (cur && cur.Id) v.Id = cur.Id;
      return cur ? Object.assign(cur, v) : v;
    });
  }
  function patchPayloadBulkReplace(payload, q) {
    const b = q.bulk;
    BULK_REPLACE_KEYS.forEach(k => { if (k in b) payload[k] = b[k]; });
    payload.Steps = (b.Steps || []).map(bulkStepForEditor);
    payload.Variables = bulkVariables(payload.Variables, b.Variables);
    payload.Expressions = bulkClone(b.Expressions || []);
    console.log('[HQ Writer v2.11.55] bulkReplace payload:', payload.Steps.length, 'steps,', payload.Expressions.length, 'expressions');
    return payload;
  }
  async function expandBulkReplace(q) {
    try {
      const nc = getNcScope();
      if (!nc || !nc.Question) { setStatus('⚠ bulkReplace: editor scope not found'); return; }
      const b = q.bulk, Q = nc.Question;
      BULK_REPLACE_KEYS.forEach(k => { if (k in b && k in Q) Q[k] = b[k]; });
      const cur = Q.Steps || [];
      Q.Steps = (b.Steps || []).map(ns => {
        const st = bulkStepForEditor(ns);
        const ex = cur.find(c => c && c.Id === st.Id);
        return ex ? Object.assign(ex, st) : st;
      });
      Q.Variables = bulkVariables(Q.Variables, b.Variables);
      Q.Expressions = bulkClone(b.Expressions || []);
      try {
        const s = angular.element(document.body).scope();
        if (s?.$root && !s.$root.$$phase) s.$root.$digest();
      } catch {}
      await new Promise(r => setTimeout(r, 500));
      setStatus('bulkReplace: question content replaced in the editor (' + Q.Steps.length + ' steps)');
    } catch (e) {
      console.warn('[HQ Writer v2.11.55] expandBulkReplace error:', e.message);
    }
  }

  function patchPayload(body, qOverride) {
    const q = qOverride || load(WRITER_KEY, null);
    if (!q) return body;

    let payload;
    try { payload = JSON.parse(body); } catch { return body; }

    const mode = detectWriterMode(q);
    // v2.11.43: capture the incoming preview dims before any path rebuilds the
    // TextBoxes, and put them back afterwards (see snapshotPreviewDims).
    const _dims = snapshotPreviewDims(payload);
    if (mode === 'bulkReplace') {   // v2.11.55: lossless, no preview-dim rebuild needed
      return JSON.stringify(stripRejectedMetadata(patchPayloadBulkReplace(payload, q)));
    }
    if (mode === 'minimalEdit') {
      return JSON.stringify(stripRejectedMetadata(restorePreviewDims(applyTags(patchPayloadMinimalEdit(payload, q), q), _dims)));
    }
    if (mode === 'multiStep') {
      return JSON.stringify(stripRejectedMetadata(restorePreviewDims(applyTags(patchPayloadMultiStep(payload, q), q), _dims)));
    }
    if (mode === 'multiStepMixed') {
      return JSON.stringify(stripRejectedMetadata(restorePreviewDims(applyTags(patchPayloadMultiStepMixed(payload, q), q), _dims)));
    }
    if (mode === 'nativeSynthesis') {
      return JSON.stringify(stripRejectedMetadata(restorePreviewDims(applyTags(patchPayloadNativeSynthesis(payload, q), q), _dims)));
    }
    if (mode === '_unsupported') {
      console.warn('[HQ Writer v2] Unsupported mode — passing payload through unchanged');
      return body;
    }
    return JSON.stringify(stripRejectedMetadata(restorePreviewDims(applyTags(patchPayloadSynthesis(payload, q), q), _dims)));
  }

  function installInterceptor() {
    W.XMLHttpRequest = function () {
      const xhr = new OrigXHR();
      let _url = '', _method = '';
      const origOpen = xhr.open.bind(xhr);
      xhr.open = function (method, url, ...args) {
        _url = url; _method = method;
        return origOpen(method, url, ...args);
      };
      const origSend = xhr.send.bind(xhr);
      xhr.send = function (body) {
        const methodOk = (_method === 'POST' || _method === 'PUT');
        const urlOk = /\/api\/questions(?:\/[^?]*)?$/i.test(_url) || /\/api\/questions\?/i.test(_url);
        // v2.11.52: strip the Metadata keys the server rejects on EVERY question
        // save, not only while a question is armed.
        if (methodOk && urlOk && body && !load(WRITER_KEY, null)) {
          try { body = JSON.stringify(stripRejectedMetadata(JSON.parse(body))); }
          catch (e) { /* not JSON: send unchanged */ }
        }
        if (methodOk && urlOk && body && load(WRITER_KEY, null)) {
          try {
            body = patchPayload(body);
            if (W.__HQ_DEBUG_DL) {
              try {
                window.__HQ_LAST_PAYLOAD = body;
                const a = document.createElement('a');
                a.href = URL.createObjectURL(new Blob([body], {type:'application/json'}));
                a.download = 'hq_payload_' + Date.now() + '.json';
                document.body.appendChild(a); a.click(); a.remove();
                console.log('[HQ Writer v2] Debug payload downloaded. Also in window.__HQ_LAST_PAYLOAD');
              } catch (e) { console.warn('[HQ Writer] debug DL failed', e); }
            }
          } catch (e) { console.error('[HQ Writer v2]', e); }
        }
        return origSend(body);
      };
      return xhr;
    };
    W.XMLHttpRequest.prototype = OrigXHR.prototype;
    console.log('[HQ Writer v2] XHR interceptor installed (catches POST+PUT)');
  }

  // ─────────────────────────────────────────────────────────────────────────
  // Panel UI
  // ─────────────────────────────────────────────────────────────────────────
  let statusEl = null;
  function setStatus(msg) {
    console.log('[HQ Writer v2]', msg);
    if (statusEl) statusEl.textContent = msg;
  }
  function escP(s) {
    return String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function createPanel() {
    if (document.getElementById('hq-writer-panel')) return;
    const pending = load(WRITER_KEY, null);
    const qName = pending?.name || '';
    const mode = pending ? detectWriterMode(pending) : null;
    const hasVisuals = pending?.visuals?.length > 0;

    const p = document.createElement('div');
    p.id = 'hq-writer-panel';
    p.style.cssText = `position:fixed;bottom:16px;right:12px;z-index:999999;background:#0f172a;color:#f1f5f9;padding:14px 16px;border-radius:12px;box-shadow:0 8px 28px rgba(0,0,0,.5);font:12px/1.5 "DM Mono",monospace;width:300px;border:1px solid #1e293b;`;

    const modeColor = (m) => {
      if (m === 'minimalEdit') return '#f59e0b';
      if (m === '_unsupported') return '#ef4444';
      if (m === 'multiStepMixed') return '#22d3ee';
      return '#10b981';
    };

    p.innerHTML = `
      <div style="display:flex;align-items:flex-start;gap:8px;margin-bottom:2px">
        <div style="flex:1;font-weight:700;font-size:13px;color:#a78bfa">HQ Writer v${WRITER_VERSION}</div>
        <button id="hq-writer-min" type="button" title="Minimize" aria-label="Minimize the HQ Writer panel" style="flex:none;width:24px;height:22px;padding:0;border-radius:5px;border:1px solid #334155;background:transparent;color:#94a3b8;cursor:pointer;font:700 14px/1 monospace">−</button>
      </div>
      <div style="font-size:10px;color:#475569;margin-bottom:10px">MC/FR synth + visuals + SBS + multi-step mixed</div>
      <div id="hq-writer-load-section">
        <div style="margin-bottom:8px;font-size:11px;color:#94a3b8">
          Load variant JSON. Fill the QB form manually, then click <b>Save</b> — the writer will swap in the real content.
        </div>
        <input type="file" id="hq-writer-file" accept=".json" style="display:none">
        <button id="hq-writer-browse" style="width:100%;padding:7px;border-radius:7px;border:none;background:#1e3a5f;color:#fff;cursor:pointer;font-size:12px;margin-bottom:6px">📂 Load Variant JSON</button>
        ${qName ? `
        <div style="background:#1e1b4b;border:1px solid #3730a3;border-radius:6px;padding:8px;margin-bottom:6px;font-size:10px;color:#a5b4fc">
          <div style="font-weight:700;margin-bottom:2px">✓ Variant loaded & armed:</div>
          <div style="color:#e2e8f0;word-break:break-word">${escP(qName)}</div>
          <div style="color:#64748b;margin-top:4px">Mode: <b style="color:${modeColor(mode)}">${mode || '?'}</b> — auto-patch on next Save click</div>
          ${hasVisuals ? `<div style="color:#22d3ee;margin-top:2px">📊 Includes ${pending.visuals.length} visual(s)</div>` : ''}
        </div>
        <button id="hq-writer-clear" style="width:100%;padding:6px;border-radius:7px;border:none;background:#1c1917;color:#94a3b8;cursor:pointer;font-size:11px">✕ Clear / disarm</button>
        ` : '<div style="font-size:10px;color:#475569">No variant loaded.</div>'}
      </div>
      <div id="hq-writer-status" style="margin-top:10px;font-size:10px;color:#64748b;min-height:14px;border-top:1px solid #1e293b;padding-top:8px"></div>
      <div style="margin-top:8px;font-size:9px;color:#334155;line-height:1.6">
        <b style="color:#a78bfa">Modes:</b><br>
        <b>synthesis</b>: 4-answer MCQ with per-iter EEs (v1.2 behavior)<br>
        <b>minimalEdit</b>: swap only Name + iteration table on a cloned question<br>
        <b>multiStep</b>: multi-step all-MC, visuals supported<br>
        <b>multiStepMixed</b>: multi-step where each step can be MC or FR<br>
        <b>nativeSynthesis</b>: 1-step MC/FR, literal stem/answers, visuals + SBS supported<br>
        <b>bulkReplace</b>: replace the whole question with a fixed Bulk Upload question (v2.11.55)<br>
      </div>
    `;
    document.body.appendChild(p);
    statusEl = document.getElementById('hq-writer-status');

    // v2.11.56: minimize. The panel stays on the page (hidden), because the
    // batch runner works through its file input, Clear button and armed text;
    // a small "HQ Writer" button sits in its corner and opens it again. The
    // choice is remembered across page loads.
    const applyMin = () => {
      const min = load(MIN_KEY, false);
      p.style.display = min ? 'none' : '';
      let pill = document.getElementById('hq-writer-pill');
      if (!min) { if (pill) pill.remove(); return; }
      if (!pill) {
        pill = document.createElement('button');
        pill.id = 'hq-writer-pill';
        pill.type = 'button';
        pill.title = 'Open the HQ Writer panel';
        pill.style.cssText = 'position:fixed;bottom:16px;right:12px;z-index:999999;padding:7px 12px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#a78bfa;cursor:pointer;font:700 12px/1.2 "DM Mono",monospace;box-shadow:0 4px 14px rgba(0,0,0,.4)';
        pill.onclick = () => { save(MIN_KEY, false); applyMin(); };
        document.body.appendChild(pill);
      }
      pill.textContent = '◆ HQ Writer' + (qName ? ' · armed' : '');
    };
    document.getElementById('hq-writer-min').onclick = () => { save(MIN_KEY, true); applyMin(); };
    applyMin();

    document.getElementById('hq-writer-browse').onclick = () => document.getElementById('hq-writer-file').click();
    document.getElementById('hq-writer-file').onchange = e => {
      const file = e.target.files[0]; if (!file) return;
      const reader = new FileReader();
      reader.onload = ev => {
        try {
          let data = JSON.parse(ev.target.result);
          if (Array.isArray(data)) data = data[0];
          save(WRITER_KEY, data);
          const m = detectWriterMode(data);
          setStatus('✓ Armed: ' + (data.name || 'unnamed') + ' (mode: ' + m + ')');
          p.remove(); setTimeout(createPanel, 100);
        } catch { setStatus('❌ Could not parse JSON.'); }
      };
      reader.readAsText(file);
      e.target.value = '';
    };

    const clearBtn = document.getElementById('hq-writer-clear');
    if (clearBtn) clearBtn.onclick = () => { save(WRITER_KEY, null); p.remove(); setTimeout(createPanel, 100); };

    function hookSaveButton() {
      const saveBtn = [...document.querySelectorAll('button')].find(b =>
        /^Save$/i.test(b.textContent.trim()) && !b.closest('#hq-writer-panel')
      );
      if (!saveBtn || saveBtn._hqWriterHooked) return;
      saveBtn._hqWriterHooked = true;
      saveBtn.addEventListener('click', async () => {
        const q = load(WRITER_KEY, null);
        if (q) {
          await expandVariableColumns(q);
          await new Promise(r => setTimeout(r, 800));
        }
      }, true);
      console.log('[HQ Writer v2] Save button hooked for column expansion');
    }
    hookSaveButton();
    setTimeout(hookSaveButton, 2000);
    setTimeout(hookSaveButton, 5000);
  }

  // ─────────────────────────────────────────────────────────────────────────
  // v2.11.44: PUBLIC SURFACE for the batch runner
  // ─────────────────────────────────────────────────────────────────────────
  // The batch runner (Hawkes_QB_Batch) must NOT fork the patch engine — 43
  // revisions of fixes live in these functions and a copy would rot instantly.
  // Instead we expose exactly what a batch caller needs. Everything here is
  // read-only from the writer's point of view; nothing below changes how the
  // interactive single-question flow behaves.
  W.__HQ_WRITER = {
    version: WRITER_VERSION,
    WRITER_KEY,
    // (bodyString, questionObj) -> patched bodyString. Pure: no GM storage
    // read, no DOM, no network. This is the whole batch engine.
    patchPayloadWith: (body, q) => patchPayload(body, q),
    detectWriterMode,
    // Exposed so the runner's preflight can report shape limits using the
    // writer's own constants rather than hardcoding its own copy.
    limits: { maxTextBoxes: QB_MAX_TEXTBOXES, maxAnswers: QB_MAX_ANSWERS },
  };

  installInterceptor();
  console.log('[HQ Writer v2.11.44] loaded, URL:', location.href);
  console.log('[HQ Writer v2.11.44] batch surface exposed at window.__HQ_WRITER');

  function tryPanel() {
    if (!document.body) return;
    if (!document.getElementById('hq-writer-panel')) createPanel();
  }
  if (document.body) { tryPanel(); }
  else { document.addEventListener('DOMContentLoaded', tryPanel); }
  setTimeout(tryPanel, 1000);
  setTimeout(tryPanel, 3000);

})();