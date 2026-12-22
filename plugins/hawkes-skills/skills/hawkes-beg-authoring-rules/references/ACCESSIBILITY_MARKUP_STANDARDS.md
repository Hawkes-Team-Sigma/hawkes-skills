# Accessibility & Markup Standards (BINDING)

Source: accessibility/QA review of **BEG 3.1.CQ6** (Aug 2026), tested with **NVDA**.
Canonical location for these rules; `hawkes-qb-authoring`,
`hawkes-qb-method-blocks`, and `hawkes-other-technologies-widget` all point here.

Everything below applies to **question content and tutor content alike** --
`questionStatement`, `questionHeader`, `steps[].questionStatement`, answer text,
`hint`, `solution`, `stepByStep`, `explainError` -- and to any HTML the method-block
and Technology Instructions generators emit.

---

## 0. The house pattern (BINDING, supersedes `aria-label` — 2026-08-13)

Source: **"Question Builder Accessibility Support"** (Hawkes accessibility team,
archived at `_a11y_official/`) and the format reply of 2026-08-13. This section
outranks every `role="img"` + `aria-label` instruction later in this file.

**One pattern for everything except SVG:**

```html
<span aria-hidden="true">[visual version]</span><span class="sr-only">[spoken version]</span>
```

The visible glyphs are hidden from the accessibility tree; the spoken version is
**real text in the document**, which every reader speaks in every reading mode.
It applies to superscripts, subscripts, Roman numerals, en-dashes, abbreviated
words, and math expressions alike.

### 0b. The one carve-out: `aria-label` on an `<mrow>` INSIDE the MathML (Elite, 4.5.TB35, 2026-10-29)

`{}_{n}C_{r}` built in the Expression Builder is read "sub n C sub r"; the reader
must hear "n choose r". A twin cannot fix it (§0a: the visible half is built and
MathJax speaks it anyway). What does fix it is a label on the symbol INSIDE the
MathML, which MathJax's speech engine reads in place of the symbol:

```html
<math …><mrow aria-label="n choose r"><msub><mrow class="MJX-TeXAtom-ORD"></mrow><mrow class="MJX-TeXAtom-ORD"><mi>n</mi></mrow></msub><msub><mi>C</mi><mrow class="MJX-TeXAtom-ORD"><mi>r</mi></mrow></msub></mrow><mo>=</mo>…</math>
```

Spoken: "n choose r equals the fraction with numerator n factorial…" (checked with
speech-rule-engine 4.0.7, ClearSpeak and MathSpeak). A permutation is `n P r`;
`{}_{n}C_{n-1}` is `n choose n minus 1`. The retirement in §0 still stands for
`aria-label` on HTML elements; this is MathML, and only for a symbol the Builder
cannot make speakable. The Builder drops the label when the expression is opened,
so re-add it after any Builder edit. The validator ERRORS on an unlabelled
`nCr` / `nPr` (`counting-notation-spoken`). Confirm on the live page with NVDA
the first time a lesson uses it.

**Three forms (applied across BEG4 Chapters 4-5, 2026-10-29):**

| The symbol holds | Write | ClearSpeak says |
|---|---|---|
| letters or numbers (`{}_{n}C_{r}`, `{}_{70}C_{5}`) | `<mrow aria-label="70 choose 5">` around the two `<msub>` | "70 choose 5" |
| a `@Variable` value (`{}_{\variable[var][A]}C_{\variable[var][B]}`) | `<mmultiscripts><mi aria-label="choose">C</mi>POST<none/><mprescripts/>PRE<none/></mmultiscripts>`; a permutation keeps a plain `<mi>P</mi>` | "8 choose 3" / "8 P 3" |
| the TI-84 **command** typed between two numbers (`8 nCr 3`, 5.4.CQ7) | `<mrow aria-label="choose">` around it — **one structure per item, "choose"** (Elite, 4.6.RD1/RD2, 2026-11-10; was "n C r") | "8 choose 3" |

**Open, 2026-11-09 (Elite, 5.4.CQ7):** NVDA on the live page read 5.4.CQ7's
whole Solution formula as blank ("clickable, math"). That expression used the
`mmultiscripts` form on both rows. Its letters row now uses the `<mrow
aria-label="k choose x">` msub form, which NVDA reads correctly live (4.5.TB35,
Elite screenshot 2026-11-09); the value row keeps the variable form below. Elite
is retesting: if the value row is still silent, the variable form needs replacing.

Why the variable form differs: a `@Variable` is not known to be filled inside an
attribute (`hawkes-qb-authoring` § Iteration: it resolves in SVG text, not SVG attributes), so
the value stays a real `<mn>` and only the C carries a label. MathSpeak reads
it "Subscript 8 Baseline choose Subscript 3"; ClearSpeak, which is what the
reviewer heard ("sub n C sub r"), reads it right. Check one on the live page.

**A letter that names a group (Hala 2026-12-22, 3.2.CQ1 and 9.4.CQ1-CQ9).** A single upright capital from `\minorm{A}`
is spoken as a unit: A "amperes", B "bytes", C "Celsius"; other letters "normal D". Write
`<mi mathvariant="normal" aria-label="A">A</mi>` ("p sub A"). When the letter comes from a variable, write
`<mn>@Variable.VAR[AH]</mn>` ("SD sub cap A"): a variable is not known to be filled inside the label. The look is the
same. Guard rule `group-letter-spoken`. The Builder drops the label when the expression is opened, so re-add it.

| Category | Visual | sr-only text |
|---|---|---|
| Superscript, variable | `<var>n</var><sup>th</sup>` | `n superscript th` |
| Superscript, numeric | `4<sup>th</sup>` | `fourth` |
| Subscript | `<var>n</var><sub>1</sub>` | `n subscript 1` |
| Roman numeral | `Type I Error` | `Type one Error` |
| En-dash range | `&ndash;` | `to` |
| Abbreviation | `Mon` | `Monday` |
| Math / formula | `=STDEV.P` | `equals S T D E V dot P` |

**SVG is the only exception**, because it is an actual graphic:

```html
<svg role="img" aria-labelledby="[…]-name" aria-describedby="[…]-desc" viewBox="…">
  <title id="[…]-name">[SHORT TITLE — PLAIN TEXT ONLY]</title>
  <g aria-hidden="true">…paths, svgMath text…</g>
</svg>
<div id="[…]-desc" class="sr-only">[FULL DESCRIPTION — plain text or MathML]</div>
```

> **REVISED 2026-08-18 (Syam, answering the 2026-08-14 clarification).** The
> description is wired with **`aria-describedby`**, and `aria-labelledby` now
> names the **title only**. The previous house form —
> `aria-labelledby="descId titleId"`, two ids, no `aria-describedby` — is
> retired. **927 figures across 70 files are still on the old shape**; see the
> migration note below before touching any of them.

**Which slot takes maths — this is the rule that was in dispute for four days:**

| Slot | Maths allowed? | Form |
|---|---|---|
| `<title>` | **No.** Plain text only. | Words, or simple notation with `^`: `7x^3 + 5x + 3` |
| sr-only description | **Yes**, or plain text — either is fine | It sits *outside* the `<svg>`, so MathML is valid there |
| visible text inside `<svg>` | Never a bare `<math>` | words: `<text>`/`<tspan>`; numbers: `<foreignObject>` → `<div>` → `<math>` (Elite; the default since 2026-12-03, FIGURE_STANDARD §5a) |

