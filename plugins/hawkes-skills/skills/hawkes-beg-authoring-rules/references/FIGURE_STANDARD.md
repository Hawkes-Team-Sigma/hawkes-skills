# Normal-curve figure standard (BINDING)

Derived from three Hawkes sources that already agree with each other, and which
the QB bank did not follow: the **textbook** figure for area-between-two-z, the
**learn screen** SVG for Example 6.2.6, and the **practice page** figures for
area-in-the-tails. Where this document and a QB figure disagree, the QB figure
is wrong.

Written 2026-08-13, after an accessibility/SME review of Chapter 6 reported
"the maths is displayed in a large font and overlaps other values" and "the
values are not aligned in proper order and appear unevenly positioned". Both
complaints trace to the same root cause, described below.

---

## 0. BUILD THE FIGURE WITH `house_figure.py`. DO NOT DERIVE A LAYOUT.

**Sections 1–5 below are the reasoning that led here. Section 0 is the answer.**
On 2026-08-13 the shipped markup for a house three-panel figure was supplied
directly — both the "?" form and the answered form of the same figure. Every
constant was read out of it and every formula reproduces the shipped
coordinates *to the last decimal*. There is nothing left to infer.

```
x(z) = 127.5 + 28.125·z          canvas 255 × 175, NO viewBox scaling
y(z) = 148 − 135·exp(−z²/2)      axis at y = 150, from x = 15 to x = 240
tick                              axis down to y = 153.375
axis label                        <text y="162.875"><tspan dy="5.5">
cut-off label                     <text y="163.375"><tspan dy="5.5">
area value, centred               y = (y_curve(x_mid) + 152) / 2
area value, shallow region        leader from (y_curve+152)/2 up to 2·y_curve−146,
                                  label 9.5 above the leader's top
type                              10px Arial
```

Verified against the shipped figure: `y(−4) = 147.95471254523315`,
`x(−0.75) = 106.40625`, `x(1.83) = 178.96875`, area centre
`91.65768773935295` and `112.53095603212228`, leader `145.97785598356595` →
`133.91142393426378`, label `124.41142393426378`. `house_figure.py` self-checks
all nine on every run.

### The four things that actually caused the reported defects

1. **There are NO dashed cut-off lines.** The vertical edge of the shaded
   region path *is* the cut-off marker. Four repair passes chased "the value
   overlaps the line" — the house has no line to overlap. Delete the dashed
   line and the defect cannot recur.

2. **The operators live OUTSIDE the SVG.** `=` and `−` are separate elements
   between the panels. Ours were `<text font-size="13">` inside a 743-wide
   canvas, sitting against 10px labels — which is the "maths is displayed in a
   large font" complaint, verbatim.

3. **Three panels are three separate 255×175 SVGs**, not one wide canvas with
   `translate()` groups.

4. **The mean label is CONDITIONAL.** The house prints `0` at the mean when it
   clears the nearest cut-off label and emits an *empty* text element when it
   does not — both states appear in the same shipped figure set. It is neither
   "always label the mean" (which caused 382/400 and 902/1050) nor "never label
   it" (which an earlier pass assumed, and which is wrong).

### What is deliberately NOT copied

| | why |
|---|---|
| CSS classes (`stat-curve`, `area first disable`, `stringLabel`) | QB does not load that stylesheet — see §7 |
| `fill="none"` on the region | the fill comes from those classes; QB needs it inline |
| `role="presentation"` on the root | QB follows the official Question Builder a11y pattern — see §6 |
| the black-only palette | we keep the QB palette so this figure matches the question-statement figure above it |

---

## 1. Every axis label sits on ONE baseline

No value is ever dropped to a second line to make room. All three references
hold this even when labels are close: the practice figure puts
`−4  −1.34  −0.49  4` on a single baseline, and `−1.34`/`−0.49` are adjacent.

**This is the rule that was broken.** 35 of 40 figures in 6.2.CQ2 had a label
pushed onto a second baseline — the author working around labels too wide for
the space. A dropped label is what a reviewer sees as "not aligned in proper
order", and what a reader describes as "the font is too big": the type is too
large for the room, so the layout broke to accommodate it.

