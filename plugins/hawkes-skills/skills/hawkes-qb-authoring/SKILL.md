---
name: hawkes-qb-authoring
description: "Build Hawkes question-bank questions as writer-input (Format B) JSON that loads into the HQ Writer v2.11 extension and pastes into the Hawkes QB editor. Use whenever authoring, building or generating a new Hawkes QB question (BEG/CLC/VLM/DEV item banks), or when the user mentions Format B, _writerMode, the HQ Writer, the QB editor, iteration tables, build scripts, text box size, Copy Data placement, caption vs summary, var vs em tags, the dollar sign unit, summation, eqalign, left and right parentheses, br and nbsp around a div, not repeating the rounding instruction, the Solution following the Step-By-Step, or a 400 or 500 error on save. It does NOT stand alone: always compose it with hawkes-beg-authoring-rules, hawkes-qb-objectives, hawkes-qb-method-blocks and hawkes-qb-tech-answers; load hawkes-qb-build-from-queue first for a queue target and hawkes-thread-builder for a thread question."
---

# Hawkes QB Authoring (Format B writer input)

Produce a single Format B JSON object that loads cleanly into the HQ Writer
v2.11 extension and saves in the Hawkes QB editor without 400/500 errors.

## LOAD FIRST — this skill does not stand alone

This skill owns the Format B **schema and the writer**. It does not own the house
conventions, the objective, the method block, or the answer value. Authoring
against this file alone is how a rule reaches review.

**Before writing any JSON, check this routing:**

| If… | Load FIRST |
|---|---|
| the target came from the BUILD QUEUE / backlog / "build priority N" | `hawkes-qb-build-from-queue` — it owns the exact QB name, and the name is what keeps the coverage tracker working |
| the question belongs to a threaded dataset (TH1–TH12) | `hawkes-thread-builder` — thread rules are additional to these, never a replacement |

**Then load ALL of these alongside this skill — none is optional:**

| Skill | Owns |
|---|---|
| `hawkes-beg-authoring-rules` | House conventions, accessibility/markup, and the **delivery-gating validator** |
| `hawkes-qb-objectives` | The objective and its ObjectiveID — never hand-pick a code |
| `hawkes-qb-method-blocks` | Any table / technology method block in a Solution or SBS |
| `hawkes-qb-tech-answers` | The answer VALUE, `Tolerance`, and `DecimalAccuracy` |

Skip one and the failure is silent: the JSON saves, the question looks finished,
and the rule surfaces in SME review instead. The sections below expand each of
these, but the load decision happens here, before the first line of JSON.

> For the **table / technology method block** in a Solution or SBS, use the
> `hawkes-qb-method-blocks` skill. Its embedded Technology Instructions tool now
> includes the verified **Desmos** syntax, step-by-step instructions, help links,
> and screenshots for all 46 operations — source of truth is
> `BEG/BEG4/docs/Desmos_Technology_Instructions.docx` and the data in
> `BEG/BEG4/tools/BEG_Function_Finder.html`. Don't hand-write Desmos instructions.

> For the **answer VALUE of a calculation question** -- what each of the 9
> technologies actually computes, the FR `Tolerance` / `DecimalAccuracy` (2-4 dp)
> so every technology and table variant is accepted with no distractor collision,
> and two 100%-credit answers when a by-hand method and technology diverge (e.g.
> the 11.2 degrees of freedom) -- use the `hawkes-qb-tech-answers` skill.