The CQ3 note ("plain text only") and the CQ4/5/6 note ("format the maths as Math
expressions") were never in conflict — the first governs the **title**, the second
the **description**. And the reason the description moved out of the `<svg>` in
the first place is the `mean (z = )` defect: MathML inside an `<svg>` renders
nothing without a `<foreignObject>` wrapper. Outside it, in the div, it is fine.

**Ids must be unique per figure**, using the house convention
`[PRODUCT][SUBTYPE][LESSON][SCREEN]` plus `-name` / `-desc`. This matters more
than it looks: `aria-describedby` resolves to the **first matching id in the
document**, so a duplicate means one figure silently narrates another's
description. Audited 2026-08-18 — **108 distinct title ids across 927 figures, 58
of them reused in more than one file** (`ch6Title3` appears in 37). No live
collision today, because one question renders at a time; it is one shared page
away from being one.

---

## 0a. WHY the twin, and not MathML — measured on the live page, 2026-08-30
## (BINDING. This is the mechanism behind §0; read it before proposing MathML.)

> **Corollary, 2026-09-23 (Elite, 3.3.TB8): wrapping built maths in
> `aria-hidden` does NOT silence it.** The twin pattern assumes the visible half
> leaves the accessibility tree. For rendered MathML it does not reliably do so:
> MathJax attaches its own speech string to the expression (the `mjx-speech`
> `role="img"` node above), and a reader can announce that string even with
> `aria-hidden="true"` on an ancestor span. 3.3.TB8 shipped
> `<span aria-hidden="true">@Expression[8]</span><span class="sr-only">equals
> SUBTOTAL of one hundred two comma A2 to A53</span>` — a correct-looking twin
> — and Elite still heard *"A2 colon A53"*.
>
> **So a twin can only fix a string that is NOT built.** If the hostile glyph
> is inside an expression, the glyph has to leave the expression; see the
> variable-or-not table in `hawkes-beg-authoring-rules` §2. This is the same
> lesson as the 5.2.CQ9 aria-label finding, one layer down: ARIA does not
> decide what a reader says about maths, MathJax does.

§0 says "real text… which every reader speaks in every reading mode". Here is
what happens when you ignore it, captured from the DOM of a live BEG 6.4.CQ4:

```html
<mjx-math class="NCM-N" aria-hidden="true">
  <mjx-mn data-semantic-speech-none="number minus 2 period 5"> … </mjx-mn>
</mjx-math>
<mjx-assistive-mml aria-hidden="true"> … </mjx-assistive-mml>
<mjx-speech aria-label="number minus 2 period 5, math" role="img"></mjx-speech>
```

**MathJax generates its own speech string and attaches it as an `aria-label` on
an element with `role="img"`.** The screen reader never sees our MathML — it
reads MathJax's precomputed sentence. So `<mn>−2.5</mn>` is announced as
*"number minus 2 period 5"*, and every `<math>` we place in content becomes the
exact `aria-label`-on-`role="img"` shape §0 retired.

Three consequences, all HARD:

1. **NEVER put `<math>` in a lookup-table cell (`<th>` / `<td>`).** Not
   `<mn>−3.4</mn>`, not the `<mo>&#x2212;</mo><mn>3.4</mn>` lift, not braces.
   All three were tried on 6.4.CQ4 and all three speak "minus … period".
   A negative row label is `<span aria-hidden="true">&#8722;3.4</span><span
   class="sr-only">negative 3.4</span>` — the §0 twin, nothing else.
2. **NEVER put `<math>` in a highlight announcement.** MathJax double-announces
   it: once inline, once as its own speech string. 6.3.CQ3–CQ6 (Elite-approved)
   were always plain text; 18 files carrying MathML were converted 2026-08-30.
   The announcement is prose, spoken once — plain digits, `&#8722;` for the sign.
3. **A bare `&#8722;` in PLAIN text is silent by default.** NVDA speaks symbols
   by punctuation level, and at the default level the minus is suppressed — a
   screen-reader student hears "3.4" for the row that reads −3.4 and looks up
   the wrong value. This is a *reader setting*, so no markup fixes it; only the
   spoken half of the twin does. Verified with real NVDA, 2026-08-30.

**MathML is still correct where §0 already allows it** — inside the Expression
Builder for displayed mathematics, and in an sr-only SVG description. The ban is
on hand-written `<math>` in table cells and announcements.

> ### SCOPE: LOOKUP tables, not DATA tables (RESOLVED 2026-09-03)
>
> Consequence 1 says "lookup-table cell", and that word is load-bearing. It was
> never spelled out, and the omission cost four questions:
> 5.3.TB7-10 / 11-12 / 13-14 / 15-16 were each reviewed with *"the values in the
> table should also be formatted in Math"* and one of them was actually rewritten
> that way before the conflict surfaced.
>
> | | what it is | rule |
> |---|---|---|
> | **Lookup table** | the student reads a published constant FROM it — standard normal, t, chi-square, a Table F Poisson excerpt | **§0a.** No `<math>` in `<th>` **or** `<td>`. Cells are plain text; a sign or operator that must be spoken takes the §0 twin. |
> | **Data table** | question data the student computes WITH — populations, measured counts, a given probability distribution | **§4.** Every numeric `<td>` holds Expression Builder MathML. |
>
> An excerpt is still a lookup table. Five rows of Table F is the same kind of
> object as the 690-cell z-table — the student reads a value out of it — so the
> row count does not move it into the §4 column.
>
> **This is why the two rules never actually conflicted**, and why
> `validate_format_b.py` used to split them by TAG (`<th>` banned, `<td>`
> required), which satisfies neither. `MATH_IN_CELL` now covers `<td>` and is
> gated on `REFERENCE_TABLE`; `RULES.json` carries the scope in the
> `no-math-in-table-cell` statement. Change it in all four places or not at all:
> this file, `SKILL.md` §4, `EXPRESSION_BUILDER_RULE.md`, and the validator.
>
> **A reviewer asking for Math in a lookup table is asking for the retired
> shape.** Answer with the measurement in this section rather than implementing
> it — and note that a lookup table whose header already carries MathML (such as
> a `P(X = x)` column head) is itself the defect: consistency means converting
> *that* to a twin, not converting the numbers to MathML.

### The same mechanism explains the negative-number defect (6.4.CQ5, 2026-08-30)

Because MathJax writes the speech string, a sign **inside** a number token is
spelled out with the digits. 6.4.CQ5 was in the state every rule called correct —
U+2212 stored, `<mn>` not `<mtext>`, both references braced — and Elite still
reported *"read as 'minus 1 period 5 5' instead of 'negative 1 point 55'"*.

| form | what MathJax says |
|---|---|
| `<mtext>@Variable.V[E]</mtext>` | "minus 1 period 5 5" |
| `<mn>−1.55</mn>` (U+2212 **inside** the token) | "minus 1 period 5 5" |
| `<mo>&#x2212;</mo><mn>1.55</mn>` (the **lift**) | "negative 1 point 55" |

**The lift is the fix, not an alternative to U+2212.** SKILL.md's
"real MINUS SIGN" item was corrected the same day. It needs a column that is
negative in *every* iteration. A mixed-sign column (2026-11-12, Elite 6.2.CQ4)
takes a **sign column**: `<mrow><mo>@Variable.V[S]</mo><mn>@Variable.V[M]</mn></mrow>`,
S = U+2212 or empty, M = the magnitude. MathJax 3.2.2: "negative 0.50" / "1.40";
NVDA in QB not yet confirmed. See SKILL.md §4c.

| form | what MathJax says |
|---|---|
| `<mrow><mo>@Variable.V[S]</mo><mn>@Variable.V[M]</mn></mrow>`, S = U+2212 | "negative 0.50" |
| same, S empty | "1.40" (the empty `<mo>` is silent) |

### "Clickable math" — when MathJax offers exploration, and when it should not
### (author, 2026-08-31)

NVDA prefixes an expression with *"clickable math"* when MathJax has made it
explorable — arrow keys walk its sub-terms. That is right for a formula and
wrong for a bare value: `z = −1.55` is one fact, not something to explore.

MathJax decides from STRUCTURE. Two sibling tokens are structure; one braced
ORD group is not:

| stored MathML | announced |
|---|---|
| `<mo>−</mo><mn>@Variable.V[V]</mn>` (hand-written) | "clickable math, negative one point five five" |
| QB's braced ORD group with `<mstyle><mtext>` | "negative one point five five" |

**The fix is to store what QB generates**, and the way to get that exactly is to
retype the expression in the Builder, click OK, save, and scrape — not to
reconstruct MathJax's output by hand. Nine expressions in Chapter 6 were
normalised this way on 2026-08-31 and are byte-identical to QB's own.

**Leave longer formulas alone.** `x = μ + zσ = 250 + (−1.55)(12) ≈ 231.4` is
genuinely compound and *should* be explorable. The defect is only a bare value
announcing as if it had parts.

### R-style names split after the LEADING LETTER (Elite, 6.4.CQ6, 2026-08-30)

The existing split rule targets the *tail* — before `pdf` / `cdf` / `dist` /
`Norm`, so `normalcdf` becomes `<mi>normal</mi><mi>cdf</mi>`. R and Python name
their distribution functions the other way round, with a one-letter prefix, and
that family needs the split at the **front**:

> *"Functions such as qnorm, dbinom, ppois, and dpois are not being read
> correctly by screen readers. They should be read clearly as 'q norm',
> 'd binom', 'p pois', and 'd pois.' Please review similar functions and update
> their formatting to ensure they are read clearly and consistently."*

| prefix | means | examples |
|---|---|---|
| `d` | density / mass | `dnorm`, `dbinom`, `dpois`, `dgeom` |
| `p` | cumulative | `pnorm`, `pbinom`, `ppois` |
| `q` | quantile / inverse | `qnorm`, `qbinom`, `qpois` |
| `r` | random draw | `rnorm`, `rbinom` |

**In the Builder:** `\text{q}\text{norm}` → `<mi>q</mi><mi>norm</mi>`. Adjacent
multi-character `<mi>` carry no lspace, so the split is rendering-neutral.

**In a card header,** which is plain text and cannot enter the Builder, the §0
twin: `<span aria-hidden="true">qnorm</span><span class="sr-only">q norm</span>`.

**Both halves, or the fix is half-applied** — that was Elite's 6.3.CQ4 finding
("not applied to all the areas where these type of functions are used"). Chapter
6 had it exactly that way on 2026-08-30: the 6.3 files carried the header twin
and *not* the Builder split; the 6.4 files carried neither.

**Checked since 2026-11-06.** Chapter 5 shipped 16 R card headers with the bare
name ("R &middot; dbinom") two months after this rule; Elite flagged four
(5.2.CQ10, 5.3.RD2, RD3, 5.4.CQ7). `check_r_header_spoken` now WARNs on a bare
d/p/q/r name in an R header. A function name inside a "1 - function(...)"
formula rides in the formula's own expression as an `aria-label`; see
EXPRESSION_BUILDER_RULE.md, "A technology formula is ONE expression".

### Ordinals: out of the Builder, but they still take the twin

The Expression Builder rule exempts ordinals — `35<sup>th</sup>` stays HTML. That
exemption is about the *Builder*, not about accessibility: the §0 table above
still applies, so an ordinal in a variable cell or in prose carries the spoken
half. Elite reported this on 6.4.CQ5, where `5th` / `95th` were bare text in the
variable columns feeding the stem.

```html
<span aria-hidden="true">5<sup>th</sup></span><span class="sr-only">fifth</span>
```

Elite's note offered `^{\text{th}}` in the Builder as the first option; the house
rule takes the second, because ordinals are the documented Builder exception.

### Tested dead end — do not retry `aria-describedby` on a `<table>`

Elite's 2026-08-26 order (table information → caption → highlighted values →
Row 1) has exactly one legal home, the leading `<thead>` row. The obvious
alternative was tried and **fails**: `aria-describedby` on the `<table>`,
pointing at an sr-only div after `</table>`. NVDA reads it **after the entire
grid** — "the bottom of the table", the position Elite named as wrong. Tested on
6.4.CQ4 with real NVDA, 2026-08-30. The candidate build was deleted.

Order confirmed working, same test, with the leading `<thead>` row in place:

```
Standard normal distribution table — cumulative area to the left of z   <- .ztcap
Rows are the z-score to one decimal place, columns are the hundredths   <- <caption>
  digit, and each cell is the cumulative area to the left of that z-score.
The highlighted row is z = 2.0 and the highlighted column is .05.       <- thead row
  Their intersection, 0.9798, is the cumulative area to use.
z .00 .01 .02 …                                                          <- Row 1
```

### The `<caption>` carries STRUCTURE, never the title again