## 2. Give the figure enough coordinate space

The room comes from the coordinate space, not from the rendered size.

| | coordinate width | rendered | px per unit |
|---|---|---|---|
| learn screen | 900 | 520 px | **0.58** |
| QB Chapter 6 | 320 | 440 px | **1.38** |

The learn screen gives itself ~2.4x more coordinate space per rendered pixel,
which is the entire reason its labels never collide.

**Scaling the image does not help.** Rendering the same viewBox larger scales
text and gaps together; the overlap in user units is identical. Only the RATIO
of label width to label spacing matters, and that is changed by widening the
coordinate space (or shrinking the type, which costs legibility).

Worked example -- `382` and `400` are 13.5 units apart and a three-digit label
at 10.5pt is ~19 units wide:

    font 10.5pt, viewBox 320, width 440   ->  gap  -7.4 px   (overlap)
    font 10.5pt, viewBox 560, width 700   ->  gap  +5.9 px   (fits)
    font  6.3pt, viewBox 320, width 440   ->  gap  +2.2 px   (illegible)

## 3. A value that cannot sit inside its region gets a leader line

Where a shaded region is wide, the value goes inside it. Where it is too narrow,
the value goes outside with a short rule drawn into the region. The learn screen:

```html
<text class="svgMath" text-anchor="middle" x="20" y="90">0.0465</text>
<path class="line strokeAxis" d="M30 95 l 15 33"></path>
```

The practice page uses the same device for an unknown area, with `?` in place of
the value.

**Do not delete the label instead.** An earlier repair pass removed all 24 area
values from 6.2.CQ2 on the grounds that they did not fit. Both the textbook and
the learn screen keep them. Measured afterwards, 19 of the 24 already sat inside
their region correctly; only 5 needed a leader.

## 4. Label the axis endpoints

The practice figures label the ends of the axis (`−4` … `4`). It gives the axis
an explicit scale and lets interior ticks be placed honestly rather than
crowded near the mean. QB figures omit this.

### Measured house geometry (practice-page figure, 2026-08-13)

Taken from the shipped SVG, not inferred from a screenshot:

| | value |
|---|---|
| canvas | 255 x 175, **no viewBox** — 1:1 pixel coordinates |
| axis | 225 px for z in [-4, 4] = **28.1 px per z** |
| tick | 3.4 px below the axis |
| axis label baseline | **18.4 px below the axis, all labels on one line** |
| value leader | **vertical** line from the curve up to the label; label sits 9.5 px above the leader's top |
| type | 10 px Arial = 3.9% of canvas width |

The learn screen draws its leader **diagonally** and the practice page draws it
**vertically**; both run from the value into the region it names. Either is
house style. What is not house style is a value floating near a region it does
not touch.

Note the type here is 3.9% of canvas width against our 3.3% — the house figures
are not using *smaller* text than ours. They avoid collisions by spacing the
data across more of the canvas, which is rule 2.

## 5. Typography

- **Numerals in a lining-figure face.** Georgia is an *oldstyle* face: its `0`
  is x-height and ring-shaped, which is why the review reported "the value 0
  appears similar to the alphabet O". That is a font-selection defect, not a
  content one. Letters stay in the serif so `x`, `z` and the Greek still read
  as mathematics.
- **No label larger than the panel type.** 6.2.CQ2 shipped `−` and `=` at
  font-size 20 against 10-13 labels.
- **Spaces around the equals** — `z₂ = 2.00`, matching all three references.
  QB figures set it closed up as `z₂=2.00`.
- **Figure precision matches the step's answer accuracy.** CQ2's z-labels
  carried 4 decimals while its Step-By-Step grades to 2.

## 5a. MathML numerals on a figure (verified in QB, 2026-09-02)

**This is the default for every number on a figure** (2026-12-03, Hala: "Yes,
update the rule"; Elite asked for it on Chapter 6 in 2026-08/09 and again on
7.1.CQ8). Until then this section read "plain `<text>` remains the default; use
this only when a reviewer asks", so only Chapter 6 was converted and later
figures shipped plain numbers. Build with plain `<text>`, check collisions, then
run `scripts/svg_math_labels.py` (`mathify(svg)`) as the last step;
`validate_format_b.py` reports a plain-text number as an ERROR. Words (the axis
name, legend words) and a year on its own stay plain text. It is a typographic
change, not an accessibility one (the drawing sits inside `<g aria-hidden>`, so
a screen reader never sees these labels either way; the sr-only description
still carries the content).