> For **classification / conceptual (CQ)** items — discrete vs. continuous,
> spot-the-error — follow the CQ rules in `hawkes-beg-authoring-rules`
> (§ "Critique / conceptual (CQ) item design" and § "Discrete vs. continuous
> classification CQ"). Recurring traps: never define discrete as "whole-number
> values only" (money is discrete yet has decimals); don't tie a variable's type
> to how it is measured/recorded (the type is intrinsic); every distractor and EE
> must reference the *exact* quantity the stem asks about; and offer an
> "It is impossible to determine from the information provided" option when the
> stem names no specific value or quantity.

> **Accessibility & markup are binding, not polish.** Before emitting any table,
> formula, list, Roman numeral, or answer box, read
> `hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` and
> ANATOMY.md formatting standards #6-#10. The short version: no fixed table
> widths; every table is named (a `<caption>`, or on a Copy Data table the title
> `<p>` above it plus `aria-labelledby`, so the paste starts at the column names:
> D9, 2026-11-12); `summary` never duplicates the name; the "Copy Data" button is
> right-aligned and appears **only** in the question statement / `questionHeader`,
> never in a tutor; lists are `<ol>`/`<ul>`, never `&bull;`; single-letter
> variables are `<var>`; every formula, cell range, and Roman numeral carries a
> spoken twin (`aria-hidden` + `sr-only`, **never `aria-label`** — retired
> 2026-08-13); tutor restatements name the actual question; the GEE header
> ends with `<br />&nbsp;`; and every FR step sets `metadata.TextBoxSize` to
> `Small`/`Medium`/`Large`, never `Auto`.

## What you get (team workflow, author 2026-11-13)

Every build gives the person two kinds of files. Hand back both, and say how to use them:

1. **A bulk upload file.** In QB, open Bulk Upload, choose a folder, and pick the file. For new questions, choose the folder where they belong. For rebuilt or scraped questions, start a new folder for testing. The upload always creates new questions and never changes questions already in QB, so upload each file once. Set each question's objective in QB afterwards.
2. **A writer JSON for each question.** Keep these. They document the question and are used to sync the approved version back.

**To re-upload a folder later** (for example, after the questions are fixed in QB), use the QB Collector in Tampermonkey: open the folder, click Crawl folder, and upload the bulk upload file it makes. It builds the file from the questions as they are in QB now, with every edit made since.

## The rule registry — check this BEFORE arguing about a rule
## (added 2026-08-19)

`../../RULES.json` and `../../RULE_COVERAGE.md` (regenerate with
`python ../../rule_registry.py`) are the single source of truth for **which
rules exist, which are enforced, and by what**. Read the coverage table before
you assume a rule is covered, and before you "fix" a whole chapter on the
strength of one sentence in one document.

It exists because rules were being missed for six reasons, and none of them were
visible without it:

1. **the same rule written twice, differently** — the `SEP` / `SEP_PARA` pair
   said one thing in one skill and another in the next; 726 fields were
   rewritten to the wrong standard before anyone noticed. **If two documents
   disagree, the registry names the winner — do not pick for yourself.**
2. **documented but not enforced in the GENERATOR** — list punctuation was ruled
   on 2026-08-14 and written up, while `steps_cards.py` kept emitting items
   without it.
3. **enforced as a WARNING only** — a warning that never blocks is a log line,
   not a rule. The coverage table lists these separately for that reason.
4. **the gate not actually running** — the ratchet baseline covered 102 of 445
   files, so most of the bank was never checked at all.
5. **superseded tooling left runnable** — `fix_a11y_5_3_TB7-10.py` finding F3
   was reversed on 2026-08-14 and would still have stripped 541 correct periods.
6. **a rule that lives only in a reviewer's email** — the "You were asked to
   solve the following problem." tutor header is in 32 questions and no spec.

**When a new rule arrives from review:** add it to `TOPICS` in
`rule_registry.py`, write it in the authoring doc, add the check to
`validate_format_b.py`, and add the reviewer-checklist line. A rule that lands in
only one of those four places is how this list got long.

## Before building: intake

Before generating a question, confirm these four things. If the user already
specified some in their request (e.g. "a one-step MC question"), don't re-ask
those — only fill the gaps. When asking, prefer tappable options over prose
questions.

1. **Number of steps** — 1 step (→ `_writerMode: "nativeSynthesis"`) or 2+
   steps (→ `multiStepMixed`, never plain `multiStep`).
2. **Answer type** — MC or FR. For multi-step, this can differ per step. For FR,
   also fix the **text box size** (`metadata.TextBoxSize`: `Small` / `Medium` /
   `Large`, per step) from the longest accepted answer across iterations — never
   leave it on `Auto`.
3. **Tutor scaffolding** — which to include: Hint? Step-by-step (SBS)?
   (Solution and step-level GEE are included by default unless the user opts
   out.)
4. **Who authors the content** — for each of distractors, per-distractor EE,
   and solution: does the user want to supply the text, or should it be
   AI-generated? Default to AI-generated if the user doesn't say.
5. **Iteration** — is this a fixed (single-scenario) question or iterated? If
   iterated: how many iterations (aim for 50, see Iteration below), and what's the data source or value
   ranges/notes for the columns? (Fixed → empty `variables`, literal numbers.
   Iterated → values live in `variables[].set`; see Iteration below.)
6. **Method check, before any iteration is built** (author, 2026-11-01). For
   every computed part (a free-response number, or multiple choice whose choices
   are numbers), show the author a method card and wait for an explicit OK
   before writing the rows or the script that computes them: the book section or
   example it follows, the book FORMULA in math notation with one version's
   numbers substituted, and the tail or region, degrees of freedom, and the
   rounding the stem asks for. No TI keystrokes or driver codes on the card; the
   method is judged from the formula. A wrong method caught here costs one
   message; caught after the build, it costs every version. The OK is recorded
   later with the TI-84 or hand check (`hawkes-qb-rebuild`, "The sign-off").

If the source material (a screenshot, pasted problem, or AC) already pins the
scenario and the user just says "build it," still confirm steps + MC/FR if
ambiguous, but don't stall — a single quick options prompt covers it.

**Then check the model's conditions before the numbers are settled**, and for
EVERY iteration, not the one in front of you. The conditions and the flag-don't-fix
rule live in `hawkes-beg-authoring-rules` § 8.0 — np ≥ 10 and n(1 − p) ≥ 10 for a
proportion, normal population or n ≥ 30 for a mean, and chi-square's two separate
expected-frequency rules. You choose n and p here, so a new question has no excuse
for failing one. An existing question that fails is flagged, never quietly
re-numbered: it changes the printed question, its answer and its answer key.

## REQUIRED: objective, field, filename, and save location (QB pipeline)

Every authored question MUST carry this metadata, be named exactly, and be saved
in the right repo — otherwise it will NOT appear in the QB tracker, the BEG4 New
TOC, or the Objective Manager. The JSON is the source of truth for all of it.

**1. Objective + ObjectiveID.** Resolve the objective with the
`hawkes-qb-objectives` skill (reuse an existing objective's code, or mint the
next-in-series code from the framework). Write BOTH into the JSON — never
hand-pick a code:
```
"objectiveId": "DP-50-U-03",
"objective": "…the objective wording…",
```
The code encodes topic / subtopic / cognitive type, so nothing else needs
tagging for the objective.

**2. Field (scenario discipline) — REQUIRED.** Set `"field"` to exactly one label
of the controlled list in hawkes-beg-authoring-rules §9 ("Scenario fields"),
verbatim; the list there wins (aligned 2026-12-05, 9.2 walk): `Business / Management`,
`Economics`, `Finance`, `Psychology`, `Sociology`, `Political Science`, `Biology`,
`Public Health`, `Nursing / Allied Health`, `Engineering`, `Computer Science`,
`Data Science / Analytics`, `Technology`, `Education`, `Environmental Science`,
`Agriculture / Food Science`, `Communications / Journalism`,
`Criminal Justice / Criminology`, `Medicine / Pre-Med`, `General`,
`Mixed (Iterated scenario)`, `Sports`, `Transportation`. Never `Business` alone or `Manufacturing`
(manufacturing and quality control go under `Engineering`). `Transportation` (commuting, transit,
airlines, vehicles) is Hala's tag from commit de742c062 (2026-08-01), added to the list with her approval
2026-12-21 (BEG4 1.2 walk).
- An abstract concept question with no real-world scenario → `"field": "General"`.
- A scenario that rotates disciplines per iteration → `"Mixed (Iterated scenario)"`.
  Rotating disciplines are Mixed even when some versions share a field; `"General"` is for a question where
  no field clearly applies (Hala 2026-12-05 CD2, reworded 2026-12-11 9.2 walk R5; §9).
- Do **NOT** use `Statistics` — abstract items are `General`.
```
"field": "Public Health",
```

**3. Filename — EXACT format.** Name the file exactly
`BEG_4e_<chapter>_<lesson>_<CODE>.json`, where `<CODE>` is `CQ`, `RD`, or `TB`
plus a number — e.g. `BEG_4e_5_3_CQ1.json`, `BEG_4e_5_3_RD2.json`,
`BEG_4e_5_3_TB1.json`. The internal `"name"` uses the dotted form, e.g.
`"name": "BEG 4e 5.3.CQ1"`. `sync_toc` only adds a TOC row when the name matches
`BEG 4e <ch>.<les>.(CQ|RD|TB)<n>` — any other naming is invisible to the TOC.

**Every file in `BEG4/json writer` follows this one name form, whoever wrote it**
(author, 2026-09-28). A Team Elite question is `BEG_4e_<ch>_<les>_CQ<n>_elite.json`
(underscores, lowercase `_elite`), never the name it arrives with
(`BEG 4e 8.3.CQ1_Elite.json`). Before committing any file with spaces, dots or a
capital `_Elite`, run `python3 rename_canonical.py --apply` in QB-source; it renames the
file and its iteration table and writes `migrate_statuses.js`, which is pasted once on
the library page (signed in) so saved statuses follow the new name. The publish
workflow warns about any file that breaks the rule. Why: 84 Elite files added after the
July 1 rename drifted because nothing renamed new files.

**4. Save location — the STANDALONE repo.** Save to
`C:\dev\QB-source\BEG4\json writer\Chapter <chapter>` (the standalone QB-source
checkout, NOT the beg-evaluation submodule) — the publish pipeline runs there.
If you don't have access to that folder, request folder access before writing.

**5. Publish.** After saving, commit + push, then run the **Publish QB library**
GitHub Action (manual `workflow_dispatch`). That run harvests the objective into
the bank, adds the TOC row, fills the Scenario Field from the JSON `field`, links
the question in the Objective Manager, and rebuilds the tracker.

## Communication style for this user

Work fast and concise. Show the diff or the fix; explain only when asked. No
long preambles. Do not paste full JSON into chat replies — deliver files. After
a save failure, do NOT iterate speculatively: ask for the actual DevTools
Network → Response body, or for a known-working reference JSON to diff against.

## The save workflow (browser: Chrome/Edge)

Saving is a four-beat sequence. Skipping the disarm is the #1 cause of 500s:

1. Load the Format B JSON into the writer.
2. Click **Save** — the writer pastes into the editor.
3. **Disarm** the writer.
4. Click **Save** again.

## Format B contract (writer input)

- A **single object** `{...}`, never an array.
- **Required top-level fields**: `questionId`, `name`, `folder`, `difficulty`,
  `scenario`, `answerType`, `questionStatement`, `_writerMode:
  "nativeSynthesis"`, `variables`, `iterations: []` (empty), `expressions`,
  `visuals`, `steps`.
- **Plus the QB-pipeline metadata** (source of truth for the tracker / TOC /
  Objective Manager): `objectiveId`, `objective`, and `field`. See the
  "REQUIRED: objective, field, filename, and save location" section above.
- **Every id-typed field must be a real UUID** (`xxxxxxxx-xxxx-xxxx-xxxx-
  xxxxxxxxxxxx`). Made-up strings → **400 Bad Request**. Applies to
  `questionId`, every `variables[N].id`, every `visuals[N].graphId`, every
  `expressions[N].id`. Generate with `uuid.uuid4()` — never hand-write them.
- `difficulty` accepts a string (`"Low"`) or integer (`1`) — both save.
- `scenario` accepts `""` or `null` — both save.
- `stepByStep` is a **list of sub-step objects** with lowercase keys
  (`sbsStep`, `instruction`, `answerType`, `answers`, optionally
  `text`/`explainError`/`solution`/`hint`) — NOT a PascalCase nested object.
  `answerType` is required on each sub-step; the optional fields may be dropped
  to match the collector-scraped reference shape.
- MC answers use a `text` field; FR answers use a `value` field.

Always validate before delivering with **the** validator:
`hawkes-beg-authoring-rules/scripts/validate_format_b.py`. It makes the structural
checks QB rejects on save (array-vs-object, missing field, bad UUID, separator,
no correct answer at 100) *and* every house rule (tutor header, data table,
TextBoxSize, `<var>`/`<em>`, DecimalAccuracy, tolerance, accessibility).

A question is not done until it reports 0 errors.

`scripts/validate_format_b.py` in this skill is now only a shim that runs that
validator with the same arguments and exit code. It used to be a separate
225-line structural copy, and in the Chapter 8 review (2026-10-30) it printed
"OK — 0 errors. Ready to load" on 18 files the real validator fails with 44
errors. Running only the old copy was the single most common way a house rule
reached review — see `../../RULE_COVERAGE.md`.

Use `scripts/build_format_b.py` to stamp fresh UUIDs into a draft.

## Don't conflate the three formats

- **Format A (scraped)**: an array `[{...}]`, has `_collector`, `_editUrl`, and
  populated `iterations[]`. Comes OUT of Hawkes via the collector script.
- **Format B (writer input)**: single object, `_writerMode:"nativeSynthesis"`,
  empty `iterations[]`. Goes INTO the writer. **Default to this** unless the
  user says otherwise.
- **Format C (server payload)**: PascalCase, deeply nested, has `Metadata` and
  `ExpressionServerOptions` blocks. The writer transforms B → C internally — do
  not author C by hand. Hawkes's own *Bulk Upload Field Reference* documents
  this format (as an array of questions); its allowed values, defaults and
  rejection messages are distilled in `references/SERVER_FIELD_REFERENCE.md`.

**Saving in bulk, or writing any tool that saves:** read
`references/BATCH_SAVE_MECHANISM.md` first. It documents what a save actually
does — the armed save patches the payload, the **disarmed** second save is what
commits the variable values, and there is no read endpoint at all. Skipping the
second save returns `200` and leaves every variable empty; that cost 38
questions on 2026-09-03.

## Inline CSS / interactive elements (engineering ruling, 2026-07-27)

Any question that carries a `<style>` block, a click-to-reveal, or a tab widget is
governed by
`hawkes-qb-method-blocks/references/CSS_POLICY.md` — **read it before emitting
CSS.** Engineering's position: inline CSS in question content is **not an
officially supported path.** It renders, but QC and upkeep are the authoring
team's; a platform change that breaks custom styling is a **content** fix, not an
engineering bug. CSS pass-through is CKEditor config in the editor, **not a
server-side guarantee**, and the global CSS is mid Bootstrap 4 → 5 migration.

The three things that must be true of every question you author:

1. **THE HARD RULE — CSS may enhance content, never gate it.** The default
   no-interaction state must show everything a student needs to answer. So: **no
   reveal, tab, or `<style>` block in a pre-answer field** —
   `questionStatement`, `questionHeader`, `steps[].questionStatement`,
   `questionTemplate`, `directions`, answer-choice text. Interactive markup lives
   in `solution` / `stepByStep` / `hint` / `explainError` only.
   *Two traps:* a `<style>` block can reach the stem through `@Variable.var[X]`,
   and `questionHeader` / `questionTemplate` are usually stem copies, so a widget
   exists in 2–3 places.
2. **Every class `qbx-` prefixed and scoped to a container div.** Never reuse
   `card`, `btn`, `badge`, `collapse`, `fade`, `show`, `active`, `hidden`,
   `d-none`, or names derived from them. No bare tag selectors, no `*` / `:root` /
   `:has()`, prefix `@keyframes`, no `@import` or external `url()`, avoid
   `!important`, never style `qml_*` or `hotword`. Leave platform classes (`btn`,
   `btn-default`, `data-table`, `qml_*`) alone.
3. **Test before SME review — scope depends on the field.** Print and export cover
   **student-facing content only**; tutor fields (`solution`, `stepByStep`, `hint`,
   `explainError`) **do not print and do not go to Word export**.
   - **Stem-resident CSS → four places:** student view, paper-test print preview,
     **Word export**, styles disabled. Word drops CSS entirely and the `<style>`
     block can appear as **visible text**; `@media print` rescues paper printing
     and does **nothing** for Word.
   - **Tutor-field CSS → two places:** student view and styles disabled. No print
     or export exposure; the live risks are on-screen collision with the portal's
     global CSS (mid Bootstrap 4 → 5) and possible future server-side sanitization.

`<details>` / `<summary>` render fine for students; what they do not survive is
**Word export**, and on paper they print **closed**. So they are fine in tutor
fields (`solution`, `stepByStep`, `hint`, `explainError`), which never print or
export, and **never in a stem**. Verified on the live student view 2026-07-27
(`BEG 3e 3.2.PCN2`) — the older "stripped by the student renderer" note was about
the export pipeline, not the renderer.

## Paragraph separator (critical, silent failure)

> **CORRECTED 2026-08-19.** This section used to read "Hint / Solution / GEE
> bodies must separate paragraphs with `<br />\n<br />\n`, NOT `<br /><br />`."
> Read literally that promotes **every** paragraph break into a Header/Body
> divider. It cost a 726-field rewrite across four chapters before the
> contradiction with `references/HAWKES_TUTOR_RULES.md` was spotted. The three
> tokens below are the rule; there is only ever **one** divider per field.

There are three break tokens and they are not interchangeable:

| token | markup | role |
|---|---|---|
| `SEP` | `<br />\n<br />\n` | the Header/Body divider — **exactly once** per tutor field |
| `SEP_PARA` | `<br /><br />` | an ordinary paragraph break in the body — **never** a divider |
| `BR` | `<br />\n` | keep-together break, holds a graph or table inside the Header |

The writer splits on the **first** `SEP` (the regex needs the literal `\n`):
everything before it becomes the **Header**, the rest becomes **Content**.

So there are two distinct defects, and only the first is a defect:

- **A tutor field with no `SEP` at all** — the Header saves blank and nothing
  reports it. This is the real bug. Measured at 69 fields in 22 files in
  BEG4 as of 2026-08-19.
- **`SEP_PARA` in the body** — correct, and must be left alone. Converting it
  to `SEP` renders identically in HTML but violates the token convention, and
  if the promoted break sits *above* the intended divider it moves the split
  point and pushes the figure or data table out of the Header. The validator
  catches that one as `the graph/table must be IN the Header`.

**Placement, when a field genuinely has no divider.** Do not simply insert at
the first paragraph break — in a Header that restates the givens and then shows
the figure, the first break is intra-Header spacing. The divider belongs
*after* the figure. Insert, then run `validate_format_b.py` and confirm the
Header still carries the graph/table.

**Around a `<div>` panel** the spacing is `<br />&nbsp;` in front of the opening
tag and a single `<br />` after the closing tag (§5b) — a double `<br />` before
a `<div>` is neither a divider nor a paragraph break, it is a two-line gap.

## Expression conventions

- Math beyond a bare single Roman letter goes in `@Expression[N]` refs, not raw
  LaTeX in HTML.
- **Single-character variables are `<var>`, never `<em>`** (QB editors,
  2026-08-04). A bare inline letter is `<var>x</var>`, `<var>c</var>`,
  `<var>f</var>`. **This supersedes the old "bare `<em>x</em>` is fine inline"
  guidance** — `<em>` on a variable is now a review finding. The rule holds in
  every field and **inside table markup too** (`<caption>`, `<th>`, `<td>`); there
  is no table exception. Multi-character function names (`NORM.DIST`, `stdev`,
  `IQR`) are **not** `<var>` — those are `<code>` or plain text, and MathML `<mi>`
  already carries the semantics, so never nest `<var>` inside MathML. Full rule:
  `hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` §3.
- **The dollar sign is `\unit{$}\invistimes`, not `\$`** (QB editors,
  2026-08-04). In an expression `value`, a currency amount is
  `\unit{$}\invistimes 12{,}500` (under 10,000 no comma: `\unit{$}\invistimes 1250`) — `\unit{}` marks `$` as a unit rather than math
  and `\invistimes` binds it to the number with no rendered space and nothing
  spoken. Applies to FR `prefix`/`suffix` money boxes as well.
- **Summation is `\displaystyle \sum`, never a bare `\sum`** (QB editors,
  2026-08-05). In an expression `value`, write
  `\displaystyle \sum_{i=1}^{n} x_i` — a bare `\sum` renders inline-size with the
  limits pushed to the right; `\displaystyle` gives the full-height sigma with
  limits set above and below, matching the textbook. Holds everywhere an
  expression can appear (stem, answers, hint, solution, EE/GEE/SBS).
- **Parentheses inside an expression `value` are `\left( \right)`, never bare
  `(` `)`** (QB editors). The auto-sizing pair grows to whatever sits inside it;
  bare parens stay one character tall and clip a fraction, radical or summation.
- **A multi-line calculation is ONE expression using `\eqalign{}`, never two
  stacked expressions** (QB editors, 2026-08-11). Write
  `\eqalign{line 1\\line 2}` — in JSON, `\\\\` for the line break. Splitting one
  continuous derivation into two `expressions[]` entries forces hand-tuned
  spacing between their `<div>`s, lets the halves drift apart under editing, and
  makes a screen reader announce two unrelated statements instead of one
  derivation. Separate expressions are correct only when the results are
  independent and prose sits between them. Full rule:
  `hawkes-beg-authoring-rules/references/EXPRESSION_BUILDER_RULE.md`.
- **A general formula and the same formula for the question's case are two
  expressions** (Elite, 4.5.TB35, 2026-10-29). `{}_{n}C_{r}=…` and then
  `{}_{n}C_{n}=…` are two different formulas: show the general one, a sentence
  ("Substituting r = n into the formula gives the following."), then the
  substituted one. Lines that continue one derivation with `&=` stay in one
  `\eqalign`.
- **No `<var>` inside an Expression Builder value, and a single variable is
  never an expression** (Elite, 4.5.TB35, 2026-10-29). Write `r=n`, not
  `r=<var>n</var>`. A multiple-choice option, closer or sentence that is just
  one variable is `<var>n</var>` in the HTML, not `@Expression[k]` holding `n`.
- **A free-response answer that is a single variable is plain `n`** (Elite,
  4.5.TB35, 2026-10-29), in the main step and in the SBS. The answer box is
  already in math format, so `<var>n</var>` would mean adding it through the
  Expression Builder for nothing.
- **Counting notation: `{}_{n}C_{r}` / `{}_{n}P_{r}`, every subscript braced,
  read "n choose r" / "n P r"** (Elite, 4.5.TB35, 2026-10-29). Never `C_r`. The
  Builder's MathML reads "sub n C sub r", so wrap the whole symbol in
  `<mrow aria-label="n choose r">…</mrow>` inside the MathML (`n P r` for a
  permutation; `n choose n minus 1` for `{}_{n}C_{n-1}`; a `@Variable` value
  and the TI-84 `nCr` command each take their own form, §0b). MathJax's speech
  engine takes the label in ClearSpeak and MathSpeak. This is the one place an
  `aria-label` is right: it sits inside the MathML, where MathJax reads it, not
  on an HTML element (see `ACCESSIBILITY_MARKUP_STANDARDS.md` §0b). Opening the
  expression in the Builder regenerates the MathML and drops the label, so
  re-add it after any Builder edit.
- **A plain-text symbol goes in `<var>` too** (QB editors, 2026-08-11). Symbols
  are single characters for markup purposes: when a symbol is written as text
  rather than through the Expression Builder, wrap it — `<var>&lambda;</var>`,
  `<var>&mu;</var>`, `<var>&sigma;</var>`. Inside MathML it is `<mi>`, and a
  symbol carrying a numeric value still belongs in the Expression Builder.
  Only a symbol with a keyboard code (an HTML entity) may be text; one with
  none, such as x-bar or p-hat, goes in the Expression Builder (2026-10-14).
- `f(x)`, `f(c)`, and any non-trivial math get their own expression entries.

For deeper authoring conventions (tutor field headers, per-distractor
EE/SEE/GEE wording, data-table HTML, FR prefix/suffix rules) read the bundled
references rather than reconstructing them from memory — see below.

*Authoring: build to these. `validate_format_b.py` does not yet check most of
them, so a clean validator run is not evidence that they were followed.*

## ★ LaTeX & Expression Builder conventions (Hawkes wiki, read 2026-08-12) ★

Sources, in precedence order. Where they disagree, the newer page wins:

1. [Question Builder - Math Formatting Tips](https://wiki.hawkeslearning.com/content/Question_Builder_-_Math_Formatting_Tips) — 3 Jul 2024. **Authoritative.**
2. [LaTeX Examples](https://wiki.hawkeslearning.com/content/LaTeX_Examples) — layout patterns.
3. [QB General LaTeX Accessibility Guidelines](https://wiki.hawkeslearning.com/content/QB_General_LaTeX_Accessibility_Guidelines) — 17 Dec 2020.
4. [Question Builder - Standards](https://wiki.hawkeslearning.com/content/Question_Builder_-_Standards) — **carries a "wildly outdated" banner. Do not cite it against a newer page.**

### What goes through the Expression Builder

- Numerical variables and bare numbers go through the Builder whether or not they
  are part of an expression.
- **EXCEPTION — ordinals do not.** 1st, 2nd, 3rd, 35th stay in plain text with an
  HTML superscript: `35<sup>th</sup>`, `Find the <var>n</var><sup>th</sup> term`.
  *(SME-confirmed 2026-08-12. The outdated Standards page says the opposite and
  files ordinals under "Cardinal Numbers" — ignore it.)*
- A variable **by itself** uses `<var>`, not the Builder: `Solve for <var>x</var>`.
- Text variables are inserted as variables, not through the Builder.
- SETTLED (units-form, hawkes-beg-authoring-rules §Units): whole-word units are not built; abbreviated units are.
- Inline LaTeX in the Variable table but outside the Builder is banned — it breaks
  Student Portal and Export display.

### Macros — correct vs wrong

| | Correct | Wrong |
|---|---|---|
| Display fraction | `\dfrac{}{}` | `\frac`; `\large` `\Large` `\LARGE` `\huge` to resize |
| Fractional **exponent** | `\frac{}{}` — always, even if the book sets it horizontally | `\dfrac` inside an exponent |
| Sub/superscript > 1 char | `x^{10}` | `x^10` |
| Multiplication dot | `\cdot` | a typed `·` |
| Composition | `\circ` | — |
| Prime / double / triple | `^{\prime}` `^{″}` `^{‴}` (real characters) | `\prime\prime`, apostrophes |
| Percent | `\percent` or `\mmlToken{mo}{%}` | `\%` — marks up `<mi>`, must be `<mo>` |
| Dollar | `\unit{$}\invistimes` — omit `\invistimes` when it prefixes the answer box | `\$` — makes it `<mi>`, loses the class |
| Degrees of freedom | `\miitalic{df}` | plain `df` |
| Baseline ellipsis | `\horellipsis` | a typed `...` |
| Midline ellipsis | `\cdots` | a typed `...` |
| Infinity | `\infty` — required for accessibility | the character `∞` |
| Degrees | `^\unit{°}`; `\unitapplication\unit{℉}` / `\unit{℃}` | — |
| Commas in numbers | `1{,}234{,}567` | `1,234,567` — splits into five parts and is read aloud wrongly |
| Multi-char identifier | `\mmlToken{mi}{hello}` | a bare word — announced letter by letter |
| Plain text in an expression | `\text{hello}` | bare text |
| Triangle vs delta | `\triangle` names triangles; `\delta` is the Greek letter | interchanging them |
| **Work notes** | `\worknote{…}` | `\color{teal}` — works in Student Portal but **errors in the database testing tool** |
| Stacked expressions | `\underline` | `\hline` — presentational only |
| Piecewise functions | `\cases{…}` | ad-hoc arrays |

### Units

`5\unitapplication\unit{cm}` — `\unitapplication` always precedes a `\unit` that
follows a number, giving the invisible times and buffer space. Compound units mark
each part: `5\unitapplication\dfrac{\unit{kg}}{\unit{s}}`,
`5\unitapplication\unit{J}\cdot\unit{kg}`, `5\unitapplication\unit{ft}/\unit{s}`.
**Omit `\unitapplication` when the unit is the suffix for the answer box.**

### Spaces, parentheses, punctuation

- Spaces inside an expression: `\,` thin, `\;` medium, `\:` thick — use `\:` for a
  single space. `\!` (negative) generally never.
- **Parentheses AROUND an expression are typed as text**, not built. Exception: a
  fraction, where they must be built so they scale.
- **Parentheses INSIDE an expression** use `\left(` `\right)` — same for brackets
  and braces.
- Punctuation after an expression stays **outside** it.
- A colon used mathematically (a ratio) goes **inside** the expression. If it is
  ambiguous, include it.

### The invisible-operator macros

`\funcapp`, `\invistimes` and `\invisadd` were **intentionally not adopted for use
in Expression Builder expressions as a wide standard** — to align with code-based
questions, with expressions typed into answer boxes, and with pre-existing QB
questions. They must also never appear in a prefix or suffix whose intended target
is the answer box itself.

### Answer text — approved acronyms

**DNE** (Does Not Exist), **NP** (Not Possible), **NS** (No Solution — consider ∅
instead or as well), **IS** / **IMS** (Infinitely Many Solutions — consider ℝ or
(−∞,∞)), **NA** (Not Applicable). Abbreviations only if necessary, acronyms
preferred: **Und** (Undefined), **Inf**. Defined **without** `\text{}`.

Banned: `None` and `All` (both evaluate as Unsimplified unless entered exactly),
actual words, and any acronym with a repeated letter (SOS, NaN, LOL).

### Answer blanks — the "(blank)" marker

```
in an expression:  \hspace{4px}\rule{60px}{2px}\hspace{4px}\class{d-none sr-only}{\text{blank}}
in HTML:           <span class="HTML-Blank"><span aria-hidden="true">_________</span><span class="sr-only">(blank)</span></span>
in MathML:         <mrow><mtext style="font-size: 0;">(blank)</mtext><mspace role="math" depth="1px" width="65px" style="background: black;" /></mrow>
```

### Accessibility structure

- Never use white-space to fake a character or a relationship (spoofed greatest
  integer, fake fractions, arrow diagrams). Text-to-speech reports none of it.
- Do not nest alignment environments for presentation; keep columns few and
  meaningful; **do not use one environment to display multiple equations** — split
  into distinct expressions. *(This is the source behind the one-continuous-
  calculation rule.)*
- Multiline super/subscripts only break if the argument of `^` or `_` is a
  `\class` command.

### Operational

- **Do not edit questions in Firefox.** It is the documented cause of stray `?`
  characters that appear on the student side but not in the editor or preview. The
  reliable repair is to delete and rewrite the neighbouring expression.
- STAT products use "**decimal places**" in rounding instructions (algebra and VLM
  use "nearest hundredth").
- Credit is **0% or 100%** — no partial credit.
- Multiple answer boxes in a free-response question: **order locked**, unless the
  order genuinely does not matter. The lock is **derived** — the writer sets
  `AllAnswersAreLocked` when one FR answer carries more than one `TextBox`, so
  author the shape (`frPattern: "multipleTextBoxes"` + `textBoxes[]`) rather than
  writing an `AnswerOrder` value by hand, then **confirm the lock in QB after the
  save**. Space the boxes in the `suffix` of every box but the
  last: `";&nbsp;"` after a comma or semicolon, `"&nbsp;&nbsp;"` otherwise.
- **A reported "it reverted back" is a tooling version problem until proven
  otherwise.** Text box size, SBS rounding/tolerance and the answer-order lock
  were all silently undone by collector→writer round trips below **Writer
  v2.11.46 / Collector v4.26**. Check the script versions before re-applying the
  setting. Full table and the four post-save checks:
  `hawkes-beg-authoring-rules` §4d.

### Not yet adopted — awaiting SME

Two items from the 2026-08-12 SME review are **not** in force, because they are
not on any wiki page or they conflict with an existing rule. Do not enforce them:

- negative-value display ("plus sign and the absolute value")
- suppressing an exponent or coefficient of 1 in display

A third, the suffix spacer, was settled on 2026-10-06: one `&nbsp;` after a
comma or semicolon, two when nothing or only a unit separates the boxes.

---

## Hint level (BINDING, 2026-11-20)

Why: research on step-based tutoring gives help for a step in levels from weak to strong: point (what in the problem shows which idea applies), teach in general form, teach applied to the problem, and bottom-out (the step itself); the first levels give away little so the student does the thinking (VanLehn, K. (2006). The Behavior of Tutoring Systems. *International Journal of Artificial Intelligence in Education*, 16(3), section "How to hint the next step"). Hints guide the learner without presenting the correct answer, and hints that always end in the correct answer are to be avoided (Shute, V. J. (2008). Focus on Formative Feedback. *Review of Educational Research*, 78(1), 153–189, Table 1 p. 160 and Table 3 p. 179). In a Hawkes step the header is the point level, the Hint the general teach level, the Step-By-Step the applied level, and the Solution the bottom-out.

The tutor header points to the question; the Hint teaches the idea in general form; the Step-By-Step applies it to this question; the Solution gives the finished work.
- The header already restates the question, so the Hint does not repeat it.
- Name the idea in a few words ("Use the cumulative Poisson probability."), give the formula in general form with letters only, centred, then say what each letter means ("Here, *λ* is the mean number of successes in each interval and *k* is the largest value of *x* to include.").
- Add the technology link when the Solution has a technology block.
- A decision step names the comparison with the cutoff the question states: "Compare the probability from Part 1 with 0.05."
- A find-the-error step gives a method reminder, then "Work the problem yourself and compare each step with the student's."
- Never in a Hint: the question's event rewritten (P(X < 4) = P(X ≤ 3)); the question's numbers or an earlier part's value in a formula; a result; the steps in order; which way a comparison comes out; the correct choice's wording or the fact that decides it. When the rule itself is the answer, name what to look at instead.
- Formal language: Recall, Use, Compare, Decide, Determine, Consider. Never "think about", "ask whether", "tells you", contractions, or vague endings such as "found that way".
- Test: with only the question and the Hint, a student cannot type or pick the answer without doing the step.
- Example. Before: "Because the inequality is strict, P(X < 4) is the same as … P(X < 4) = P(X ≤ 3). … Add those probabilities …" After: "Use the cumulative Poisson probability. [P(X ≤ k) = Σ e^(−λ)λ^x / x!] Here, *λ* is the mean number of successes in each interval and *k* is the largest value of *x* to include."
- A step has a Hint **or** a Step-By-Step, never both. The Step-By-Step may use the question's numbers; the student does each part, and it does not hand over the final answer. A Step-By-Step carries the plain sentence "You may also use technology." with no link.

Sources, the Step-By-Step rule and Hala's approved examples: hawkes-beg-authoring-rules SKILL.md, 'Hint and Step-By-Step levels'; validator check_hint_level.

## Tutor field headers (hint / solution / GEE)

Every tutor field (hint, solution, step-level GEE) opens with a header that is
`"You were asked to "` + the **full restated question statement** — every given
in the scenario plus the question itself, not a stripped paraphrase — followed
by **exactly one** SEP divider (`<br />\n<br />\n`), then the body.

Restating only the question and dropping the setup numbers is a recurring
mistake — include the givens. For CB→QB clones, pull the header verbatim from
the scrape's `tutorMeta.tutorHeaderDescription`; never invent it.

Per-distractor EE (current format): drop the "The answer you submitted is
incorrect." opener and the "It appears you…" sentence — start directly with
`"Remember that …"` (misconception + ≤1 corrective sentence), keep the footer
`"You may want to check your work and try again."` Step-level GEE keeps the old
wrapper. See `references/EE_GEE_SBS_RULES.md`.

## Solution must mirror the Step-By-Step sequence (QB editors, 2026-08-04)

When a question walks the student through the work step by step, **the Solution
follows the same steps in the same order.** It is the tutor for a staged question,
not an independent write-up.

**The defect this fixes:** a Solution that collapses several steps into one
explanation and then uses a value without showing where it came from. The student
meets a number in the Solution that the question computed back in step 2, with no
visible link to step 2 — so it reads as if it appeared from nowhere.

Rules:

- **Same sequence, same granularity.** One Solution movement per SBS step, in step
  order. Do not merge two steps into a single paragraph because the algebra is
  short.
- **No value arrives unexplained.** Every number in the Solution is either a given
  from the stem or the stated result of an earlier step. If it was computed in step
  N, the Solution shows it being computed at position N — before it is used.
- **Reference and build on earlier steps.** Later movements say what they are
  reusing ("using the mean found above, …") so the chain from givens to answer is
  unbroken.
- **Consistency is the test.** Read the SBS and the Solution side by side: the
  order of operations, the intermediate values, and the rounding should match. A
  reader should not be able to tell the two were written separately.

This applies to `multiStepMixed` questions and to any single-step question whose
`stepByStep` stages the work.

## After every build: the eight checks (author, standing instruction)

Before a question is called done, check all eight, on every iteration:

1. The scenario and numbers are realistic (and modern).
2. Every correct answer is actually correct.
3. Every distractor carries a common student misconception, with an accurate
   error explanation. No misconception, no distractor.
4. Every iteration, not a sample: iterations drift.
5. Language: accurate and unambiguous by common instructional-design standards.
6. The book's voice, verbatim where possible (stems, solution wording, terms).
7. Every authoring rule in these skills (run the validator in
   `hawkes-beg-authoring-rules`).
8. A detailed solution that follows the book's method.

## Code-based clones (author, 2026-10-15; naming corrected 2026-10-24)

A code-based BEG3 lesson question rebuilt in QB goes in the BEG3 folder under its
chapter and section, **named by its PCN in the lesson**: "BEG 3e 9.2.PCN1", file
`BEG_3e_9_2_PCN1_writer.json` (PCN1 is the first code-based case in the lesson's
scrape). The PCN marks it as a code-based rebuild, so it can be told apart from a
QB question that was updated in the same section folder ("BEG 3e 9.2.15"). The
older case-order names ("BEG 3e 9.2.1") are retired; 9.2's ten were renamed. It recreates the deployed original exactly, except that
errors are fixed; it accepts both the table answer and the technology answer and
carries a tech block. The rebuild workflow itself is `hawkes-qb-rebuild`.

## Iteration

A fixed question has empty `variables` and literal numbers in the stem. An
**iterated** question parameterizes the scenario so each student sees a
different version:

- All iteration values live in `variables[N].set` — an **array of rows**, one
  row per iteration; columns are the per-iteration values. `iterations[]` stays
  **empty** in Format B (the `.set` IS the iteration source; non-empty
  `iterations[]` is Format A / scraped).
- The stem, answers, and tutor fields reference cells with
  `@Variable.<NAME>[<col>]` (e.g. `@Variable.VAR[A]`, `@Variable.VAR[D]`),
  where `<NAME>` matches `variables[N].name` and `<col>` is the column letter.
  See `references/known_good_format_b.json` for a live 5-iteration example.
- Each variable needs `type: "Set"`. `variables[N].id` is not required (writer
  assigns one) but stamp it anyway via `build_format_b.py`.
- Pre-compute derived values into their own columns rather than concatenating
  refs — multi-token answer values can crash the save.
- Per-iteration **data tables and SVGs** must be baked as full HTML strings
  inside a variable column and injected via the ref; `@Variable` resolves in
  SVG text content but not SVG attributes, and form controls (checkboxes, Copy
  Data buttons) get stripped from variable cells — keep those in the stem body.
- **Aim for 50 iterations, as long as every one stays realistic** (Elite
  review meeting, 2026-10-14). Go as close to 50 as the scenario honestly
  allows; never force it. Stop short of 50 when more rows would need
  unrealistic numbers, repeated rows, or rows that only change a name. A
  conceptual question (CQ) usually has far fewer real variations, and a real
  data question (RD) has only as many rows as the real data gives; both
  stop where the real options end. Every row still passes the model's
  conditions, the no-collision tolerance check and the other per-iteration
  checks, so more rows means more to check, not less.
- **Build the rows only after the method check** (intake item 6): every row is
  computed from the method the author approved, never from one Claude chose.
- Pull iteration data from authoritative sources (OWID, Ember, World Bank, Pew,
  NCES, CDC, etc.) and validate the exact figures before building.
- **Deliver the paired iteration XLSX** alongside the JSON so the values are
  reviewable — an iterated question ships as both files, not JSON alone.
- **Save the build script on the author's computer, never in the repo** (author,
  2026-11-01; overrules "beside the question, committed with the JSON": QB-source
  is deployed with the website and its storage is limited). Every new or rebuilt
  question keeps the script that made it, named `_build_<code>.py` (e.g.
  `_build_7_3_TB9.py` for `BEG_4e_7_3_TB9.json`), in the author's **QB build
  scripts** folder (Documents), under the book and the same subfolders the
  question has in the repo (`QB build scripts/BEG4/Chapter 7/`,
  `QB build scripts/BEG3/Chapter 9/Section 9.2/`). QB-source's `.gitignore`
  refuses `_build_*.py`; never force-add one. When the session is linked to the
  computer, Claude writes the script there through the bridge; otherwise it sends
  the file for the author to save there. Once a question is approved, the author
  moves its script to SharePoint as a template. Helper modules a script imports go
  in the same local folder. The STARTING ROWS sit at the top in one list (the
  scenario words and the input numbers of every version, each real-data row with
  its source); everything below computes from them (derived values, keys, wrong
  answers, the condition and collision checks). The rows are chosen, not drawn at
  random, so they must be readable in one place, and rerunning the script must
  reproduce the JSON exactly. A fix made in the JSON is made in the script too,
  or the next rerun undoes it: after ANY change to a question file (a fix, an
  Elite note, a sync from QB), run QB-source
  `tools/build_scripts/refresh_build_script.py <script> <question json> --write`
  on its script (2026-11-02). It regenerates a snapshot script, merges the new
  text into a computed script's QUESTION literal, refreshes its input rows and
  reruns the formulas; "finding" means a formula gives a different value from
  the question (fix the question or the formula, never hide it), and a change
  the formulas cannot express (e.g. a spoken twin on computed choice cells) is
  added to the script by hand. When the computer is linked, `--check
  "<QB build scripts folder>" <QB-source> [--write]` checks every script at
  once; the 89 first-build scripts (`first_build_scripts.txt`) are never
  auto-refreshed.
- **Every version's numbers carry their basis** (author, 2026-11-01). Rows that
  Claude writes (every version of a TB, CQ or DIS question beyond the book's own
  exercise) are chosen from general knowledge, so realism must be backed, not
  assumed. Beside the starting rows, the build script keeps a `BASIS` list: for
  each scenario, the quantities that make it realistic (a rate, a mean, a spread,
  a sample size, a price) and a source that shows that range, with its URL and
  what it says ("BTS 2024 on-time arrivals by carrier, 68% to 84%"). One source
  may cover several rows. The source is looked up and read during the build (web
  search or fetch); never cite from memory and never invent one. A value no
  source supports is changed to one that a source does. Pure counting or
  textbook-style values with no real-world scale (a die, a deck of cards, coin
  tosses, a lettered set of objects) are marked "no real-world scale". The basis
  list goes into the proposal or the report with the rows, so the reviewer reads
  both together. Real-data questions already cite their data; their basis is that
  citation. Scope (author, 2026-11-01): this is for NEW versions only, those of a
  question being built now or a version added or replaced later. Questions already
  built are never changed to meet it: their versions stay as they are, and a fix
  to an existing question does not reopen its numbers.
- **Source line (real data): the book's citation pattern** (Hala, 2026-12-03). One italic line at the bottom of
  the stem, never repeated in a tutor:
  `<em>Source: Last, First. "Title." Publisher. Day Mon. Year. URL (access date).</em>`
  With no person as author, the organization takes the author's place. Dates as the book writes them
  (`17 Sep. 2018`), the access date in brackets with no word before it (`(28 Jan. 2019)`). Book model (BEG3 Ch 1):
  `Source: Perrin, Andrew. "5 Facts About Americans and Video Games." 17 Sep. 2018. http://www.pewresearch.org/... (28 Jan. 2019).`
  Full rule and its placement: hawkes-beg-authoring-rules, "Source line format". Citation coordinates stay plain
  text (rule citation-label-plain).

## Graph architecture

Prefer points-defined geometry over coefficient-based — it guarantees visual
quality (a coefficient parabola can accidentally render flat):

- `<parabola definedby="points">` with 3 explicit points: left endpoint, an
  invisible vertex guide, right endpoint.
- `<line definedby="twopoint">` with 2 explicit points.

See `references/GRAPH_BUILDER_SCHEMA.md` for the full graph element schema.

## When a save fails

Diagnose, don't guess. Always read DevTools **Network tab → Response tab** for
the real error message, not just the status code.

- **400** = validation error. Usually a missing/wrong-format field — **check
  UUIDs first**, then required top-level fields, then array-vs-object.
- **500** = server crash. Almost always the writer-was-still-armed-during-save
  issue — **disarm and retry** the four-beat sequence.

If the cause isn't obvious, stop and ask the user for the Network Response body
or a known-working reference JSON to diff against. Don't ship speculative
rebuilds.

### Known 400: "Only one answer can be marked correct in Radio mode"

```json
{"message": "The request is invalid.",
 "modelState": {"question.Steps[4].Mode":
   ["Only one answer can be marked correct in Radio mode."]}}
```

**Cause — a writer limitation, not a defect in your JSON.** The step is
select-all-that-apply: two or more `answers` with `isCorrect: true` / `credit:
100`. The QB requires that step's `Mode` to be **`Checkbox`**, but the HQ Writer
**cannot emit Checkbox** — the string does not appear anywhere in v2.11.40, and
all four `Mode:` literals in the script are `'Radio'`. `patchPayloadMultiStepMixed`
patches the existing payload and never writes `Mode` at all, so the step keeps
whatever the editor already had, which defaults to Radio.

**Fix:** in the QB editor, switch that step's answer mode from Radio to
**Checkbox**, then arm / paste / disarm / save as normal. Because the writer never
touches `Mode`, setting it **before** the paste survives. Do not "fix" the JSON —
splitting the credit 50/50 or dropping a correct answer changes the pedagogy to
work around a tooling gap.

**Reading the index:** `Steps[N]` is **0-based**, so `Steps[4]` is the step the
editor labels 5.

**Affects every select-all step in the bank.** As of 30 Jul 2026, BEG4 has seven:
3.2.TH6 s5, 1.2.TH1 s3, 7.1.CQ1 s1 + s2, 8.3.CQ1 s1, 11.3.CQ2 s2, 11.3.CQ3 s1.
Each needs the Checkbox flip by hand on first save. An FR step with several
100-credit answers is unaffected — Radio/Checkbox is a multiple-choice concept
only, which is why 3.2.TH6 step 3 saves while step 5 does not.

### Known 400: "Metadata key 'TextBoxSize' is not recognised"

```json
{"message": "The request is invalid.",
 "modelState": {"question.Steps[0].StepByStep.Steps[1].TextBoxSize":
   ["Metadata key 'TextBoxSize' is not recognised."]}}
```

**Cause:** a Step-By-Step sub-step carries `TextBoxSize` inside its
`metadata`. Main steps take `metadata.TextBoxSize`; a sub-step does not. Keep
only the sub-step's own `textBoxSize` field. Found on 4.5.TB38 (2026-10-13);
`validate_format_b.py` now ERRORS on it (`check_sbs_metadata_textboxsize`).

### Known 400: "Expression MathML is required"

```json
{"message": "The request is invalid.",
 "modelState": {"question.Expressions[16].MathML": ["Expression MathML is required."]}}
```

**Cause:** an expression in the JSON has an empty `mathml`. The writer does not generate
it; every expression you ADD or EDIT needs its own. The number is the expression's
**position** in the array, not its `index` field. Generate the MathML from the LaTeX with
MathJax (`tex2mml`), writing each `\variable[NAME][COL]` as `<mn>@Variable.NAME[COL]</mn>`.
Found on DIS 4e 16.1.12 (2026-10-19, 25 expressions); `validate_format_b.py` now ERRORS
on it (`check_expression_mathml`).

**Never empty an unused expression to avoid renumbering** (value `""`, `<math></math>`):
the save fails the same way (BEG 4e 8.2.RD1 and RD2, 2026-10-30). Remove it, then move
every later expression down one, both its `index` and every `@Expression[n]` reference.
The validator ERRORS on an empty expression too.

### Known 400: "Answer[0] Text Box[0] MathML is required"

```json
{"message": "The request is invalid.",
 "modelState": {"question.Steps[0].StepByStep.Steps[0].MathML":
   ["Answer[0] Text Box[0] MathML is required."]}}
```

**Cause:** a free-response answer whose value is LaTeX with structure, such as
`\dfrac{\variable[BEG4][H]}{\variable[BEG4][I]}`. The writer builds an answer's
MathML only for a bare variable chip or a number, and sends none for a fraction,
power or root. **Fix:** give the answer a `textBoxes` entry carrying its MathML, as in
4.5.TB35, and set the step's `frPattern` to `"multipleAnswers"`:
`{"value": L, "textBoxes": [{"value": L, "mathml": "<math ...><mstyle
displaystyle=\"true\"><mfrac><mn>@Variable.BEG4[H]</mn><mn>@Variable.BEG4[I]</mn></mfrac></mstyle></math>"}]}`.
The step numbers in the message are 0-based (`Steps[0]` is Step-By-Step Step 1).
Found on BEG 4e 4.3.CQ1_elite (2026-11-04), a question scraped from Team Elite's
folder and never saved by the writer before. `validate_format_b.py` now ERRORS on
it (`check_fr_answer_mathml`).

### "Math input error" in the QB preview

**Cause:** an expression's `mathml` holds LaTeX text, for example `<math>x_i</math>` or
`<math>{<mtext>@Variable.var[A]</mtext>}</math>`. QB renders the MathML, so every such
expression shows "Math input error" (BEG 3e 3.2.PCN1, 2026-10-25: the whole solution).
Always generate the MathML with MathJax `tex2mml`, never by wrapping the LaTeX in
`<math>`. A Set column that goes into MathML holds plain values (`-8`, `(−9)`, `≈`), never
LaTeX (`\left({-9}\right)`, `\approx`): QB puts the column's value into the MathML as text.
`validate_format_b.py` ERRORS on LaTeX inside MathML and WARNS on LaTeX in such a column.

### Known 400: "Unexpected character ... Metadata.StartingDesmosGraph"

```json
{"message": "The request is invalid.",
 "modelState": {"question.Steps[0].StepByStep.Steps[0].Metadata.StartingDesmosGraph":
   ["Unexpected character encountered while parsing value: {. Path ..."]}}
```

**Cause:** QB keeps a default Desmos graph as an OBJECT on every Step-By-Step sub-step,
the server only accepts it as a STRING, and writer files exported by collectors before
v4.35 carry the object in each sub-step's `metadata` (the twin of the StartingGraph 400,
fixed in writer v2.11.47 and collector v4.26). Fixed for good in **writer v2.11.53**
(drops a non-string StartingGraph / StartingDesmosGraph on every save, armed or not) and
**collector v4.35** (no longer scrapes it). For a file already carrying it, delete the
key. `validate_format_b.py` now ERRORS when either key is an object, not a string (`check_graph_metadata_strings`). Found on
DIS 4e 16.1.12 (2026-10-19).

**Building a new userscript version:** start from the newest copy the author has
INSTALLED, not the newest in the repo (they can differ: collector v4.34 was installed and
not in the repo, 2026-10-19), and bump `@name`, `@version`, the description and the
`_collector` / panel stamps together.

### Check the arithmetic of every tutor calculation (2026-10-19)

A tutor calculation line can show values from the WRONG COLUMN while the key, stored in its
own column, is right, so nothing that checks keys catches it. DIS 4e 16.1.12's Part 1
Solution read "s² = 77.221429/13 = 2.590" in all 50 iterations: 77.221429 is the mean,
not the sum of squared deviations, and 77.221429/13 is 5.940. `validate_format_b.py` now
recomputes every numeric line per iteration and reports a line that does not evaluate to the next (`check_solution_arithmetic`, module
`solution_arith_check.py`): a gap beyond the rounding of the shown values is a WARNING, a
gap over 5 percent is an ERROR. When a later part uses an earlier part's answer, follow
the full-precision rule in `hawkes-qb-tech-answers` ("A later part that uses an earlier
part's answer"): the later part's question says *"Use full precision, or at least six
decimal places, in your calculations, not the rounded answer from the previous part."*

### Ruled-out red herrings (don't re-investigate these)

These were chased down already and are NOT causes of save failure:

- `evaluator` field on an FR step — irrelevant to save success.
- `\lim` / `\to` in MathML — not the cause of 400s (UUIDs are).
- SBS sub-step extra fields (`text`, `explainError`, `solution`, `hint`) — all
  optional.
- `difficulty` integer vs string — both save fine.
- Per-distractor `explainError` on SBS MC answers — the writer accepts them but
  **silently drops them** when transmitting to Hawkes (data loss, not failure).
- FR distractor `explainError` text — also dropped by the writer; re-add it in
  the Hawkes UI after save if it matters.

## Bundled references

Read these when the task touches the relevant area — don't reconstruct their
rules from memory:

- `references/FORMAT_B_SCHEMA.md` — full field-by-field Format B schema from
  writer v2.11.39. **What the writer reads.**
- `references/SERVER_FIELD_REFERENCE.md` — **what the server accepts.** Allowed
  values and ranges, the `EvaluateAs` screen-name→JSON map, the text box
  pixel dimensions for Small/Medium/Large, `FreeResponseTextBoxOptions`
  defaults and the full `Symbols` list, `Tags` / `Details.Accessible`, and the
  exact server rejection strings. Check a 400 against §7 before guessing.
- `references/known_good_format_b.json` — a verified, loads-and-saves Format B
  question. **Diff against this** when a build fails.
- `references/ANATOMY.md` — anatomy of a complete question (statement, steps,
  tutor fields, variables, expressions).
- `references/EE_GEE_SBS_RULES.md` — explain-error, GEE, and step-by-step
  wording rules (per-distractor EE/SEE, headers, brevity).
- `references/HAWKES_TUTOR_RULES.md` — tutor content rules (hint/solution/GEE
  structure, "You were asked to" headers, CB→QB verbatim sourcing).
- `references/GRAPH_BUILDER_SCHEMA.md` — graph element schema (parabola, line,
  points).
- `references/STANDARDS_LOG.md` — running log of authoring standards/decisions.

## Scripts

- `scripts/build_format_b.py` — stamp fresh UUIDs into all id-typed fields of a
  draft Format B JSON (questionId, variables, visuals, expressions). Run it
  before delivery so no hand-written ids slip through.
- `scripts/validate_format_b.py` — a shim that runs
  `hawkes-beg-authoring-rules/scripts/validate_format_b.py` (the one validator:
  structural checks plus every house rule) with the same arguments and exit
  code. Run before delivering any question.