The visible `.ztcap` title sits outside the scroll container and the `<caption>`
sits inside it, so both are announced. When they hold the same sentence the
reader hears it twice. The `<caption>` therefore carries what the title does not
— how to read the grid:

> Rows are the `<var>z</var>`-score to one decimal place, columns are the
> hundredths digit, and each cell is the cumulative area to the left of that
> `<var>z</var>`-score.

This is the wording put to Elite on 2026-08-25 and never answered; implemented
and NVDA-verified 2026-08-30. It is the §4 caption/summary rule — *don't repeat,
add* — applied to the same pair.

### Test instruments: real NVDA only

**A browser extension is not a screen reader.** An "NVDA WEB READER" extension
walks the DOM and reads text nodes, so it does **not** honour `aria-hidden` — it
reads both halves of every twin and reports a correct twin as a defect. Two
hours were spent on 6.4.CQ4 chasing a doubling that only the extension produced.

- Verify with **real NVDA**. It runs portable: download the installer from
  nvaccess.org, run it, choose **Create portable copy** — no install, no admin.
  Speech Viewer is under Tools in the NVDA menu (`Insert`+`N`).
- **Narrator is not a substitute for math**; its MathML handling differs and
  Elite tests on NVDA.
- The zero-install check for wiring is **DevTools → Accessibility pane →
  Computed Properties → Name** on the element. That is the browser computing
  what a real reader receives, and it outranks anything an extension says.
- NVDA cannot read MathML at all without **MathCAT** (MathPlayer is
  discontinued); it is built in from NVDA 2026.1. Without it, MathML falls back
  to characters. One more reason content does not rely on it.

**The id format, read from the source document 2026-08-18** (`SVG Alt Text.html`
in `$/Hawkes/ContentTools/DEV/Documents/Best Practices/SVG Best Practices`):

> The suggested format for the id value is **[Product ID][Lesson EXE][Screen]
> [Figure number]**. So for a image in the calculus lesson REPER learn 2 my id
> value would look like `id="CLCreperlearn2figure1"`.

Two traps in applying it to a question bank:

- **The doc wrote this for `<img aria-describedby>`, not for SVG.** In that
  document an SVG carries **no id at all** — its description sits in a `<desc>`
  inside the `<svg>`. Extending the convention to SVGs is the 2026-08-18 ruling,
  not something the doc already covers.
- **A QB question has no "Screen" and no "Lesson EXE".** Syam's worked example
  substitutes the question code and drops the figure number:
  `BEG4e2pt3ptCQ1` = `BEG4e` + `2pt3pt` + `CQ1`. That is safe only because 2.3.CQ1
  renders **one** figure per iteration. **6.2.CQ2 renders four.** Always emit the
  figure number — `BEG4e6pt2ptCQ2figure1`…`figure4` — or the ids collide inside a
  single render, which is precisely the failure `aria-describedby` invites.

Full reading of all eight files, and where the bank diverges:
`BEG_4e_SVG_Best_Practices_TFS_findings_2026-08-18.md`.

**Caveat from Syam, confirmed: its Title and Description section still shows
`<desc>` inside the SVG, which is the part that changed.** 108 figures in the bank
are still on that form.

#### STAT-specific rules from the same folder — none of these have reached the bank

Measured 2026-08-18 across 1,093 SVGs:

| Rule (`STAT Specific SVG Use Cases.html`) | Bank |
|---|---|
| `class="fontLarge bold"` on the graph-title `<text>` | 0 |
| Bar graphs: **no gridlines, exact value printed on top of each bar** | not applied |
| Legend top-right inside the SVG, or below if it will not fit | — |
| Source line as `<p class="source">` below the SVG, links `target="_blank"`, Chicago style | 0 |
| House `onePip`…`sixPip` `<defs>` for dice | 0 of 10 die figures |
| `<figure>` / `<figcaption>` wrapper around every SVG | 4 of 1,093 |

The dice templates are worth knowing about before drawing another one — a shared
rounded-square path plus pip circles, colour applied by reference, in
`STAT Specific SVG Use Cases.html`.

**Description phrasing has its own house reference**, not in this repo:
`G: > Shared Documents > Accessibility > Image Description > Larrys Speakeasy`.
Pull it before deciding whether the QML component's generated descriptions pass.

**Five tips for descriptions** (same doc): count the elements; state horizontal and
vertical relationships; use ordinal lists; when a figure repeats on a screen refer
back to its Figure Number and describe only the change; and **put highlighted
elements last**. That last one contradicts the current Chapter 6 descriptions,
which open with the shaded region — unresolved, and it touches every shaded figure.

### Why not `aria-label`

`aria-label` is **retired for content markup**. It is not a persistence problem —
QB stores `role` and `aria-*` verbatim (verified 2026-08-12; section 1a). The
reasons are:

- `role="img"` announces the element as a picture, which is wrong for a math
  expression, and makes its children presentational so the student can no longer
  arrow through the string character by character.
- Long labels full of "open parenthesis"/"comma" are easy to mistype or truncate,
  and some reader/browser pairs do not speak them in full.
- It would be the only category not matching the official pattern.

This is the same *outcome* argument section 4a already makes about highlighted
table cells: a label on the element did not produce the announcement when Elite
tested 5.2.CQ9 on 2026-08-06; real text in the same field does.

### Two caveats before you rely on it

1. **`.sr-only` must be defined in the rendering context.** If the platform CSS
   does not carry the class, the "spoken" text renders **visibly** next to the
   glyphs. Verify in the student preview on the first question of any new surface
   (question body, tutor field, generated card, Technology Instructions widget)
   before building at volume.
2. **A mathematical string still goes through the Expression Builder** (section
   1a). The sr-only pattern is for glyphs, abbreviations, and technology command
   strings that must stay verbatim — it does not replace MathML for maths.

### Interactive controls are out of scope

`aria-label` on a **button, link, or form control** is correct and stays. The
official document addresses content markup only. `QB-source/index.html` (the
writer library UI) is untouched by this rule.

---

## 1. Screen readers must hear the math, not the glyphs

Symbol announcement depends on the screen reader's punctuation/symbol verbosity
level and on the TTS voice, and most students never change the defaults. At NVDA's
default settings a combining bar over `x` is simply not spoken (so `x` with a bar
and a plain `x` sound identical), `*` comes out "star", `A1:A4` comes out "A1 colon
A4", `/` comes out "slash", and parentheses are commonly skipped entirely -- so a
student on a screen reader hears a formula that is ambiguous at best and
unparseable at worst. **We do not get to assume a tuned configuration**, which is
why the markup, not the reader's settings, has to carry the meaning.

> **SUPERSEDED Aug 13 2026 — read section 0 first.** The `role="img"` +
> `aria-label` shape described in the rest of this section is **retired for
> content markup**. The house pattern is now
> `<span aria-hidden="true">…</span><span class="sr-only">…</span>`, per the
> official "Question Builder Accessibility Support" document. What survives from
> this section is the **wording** — the symbol-to-spoken-word lookup below is
> still the standard, it now goes in the sr-only span instead of an attribute.
> The historical notes are kept because they document what was tested and when.

> **CORRECTED Aug 12 2026 -- read section 1a first.** This banner used to say the
> ARIA pattern below was superseded for QB-saved content because QB's content
> filter strips `role` and `aria-*` on save. **It does not.** QB stores them
> verbatim -- verified 2026-08-12 by typing an `aria-label` into a Solution,
> saving, and scraping it back intact. `BEG_4e_3_2_CQ1_elite.json` holds 128
> `role="img"` + 128 `aria-label` in its Solution and is Elite-approved. The
> pattern below, and the per-symbol pattern for generated cards, are available and
> approved.
>
> What has **not** changed: a **mathematical string** still goes through the
> Expression Builder (section 1a) and a **highlighted table value** is still
> announced with real text (section 4a). The reason is not stripping -- it is that
> ARIA alone did not produce the announcement when Elite tested it (2026-08-06).
> Read 1a before applying this section to maths.

### The primary rule -- one spoken version per formula

Give **the whole formula/expression one sr-only twin that spells it out in words**
and leave the visible string exactly as it is, hidden from the reader:

```html
<span aria-hidden="true"><code>=1-NORM.S.DIST(1.25,TRUE)</code></span><span class="sr-only">equals 1 minus NORM dot S dot DIST, open parenthesis, 1.25, comma, TRUE, close parenthesis</span>
```

```html
<span aria-hidden="true"><code>=AVERAGE(A1:A4)</code></span><span class="sr-only">equals AVERAGE, open parenthesis, A1 to A4, close parenthesis</span>
```

Two constraints, both binding:

- **The spoken version must be complete enough to retype from.** Spell every
  character the student must type, punctuation included -- not a paraphrase, not
  "the Excel formula for the mean."
- **Never wrap a long block.** One formula, one command, one cell range per pair.
  If a step contains prose *and* a formula, pair only the formula.

If a string is short enough that the visible text can simply *be* the words
(see "In running prose"), that is the better fix -- no twin needed.

Do this for every technology step that shows a command, formula, cell range, or
menu path with symbols in it -- Excel, R, Desmos, Minitab, SPSS, JMP, Rguroo,
Hawkes, TI-84 keystrokes.

**It is the string that matters, not the tag.** Most shipped generators wrap
formulas in a styled `<span>` (`class="mono"`, `class="kbd"`,
`style="font-family:Consolas,monospace"`) rather than `<code>`. Those need the same
treatment -- and preferably should be normalized to `<code>` so the pre-delivery
grep can find them.

### Symbol -> spoken word lookup

Use these words in the sr-only span (and, in prose, prefer the word outright):

