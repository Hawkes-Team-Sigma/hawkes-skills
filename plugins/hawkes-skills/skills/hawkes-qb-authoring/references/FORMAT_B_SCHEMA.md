# Format B Schema — Reverse-Engineered from `Hawkes_QB_Writer v2.11.39`

Source: every `q.*`, `qStep.*`, `qa.*`, `qv.*`, `sbs.*`, `tb.*` read site in the writer.
This document is the **single source of truth** for the JSON generator tool. If a field is
not listed here, the writer does not read it (e.g. `tolerance`, `decimalAccuracy`,
`field` are doc-only — writer ignores them).

-----

## 1. Top-level fields (object `q`)

|Field                                                                       |Read by mode                                             |Type                                                                                               |Notes                                                                                                                                                                     |
|----------------------------------------------------------------------------|---------------------------------------------------------|---------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|`_writerMode`                                                               |mode dispatch                                            |`"nativeSynthesis"` / `"multiStepMixed"` / `"minimalEdit"` / `"multiStep"` / `"synthesis"` (legacy)|Required. Drives which expander/patcher runs. Without it, heuristic fallback (line 60-82).                                                                                |
|`name`                                                                      |all                                                      |string                                                                                             |Run through `cleanNameForQB` — strips chars outside `\w \s ~!?$%^&*+-_=` `.,;:/                                                                                           |
|`difficulty`                                                                |nativeSynthesis, multiStepMixed (via fallthrough)        |int OR string                                                                                      |`normalizeDifficulty`: numeric passes through; `easy=0 medium=1 hard=2`; else `parseInt`. Undefined = leave payload value.                                                |
|`questionHeader`                                                            |nativeSynthesis, multiStepMixed                          |string                                                                                             |Written to BOTH `payload.Header` AND `payload.QuestionHeader` (force-set). Scope hedges `Header`/`QuestionHeader`/`Description`/`Scenario`. **Empty string `""` allowed.**|
|`questionStatement`                                                         |(legacy synthesis only at top-level)                     |string                                                                                             |In nativeSynthesis/mixed, statement lives on `qStep.questionStatement`.                                                                                                   |
|`questionTemplate`                                                          |legacy synthesis only                                    |string                                                                                             |Fallback for `questionStatement`.                                                                                                                                         |
|`variables`                                                                 |all except multiStep (which is payload-only)             |array of `{name, type, set}`                                                                       |See §5.                                                                                                                                                                   |
|`expressions`                                                               |nativeSynthesis, multiStepMixed                          |array of `{id, index, value, mathml}`                                                              |See §6.                                                                                                                                                                   |
|`visuals`                                                                   |nativeSynthesis                                          |array of `{graphId?, id?, index, xml}`                                                             |See §7. Written to `payload.Graphs`.                                                                                                                                      |
|`startingGraphXml`                                                          |nativeSynthesis (graphing)                               |string                                                                                             |Fallback for `qStep.startingGraphXml`. Goes into `step.Metadata.StartingGraph`.                                                                                           |
|`steps`                                                                     |nativeSynthesis (reads `[0]`), multiStepMixed (reads all)|array of step objects                                                                              |See §2.                                                                                                                                                                   |
|`answerType`                                                                |legacy synthesis + heuristic detect                      |string                                                                                             |Only consulted in legacy mode + `_unsupported` detect. In active modes, use `qStep.answerType`.                                                                           |
|`answers`                                                                   |legacy synthesis only                                    |array                                                                                              |Top-level legacy. In active modes use `qStep.answers`.                                                                                                                    |
|`iterations`                                                                |legacy synthesis only                                    |array                                                                                              |**Not read in nativeSynthesis/multiStepMixed**. Keep `[]` for forward compat — variables[N].set IS the iteration source.                                                  |
|`hint`, `hintObj`, `hintHeader`                                             |legacy synthesis only                                    |string/obj                                                                                         |In active modes use `qStep.hint`.                                                                                                                                         |
|`solution`, `solutionObj`, `solutionHeader`                                 |legacy synthesis only                                    |string/obj                                                                                         |In active modes use `qStep.solution`.                                                                                                                                     |
|`generalExplainError`, `generalExplainErrorObj`, `generalExplainErrorHeader`|legacy synthesis only                                    |string/obj                                                                                         |In active modes use `qStep.explainError`.                                                                                                                                 |
|`_stemTemplate`                                                             |legacy synthesis only                                    |string                                                                                             |Ignore for active modes.                                                                                                                                                  |

**Modes that the tool must support (active):**

- `nativeSynthesis` — 1-step MC/FR/Graphing with literal stem/answers, visuals + SBS supported
- `multiStepMixed` — 2+ steps, each step independently MC / FR / OpenEnded
- `minimalEdit` — clone-then-swap (only reads `name`, `variables[*].name`, `variables[*].set`)

-----

## 2. Per-step object (`qStep` = `q.steps[i]`)

|Field              |Type                                       |Read by                                             |Notes                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
|-------------------|-------------------------------------------|----------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|`questionStatement`|string                                     |both                                                |The stem. Written to `step.Statement`. Falls back to `questionTemplate`.                                                                                                                                                                                                                                                                                                                                                                                        |
|`questionTemplate` |string                                     |both                                                |Fallback.                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
|`answerType`       |string                                     |both                                                |`"multipleChoice"` / `"mc"` (case-insensitive) → MC; `"freeResponse"` → FR; `"openEnded"` / `"open"` / `"essay"` → OpenEnded (multiStepMixed only); `"graphing"` → Graphing (nativeSynthesis only). Default `"multipleChoice"`.                                                                                                                                                                                                                                 |
|`answers`          |array of `qa`                              |both                                                |See §3.                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|`frPattern`        |`"multipleAnswers"` | `"multipleTextBoxes"`|both                                                |**Defaults differ.** nativeSynthesis main step: default `"multipleAnswers"`. multiStepMixed: default `"multipleTextBoxes"`. See §4 for collapse semantics.                                                                                                                                                                                                                                                                                                      |
|`metadata`         |object                                     |nativeSynthesis (line 2119), multiStepMixed (mirror)|Per-step metadata override. Copied into `pStep.Metadata` BEFORE defaults. Known keys: `Tolerance`, `DecimalAccuracy`, `Evaluation`, `EvaluateAs`, `RequireUnsimplifiedCheck`, `AnswersPerLine`, `MCAnswersPerLine`, `FRAnswersPerLine`, `Separator`, `ShuffleSetOfValues`, `CaseSensitive`, `ShowPreviousStepAnswer`, `CheckAdditionalUnsimplifiedForms`, `CheckUnsimplifiedCoefficientInFraction`, `AnswerOrder`, `TextBoxSize`. Null/undefined values skipped.|
|`hint`             |string                                     |both                                                |Single string with `<br />\n<br />\n` as paragraph separator. First paragraph → `Header`, rest → `Content`. Literal `\n` required.                                                                                                                                                                                                                                                                                                                              |
|`solution`         |string                                     |both                                                |Same splitter as `hint`.                                                                                                                                                                                                                                                                                                                                                                                                                                        |
|`explainError`     |string                                     |both                                                |GeneralExplainError (per-step, not per-distractor). Same splitter.                                                                                                                                                                                                                                                                                                                                                                                              |
|`stepByStep`       |array of `sbs`                             |both                                                |See §8.                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|`stepByStepHeader` |string                                     |both                                                |Written to `step.StepByStep.Description`.                                                                                                                                                                                                                                                                                                                                                                                                                       |
|`startingGraphXml` |string                                     |nativeSynthesis (graphing)                          |Goes into `step.Metadata.StartingGraph`.                                                                                                                                                                                                                                                                                                                                                                                                                        |

-----

## 3. Per-answer object (`qa` = `qStep.answers[i]`)

### Shared MC + FR

|Field         |Type   |Notes                                                                                                                                                                                    |
|--------------|-------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|`isCorrect`   |boolean|Drives `Correct` + `ShowAsCorrectAnswer` + default `CreditPercentage`.                                                                                                                   |
|`credit`      |number |Overrides default credit (100 if correct, 0 if not).                                                                                                                                     |
|`explainError`|string |Per-distractor SEE. Stored on `MultipleChoiceAnswers[i].Explanation` and `ExplainError.Content`. **For FR `multipleAnswers` only** — silently dropped in FR `multipleTextBoxes` collapse.|

### MC-specific

|Field |Type  |Notes                                      |
|------|------|-------------------------------------------|
|`text`|string|Answer body, written to `Value` and `Text`.|

### FR-specific

|Field      |Type         |Notes                                                                                                                                                                                                        |
|-----------|-------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
|`value`    |string       |Answer value (LaTeX-flavored). Goes into `TextBoxes[].Value`. MathML auto-generated by `generateMathMLForFRValue` for pure-var-ref / pure-numeric / single-letter. Falls back to `text` if `value` undefined.|
|`prefix`   |string       |TextBox prefix (e.g. `"@Expression[5]"`).                                                                                                                                                                    |
|`suffix`   |string       |TextBox suffix (e.g. `" @Expression[6]"`).                                                                                                                                                                   |
|`textBoxes`|array of `tb`|(v2.11.38+) When present, builds N TextBoxes for THIS answer. Each `tb` has `{value, prefix, suffix}`. Triggers `AllAnswersAreLocked=true` on the step.                                                      |

### Graphing-specific (nativeSynthesis only)

|Field     |Type       |Notes                                                |
|----------|-----------|-----------------------------------------------------|
|`graphXml`|string     |XML for the answer-graph. Also falls back to `value`.|
|`id`      |UUID string|Used for `GraphingAnswers[].Id` if present.          |

-----

## 4. `frPattern` collapse semantics (CRITICAL)

|Mode + step              |Default            |`multipleAnswers` behavior                                                             |`multipleTextBoxes` behavior                                                          |
|-------------------------|-------------------|---------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------|
|nativeSynthesis main step|`multipleAnswers`  |N `FreeResponseAnswers`, each with 1 TextBox. Per-answer `Explanation` (SEE) preserved.|1 `FreeResponseAnswer` with N TextBoxes. SEEs **dropped**. `AllAnswersAreLocked=true`.|
|multiStepMixed step (FR) |`multipleTextBoxes`|Same as above (N FRAs, SEEs preserved).                                                |Same as above (1 FRA, N TBs, SEEs dropped).                                           |
|SBS sub-step (FR)        |`multipleAnswers`  |N FRAs, 1 TB each.                                                                     |1 FRA, N TBs. `AllAnswersAreLocked=true`.                                             |

**Generator rule:** when emitting >1 FR answers with distinct prefixes (e.g. `"Lower="` / `"Upper="`), use `multipleTextBoxes`. When emitting >1 FR answers as rotating distractors with their own SEEs, use `multipleAnswers`.

-----

## 5. Variables (`qv` = `q.variables[i]`)

|Field |Type           |Notes                                                                                                                               |
|------|---------------|------------------------------------------------------------------------------------------------------------------------------------|
|`name`|string         |Required. UI lookup key (matched against existing `Variables[].Name`). Defaults to `"var"`.                                         |
|`type`|string         |Defaults to `"Set"`. Other valid: rarely anything else for our pipeline.                                                            |
|`set` |array of arrays|Rows = iterations, columns = derived columns. Each cell is a string (raw text or `@Expression[N]` ref). `SetMathML` is force-nulled.|

**Note:** `variables[N].id` is not read — writer assigns a fresh UUID if missing.

-----

## 6. Expressions (`q.expressions[i]`)

|Field   |Type       |Notes                                                                                                                                                       |
|--------|-----------|------------------------------------------------------------------------------------------------------------------------------------------------------------|
|`id`    |UUID string|Falls back to `generateUUID()` if missing/empty.                                                                                                            |
|`index` |int        |**Required for stable ordering.** Must match array position (0, 1, 2, …). Missing → server error “An item with the same key has already been added. Key: 0”.|
|`value` |string     |LaTeX-flavored value (e.g. `\frac{x}{2}`).                                                                                                                  |
|`mathml`|string     |Full `<math xmlns="...">...</math>` string. Both `value` AND `mathml` required — value alone fails silently.                                                |

-----

## 7. Visuals (`q.visuals[i]`)

|Field            |Type       |Notes                                                                                      |
|-----------------|-----------|-------------------------------------------------------------------------------------------|
|`graphId` OR `id`|UUID string|Goes to `Graphs[].Id`. Falls back to fresh UUID.                                           |
|`index`          |int        |Defaults to 0 if missing.                                                                  |
|`xml`            |string     |Graph XML. Minified (`>\s+<` → `><`). Also parsed to `Graphs[].Json` via `xmlToHawkesJson`.|

-----

## 8. Step-by-step sub-step (`sbs` = `qStep.stepByStep[i]`)

|Field                  |Type            |Notes                                                                   |
|-----------------------|----------------|------------------------------------------------------------------------|
|`sbsStep`              |int             |Order (1-indexed). Defaults to `idx + 1`.                               |
|`instruction` OR `text`|string          |Sub-step statement. (`instruction` wins; `text` is fallback for legacy.)|
|`answerType`           |string          |`"multipleChoice"` / `"mc"` or `"freeResponse"`. Defaults to MC.        |
|`answers`              |array of `qa`   |Same shape as main-step answers (see §3).                               |
|`frPattern`            |string          |Same as main step (§4). Default `"multipleAnswers"`.                    |
|`hint`                 |string OR object|Passed through verbatim (NOT split). Can be `null`.                     |
|`solution`             |string OR object|Passed through verbatim.                                                |
|`explainError`         |string OR object|Passed through verbatim.                                                |

**SBS sub-step caveat:** unlike the main step, hint/solution/explainError on SBS are **NOT** split into Header/Content by the writer — they’re written as-is. If you want them split, pre-split in the JSON.

-----

### `metadata.TextBoxSize` — allowed values

> **Requires HQ Writer v2.11.43+.** (v2.11.43 also has to send the matching TextBox
> preview dimensions — the editor derives the displayed size from them. See the
> Aug 3 entry in STANDARDS_LOG.md.) `TextBoxSize` is a **step-level field** in QB's
> model (a sibling of `Metadata`, as the SBS sub-step builders in the writer show),
> **not** a `Metadata` key. v2.11.39–v2.11.42 copied writer-input `metadata` into
> `pStep.Metadata`, so `metadata.TextBoxSize` landed where QB never reads it and the
> step field kept the editor default `Auto` — an authored size was silently dropped
> on every load. v2.11.43 mirrors it onto `pStep.TextBoxSize` in both payload paths.
> Authoring format is unchanged (`metadata.TextBoxSize`); on an older writer, set the
> dropdown by hand after loading.
>
> **And Collector v4.13+ to scrape it back.** v4.12 and earlier read only
> `Metadata.Tolerance` / `Metadata.DecimalAccuracy` and never the step's
> `TextBoxSize`, so a scraped question came back with no size at all and reverted to
> `Auto` on the next load. v4.13 captures it and emits `step.metadata.TextBoxSize`
> (skipping `Auto`, which carries no authoring intent). Both halves are needed — an
> old writer drops it on the way in, an old collector drops it on the way out.

`"Auto"` | `"Small"` | `"Medium"` | `"Large"` — the four options in the editor's
**Text Box Size** dropdown. **Per STEP**, not per text box (one control governs
every box in the step). `"Auto"` is the default and must not ship: pick the size
that fits the longest accepted answer across all iterations. `"Small"` is confirmed
for a short numeric answer (3.1.CQ6). See ANATOMY.md #10.

**Preview dimensions for each size** (Hawkes bulk-upload reference, 2026-08-12):

|Size    |`PreviewHeightPx`|`PreviewWidthPx`|
|--------|-----------------|----------------|
|Small   |30               |100             |
|Medium  |60               |200             |
|Large   |90               |300             |

`Small = 100 × 30` matches the value measured independently from a saved QB model
dump, which corroborates the other two rows. **Requires writer v2.11.45+** —
through v2.11.44 `TEXTBOX_SIZE_DIMS` held only `Small`, so an authored Medium or
Large saved the right step-level `TextBoxSize` but rendered at whatever size the
box had before. On an older writer, set Medium/Large by hand in the editor after
loading. See `SERVER_FIELD_REFERENCE.md` §1.

---

## 9. TextBox object (`tb` = `qa.textBoxes[i]`, v2.11.38+)

|Field            |Type  |Notes                                                                |
|-----------------|------|---------------------------------------------------------------------|
|`value` OR `text`|string|TextBox value. (`value` preferred.)                                  |
|`prefix`         |string|TextBox prefix.                                                      |
|`suffix`         |string|TextBox suffix.                                                      |
|`mathml`         |string|(v2.11.40+ only, not in v2.11.39) Override for auto-generated MathML.|

-----

## 10. UUID rule

ALL `id`-typed fields must be RFC 4122 v4 format (`xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx`).
Writer uses `generateUUID()` to fill missing ones at payload-build time, but for fields
the generator emits, use `uuid.uuid4()`. Required on:

- `q.questionId` (writer doesn’t read but server validates)
- `q.variables[N].id` (writer auto-fills if missing)
- `q.expressions[N].id` (writer auto-fills if missing)
- `q.visuals[N].graphId` or `.id` (writer auto-fills)

Made-up non-UUID strings → 400 Bad Request.

-----

## 11. Paragraph separator rule

For `qStep.hint`, `qStep.solution`, `qStep.explainError`:

Splitter regex: `/<br\s*\/?>\s*\n\s*<br\s*\/?>\s*\n/`

→ Required separator: `<br />\n<br />\n` (literal `\n` between tags).
→ Without `\n`, the regex won’t match, Header stays blank, whole text dumps into Content.

-----

## 12. MathML auto-generation (FR values)

`generateMathMLForFRValue(v)` rules:

1. Empty/null → returns `null` (no MathML emitted)
1. `\variable[NAME][COL]` → `<math…><mtext>@Variable.NAME[COL]</mtext></math>`
1. LaTeX comma-grouped number (e.g. `31{,}536{,}000`) → strips `{,}`, emits `<mn>digits</mn>`
1. Any other `\…` (non-`\variable`) → returns `null` (writer won’t generate; you must supply via `tb.mathml` if needed — v2.11.40+ only)
1. Bare number `-?\d+(\.\d+)?` → `<mn>…</mn>`
1. Single letter `[a-zA-Z]` → `<mi>…</mi>`
1. Anything else → `null`

**Generator implication:** for hypothesis-format FR values, equations, or anything not a pure var-ref / pure number / single letter, the writer will emit `MathML: null`. That’s fine for visual rendering but breaks server validation for some answer types. v2.11.40 added `tb.mathml` override — use it if generating for v2.11.40+.

-----

## 13. Metadata defaults (per main step) — what the writer FORCES if absent

After copying `qStep.metadata` into `pStep.Metadata`, writer applies these defaults:

```js
AnswersPerLine        : 1
MCAnswersPerLine      : 1
FRAnswersPerLine      : 1
Tolerance             : "0"        // STRING, not number
Separator             : ","
DecimalAccuracy       : "6"
EvaluateAs            : "CompareExpression"
Evaluation            : "Math"
RequireUnsimplifiedCheck      : true
ShuffleSetOfValues            : true
CaseSensitive                 : false
ShowPreviousStepAnswer        : false
CheckAdditionalUnsimplifiedForms      : false
CheckUnsimplifiedCoefficientInFraction: false
```

Override by setting `qStep.metadata = { Tolerance: "0.0005", DecimalAccuracy: "4", ... }`.

-----

## 14. Defensive sweeps (writer-level corrections)

Before final payload submission, writer’s `coerceTree` walks the WHOLE payload:

- `AnswersPerLine` / `MCAnswersPerLine` / `FRAnswersPerLine` — coerced to int (default 1 if NaN)
- `HasErrors` — force-set to `false` everywhere

Don’t worry about these from the generator side; the writer cleans up.

-----

## 15. Fields the writer DOES NOT read (doc-only / silently dropped)

- `tolerance` (per-FR-answer, lowercase) — use `qStep.metadata.Tolerance` instead
- `decimalAccuracy` (per-FR-answer, lowercase) — use `qStep.metadata.DecimalAccuracy`
- `field` (top-level discipline tag) — purely for Hala’s tracking spreadsheet
- `_collector`, `_editUrl` — Format A scraper artifacts; harmless if present
- SBS `text` is an ALIAS for `instruction` — pick one consistently

-----

## 16. Minimal-edit mode JSON shape (for clone-then-swap workflows)

```json
{
  "_writerMode": "minimalEdit",
  "name": "New Question Name",
  "variables": [
    { "name": "VAR", "set": [[...row1...], [...row2...]] }
  ]
}
```

Only `name` and `variables[*].name` + `variables[*].set` are read. Everything else
(answers, expressions, SBS, etc.) is preserved from the cloned base question.

-----

## 17. Schema summary (canonical Format B — nativeSynthesis)

```json
{
  "questionId": "uuid",
  "_writerMode": "nativeSynthesis",
  "name": "string",
  "difficulty": 1,
  "folder": "string (not read by writer; for Hala tracking)",
  "scenario": "string or null (not read by writer)",
  "questionHeader": "string",
  "variables": [
    { "name": "VAR", "type": "Set", "set": [["row1col1", "row1col2"], ...] }
  ],
  "expressions": [
    { "id": "uuid", "index": 0, "value": "\\frac{x}{2}", "mathml": "<math…>…</math>" }
  ],
  "visuals": [
    { "graphId": "uuid", "index": 0, "xml": "<graph>…</graph>" }
  ],
  "iterations": [],
  "steps": [
    {
      "questionStatement": "stem text with @Expression[N] / @Variable.VAR[X] refs",
      "answerType": "multipleChoice",
      "answers": [
        { "text": "answer body", "isCorrect": true, "credit": 100 },
        { "text": "...", "isCorrect": false, "explainError": "It appears you..." }
      ],
      "hint": "Header text<br />\n<br />\nContent paragraph 1.<br />\n<br />\nContent paragraph 2.",
      "solution": "Header<br />\n<br />\nBody…",
      "explainError": "GEE header<br />\n<br />\nGEE body…",
      "metadata": { "Tolerance": "0.0005", "DecimalAccuracy": "4" },
      "stepByStep": [
        {
          "sbsStep": 1,
          "instruction": "Sub-step prompt",
          "answerType": "freeResponse",
          "frPattern": "multipleTextBoxes",
          "answers": [
            { "value": "\\variable[Table][A]", "prefix": "lower =", "isCorrect": true },
            { "value": "\\variable[Table][B]", "prefix": "upper =", "isCorrect": true }
          ],
          "hint": null,
          "solution": null,
          "explainError": null
        }
      ],
      "stepByStepHeader": "Optional SBS-block header"
    }
  ]
}
```

-----

## 18. Generator validation checklist (what your tool should enforce)

1. `_writerMode` ∈ {`nativeSynthesis`, `multiStepMixed`, `minimalEdit`}
1. Every `id`-typed field is a valid UUID v4
1. Every `expressions[i].index === i`
1. Every expression has BOTH `value` AND `mathml`
1. Every `variables[i].type === "Set"` (unless explicit override)
1. `hint` / `solution` / `explainError` contain `<br />\n<br />\n` if they need a Header/Content split
1. FR `value` is a SINGLE token (pure var-ref / pure number / single letter), OR the generator supplies `tb.mathml` override (v2.11.40+)
1. Every FR step sets `metadata.TextBoxSize` to `Small` / `Medium` / `Large` — sized to the longest accepted answer across all iterations, **never `Auto`** (3.1.CQ6 review, Aug 2026)
1. No `Copy Data` button in `hint` / `solution` / `stepByStep` / any `explainError`
1. No `&bull;` pseudo-lists; no fixed `width` on a `data-table`; every `<code>` formula, cell range, superscript, subscript, en-dash, abbreviation and Roman numeral carries its spoken twin — `<span aria-hidden="true">…</span><span class="sr-only">…</span>`. **No `aria-label` in content** (retired 2026-08-13; hard ERROR). SVGs use `aria-labelledby` + `<title id>` + `<g aria-hidden>` + trailing `sr-only` div
1. `frPattern` is set explicitly per FR step (don’t rely on differing defaults across modes)
1. `iterations` array exists (even if empty) for forward compat
1. For multiStepMixed, `q.steps.length >= 2`; for nativeSynthesis, `q.steps.length === 1`
1. Iteration table (variables[N].set) has consistent column count across rows
1. Each MC step has exactly ONE answer with `isCorrect: true` (else falls through to `_unsupported` heuristic)