**The form.** `<foreignObject>` → XHTML `<div>` → `<math>`. The `<div>` is
load-bearing twice over: `foreignObject` takes no `text-anchor`, so the `<div>`
does the centring over a fixed width, and it is the only element of the three
that accepts a `style` attribute for size and colour.

```html
<foreignObject x="{cx-60}" y="204" width="120" height="22">
  <div xmlns="http://www.w3.org/1999/xhtml"
       style="font-size:11px;line-height:1;text-align:center;width:120px;color:#1e5631;font-weight:700;">
    <math xmlns="http://www.w3.org/1998/Math/MathML"><mn>97.32</mn></math>
  </div>
</foreignObject>
```

- **11px**, not 12. MathML renders serif and optically larger than the sans
  `<text>` it replaces, so 12 reads as the "maths in a large font" complaint
  this whole document exists to prevent. 11 is the ceiling of §5's 10–11
  rendered-pixel range; the 460-wide canvas is 1:1, so nominal = rendered.
- **The labels will not *match* the plain ones, only clear them.** MathML is
  serif, the tick labels are sans. Converting the numerals changes the look of
  every figure in the question — get that approved before a bulk pass.
- **Collision threshold rises to ~40px centre-to-centre** (vs ~34.5px for 12px
  sans), because serif digits are wider. At 11px, any boundary within ~0.55σ of
  the mean will overlap it. Across 6.4's four RD questions that fired on 5 of 32
  iterations — treat it as systemic, not a per-figure surprise.