| Symbol | Say | Notes |
|---|---|---|
| `x` with a bar | **x bar** | never leave bare; also `p` with a hat -> "p hat", `y` with a bar -> "y bar" |
| `s` / the Greek sigma | **s** / **sigma** | spell Greek letters by name |
| the Greek mu | **mu** | |
| `:` in a cell range (`A1:A4`) | **A1 to A4** | "colon" is wrong; the range is spoken as a range |
| `/` | **divided by** | only when it is division; a menu path `Analyze / Descriptives` is "then" |
| `*` | **times** | never "star" or "asterisk" |
| `^` | **to the power of** | |
| `(` `)` | **open parenthesis** / **close parenthesis** | commonly skipped at default verbosity -- voice them |
| `,` inside a function call | **comma** | keeps arguments separated audibly |
| `-` | **minus** | when arithmetic; "hyphen"/"dash" otherwise |
| `=` (leading, Excel) | **equals** | |
| the approx-equal sign | **approximately equal to** | |
| the <= / >= signs | **less than or equal to** / **greater than or equal to** | |
| `>` in a menu path (`Transform > Compute`) | **then** | e.g. "Transform then Compute Variable" |
| the capital Greek sigma | **the sum of** | |
| the radical sign | **the square root of** | |

### APPROVED: per-symbol labelling for generated cards (Aug 3 2026)

**Signed off** after accessibility testing of BEG 3.1.CQ6 and 3.1.CQ7. The pattern
below is the house standard for Technology Instructions and any generated card.

**QB stores the labels.** A caveat here used to claim the content filter strips
`role` and `aria-*` on save, citing "48 labels in, 0 stored". That citation is not
reproducible and the claim is withdrawn (2026-08-12): an `aria-label` typed into a
Solution, saved, and scraped back came back intact, and
`BEG_4e_3_2_CQ1_elite.json` carries 128 `role="img"` + 128 `aria-label` in
`Steps[*].Solution.Content` -- Elite-approved. Nothing has to be re-applied on
load, editing in QB does not lose the labels, and the engineering ask to allowlist
`role`/`aria-*` is moot.

What ARIA on its own does **not** do is make a highlighted value announce as
highlighted, or read a formula the way MathJax reads an expression. Section 1a.

### Generated cards: label per symbol (APPROVED)

The whole-formula rule above is for **hand-authored** content. A generated
Technology Instructions card cannot use it: its formula strings carry
`@Expression[N]` refs that QB substitutes at render, and putting a ref inside an
`aria-label` risks the reader announcing "at Expression 7" (attribute-level
substitution is unconfirmed). Generated cards therefore label the **static glyphs**
and leave the **dynamic values** in normal text.

**This shape now has a precedent.** The 3.1.CQ6 review flagged the Technology
Instructions without supplying a corrected version, so for a while there was no
approved pattern to match. There is one now: `BEG_4e_3_2_CQ1_elite.json` ships 128
per-symbol `role="img"` + `aria-label` pairs in its Solution, stored by QB and
approved by Elite. Implementation and rationale:
`hawkes-qb-method-blocks/scripts/a11y.py` and that skill's SKILL.md.

### In running prose

When the symbol sits in a sentence rather than a code block, prefer **writing the
word** ("divide by n minus 1") over marking up a glyph. Reserve the twin-span
pattern for strings that must stay verbatim because the student retypes them into
a tool.

### Single symbols that must stay visual

Pair the glyph alone:

```html
<span aria-hidden="true">x&#772;</span><span class="sr-only">x bar</span>
```

### Roman numerals

How `I`, `V`, `X`, `III` are spoken is up to the TTS voice, not the screen reader
-- typically as letters ("eye", "vee", "ex") or letter-by-letter, and it is not
consistent between voices. Any Roman numeral used as a **label** (option
numbering, figure/step markers, table row labels) therefore gets explicit
alternate text -- and the official document is explicit that the spoken form is
the **number word in place**, not "Roman numeral three":

```html
<span aria-hidden="true">Type I Error</span><span class="sr-only">Type one Error</span>
<span aria-hidden="true">Quadrant IV</span><span class="sr-only">Quadrant four</span>
<span aria-hidden="true">Part I</span><span class="sr-only">Part one</span>
```

Pair the numeral together with the word it qualifies, as above, rather than the
numeral alone -- it reads as a phrase instead of an interruption.

**`<ol type="I">` is not a substitute.** CSS/HTML-generated list markers are
generally *not* announced by NVDA and vary by browser, so switching to it removes
the numeral from the student's hearing rather than fixing it. Use it only when the
numeral is decorative and the item is never referred to by number; whenever the
question text says "option II," label the numeral.

---

## 1a. Expression Builder, not ARIA -- the durable fix (Elite-approved 2026-08-09)

Source: the accessibility re-review of **BEG 4e 5.2.CQ9** (Aug 2026), after the
ARIA remediation from section 1 was applied and the defect came back. Elite
approved the replacement -- Expression Builder plus `<mark>` -- on 2026-08-09.

**Do not remediate a screen-reader defect on a mathematical string with ARIA
alone: it does not achieve the announcement.** 5.2.CQ9 carried 24 `role`/`aria-*`
attributes on `(`, `)`, `=`, `-`, and the `&rsaquo;` menu separators. Elite tested
it **with those 24 labels in place** and reported (2026-08-06) that *"the
highlighted value is still not being announced as highlighted by the screen
reader"*, then asked for the maths to go consistently through the Expression
Builder. The repo looked correct, the validator showed green, and the reviewer
still heard the raw glyphs -- **with the labels present**. The labels were stored;
they simply did not do the job.

> **Correction, 2026-08-12.** This section previously blamed QB's content filter
> ("48 `role`/`aria-*` in, 0 stored"). That is false: the citation is not
> reproducible and appears to have been an inference written up as a measurement.
> QB stores `role`/`aria-*` verbatim -- verified by saving an `aria-label` into a
> Solution and scraping it back intact, and by `BEG_4e_3_2_CQ1_elite.json`, which
> holds 128 of each. The rule below is unchanged; only its reason is.

### The rule

**Every mathematical string in question or tutor content goes through the
Expression Builder** -- `expressions[]` with BOTH `value` (LaTeX) and `mathml`,
referenced as `@Expression[N]`. Not just the numbers: the whole command, formula,
or function call, function name and punctuation included.

```jsonc
// 5.2.CQ9, Excel card. Was: <code>=BINOM.DIST(@Expression[8], ...)</code>
// with three aria-labels that did not make it announce. Now one ref, spoken by
// MathJax.
{ "index": 24,
  "value": "=\\text{BINOM.DIST}\\left(\\variable[V][J],\\variable[V][A],\\variable[V][C],\\text{TRUE}\\right)",
  "mathml": "<math xmlns=\"http://www.w3.org/1998/Math/MathML\"><mo>=</mo><mi>BINOM.DIST</mi><mo stretchy=\"false\">(</mo><mtext>@Variable.V[J]</mtext><mo>,</mo>…</math>" }
```

**Why this works where a hand-written label did not.** The platform renders
expressions through MathJax, whose `a11y/speech` component generates a speech
string per expression and injects it as an `aria-label` **in the browser at render
time** -- a complete reading of the whole expression, on every iteration, with no
author judgement and no per-symbol fragmentation in it. This is also why the
reviewer consistently reports that "the mathematical content is read correctly
while the plain text is not": the math went through a pipeline that speaks it, and
the plain text did not.

- Function names are `<mi>`, operators and punctuation `<mo>`, numbers `<mn>`,
  variable refs `<mtext>@Variable.NAME[COL]</mtext>`.
- **Mixed is worse than either.** A card whose values are refs and whose function
  names are plain text is the exact defect 5.2.CQ9 was failed for. If one string
  in a Technology Instructions card goes through the Builder, they all do.
- **Menu paths are not math.** `&rsaquo;` / `&rarr;` / `>` between menu items get
  the word: `Transform then Compute Variable`. Section 1's prose rule, applied
  literally -- no glyph, so no label needed.
- `scripts/a11y.py` in `hawkes-qb-method-blocks` emits the per-symbol ARIA
  pattern. QB stores what it emits, and that pattern is approved for generated
  cards (precedent: `BEG_4e_3_2_CQ1_elite.json`, 128 labels). On a **mathematical
  string** in QB content it is not the first move: the Expression Builder is, and
  ARIA there is at most an addition to it.

**ARIA is an available tool in this bank** -- QB stores it, and the earlier ask to
engineering to allowlist `role`/`aria-*` is moot. It is simply not *sufficient* for
the case this section covers: a mathematical string goes through the Expression
Builder, and a highlighted value is announced in real text (section 4a).

### 1c. The collector flattens the Header/Body divider (Aug 10 2026)

The divider is `<br />\n<br />\n`, **with the newlines**. The QB Collector joins
QB's Header and Body regions with the flat `<br /><br />` instead, so the sentinel
is gone and the HQ Writer splits at the next surviving one further down. The
header then swallows everything above it. Every scraped question is suspect.

Measured on BEG 4e 5.2, comparing a scraped question against 5.2.CQ9 (authored in
the repo, never scraped): CQ9 has a flat break after "…for the following
information." and a **divider** after the scenario; CQ7 has flat breaks in both
places, so the writer split after the centred equation instead — pulling the
reasoning and the equation into the Header.

**Only one case is safely automatable.**

- **Orphan (deterministic, auto-fix).** The header ends on a bare word and the
  body continues in lower case — `…show up.<br /><br />The` | `airline&#39;s
  scheduler claims…`. A sentence was cut in half. Rejoin it; the true divider is
  the next one down.
- **Flattened join (REPORT, never auto-fix).** A header with two or more flat
  breaks is *indistinguishable from a correct one*. 5.2.CQ7 steps[1] (restatement
  / scenario / the scheduler's claim) and 5.2.RD2 (restatement / scenario / the
  table reference) are both CORRECT and both have two flat breaks. Promoting the
  last break would push the claim — and RD2's table, which §4 requires in the
  Header — into the body. Judge it by what the Header *contains*: restatement plus
  scenario is right; restatement plus scenario plus **reasoning or working** means
  the join was flattened.
- **`<br />&nbsp;` immediately before a divider marks an authored header end.**
  Leave that field alone.

`scripts/qb_transform.py --divider` implements exactly this: it repairs orphans
and reports the rest as `REVIEW-divider`.

### The validator enforces this (Aug 10 2026)

`validate_format_b.py` used to enforce the **opposite** rule, and that is how
5.2.CQ9 reached a reviewer green. Its `CODE_BLOCK` pattern carried
`(?![^>]*aria-label)` plus an `if "aria-label" in inner: continue`, so an
`aria-label` **suppressed** the formula check. Measured on the pre-SME 5.2.CQ7:

| file | `role`/`aria-*` attrs | old validator | patched |
|---|---|---|---|
| pre-SME 5.2.CQ7 (ARIA-remediated) | 48 | 1 error, 0 formula warnings | 49 errors |
| synced 5.2.CQ7 (Expression Builder) | 0 | 0 errors, 11 warnings | 0 errors, 11 warnings |

The ARIA-remediated file passed and the correct file was flagged. Now:

1. **`role=` / `aria-*` in Format B content is a WARNING** pointing at the
   Expression Builder. It was an ERROR from Aug 10 on the grounds that the save
   discarded it; that was corrected on 2026-08-12 — QB stores it, so the finding
   is a note about *sufficiency* (ARIA did not make 5.2.CQ9's value announce,
   2026-08-06), not about persistence. `aria-describedby` on an `<img>` is QB's own
   long-description feature and is exempt. (This validator only reads question
   JSON; s1b's ARIA rule for directly-served artefacts is untouched.)
2. **A `<code>` formula with screen-reader-hostile symbols as literal text is a
   WARNING** pointing at the Expression Builder, not at `aria-label`.
3. **MIXED PIPELINE is an ERROR** — some formulas in a card as `@Expression[N]`
   and others as literal text is precisely what 5.2.CQ9 was failed for, and
   nothing caught it before.

**Sweep the bank when adopting this.** In BEG4 Chapter 5 alone, 11 of 48 files
flip, and 5.3.RD1, 5.3.RD2 and 5.3.RD3 went from a **clean 0-error validation** to
92, 48 and 44 findings: finished-looking questions carrying 184 ARIA attributes
between them where the maths should have gone through the Builder. (Those counts
were measured while ARIA was an error; they land as warnings now.) A file that
validated clean under the old rule is not evidence of anything.

---

## 1b. Directly-served artefacts: MathML **and** a generated label (Aug 9 2026)

Source: converting the Function Finder and the 128 Other Technologies widgets.
These are **not** QB-saved content -- they are HTML served as-is -- so s1a's
Expression-Builder-first rule does not bind here, and the labels do the whole job.

**Use MathML, because the platform already does.** BEG 4e 5.2.CQ9 carries 103
`<math>` elements and no TeX, so MathML is the house pattern, not a new one.
Copy its conventions exactly:

```html
<math xmlns="http://www.w3.org/1998/Math/MathML">   <!-- namespace, nothing else -->
  <mo stretchy="false">(</mo>                       <!-- parentheses -->
  &#8804;                                           <!-- numeric entities -->
```

**But MathML alone is not the accessibility fix, and assuming it is was a
mistake made here.** s1a states plainly *why* QB's maths is read correctly: the
platform runs MathJax, whose `a11y/speech` component injects an `aria-label` at
render time. An artefact that carries MathML but does **not** load MathJax gets
no such injection, and speech falls back to whatever the browser and the screen
reader negotiate -- reliable in Firefox with NVDA, patchier in Chrome. **The
markup being correct and the student hearing it are two different claims.**

So for anything served directly:

1. Convert the maths to MathML (`stat-tools/automation/tex_to_mathml.py`).
2. Add `role="img"` + `aria-label` to every `<math>`
   (`label_math.py`, wording generated by `mathml_speech.py` from s1's lookup
   table). Here the label is the only thing that will speak the expression --
   as noted just above, MathJax is not loaded to do it.
3. Leave `<code>` / `.mono` / `.kbd` / `<b>` alone -- keystrokes and control
   names. `SUM(C1*C2)` typeset as maths reads back as "SUM of C sub 1 times C
   sub 2": a correct description of a product and a useless instruction. Those
   strings get s1's whole-formula label instead.

### Two traps, both of which did real damage

- **Non-greedy is not local.** `(<math[^>]*>)(.*?)</math>&sup2;` matched from
  one element's opening tag to a *later* element's closing tag, swallowing the
  first element's `</math>`. It corrupted 56 elements across 5 files. Exclude
  the tag from the body: `((?:(?!</?math)[\s\S])*?)`.
- **A pass that finds nothing is a claim worth checking.** The widget converter
  returned early when its TeX rules matched nothing -- which is exactly the state
  of a file whose only fault is a relation stranded outside a `<math>`. It
  reported "0 of 128" with 782 real defects untouched.

---

## 2. Lists use list markup

Use `<ol><li>...</li></ol>` for numbered/ordered items and `<ul><li>...</li></ul>`
for bullets. **Never** hand-build a list with `&bull;`, a bullet glyph, `-`, `*`, or
`<br />`-separated lines: a screen reader then announces no list, no item count,
and no position, and the indentation is inconsistent with the rest of the bank.

```html
<!-- do -->
<ul><li>the sample mean</li><li>the sample standard deviation</li></ul>

<!-- don't -->
&bull; the sample mean<br />&bull; the sample standard deviation
```

This applies to the FR GEE's "You may have made a mistake in one of the
following:" list as well -- that one is already a `<ul>`; keep it that way.

**Punctuation (SME 2026-08-14).** Every item ends with a **semicolon**; the last
item ends with a **period**. This holds for GEE lists and for Technology
Instruction cards alike. It SUPERSEDES the 2026-08-12 reading that a terminal
period is "stranded" and should be deleted -- and it supersedes finding F3 in
`QB-source/fix_a11y_5_3_TB7-10.py`, whose write path is now guarded because
running it strips 541 correct final periods across the bank.

> **TWO EXCEPTIONS, both found on 5.4.CQ7 (author, 2026-09-03).**
>
> **1. A menu name that ends in an ellipsis is already terminated.** Minitab and
> SPSS write `Probability Density Function…` to signal that the item opens a
> dialog. Appending the separator gives `&hellip;;`, which reads as a doubled
> mark. Keep the ellipsis, drop the separator on that item only. Five occurrences
> across 5.4.CQ7 and the four 5.3 TB questions; the validator now skips an item
> whose stripped text ends in `&hellip;`.
>
> **2. The mark goes with the VALUE, not after the block.** Where an item ends in
> a `<div>` holding the computed value, the separator belongs **inside** that
> div's span, beside the value. Putting it after `</div>` puts it after a block
> element, so it renders alone on the next line -- a floating `;` under the
> answer. 5.4.CQ7 shipped 18 of these, and they were doubled as well: the span
> already carried the mark. The validator strips tags before testing, so a mark
> inside the final element satisfies the rule; do not "fix" it by moving the mark
> out.

```html
<ol>
 <li>Press 2nd then VARS to open DISTR and select @Expression[14];</li>
 <li>Enter @Variable.VAR[P] for the area to the right of z;</li>
 <li>Press ENTER: @Expression[12].</li>
</ol>
```

**Lists also live in VARIABLE CELLS.** A per-iteration technology card is often
baked whole into a variable column, so a pass that walks only step and answer
fields misses it -- 204 of 218 outstanding violations were there when this was
last measured. Walk `variables[].set[][]` too.

---

## 3. Single-character variables go in `<var>`

Every standalone single-letter variable in prose or tutor text is wrapped in
`<var>`: `<var>n</var>`, `<var>x</var>`, `<var>p</var>`, `<var>s</var>`.

**Never `<em>`, and there is no table exception** (QB editors, 2026-08-04). The
two recurring findings are (a) a bare letter marked up as `<em>x</em>` in prose,
and (b) letters left as `<em>` inside **table code** — a `<caption>`, `<th>`, or
`<td>` — on the theory that tables are different. They are not: a single-character
variable in table markup is `<var>`, same as everywhere else. `<em>` on a variable
is a defect to fix, not a house pattern. (This also retires the older
"bare `<em>x</em>` is fine inline" line in `hawkes-qb-authoring`.)

> **What this rule is and isn't.** `<var>` is the HTML element for "a variable in a
> mathematical expression or programming context." It is a **house semantics and
> consistency** rule (and it keeps variables machine-identifiable for later
> tooling) -- it has no ARIA role mapping and NVDA announces nothing extra for it.
> Do not cite it as a screen-reader fix; the screen-reader fixes are in section 1.
>
> **Italics caveat:** browsers render `<var>` italic by default. The no-italics
> convention targets *decorative* emphasis and inline `font-style:italic`, not the
> `<var>` element -- but confirm the platform's own `<var>` styling before rolling
> it through a lesson, and never add `<em>`/`<i>` on top of it.

- Multi-character function/statistic names (`NORM.DIST`, `stdev`, `IQR`) are
  **not** `<var>` -- those are `<code>` (a command) or plain text (a statistic).
- `<var>` does not replace the Expression Builder. **Numbers** still go through
  `expressions[]` / `@Expression[N]`; `<var>` is for the letter symbols that are
  not numeric values.
- Inside MathML the `<mi>` element already carries the identifier semantics -- do
  not nest `<var>` in MathML.

---

## 3a. Symbols count as single characters -- `<var>` them too
## (QB editors, 2026-08-11)

**Symbols should also be treated as single characters.** When a symbol is written
in plain text instead of going through the Expression Builder (Math), it goes in
`<var>` for the same formatting and accessibility reasons a Roman letter does:

```html
<var>&lambda;</var>   <var>&mu;</var>   <var>&sigma;</var>   <var>&rho;</var>
```

The decision order for a symbol is:

1. Does it carry a **numeric value** the student computes with? -> Expression
   Builder (`expressions[]` / `@Expression[N]`), not text at all (§1a).
2. Is it inside MathML already? -> `<mi>`; never nest `<var>` in MathML.
3. Otherwise it is a plain-text symbol in prose -> `<var>&lambda;</var>`.

The recurring finding is a bare `&lambda;` or `&mu;` sitting loose in a sentence
("where &lambda; is the mean number of arrivals") -- same defect class as a bare
`<em>x</em>`, and it is fixed the same way. Note the review rubric separately
flags **127 raw Greek entities in Chapters 5-6** that should have gone through the
Expression Builder under rule (1); wrapping one in `<var>` is the right fix only
when the symbol is genuinely narrative, not a value.

---

## 3b. Function names must be spoken in full
## (QB editors, 2026-08-11)

A calculator or software function name written as an undifferentiated lowercase
run gets segmented by the screen reader on the word it recognises and the rest is
dropped. **`poissoncdf` is announced as "Poisson"** -- the student never hears
`cdf`, so they cannot tell the cumulative function from the pdf, which is the one
distinction the step turns on.

Affected names are every run-together TI function: `poissoncdf`, `poissonpdf`,
`normalcdf`, `invNorm`, `binomcdf`, `binompdf`, `geometcdf`, `tcdf`, `Fcdf`,
`X²cdf`.

> **Current form for calculator names, 2026-11-17 (Hala's ruling on Elite's
> 6.5.CQ2_compare note):** the word part is one `\minorm{}` name and the abbreviation
> is spelled out, `\minorm{normal}\text{c}\text{d}\text{f}` →
> `<mi mathvariant="normal">normal</mi><mtext>c</mtext><mtext>d</mtext><mtext>f</mtext>`,
> read "normal c d f"; the HTML twin says "normal C D F". Full table: SKILL.md §7d(b).
> The one-name `\minorm{normalcdf}` of 2026-11-09 is retired (read as one word). The
> split below is kept as history; R names still split after the first letter.

**Fix:** route the whole command through the **Expression Builder** so the
`mathml` carries the spoken form, exactly as §1a requires for any other
mathematical string. Concretely, the Builder fix is to **split the identifier
into two adjacent tokens** -- `<mi>poisson</mi><mi>cdf</mi>`, not
`<mi>poissoncdf</mi>`. Adjacent multi-character `<mi>` carry no lspace, so the
rendering is byte-identical and only the speech string changes. Split before the
trailing `pdf` / `cdf` / `dist` / `Norm`, never mid-word (`poissond|ist` speaks
"poissond ist"). Do **not** reach for `aria-label` instead -- QB does store it
(§1a), but a hand-written label is the route Elite tested on 5.2.CQ9 and rejected
on 2026-08-06 in favour of the Builder, whose speech string is generated rather
than typed. Where
a function name must remain literal text in a `<code>` element, give the full
term in the surrounding prose on first use ("the Poisson CDF, `poissoncdf(`")
so the expansion is heard at least once.

> **This section covers RUN-TOGETHER names only. A DOTTED name is a different
> finding with a different fix.** `NORM.S.DIST`, `CDF.BINOM`, `lower.tail` are
> voiced "period", and the Builder cannot change that: measured against
> speech-rule-engine 4.1.4 in both rule sets, the split form
> `<mi>NORM</mi><mo>.</mo><mi>S</mi>`, the merged `<mi>NORM.S.DIST</mi>` and
> `<mtext>NORM.S.DIST</mtext>` all say "period", and `intent=` is ignored. Those
> take the §1a spoken twin (`aria-hidden` visible half + `sr-only` half) and
> **only in a tutor field** -- in student-facing copy Word export drops the CSS
> and the hidden half renders as visible duplicate text. Elite files the two as
> separate findings; collapsing them is the most repeated mistake in this area.
>
> **The worked pattern — copy it, do not re-derive it.** Reference
> implementation: `BEG4/json writer/Chapter 6/BEG_4e_6_3_TB5.json` (Excel, SPSS
> and Desmos panels), replicated into 5.3.TB7-10 / 11-12 / 13-14 / 15-16 on
> 2026-09-03. The function NAME leaves the Builder and becomes plain text with a
> twin; the ARGUMENTS stay in the Builder, which is what keeps per-iteration
> values out of the spoken half:
>
> ```html
> <code style="font-family:Consolas,monospace"><span aria-hidden="true">=NORM.S.DIST</span><span class="sr-only" style="…">equals NORM dot S dot DIST</span>@Expression[42]</code>
> ```
>
> where `@Expression[42]` is `\left({-\variable[V][AE]}, \text{TRUE}\right)` —
> the argument list and nothing else.
>
> Three shapes cover every case seen so far:
>
> | source | visible (aria-hidden) | spoken (sr-only) | Builder keeps |
> |---|---|---|---|
> | `=POISSON.DIST(x, λ, FALSE)` | `=POISSON.DIST` | equals POISSON dot DIST | `(x, λ, FALSE)` |
> | `PDF.POISSON(x, λ)` | `PDF.POISSON` | PDF dot POISSON | `(x, λ)` |
> | `poissondist(λ).pdf(x)` | `.pdf` | dot PDF | `poissondist(λ)` **and** `(x)` — two expressions, twin between them |
>
> A constant prefix rides in the visible half (`=1 &minus; POISSON.DIST` →
> "equals 1 minus POISSON dot DIST"); it carries no per-iteration value, so the
> twin rule is satisfied. Retire the old dotted expression afterwards — leaving
> it orphaned in `expressions[]` is what makes the next audit report the finding
> as unfixed.
>
> **Never put a per-iteration VALUE in a spoken twin.** Spelling the arguments
> needs `@Variable` refs in the twin's text, which trips the *NUMERIC column used
> raw* house rule. Twin the function NAME only and leave the arguments in the
> Builder, where SRE speaks them correctly from the MathML.

> **Known debt:** `hawkes-qb-method-blocks/references/ff_snapshot.json` ships
> `<code>poissoncdf(</code>` and `<code>normalcdf(</code>` bare in the Function
> Finder step cards. Those cards are generated from the snapshot, so this is a
> snapshot-level fix, not a per-question one -- track it separately before
> promoting the validator check to an error.

---

## 4. Data tables

See `hawkes-beg-authoring-rules` SKILL.md section 4 for the full pattern. The
accessibility-relevant points:

- **No fixed width** on the `<table>` -- no `style="width: 500px;"`, no `width`
  attribute. Tables size to their content and reflow at zoom / on narrow screens.
- **Every table has a name. `summary` only when it adds something.** A `summary`
  that repeats the name is announced twice and tells the student nothing -- omit the
  attribute instead. The name is a `<caption>`, **except on a Copy Data table**
  (author, 2026-11-12), which takes it from a centred `<p id="qbx-<source>-title">`
  directly above the table, with `aria-labelledby="qbx-<source>-title"` on the
  `<table>`. Copy Data copies the whole `<table>`, so a caption is pasted as the
  first line and statistics software reads it as the column names. The
  `aria-labelledby` gives the table the same accessible name as a caption (tested
  in the Learn accessibility tree, 2026-11-12); a Copy Data table with the title
  paragraph but no `aria-labelledby` has NO name and fails.
- **Inside a Copy Data table** (D9, 2026-11-12) the cells hold what the student
  pastes, so the accessible form must also be the paste-ready form:
  - no sr-only spoken twin in a cell when a visible form says it: a class range is
    written "50 to 54", not "50&ndash;54" with a hidden "to" (Copy Data pastes the
    hidden word too). An acronym label whose letters must be spelled out (SQL,
    TOEFL) may keep its twin;
  - a negative value is the grouped house minus,
    `<mrow><mo>&#x2212;</mo><mn>2.5</mn></mrow>`: it pastes as "-2.5" and is read
    "negative 2.5";
  - no `$`, `%` or thousands commas in a cell; the unit goes in the column header
    ("Price ($)"), where it is read once.
  A table with no Copy Data button (summary statistics, solution steps) keeps its
  `<caption>` and all the usual spoken twins.
- `scope="col"` on every column header `<th>`, `scope="row"` on row headers.
- The **"Copy Data"** button is right-aligned -- `<div style="text-align:right">`
  directly after `</table>`, then a `<br />` -- and lives with the question
  statement / `questionHeader` only, never inside a tutor field.

---

## 4a. Highlighted table cells must be announced

When a Solution highlights the looked-up cell of a lookup table -- the standard
normal table, the cumulative binomial table, t, chi-square -- the highlight is
**colour only**: a teal row and column, a yellow intersection, painted by
`nth-child` background rules. Colour carries no accessible name. A screen-reader
student reaches the table and hears an undifferentiated grid of four-decimal
numbers, with nothing saying which cell was looked up or that its value is the
one to carry into the calculation. The sighted student is handed the answer's
location; the non-sighted student is handed 700 numbers.

**The rule -- the highlight is described in words, in ONE sentence, appended to
the `<caption>` after the sentence describing the table's structure. Nothing
about the highlight sits in a `<thead>` row, and nothing follows `</table>`.**
(Elite, 2026-08-30, answering the Row 1 question: *"Instead of keeping the
highlighted-value information outside the table, we can include it in the table
caption itself."*)

```html
<span class="ztcap">Standard normal distribution table&mdash;…</span>  <!-- 1. table information -->
<div class="ztwrap">
<table class="zt">
  <caption style="…sr-only…">Standard normal distribution table…</caption>  <!-- 2. table caption -->
  <thead>
    <tr><td colspan="11" style="…sr-only…">@Variable.VAR[COL]</td></tr>  <!-- 3. highlighted values -->
    <tr><th scope="col">z</th>…</tr>                                     <!-- 4. all values -->
  </thead>
  …grid…
</table></div>@Variable.VAR[STYLE]                                  <!-- paint only -->
```

The reader meets the description, then the caption on entering the table, then
which cells were looked up, and only then the grid. That is the order the
2026-08-26 ask states outright. Leave the visible `.ztcap` description outside
the table and do **not** `aria-hidden` it -- it is the "table information",
hiding it leaves the reader with no description, and a lone `aria-hidden` span
with no `sr-only` twin is itself a finding (`validate_format_b.py` warns on it).

A `<td>`, not a `<th>` -- it heads nothing. It carries the sr-only style itself
so the row has no visible height, and because it lives in `<thead>` it leaves
`tbody tr:nth-child(k)` highlight rules and any "Row N" wording untouched.

> **Changed 2026-08-26 (Elite review of 6.3.RD1). This is the FOURTH position
> this sentence has occupied. Read the whole history before moving it a fifth
> time, and if you move it, move it in all five places listed at the end of this
> box.**
>
> | date | reading | where the sentence went |
> |---|---|---|
> | 2026-08-14 | "not *before* describing the table" read as markup placement | after `</table>` |
> | 2026-08-21 | "…or not at the end of the table" read as excluding that too | into the `<caption>` |
> | 2026-08-25 | "not in the caption itself" | back after `</table>` |
> | 2026-08-26 | the required order stated as a list | leading `<thead>` row |
> | 2026-08-30 | *"we can include it in the table caption itself"* | into the `<caption>`, after the structure sentence |
>
> **The 2026-08-30 note REVERSES 2026-08-25**, which said in terms *"we should
> not mention the highlighted values in the table caption… not in the caption
> itself."* The reversal was noted and the newer instruction taken as FINAL
> (author, 2026-08-30) — it is not pending any further confirmation.
> It is the answer to the Row 1 problem the `<thead>` row created: a `<caption>`
> is announced on entering the table, before Row 1, and is not a row, so it
> satisfies the stated order without being counted as table content.
>
> The 2026-08-26 note is the one that closes it, because it is the first to give
> the order as a list rather than as a set of exclusions:
>
> > *"Technology Instructions (Table Values): The information in the table should
> > be presented in the following order for screen-reader accessibility: Table
> > information; Table caption; Highlighted values or rows; All values in the
> > table. The highlighted values should not be mentioned in the table caption or
> > at the bottom of the table. They should be announced immediately after the
> > table information and caption, followed by the remaining values in the
> > table."*
>
> **Why this retires the after-`</table>` form.** That form put the sentence
> after *all* the values, which the note names directly as "at the bottom of the
> table". The stated order -- caption, then highlight, then values -- has exactly
> one legal home, because `<table>` accepts only
> `caption`/`colgroup`/`thead`/`tbody` as children: a row at the **top** of
> `<thead>`. The 2026-08-21 reading of "the end of the table" as *a trailing row
> inside the grid* stands and is unchanged; a **leading** row was never excluded,
> and this note makes it the required one.
>
> **Move it in all five places or not at all.** `RULES.json` has been updated
> alongside this document, `SKILL.md` §4a, `a11y_table.py` (the generator) and
> `validate_format_b.py` (the check). The 2026-08-21 change was made in four of
> them and not in the registry, and per the registry rule in
> `hawkes-beg-authoring-rules/SKILL.md` -- *"if two documents disagree, the
> registry names the winner"* -- that omission is exactly what let the
> contradiction stand for four days.
>
> What did **not** change, across every revision: the announcement is real text,
> not `aria-label` -- see "Real text, not `aria-label`" below.
>
> **Open with Elite:** the `<caption>` currently repeats the visible `.ztcap`
> title word for word, so a reader hears the same sentence twice. Asked
> 2026-08-25 whether the caption should instead carry the table's *structure*
> ("rows are the z-score to one decimal, columns the hundredths digit, cells the
> cumulative area"), which would satisfy "table structure and information" without
> the duplication. Not changed pending their answer.
>
> **Move it in all five places or not at all:** this file, `SKILL.md` §4a,
> `a11y_table.py` (the generator), `validate_format_b.py` (the check), and
> `RULES.json` via `rule_registry.py`.

The reviewer's wording, 2026-08-21:

> *"When the alt text is read for a table and a value is highlighted, the screen
> reader should first announce the table information and then identify the
> highlighted row. It should not announce the highlighted value before
> describing the table or not at the end of the table."*

and 2026-08-14, which says the same thing plus the `<mark>` finding:

> *"the screen reader should first announce the table information and then
> identify the highlighted row. It should not announce the highlighted value
> before describing the table. Also, when a row is already visually highlighted
> in yellow, additional highlighting to indicate the selected row is not
> necessary."*

**Two shapes, chosen by how much is highlighted.** Enumerating each value is
right when one row is picked out of many and wrong when everything is:
5.3.TB15-16 was announcing 122 values in a table where nothing was
*un*-highlighted.

| what is highlighted | what to say |
|---|---|
| one row / one cell | `Row 4 of the table above is highlighted, column 1 x is 2, column 2 P(X = x) is 0.2678.` |
| every data row | `All of the values in the table above are highlighted, and all of them are used in the calculation.` |
| every row, one column only | `All of the P(X = x) values in the table above are highlighted, and all of them are used in the calculation.` |

Row numbers count the **header as row 1**, which is what the reader itself says,
so the first body row is "Row 2".

Generate it -- do not hand-type the style string:

```python
from a11y_table import (zcell_announcement, lookup_sentence, caption,
                        all_highlighted_note, row_highlight_sentence)

zcell_announcement("2.09")                    # standard normal, one tail
zcell_announcement("1.25", both_tails=True)   # names the mirrored -z row too
lookup_sentence(3, "0.40", "0.9130", row_name="x", col_name="p",
                value_name="cumulative probability to use")   # binomial et al.
all_highlighted_note()                        # every row highlighted
all_highlighted_note("P(X = x)")              # every row, that column only
row_highlight_sentence(4, ["2", "0.2678"], ["x", "P(X = x)"])

caption("@Variable.V[P]")                     # wrap it for the <table>
```

All of these emit the sentence; **you place it in the leading `<thead>` row via
`announce_row(sentence_ref, colspan)`**, where `colspan` matches the real header
row's column count. The sentence is per-iteration, so it rides in its own
variable column and the `<td>` holds the reference. The `<style>` block that
paints the highlight is position-independent and stays after `</table>`.

The sentences carry no direction word. The sentence now sits *inside* the table,
so "in the table above" would be wrong as well as unnecessary; the validator
flags "table above" and "table below" alike, so leave it out.

### Real text, not `aria-label` -- this is the whole design

This is **not** a persistence argument. QB stores `role` and `aria-*` verbatim
(verified 2026-08-12; section 1a) -- an earlier version of this paragraph claimed
otherwise and was wrong. It is an *outcome* argument: Elite tested 5.2.CQ9 **with**
24 aria-labels in place and reported on 2026-08-06 that "the highlighted value is
still not being announced as highlighted by the screen reader". A label on the cell
did not produce the announcement. A real sentence in the same field does, on every
reader and in every reading mode, and Elite approved that shape -- real text plus
`<mark>` -- on 2026-08-09.

**With styles disabled the sentence becomes visible** -- one of the two required
test modes for tutor fields (section 6). That is deliberate, not a defect: it is
written as ordinary prose, so the degraded state is a plain sentence in a plain
document. Pass `visible=True` to show it to everyone on purpose, which is always
safe and sometimes better.

### Where the announcement goes, and why not on the cell

For the standard normal table the highlight is **per-iteration** and rides in a
variable column, while the table markup is **static and shared by every
iteration** -- there is no per-iteration `<td>` to attach anything to. The
sentence goes where the highlight goes: the same variable column, injected in
the **Solution only**, referenced from the leading `<thead>` row (changed
2026-08-26; it landed after `</table>` from 2026-08-25, and in the `<caption>`
before that). The `<style>` half of `table_highlight()`'s return value is
position-independent and stays after `</table>`.

When a table is built per-iteration with a known cell (`cum_binom_table`), the
cell **is** addressable, so it is marked in place as well -- a student browsing
in table-navigation mode hears "highlighted: 0.9130" on arriving at the cell,
not only in the lead-in. The two serve different reading modes; do both where
both are possible.

### `<mark>` on the cell as well — WITHDRAWN 2026-08-14

> **Do not use this in new work.** It was PROVISIONAL from Aug 7 2026 and the SME
> review of Aug 14 2026 withdrew it: *"when a row is already visually highlighted
> in yellow, additional highlighting to indicate the selected row is not
> necessary."* The yellow background carries the highlight for a sighted student
> and the table-level sentence carries it for a screen-reader student; `<mark>`
> was a third signal that said the same thing once per cell. In an
> all-highlighted table that is 122 announcements distinguishing nothing.
>
> `mark_cell()` is a passthrough as of 2026-08-14 — it returns the cell payload
> unchanged. `semantic=True` restores the old behaviour for anything that still
> depends on it. The validator warns on `<mark>` inside a highlighted cell.
>
> The measurement below is kept because it is still the reason the **text**
> announcement is mandatory: two of five readers say nothing for `mark`, so it
> could never have been the carrier on its own.

The withdrawn shape, for reference:

```html
<td style="background:#fff3b0;font-weight:700"><mark style="background:transparent;color:inherit">0.8862</mark></td>
```

The inline `background:transparent;color:inherit` cancels the UA yellow so the
cell looks exactly as it did; the element is there for the accessibility tree,
not the eye. Support, on **default** settings (Faulkner/TPGi AT matrix):

| | JAWS | NVDA | Narrator | VO macOS | VO iOS |
|---|---|---|---|---|---|
| `<mark>` | voice change + "mark / end mark" | "highlighted" | nothing | nothing | nothing |
| CSS `background` | nothing | nothing | nothing | nothing | nothing |

**Use the element, never `role="mark"`** -- the element is what the AT matrix above
was measured against; a role is not. (QB stores either; section 1a.)

Both of the open items this section used to carry are now moot — `<mark>` is
withdrawn, so whether QB's sanitizer preserves it no longer matters.

Because Narrator and both VoiceOvers announce nothing for `mark`, **the text
announcement is never optional** — and since Aug 14 2026 it is the only
announcement. Questions already shipped still carry `<mark>`; they are not
wrong on the page, but re-emit without it whenever one is next touched.

### Math in the table's own furniture (Aug 7 2026)

5.2.CQ9's cells were clean while its `<caption>` and both header axes still held
`P(X &le; x)`, `n = 8`, `x = 3`, `p = 0.25` as plain text -- the same
mixed-pipeline defect as section 1a, one level up. **A table's furniture is
content: its math goes through MathML like everything else.**

**The line to draw: anything with an operator or a variable in it gets marked up;
a bare number does not.** `&le;`, `=` and `P(X …)` are unreadable at default
verbosity; a bare `0.8862` or a `0.25` column header is announced correctly on
its own (section 1). So `P(X &le; x)`, `n = 8`, the `x` header and any inequality
get MathML -- and the ~570 numeric cells and ~190 numeric headers of a reference
lookup table stay plain. Wrapping those too costs 34 KB and buys the student
nothing; it is also what `REFERENCE_TABLE` in the validator already exempts.

### Caption is a title. Description is text above the table.

**The `<caption>` holds the table's name and nothing else** -- "Cumulative
binomial probabilities `P(X ≤ x)` for `n = 8`". It is announced every time the
student enters or re-enters the table, so a paragraph in there is read back on
every visit.

The highlight description is **normal text in a `<p>` directly above the
`<table>`, inside the same block** (for a per-iteration table, the same variable
column, so the two never drift apart):

```html
<p>Highlighted: row <math…>x = 3</math…>, column <math…>p = 0.25</math…>, value <math…>0.8862</math…>.</p>
<table class="data-table"><caption>Cumulative binomial probabilities <math…>P(X ≤ x)</math…> for <math…>n = 8</math…></caption>…
```

Keep the `<caption>` element -- it is the only table title that is
*programmatically associated* with the table, so a student jumping table to table
still gets it. Text above the table is not associated and is skipped on that jump,
which is exactly why the short title stays in the caption and only the longer
description moves out.

`summary` is an **attribute** and cannot hold markup, so it cannot carry math at
all. Give it only what the caption does not have -- "Rows are the number of
successes x; columns are the success probability p." -- or drop it (section 4).

### The SBS is deliberately exempt

Step-By-Step practice shows the table **plain**, so the student reads the value
themselves. No highlight means no announcement -- adding one there would hand
over the answer.

---

## 4b. SVG figures need an accessible name (REWRITTEN 2026-08-13)

An unnamed inline `<svg>` is the same failure section 1 describes, one level up.
Every bell curve, box plot, or diagram the student needs gets a name that states
what it shows and the values marked on it, without giving away the answer (BEG
rules section 7).

**`aria-label` on the `<svg>` is not the fix.** The official document is specific:
the description must live in **real HTML content** that the reader is pointed to,
because the attribute-only form is announced only when the user interacts with the
exact part of the image, and is missed by keyboard navigation.

```html
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 230 130" width="190" height="108"
     role="img" aria-labelledby="a11yDesc7 a11yTitle7">
  <title id="a11yTitle7">Bell curve</title>
  <g aria-hidden="true"><path d="…"/>…</g>
</svg><div class="sr-only" id="a11yDesc7">Bell curve with shaded region between negative 2 and positive 2 standard deviations</div>
```

Four required parts:

1. `role="img"` **and** `aria-labelledby="[descId] [titleId]"` on `<svg>` —
   description id first, title id second.
2. `<title id="[titleId]">` — a **short** name for the figure ("Bell curve",
   "Probability scale", "Bar graph of mean MIST score by generation").
3. `<g aria-hidden="true">` wrapping all graphical content, opened after the
   `<style>`/`<title>` and closed immediately before `</svg>`.
4. `<div class="sr-only" id="[descId]">` **after** `</svg>`, holding the full
   description. This replaces `<desc>`, which readers do not reliably announce.

**Ids must be unique per occurrence.** A question whose iterations each carry a
figure produces many SVGs in one field; reusing one id pair breaks the
association. Generators mint `a11yTitle{n}` / `a11yDesc{n}` with a running
counter.

`scripts/normal_curve_svg.py` in `hawkes-qb-method-blocks` must emit this shape.
The converter that migrated the existing bank is
`scripts/a11y_sronly_convert.py` (section 6).

---


### Canvas figures (added 2026-08-13)

A `<canvas>` is a graphic with no DOM inside it, so it is named the way an SVG
is — `role="img"` plus `aria-labelledby` at real text — never `aria-label`.

```html
<canvas id="plot" role="img" aria-labelledby="plot-desc"></canvas>
<div class="sr-only" id="plot-desc" aria-live="polite">Starting description.</div>
```

**The live part is not optional for an explorer.** A canvas in a slider-driven
widget redraws constantly; a name fixed at page load describes a figure the
student is no longer looking at. Update the text node as you redraw, debounced
(~250 ms) so a drag announces the settled value rather than every frame.

The failure this replaces: `canvas.setAttribute('aria-label', desc)` inside the
draw loop. It works until the canvas is converted to `aria-labelledby`, at which
point the call updates an attribute nothing reads and the description freezes
with no visible symptom. Grep for that call whenever converting a canvas.

`hawkes-interactive-html/assets/skeleton.html` ships the `hwDesc()` helper.


## 5. Answer text boxes are sized to the expected answer

Set the step's `metadata.TextBoxSize` to fit the answer the student is expected to
type. Leaving it at `Auto` -- the default -- produces a box that is either comically
wide for a two-digit answer or too tight for a currency figure, and the visible
width is the strongest cue a student has about the expected form of the answer.

The editor's **Text Box Size** dropdown offers exactly four values: **Auto**,
**Small**, **Medium**, **Large**. The control is **per step**, not per text box, so
a step with several boxes takes one size for all of them.

- **Never `Auto`.**
- **`Small`** = a short numeric answer — confirmed on 3.1.CQ6, whose answer is
  `82.75` (5 characters, 2 decimal places).
- Size to the **longest** accepted answer across all iterations -- sign, decimal
  point, and comma separators included; anything rendered in the `prefix`/`suffix`
  does not count, since it sits outside the box.
- `Medium` / `Large` for longer entries; the thresholds are not documented and the
  editor does not expose them (verified by A/B -- the same question saved at Small
  and at Medium renders an identical answer card),
  so match a recent approved question of similar answer length and eyeball the
  student preview before delivery. Calibration table: ANATOMY.md #10.

---

## 6. Verification

Before delivery, for any question with a table, a formula, a Roman numeral, or a
Technology Instructions block:

0. **Grep for `aria-label` in question or tutor content. There should be none.**
   It is retired (section 0); the only legitimate hits are on interactive
   controls in the writer UI, never in a question field. Then confirm every
   `<svg>` carries `aria-labelledby` with a matching `<title id>`, a
   `<g aria-hidden="true">`, and a trailing `sr-only` div.
1. Grep the JSON for `&bull;`, `width: 500px`, `width=`, `<details>`.
2. Grep for a bare `x&#772;`, `A1:A4`-style ranges, `*`, and `/` inside `<code>`
   blocks that carry **no** sr-only twin.
3. Confirm no `Copy Data` button appears in `hint`, `solution`, `stepByStep`, or
   any `explainError`.
4. Confirm every tutor restatement names the actual question (ANATOMY.md #6 in
   `hawkes-qb-authoring`), not "the question shown."
5. Grep for `qbx-zthl` and for inline `background:#fff3b0` / `#fff2a6` cells;
   confirm each highlighted table has an announcement naming the row, the
   column, and the value (section 4a).
6. Read the Solution with styles disabled -- the announcement should appear as
   an ordinary, sensible sentence, never as markup or a stray fragment. **With
   styles disabled every sr-only twin also becomes visible**, so the degraded
   read is "=AVERAGE(A1:A4) equals AVERAGE, open parenthesis, A1 to A4, close
   parenthesis". That is expected. What is *not* expected is seeing it in the
   **styled** student preview -- that means `.sr-only` is undefined on that
   surface (section 0, caveat 1) and the build must stop.
7. Run `check_contrast.py` over any directly-served artefact (widget, explorer,
   Other Technologies card). Every pair must clear its floor in section 7.
8. Read one iteration end-to-end with NVDA (or VoiceOver) before signing off. The
   markup rules above are necessary, not sufficient.

## 7. Colour contrast (BINDING, 2026-08-13)

Every colour pair ships at or above its floor, measured with the WCAG relative-
luminance formula against the surface the text **actually renders on** — not the
page default.

| What | Floor | Rule |
|---|---|---|
| Body text, captions, hints, instruction lines, placeholders | **4.5:1** | 1.4.3 AA |
| Text 18pt+ or 14pt bold | 3:1 | 1.4.3 AA |
| Icons, glyphs, chart axes, meaningful strokes, control borders, focus rings | **3:1** | 1.4.11 AA |
| Disabled controls | exempt | 1.4.3 |
| Purely decorative and `aria-hidden="true"` | exempt | 1.4.3 |

**The trap this section exists for.** A grey that passes on `#fff` can fail on the
page background. Base teal `#0E7C90` as text is 4.88:1 on white but only 4.25:1
on the page bg `#eef0ea`. Test against the real surface every time.

### Retired greys — never reintroduce the left column

Audited across 187 built widgets on 2026-08-13; 157 files were remediated.

| Retired | Was | Use instead | Now | Typical role |
|---|---|---|---|---|
| `#8a96a3` | 3.01 | `#6d7681` | 4.61 | screenshot captions (`.shot .cap`) |
| `#7a7f84` | 4.04 | `#70757a` | 4.65 | instruction line (`.instr`) |
| `#9aa0a6` | 2.64 | `#71757a` | 4.64 | inactive glyphs, chart axis strokes |
| `#b0a898` | 2.36 | `#7a7469` | 4.64 | textarea placeholders |
| `#6a6f76` | 4.43 | `#676c73` | 4.63 | finder section labels on `#eef0f2` |
| `#777` | 4.48 | `#757575` | 4.61 | generic hint text |

"Now" ratios are against `#ffffff`, except `#676c73`, which is against `#eef0f2`.

**Placeholders are text.** `::placeholder` inherits nothing useful, and browser
defaults are far below 4.5:1. Set it explicitly. This is the single most-missed
failure in the audit.

**Chart strokes are not decoration.** An axis line, a meaningful gridline, or a
plotted series stroke is a graphical object owing 3:1. Only genuinely ornamental
strokes are exempt. The `#9aa0a6` axis lines in the 6.2 CYU widgets were failing
at 2.64:1 while looking "obviously fine."

**Disabled is genuinely exempt.** Do not darken `button[disabled]` to chase a
scan — a disabled control that reads as active is a worse defect than the one
being fixed.

### Verification

```bash
python scripts/check_contrast.py <built-file>.html    # in hawkes-interactive-html
```

It reports every pair under its floor and exits non-zero on a real failure.
Two things it cannot see, so check them by eye: text sitting on a screenshot or
gradient rather than a flat colour, and whether a low-contrast element is
decorative. Automated scanning is the mechanical third of the problem only.