- **When it fires, the mean moves to the top of the dashed line** (§0.4's
  conditional, and 6.3.CQ3/CQ6's remedy), carrying its own MathML:
  `mean = <math><mn>98.25</mn></math>`. Never shrink one iteration's type to fit,
  and never drop a second baseline under it — both are defects elsewhere in this
  document.
- **Regenerate the sr-only description from the labels actually drawn.** When
  the mean leaves the tick row, the description must stop saying the axis is
  marked there. Sighted and non-sighted versions disagreeing is the failure the
  SME called indefensible on 6.2.CQ2.
- **Word export does not apply** to a figure referenced only from `solution` —
  tutor fields do not print or export (SKILL.md §4b). Check the field before
  treating `foreignObject` rasterisation as a risk.

## 6. Accessibility

The four-part shape from `ACCESSIBILITY_MARKUP_STANDARDS.md` §4b, **as revised
2026-08-18 (Syam)**: `role="img"` + `aria-labelledby="[…]-name"` naming the
short `<title id="[…]-name">` ONLY, + `aria-describedby="[…]-desc"` pointing at
the description in a trailing `<div class="sr-only" id="[…]-desc">`, with a
`<g aria-hidden="true">` around the graphics. Ids follow the SVG Best Practices
convention `[PRODUCT][SUBTYPE][LESSON][SCREEN]`, lower case, unique per figure,
e.g. `beg4qb64cq5jit3-name` / `-desc` (BEG 4e Chapter 6, migrated 2026-10-28 by
QB-source `fix_ch6_figure_aria_2026-10-28.py`). The old
`aria-labelledby="[descId] [titleId]"` form is retired.

**`.sr-only` is confirmed present in the platform CSS** (2026-08-13). The
practice page uses the class itself for its own descriptions:

```html
<span id="liveRegion_…" class="liveRegion">
  <span id="spanDesc_…" class="sr-only" aria-live="assertive">…</span>
```

This settles the one risk that could not be checked from the JSON: the sr-only
divs added to the Chapter 6 figures render hidden, not visibly on the page.

### Three surfaces, three patterns

The platform is not internally consistent, so do not take a figure you find as
authoritative just because it ships:

| surface | root | description lives in |
|---|---|---|
| learn screen | `role="img"` + `aria-labelledby` | `<title>` + sr-only sibling |
| practice page | **`role="presentation"`** | per-region `<title>`/`<desc>` + sr-only live region |
| QB (this standard) | `role="img"` + `aria-labelledby` (title) + `aria-describedby` (description) | `<title id>` + trailing sr-only div |

### Open platform defects (raise with Hawkes engineering, not fixable in content)

A WAVE scan of a rendered 6.2.CQ2 (2026-08-13) returned 15 errors, 0 contrast
errors, AIM 7.1. **None of the 15 are content defects.** Checked against the
question's own markup:

| WAVE error | count | ours? |
|---|---|---|
| Missing form label | 6 | no — the question emits no `<input>` and no `<label>` |
| Empty form label | 2 | no — same |
| Empty heading | 2 | no — the question contains zero `<h1>`–`<h6>` |
| Empty link | 5 | no — the question contains zero `<a>` |

**Verified in the live DOM** (practice player, 6.2.CQ2 rendering, 2026-08-13 —
not inferred from source):

*Empty form label — the student-facing one.* The platform already builds the
label and wires it BOTH ways. It simply never fills it in:

```html
<label class="sr-only" id="QBase1_input_AriaLabel" for="QBase1_input"></label>
<input id="QBase1_input" aria-labelledby="QBase1_input_AriaLabel" …>
```

`for` is correct, `aria-labelledby` is correct, the target resolves — and its
text content is `""`. So the accessible name computes to empty and a screen
reader announces "edit, blank" on every answer field, in every question, in
every product. **The fix is to populate that existing label**; no new markup
and no wiring is needed. An earlier draft of this note guessed the prefix span
was unwired — that was wrong, and the real defect is smaller and easier to fix.

*Missing form label — not student-facing.* All 6 are the instructor Problem
Case dialog: `ddlProblemCases`, `ddlParts`, `ddlSeeds`, `txtPartID` and two
unlabelled radios. Worth fixing, lower priority.

*Empty heading / empty link.* Zero on the rendered practice page and zero in
its `Portal/Chatbot` iframe. Those 7 come from another view; re-scan to locate.

### Confirmed working (measured, so stop re-litigating it)

- `.sr-only` computes to `position:absolute; width:1px; height:1px;
  clip:rect(0,0,0,0); overflow:hidden` — visually hidden, available to AT.
  This was previously only checked in the stylesheet source.
- Our figures survive the render intact: `role="img"`, `aria-labelledby`
  resolving to **both** the description and the title, and the
  `<g aria-hidden="true">` wrapper in place.
- 0 contrast errors with the QB palette (`#173a63` on `#a9c7e8`,
  `#222` on `#f8f2bd`).

This is the second platform-side finding, alongside `role="presentation"`
below.

---

Ours follows the official "Question Builder Accessibility Support" document.
The practice page's `role="presentation"` on the root is the outlier — it tells
assistive technology to ignore the graphic outright and relies on the live
region instead. Worth raising with Hawkes engineering; it is a platform
question, not a content one.

The learn-screen figure already does exactly this, which is a useful
confirmation that both sides now agree. Two things to check when auditing one:

- **Does the sr-only id actually resolve?** The learn screen's
  `aria-labelledby` names a `…-sronly` id that is not inside the `<svg>`. That
  is correct *if* the sibling div exists after `</svg>` — and a silent failure
  if it does not, because the figure then announces only its short title.
- **`<var>` inside an SVG `<title>` is inert.** `<title>` content is plain text
  in the SVG namespace. The name still computes correctly, but the element does
  nothing and a sanitiser could take the letter with it.

## 7. What NOT to copy from the learn screen

The learn screen styles everything with CSS classes (`svgMath`, `fontLarge`,
`strokeAxis`, `primaryStroke`, `secondaryFill1-25`) and builds curves from
`<defs>` + `<use>`.

**QB content does not load that stylesheet.** Measured across lesson 6.2: 1,000
of 1,099 `<text>` elements carry an inline `font-size`, and **zero** use a
`class`. Adopting the learn-screen markup would drop every label to browser
defaults — black Times at ~16px, no shading colours. Match the learn screen on
what a student sees; keep inline styling underneath.
