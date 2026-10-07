---
name: hawkes-interactive-html
description: Build a self-contained, Hawkes-conformant interactive HTML widget for a Stats "Learn Screen" example, name it by the house convention, and generate a print-ready QR code pointing to its hosted URL. Use this WHENEVER building or creating an interactive HTML for a Hawkes BEG/DBS/CLC/stats lesson example — normal-curve explorers, slider/canvas widgets, "Example X.Y.Z" interactives, learn-screen widgets for the GT CMS / Gutenberg, anything that gets embedded via iframe or hosted for a QR code. Also trigger on "build the explorer/interactive", "make a widget + QR", "recreate the HTML to the style guide", "interactive for lesson 6.x", or any request to produce a QR for a hosted interactive. Even if the user only asks for the HTML (no QR) or only the QR (no HTML), use this skill so the conventions and naming stay consistent. Also covers the choice-block CSS every CYU shares (2-column grid, no flex growth, never centred) and the frame and sizing rules for Interactives and Check Your Understanding widgets — trigger on "how wide is the widget", "max-width", "744", "712", "frame size", "widget height", "min-height vs height", "it looks squished", "the font is too small", "taller images", "bigger font", "GT Dimensions control", "the embed crops it", "renders on a phone", "iPhone Pro Max", "QR code scan", "standalone widget", "white space at the bottom", "inner scrollbar", "collapse breakpoint". Also owns the title bar every CYU and Interactive opens with (style C: a white badge with the family icon, the label Check Your Understanding or Explore the Concept, and the widget title under it, matching the print margin note); trigger on "title bar", "header bar", "the bar at the top", "badge", "check mark icon", "pointer icon", "Explore the Concept", "margin note icon".
---

# Hawkes Interactive HTML + QR

Produce a Hawkes Stats "Learn Screen" interactive as a **single self-contained HTML file**, named to convention, plus a **print-ready QR code** pointing to where it will be hosted, plus the **embed snippet** for the GT CMS. These conventions were hard-won; follow them exactly to avoid the failure modes called out below.

## Deliverables (per interactive)

1. The widget HTML (self-contained, responsive, embeddable) — named + filed per **Output location & naming** below.
2. `<name>_QR.svg` and `.png` — print QR (run `scripts/make_qr.py`), when a QR is requested.
3. The embed snippet (iframe + resize listener) for pasting into the GT CMS — see "Embed snippet" below.

Build in `/mnt/user-data/outputs/` first, then save the final HTML into the content repo at the
designated folder below, and present it.

## Output location & naming

**Finding the content repo:** save into the connected folder that contains the top-level
`BEG/`, `DBS/`, and `DIS/` product folders (the content repo, e.g. `beg-evaluation`). If no such
folder is connected, ask the user to connect it before saving — never leave the final file in the
scratch/outputs folder.

Save every learn-screen widget into the content repo, keyed by product family, version, type,
and chapter — **never at the repo root**:

    <FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/

- `<FAMILY>/<VERSION>` = e.g. `BEG/BEG4`, `DBS/DBS2`, `DIS/DIS4`
- `ch<NN>` = `ch` + two-digit chapter from the number (6.1.1 -> `ch06`; 5.1 -> `ch05`)
- `<TYPE>`, folder, and filename depend on which of the three learn-screen types it is:

| Type | Folder | Filename |
|------|--------|----------|
| Worked-example interactive | `Interactives/ch<NN>/` | `Example_<chapter.section.activity>_<descriptor>.html` |
| Section-level interactive (not tied to one example; former lessons/tools) | `Interactives/ch<NN>/` | `Interactive_<section>_<Name>.html` |
| Check Your Understanding | `Check_Your_Understanding/ch<NN>/` | `CYU_<section><letter>_<Topic>.html` |

Examples:
`BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`,
`BEG/BEG4/learn-screen/Interactives/ch05/Interactive_5.1_Three_Coin_Game.html`,
`BEG/BEG4/learn-screen/Check_Your_Understanding/ch06/CYU_6.4a_z_from_Area.html`.

## Naming

Filename pattern per type is in the **Output location & naming** table above. General rules:
- Keep the filename **stable** — the hosted URL and the QR are derived from it. Renaming breaks the QR.
- The `<title>` and the on-page title (the second line of the title bar) use the full title, not the filename.
- **Worked-example interactive:** `Example_<chapter>.<section>.<example>_<short-descriptor>.html`, e.g. `Example_6.1.1_explorer.html`.
- **Section-level interactive** (former lessons/tools, not tied to one example): `Interactive_<section>_<Name>.html`, e.g. `Interactive_6.2_Normal_Area.html`.
- **Check Your Understanding widgets:** section-level, named `CYU_<section><letter>_<Topic>.html`, e.g. `CYU_6.4a_z_from_Area.html`. `<letter>` is `a/b/c` for the 1st/2nd/3rd CYU in that section — always include it (start at `a`) so adding a second never forces a rename. The title bar reads `Check Your Understanding` with the CYU's own title under it, never an example number (see **Title bar (style C)**).

## Check Your Understanding (MC) widgets — ALWAYS ITERATED

A "Check Your Understanding" (CYU) is the multiple-choice practice widget that follows a worked Example. Reference build: `Example_6.3.3_check_understanding.html`. Required format:

- **Card / header:** royal-blue card (`#125A9B` border + header bar) — the Check Your Understanding family colour; the header is the style C title bar: check badge, the label `Check Your Understanding`, and the CYU's title under it, never the example number. See **Title bar (style C)**. Completed-segment bars use the light tint `#8FB4D4`.
- **Feedback colours are semantic, not brand.** Correct feedback stays green (`#1f9d57` on `#effaf1`, border `#bfe6cb`) and incorrect stays red (`#d14b4b` on `#fdeeee`, border `#f0c4c4`). Never repaint these to the family colour — they signal right/wrong, not identity.
- **Structure:** a short `.context` line stating the distribution, a multi-part navigator (`Question 1 / 2 / 3` with prev/next arrows + segment bars), one MC question per part (`Part a.`, `Part b.`, ...), a 2-column `.choices` grid, and a feedback panel.
- **No bell curve / figure.** A CYU is text + choices only — do NOT include a bell-curve SVG or any figure. (Dropping it keeps the widget inside the frame and focuses the question on the computation.)
- **Size:** `max-width:740px` — the standard width every learn-screen widget targets — and a `min-height` floor (CYU uses `min-height: 460px` on the card) — see **Embed frame** below. The navigator swaps parts in place, so verify the tallest part (longest choices + feedback open) reads well; if it needs more room, raise the floor and the GT Dimensions height rather than shrinking type. Never a fixed `height`, and nothing a student reads below **14px** (see the Type row under **Embed frame**).
- **MC + EE + solution (all three required):** every choice carries feedback. The **correct** choice's feedback contains the full worked **solution** (e.g. `z = (x - μ)/σ = (54 - 60)/4 = -1.5`). Every **distractor** carries an **error explanation (EE)** that names the specific mistake (reversed subtraction order, forgot to divide by σ, divided by the mean, etc.) and shows the correct step.
- **Assess the example's exact objective, do not copy it.** Use the same skill the Example teaches and the same abstract style (e.g. "Consider a normal distribution with a mean of μ = … and a standard deviation of σ = …"). Do NOT reuse the example's exact numbers and do NOT invent a real-world scenario unless the Example itself uses one.
- **Technology Instructions button (whenever the CYU uses a calculator function):** add the Function Finder popup — a `Technology Instructions` button in the header that opens the hosted Function Finder filtered to the exact function the CYU practices. Include it for any CYU whose answer comes from a tool function (normal area, inverse normal, binomial / Poisson / hypergeometric probability, 1-Var stats, etc.); OMIT it for concept-only CYUs with no computation ("normal / Poisson / hypergeometric or not?", identify-the-distribution, pure z-score conversion). See **Technology Instructions button (Function Finder popup)** below.

**ITERATION IS MANDATORY — never hardcode the numbers.** A CYU must regenerate fresh values (mean, standard deviation, x-values, etc.) on every page load, and expose a **"New values"** control that rebuilds them on demand. The prompts, all four choices, the per-distractor error explanations, the worked solution, and the figure must ALL be derived from the generated values — nothing static. Generate so answers stay clean (e.g. pick σ and integer deviations that yield a ≤ 2-decimal z), keep the four displayed choices distinct, and shuffle their order. Verify with a many-iteration loop that the displayed answer always equals the recomputed value and every part always has four distinct options. For values sampled from N(μ,σ) for a **non-negative** quantity, also keep **σ ≤ μ/3** so the curve never crosses 0 — after choosing μ and σ, resample when `sigma * 3 > mu` (e.g. `if (sigma * 3 > mu) return genVals();`). This is exempt for pure standard-normal (z) drills and quantities that can legitimately be negative (returns, temperature changes, z-scores).

### Choice block — the house CSS, copied verbatim (BINDING)

Every CYU uses the SAME choice block, whatever the answers are — one-word labels,
percentages, decimals, or stacked MathML fractions. Reference build:
`CYU_3.2b_Coefficient_of_Variation.html`. Copy these rules as they stand:

```css
#hw-cyu .choices { display: grid; grid-template-columns: 1fr 1fr; gap: 7px 10px; }
@media (max-width: 430px) { #hw-cyu .choices { grid-template-columns: 1fr; } }
#hw-cyu .choice {
  display: flex; align-items: center; gap: 11px; border: 1px solid #125A9B; border-radius: 8px;
  padding: 8px 14px; font-size: 13.5px; background: #fff; cursor: pointer; transition: background .12s, border-color .12s;
}
```

Two sanctioned variants, nothing else:

- **Sentence-length answers, or three of them** — one column:
  `#hw-cyu .choices { display: flex; flex-direction: column; gap: 8px; }` (reference: `CYU_5.4d`).
- **Three short answers side by side** — `grid-template-columns: repeat(3, 1fr)` with the
  one-column media query moved to `max-width: 560px` (reference: `CYU_3.3b`).

**Never add flex growth to the choice block.** `flex: 1 0 auto` on `.choices` (or
`flex: 1 1 auto` on `.choice`) makes the block absorb the card's leftover height, so a
button holding one fraction stretches to the height of a paragraph. The slack is
supposed to fall BETWEEN the choices and the action row — `.actions { margin-top: auto }`
in the skeleton already does that, which is why the reference builds look right without
touching `.choices`.

**Never centre or cap the choice block, and never centre inside a tile.** No
`max-width` / `margin: 0 auto` on `.choices`, no `justify-content: center` on `.choice`.
The tiles run the full card width, flush left under the prompt, radio dot on the left
edge. A centred, narrowed block floats away from the left-aligned prompt above it and
reads as a different component.

*History (Aug 2026): 4.1a and 4.1b were the only two widgets in the corpus that added the
growth, and every attempt to fix the resulting tall tiles by centring or capping the block
made it look more wrong, not less. Both are back on the house rule.*

## Technology Instructions button (Function Finder popup)

CYU and worked-example widgets whose answer comes from a **calculator function** carry a
`Technology Instructions` button in the header. Clicking it pops up the hosted **Function
Finder** (the "Technology Instructions" tool) filtered to the exact function the widget practices,
so a student who forgets the TI-84 / Excel / Desmos / R / Minitab / … syntax can get it without
leaving the question.

**Include it** whenever the answer is produced by a tool function. **Omit it** for concept-only
checks with no computation (e.g. "is this normal / Poisson / hypergeometric or not?",
identify-the-distribution, or a pure z-score formula conversion) — there is no function to show.

**How to add:** paste `assets/tech_instructions_button.html` just before `</body>` and set the one
`QUERY` variable near the top of its script. Everything else — button, modal, scoped styles,
open/close, Esc + backdrop-close — is in the partial. It renders a white pill with navy text in the
header and is **frame-safe**: the popup is `position:fixed` and fills the iframe's own viewport, so
it fits the GT embed frame, a resize-listening iframe, and a from-disk open alike WITHOUT
growing the widget at all (verified: a 396 px modal inside the frame).
Do NOT grow the widget or post a taller height to open the popup — that would violate the fixed-frame
constraint above.

**Set `QUERY` to the function or topic the widget uses:**
- One function → `QUERY = "op=<slug>"` (the finder hides its search bar and shows just that card).
- A whole distribution → `QUERY = "topic=<Topic>"` (shows every tool in that family — use when the
  widget mixes P(X = x), P(X &le; x), tables, etc.).

Common mappings (BEG ch. 5–6):

| Widget covers | `QUERY` |
|---|---|
| Standard-normal area, normal probability, continuity correction | `op=normal-probability-cdf` |
| z from a given area | `op=inverse-normal` |
| Binomial probability (any of P(X = x) / P(X &le; x) / table) | `topic=Binomial` |
| Poisson probability | `topic=Poisson` |
| Hypergeometric probability, mean &amp; SD | `op=hypergeometric-distribution` |
| Expected value &amp; SD of a discrete distribution (1-Var stats with probabilities) | `op=descriptive-statistics-one-variable` |

Slugs are `slugOf(function name)` (lowercase, non-alphanumeric → `-`); when two functions share a
slug the finder appends `-2` (e.g. binomial P(X &le; x) = `binomial-probability-p-x-x-2`). Prefer a
single-function `op=` unless the widget genuinely spans a whole family. The finder's host is the same
canonical Azure host as the **Hosting** section — the partial keeps it in ONE constant, and the popup
URL appends `&compact=1` (compact embed mode). Change the host in one place on migration, exactly like
the QR base.

## HTML build rules (non-negotiable)

Start from `assets/skeleton.html` and fill it in. The skeleton already encodes the document shell, the example header, and the iframe auto-resize. For a CYU/example that uses a calculator function, also append `assets/tech_instructions_button.html` before `</body>` (see **Technology Instructions button** above).

**Document shell**
- Full document: `<!DOCTYPE html>`, `<html lang="en">`, `<head>` with `<meta charset="utf-8">` AND `<meta name="viewport" content="width=device-width, initial-scale=1">`. The viewport tag is what makes it size correctly on phones — without it, mobile browsers render at ~980px and shrink everything (the "looks tiny on the phone" bug).
- `<title>` = the example title.

**PURE-ASCII source — critical.** Never put raw multibyte characters (μ, σ, ×, —, ·, en/em dashes) directly in the file. The GT CMS / hosts can serve as Windows-1252 and mangle them into mojibake ("Î¼ â€" Ïƒ"). Instead:
- In HTML text: use entities — `&mu;` `&sigma;` `&middot;` `&mdash;` `&minus;` `&times;` (or numeric `&#956;` etc.).
- In JavaScript / canvas strings: use `\uXXXX` escapes — `'μ − σ'` for "μ − σ".
- After building, verify with: `grep -nP '[^\x00-\x7F]' file.html` → must return nothing.

**Conformance to the Word-doc style guide** (the source of truth for Gutenberg HTML files)
- Example title: `<h3>Example X.Y.Z: Title In Headline Caps</h3>` — colon after the number, headline-style caps. Wrap the widget in `class="example"`. (`class="example completion"` for completion examples.)
- Lesson/section titles (`<h1>`/`<h2>`) carry NO numbering or lettering.
- Solution: a SINGLE `<p class="solution">Solution</p>` for the whole example, even multi-part — never one per part, no colon, not plural. An interactive explorer usually has NO Solution block at all (its tabs/lenses are exploration, not a worked solution); if you must show the worked solution, it's one Solution header with parts beneath.
- Other documented classes when they apply: `table-data`/`table-stat` (tables), `aside role="note"` (blue note), `div class="cautionBox"` (red caution), `<kbd>`/`<samp>` (calculator input/output), `<p class="source">` (citations).

**Math**
- Symbols in PROSE → native MathML, no MathJax dependency: `<math xmlns="http://www.w3.org/1998/Math/MathML"><mi>&#956;</mi></math>`. Renders in all current browsers; degrades to showing the glyph as text otherwise.
- Symbols painted on a `<canvas>` (axis labels, μ−σ markers) → **cannot** be MathML; draw them as `\uXXXX` glyph strings. They are part of the figure, like labels baked into an image.

**Fonts** — web-safe / system only, no external font downloads:
- Serif (body, prompt, figure labels): `Georgia, "Times New Roman", serif`.
- Sans (UI, controls, title): `system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`.
- If the platform standardizes on a specific face, set the widget text to match it or to `font-family: inherit` for embedded use (but keep an explicit stack for the standalone QR page).

**Styling & responsiveness**
- These self-contained files are exempt from the "no inline styles" Best-Practices rule (the Word doc governs them), so a scoped internal `<style>` is fine. Scope ALL CSS under a unique wrapper id (e.g. `#hw-explore`) so it can't collide with the host page.
- **Colour contrast is a build rule, not a review note.** Text (including captions, hints, instruction lines and `::placeholder`) needs **4.5:1** against the surface it actually sits on; icons, chart axes, meaningful strokes and control borders need **3:1**. Disabled controls and `aria-hidden` decoration are exempt — do not darken them. Full rule + the retired-grey table: `hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md` §7.
- **Never use these greys** — they are retired and each one shipped a real failure: `#8a96a3` (3.01:1), `#7a7f84` (4.04), `#9aa0a6` (2.64), `#b0a898` (2.36), `#6a6f76` (4.43), `#777` (4.48). Approved replacements in order: `#6d7681`, `#70757a`, `#71757a`, `#7a7469`, `#676c73`, `#757575`.
- Fluid widths (max-width container, `margin:0 auto`), a mobile breakpoint, and any `<canvas>` must redraw to its container width (read `clientWidth`, handle `resize`, scale by `devicePixelRatio` for crispness). Keep a fixed y-scale on data plots so heights stay comparable as sliders move.

**iframe auto-resize** (already in the skeleton): the widget posts its content height to the parent so an embedding iframe can size itself. Guard with `if (window.parent === window) return;` so it's a no-op when opened standalone.

**Verify before delivering**
- `grep -nP '[^\x00-\x7F]' file.html` → clean (no output).
- Extract the inline script and `node --check` it → no syntax errors.
- `python scripts/check_contrast.py file.html` → `all clear`.
- `grep -n "aria-label" file.html` → only interactive controls. Any hit on a `<math>`, `<span>`, `<code>`, `<canvas>` or `<svg>` is a sec 0 violation.
- `grep -n "sr-only" file.html` → the CSS rule is present, not just the spans.
- **Gate on the audit.** `python tools/a11y/audit_a11y.py <file-or-dir>` exits 1
  on any ERR, so it can fail a build. It is the ONE audit in the repo -- do not
  add a second one beside it. Chapters 2-6 are at 0 ERR as of 2026-08-27; keep
  them there.
- **Then the four jsdom suites** in `tools/a11y/`: `ti_keyboard_test.js` (dialog
  focus and containment), `cyu_keyboard_test.js` (arrows move, Enter commits),
  `newvals_announce_test.js` (the regenerate control announces),
  `canvas_runtime_test.js` (figures named in the rendered DOM). Each was written
  against a real defect and fails on the pre-fix files, so a pass means
  something. Run one against a known-bad file before trusting a green result.
- **Check the RENDERED DOM, not the source, for anything a script sets up.** Two
  findings in Aug 2026 were phantom: canvases that look unnamed in the HTML are
  converted on `DOMContentLoaded`, and a figure's `<title>` is built in JS. Both
  were "fixed" before anyone loaded the page.
- Extract the script and `node --check` it after any a11y edit — the canvas rewiring is the step most likely to break syntax. It flags any pair under its floor, any retired grey, and warns when a colour passes on white but would fail on the page bg `#eef0ea`. It cannot judge text sitting on a screenshot or tell decorative from meaningful, so eyeball the built widget too.

## Embed frame — NOT a hard constraint any more (corrected Aug 2026)

**The old rule in this section was wrong twice over, and the second version did
real damage.** It said the Embed/HTML block "does NOT honor a height field" and
that "the Dimensions Width/Height fields silently do nothing", and concluded:
design every widget to fit `≤ ~470px` tall. Both halves are false.

- **GT's Embed Media block has a working Dimensions control** — Width × Height
  with an Apply button. Height is settable. Whatever number you set becomes the
  iframe's `height` attribute.
- **Width is a standard 740px, not a moving target.** Every learn-screen widget
  declares `max-width:740px` and is meant to REACH it, so CYU, Interactives and
  OT are the same width as each other in a lesson. The card still shrinks below
  740 in a narrower frame (a tab block, a phone, a QR scan) — what changed is
  that 740 is the number to design to, not a ceiling to stay under. The `744`,
  `712`, `660`, `568` and `534` figures this skill has carried at various times
  were each one snapshot of a container that moves; 740 is a decision instead.

**What that cost.** Designing to a 470px ceiling meant shrinking type to fit.
Six BEG4 interactives ended up with figure labels at **8–10px** — Mean vs Median
Showdown reached 8px, Balance Point 9px — against a Learn body size of ~14–16px.
That is a legibility and accessibility defect, and it was self-inflicted by this
section. Fixed Aug 2026: every size under 13px scaled up one step across 13
files, and the six regained `min-height: 470 → 560`.

### 14px, not 12px — the Learn-screen target (2026-09-08)

This section used to say "nothing below 12px", which is the floor the **August
19 audit** measured against — all 288 of its type-size findings are text *below*
12px. But a floor is not a target, and with only a floor written down the corpus
drifted onto it.

**To be clear about provenance:** the BEG4 accessibility testing spreadsheet does
NOT specify a type size. Its only size findings are that images and graph
elements are *too large* (systematic 32) and the Z-labels on the 6.2 graph. 14px
is a house decision here, made because it matches the Learn screen's own body
text — not a finding handed down from testing. Record it as ours.

Measured across ch01–ch06 on 2026-09-08, before any sweep:

| Family | Most common sizes |
|---|---|
| Interactives | 13px (98 declarations), 12.5px (88), 12px (74), tailing to 9.5px |
| Check Your Understanding | 12.5px (151), 14px (117), 12px (98) |

CYU is already close to 14. **Interactives are the family that lagged**, and they
are the ones to sweep. `Interactive_1.2_What_Does_Zero_Mean` (ch01) is the first
built to 14 throughout and is the reference: its card floor went 420 → 530px in
the process, which is the trade this section already demands — raise the height,
never shrink the type.

Two things learned doing it:

- **An uppercase micro-label does not survive the bump.** Set in caps at 14px a
  section label shouts. Drop the `text-transform:uppercase` and keep the weight.
- **Re-run `check_contrast.py` after the bump, not before.** Nothing about the
  ratios changes, but a colour that was only ever used at 12px in a corner is
  suddenly body text, and it is worth confirming which surface it lands on.

### Focus must land on what was just revealed (BEG4 testing, systematic 17)

Three findings in the BEG4 accessibility spreadsheet are the same defect wearing
different clothes, and all three are about a widget revealing content without
sending focus to it:

- **Systematic 17.** "After selecting the first radio-button option, feedback is
  displayed, but focus does not move directly to the feedback. Users have to
  navigate through the remaining radio-button options before reaching the
  feedback."
- **3.1 Learn 14 / 3.3 Learn 9.** A revealed "Next Step" button that cannot be
  reached directly with Tab; selecting a step "jumps straight to the math
  instead of reading content in order".
- **"Another Example" does not behave as expected.** A button named for an
  action has to perform it.

So, for any widget that reveals content in response to an answer or a step:

| Event | Focus goes to |
|---|---|
| An answer is selected | the **feedback panel** (`tabindex="-1"`), never the advance button — jumping past the feedback IS systematic 17 |
| An advance button reveals a new question | the **new question**, so Tab from there enters the answers (an Interactive's question step: its first answer choice, with the group named by the question; see rule 9) |
| An advance button reveals a summary | the **top of the revealed block**, so it reads in order |
| A new part or screen opens (tabs, Next, Back, Start) | the part's **heading** (`tabindex="-1"`), never the whole panel; see rule 11 |
| The student changes a `<select>` | **nowhere** — they are working in that control; announce in the live region instead |

Two consequences worth writing down:

- **Do not also announce the focused text in the live region.** Focusing it is
  what reads it; doing both makes a screen reader say it twice.
- **Give every script-focused block a visible ring.** `el.focus()` is a `:focus`
  without `:focus-visible` in most browsers, so a `:focus-visible`-only rule
  leaves a sighted keyboard user with no idea where they were sent.

Reference build: `Interactive_1.2_What_Does_Zero_Mean` (ch01).

### Writing the choices (what the 1.2 review cost)

Four defects, all found by a reviewer rather than by a tool, all cheap to avoid:

- **Every option must be a complete statement.** "Nothing &mdash; the scale stops
  at 400" is meaningless read on its own, and read on its own is exactly how a
  student meets it after the prompt scrolls out of view. Write "A score of 0 is
  impossible; the section scale stops at 200."
- **Every scenario needs a setting and enough of the scale for the numbers to
  mean anything.** "One student scored 1200" is not a question &mdash; 1200 out of
  what? Give the range in the stem: "The SAT Math section is scored from 200 to
  800."
- **Make each option pair strictly parallel, or length becomes the answer.**
  Measured on the 1.2 build before the fix: the correct answer was the longer
  tile in **8 of 10** scenarios, so always clicking the longer one scored 80%
  without reading. The fix is the same sentence with and without "not"; since
  the "No" answer is correct in half the items, the longer option is then correct
  exactly half the time. Check it, don't assume it.
- **Check the numbers against the world, not just the arithmetic.** A 12-minute
  mile is fine in a PE class and impossible at a track meet. A 40&deg;F high does
  not happen in Phoenix. A 600 SAT total is roughly the 1st percentile.

And one that only shows up in the tutor text: **for an interval variable, say
what a true zero WOULD look like.** Telling a student sea level was chosen leaves
them where they started; telling them that measured from the Earth's centre the
same two overlooks differ by 0.0001 shows what the real ratio is and why the 2
was never about the mountains. Kelvin for temperature, questions-correct for a
scaled score, years-elapsed for a calendar year, elapsed time for a clock.

### Verifying behaviour: the source will lie to you

**Static source cannot answer any of this.** Across the BEG4 corpus, 37 widgets
declare `role="radiogroup"` and only 4 contain `role="radio"` &mdash; the rest build
their options at runtime. A grep-based check reports them clean.

The repo's suites have a matching blind spot: `cyu_keyboard_test.js` skipped
**35 of 36 Interactives**, because it recognises one choice structure, and jsdom
has no canvas so a canvas widget throws before the code under test runs. A green
run over a directory can mean "nothing was tested".

So, when checking a behavioural rule across widgets:

- **Count what was tested, not what passed.** `28 passed, 15 skipped` is not a
  clean sweep.
- **Drive it in a real browser** (Playwright) when jsdom skips or the widget
  draws to canvas.
- **Wait a tick before asserting.** A widget that moves focus from a
  `MutationObserver` or a `setTimeout(0)` reports a false FAIL if you read
  `document.activeElement` synchronously.
- **Target the answer group.** Some widgets mark their FIGURES `role="radio"`
  too (`CYU_2.2b`), and a disabled figure button is not the thing under test.
- **Read the file before reporting a defect.** Two of the findings in the 2026-09
  pass were already fixed &mdash; `CYU_2.1a` and `CYU_2.3b` both guard a blank answer
  with "Fill in every cell first" &mdash; and were reported as open because the grep
  looked for wording they do not use.

`tools/a11y/sys17_focus_test.js` is the fifth behavioural suite, alongside the
four in `tools/a11y/README.md`. It drives each widget, clicks an answer and
asserts focus lands in the feedback:

```
node tools/a11y/sys17_focus_test.js <files>
```

Prove a suite can fail before you trust it. Copy a widget, reintroduce the
defect &mdash; for A2, add `commit(j)` to the arrow branch &mdash; and confirm the suite
catches it. Three times in the August pass a suite passed only because it was
reading the wrong path.

### Design rules now

| | Rule |
|---|---|
| Width | **`width:100%; max-width:740px` — BOTH, always.** `max-width` alone does nothing: the card is a flex item of `body{display:flex}`, and a flex item sizes to its CONTENT, so the card stops wherever its content stops and 740 is a number that never happens. Most widgets hide this because four sentence-length choice buttons or a nine-tool tab strip push the card out to 740 anyway; a widget whose content is narrow (a short prompt plus figures) renders visibly narrow beside its siblings while every declaration in it says 740. Found Aug 2026 on CYU 2.2a; 211 of 220 widgets were missing `width:100%`. **`max-width:740px` is the STANDARD, and it is a target.** Every learn-screen widget takes it — CYU, Interactives, and Other Technologies alike — so the three families line up when a student meets them one after another in a lesson. No fixed `width`; the card still shrinks below 740 on a narrow frame. Corrected Aug 2026: this row read "744px as a CEILING, never a target", which is why widgets shipped with inner figures capped well under the card and 50px of dead space down each side. Retarget swept 220 widget files and the three Finder iframes to 740. |
| Height | Use **`min-height`, never `height`**. A `min-height` floor can grow when content needs it; a fixed `height` cannot, and clips. |
| Type | **14px is the floor for anything a student reads.** It matches the Learn screen's own body text (~14–16px); type a step below that reads as a caption on the page it sits in. **12px is the absolute hard floor** — a remediation target, not a design choice. Figure micro-labels may go to ~10px only when the figure genuinely has no room. Never shrink type to hit a height budget — raise the `min-height` floor and the GT Dimensions height instead. |

### Page padding belongs to `body.hw-standalone`, never bare `body` (Aug 2026)

The skeleton shipped `body{padding:18px 14px}` unconditionally. That spends
**28px of a 744px embed and pins the card at 716px**, so a widget that correctly
declares `max-width:744px` still reads as narrow inside its own frame — the
ceiling is never reached, and the symptom looks like a width bug in the widget
rather than in the shell.

The padding exists for the **standalone** view — opened from a printed QR or from
disk — where the card would otherwise touch the window edge. In an iframe the
frame already supplies the margin. So it is conditional:

```css
body{ padding:0; }
body.hw-standalone{ padding:18px 14px; }
@media (max-width:480px){ body.hw-standalone{padding:10px 8px;} }
```
```js
if (window.self === window.top){
  root.classList.add('standalone');          /* height:auto, page scrolls */
  document.body.classList.add('hw-standalone');   /* shell supplies the margin */
}
```

Same frame test as the height rule above, and for the same reason: a width media
query measures the frame, not the device.

**Auditing this across the corpus — read before you sweep.** The page shell is
NOT the only rule matching `body{`. Every file also carries the reset
`html,body{margin:0; padding:0;}`, and a naive `body\s*\{` scan matches THAT
first and reports `padding:0` — clean — for a file that is actually broken. A
sweep in Aug 2026 was reported as "25 files affected" on exactly that mistake;
the true count was one. Parse the rule whose selector list contains a bare
`body` **and** whose declarations paint the page (`background`, `100vh`,
`justify-content`), and spot-check a few results by eye before trusting the
total.

**When you raise a widget's height, raise the GT Dimensions height to match.** The
CSS floor and the embed height are two separate numbers, and if they disagree you
get either dead white space or a cropped widget.

Both spacings of the width declaration exist in the corpus (`max-width:712px` and
`max-width: 712px`). **Sweep with a pattern, never a literal string** — a literal
replace silently missed 22 of 37 files during the Aug 2026 retarget, and the
verification grep shared the same blind spot and reported all-clear.

### Standalone (QR) vs embedded — height must adapt

A widget is reached **three** ways and a fixed height is right for only one:

| Context | Frame | Correct height |
|---|---|---|
| Embedded in the GT / Learn iframe | fixed height | the `min-height` floor, content scrolls or grows inside |
| Opened standalone from a printed QR | none | `height:auto`, the page scrolls once |
| Opened from a **section QR**, via a Finder modal | the Finder's iframe | the Finder sizes the frame from the height the widget posts |

The third row is the one that gets forgotten, and it is the one the **section QR**
takes: the printed section QR points at `Sections/chNN/Section_x.y.html`, which hands
off to a Finder, which opens the widget in a **modal iframe**. There
`window.self===window.top` is false, so `.standalone` never applies and the widget
cannot size itself. **The embedder must listen.** See "Finder modal" below.

Detect the **frame**, not the screen size:

```css
#hw-<id>.standalone{height:auto;overflow:visible}
```
```js
if(window.self===window.top){var _s=document.getElementById('hw-<id>');if(_s)_s.classList.add('standalone');}
```

A width media query cannot do this job. An iPhone **Pro Max (430px)** showed white
space plus an inner scrollbar while a standard iPhone (~390px) was fine, purely
because 390 falls under a `max-width:420px` breakpoint and 430 misses it. Raising
the breakpoint only moves the guess, and it cannot clear tablets without also
firing on a 608px tab embed, where `height:auto` would push content past the
iframe and clip it. `window.self===window.top` answers the real question and needs
no number.

Keep the postMessage resize code — it makes the widget correct in a Custom-HTML
iframe that listens — but it is not what makes the GT embed work.

### Finder modal — the embedder must listen (Aug 2026)

The widget half of this has always worked: all 167 BEG4 widgets post their height,
in one or both of these shapes.

```js
window.parent.postMessage({type:'hw-resize',    height: v}, '*');
window.parent.postMessage({hwExplorer:'height', value:  v}, '*');
```

**FIXED — all three Finders now listen (verified Aug 2026).** Each carries the
listener below plus `lastPostedHeight`, `eframeFloor()`, and a `flowFrame()` that
injects `#hw-otech{height:auto}` into the widget document. The `470px`
(Interactives, CYU) and `432px` (Other Technologies) still in their CSS are the
DESKTOP FLOOR, not a ceiling: the frame is set to
`Math.max(eframeFloor(), lastPostedHeight)`, so a widget posting 600 gets 600, and
the floor drops to 0 under `max-width:820px` because the mobile sheet hugs the
frame. **Do not "fix" these Finders again** — read them first. This paragraph
previously read "None of the three Finders listened", which survived the fix and
has since sent at least one build off to rebuild working code.

The history it describes was real: a hardcoded frame is a short window onto a
taller document, which is what a student saw after scanning a section QR — correct
content, wrong height, scroll-within-scroll. It cropped the six interactives raised
to `min-height:560/570px`, and cropped every OT widget by the 48px between the
432px frame and the 480px widget.

Any NEW page that embeds a widget must carry this listener:

```js
window.addEventListener('message',function(ev){
  var f=$('eframe');
  if(!f||!ev.source||ev.source!==f.contentWindow) return;   // ignore other frames
  var d=ev.data; if(!d||typeof d!=='object') return;
  var h=(d.type==='hw-resize'&&d.height)||(d.hwExplorer==='height'&&d.value)||0;
  if(h) f.style.height=Math.max(floor,Math.ceil(h))+'px';
});
```

Four things this needs to get right:

- **Clear the measured height on open** (`f.style.height=''`), or a tall widget's
  height leaks into the next one the student opens.
- **The sheet hugs the frame.** On mobile `.embox` is `height:auto;max-height:100dvh`,
  **not** `height:100dvh`. Locked to `100dvh` the sheet is full screen whatever is in
  it, so a widget shorter than the phone leaves an empty band — and the *same* band on
  every widget, since only the content varies. That symptom reads as "the window is
  fixed for all widgets"; the sheet is the cause, not the frame.
- **Floor of 0 on mobile**, the desktop CSS number above `820px`. Once the sheet hugs
  the frame there is nothing to fill. Flooring the frame at the visible area to close
  the band above does not work — it only recolours it from the `.embody` grey to the
  frame's white.
- **The modal must be a real flex scroller** — `.emhead{flex:0 0 auto}` and
  `.embody{flex:1 1 auto;min-height:0}`. Without `min-height:0` a flex item refuses
  to shrink below its content, so a tall iframe pushes the header off the top
  instead of scrolling under it.

**A width media query inside a frame measures the frame, not the device.** The modal
frame is roughly `deviceWidth - 18`, so a widget whose escape hatch is
`@media (max-width:420px)` flows on a 430px Pro Max (~412px frame) and stays clamped on
a **440px iPhone 16 Pro Max** (~422px frame). Interactives and CYU are safe here only
because they use `min-height` rather than a fixed `height` — this is the concrete payoff
of the `min-height` rule above. `#hw-otech` is not, and the Finder has to unclamp it by
injecting a rule into the frame document; see the same section in
`hawkes-other-technologies-widget` for the code. Test at **440 × 956** and
**430 × 932**: if only one is right, the breakpoint is still deciding the outcome.

CYU widgets post a *larger* height when their Technology Instructions popup opens
and the natural height when it closes, so the frame must be free to shrink as well
as grow. Don't clamp it with a `min-height` in CSS.

**Being unclamped is not enough — the frame must clear the widget's DOCUMENT, not
its root.** Interactives and CYU flow, but they are sized from the height the
widget posts (`root + 12`), and the document runs several px taller than the root;
`#eframe` is `box-sizing:border-box` with a 1px border, which eats 2 more. A frame
even 5px short leaves the iframe's own document a small scroll range, and on iOS
the touch goes to that document, moves 5px, hits its end, and never chains out to
`.embody` — the student swipes over and over and the panel barely moves. Measured
Aug 2026: all eight OT panels sat 5-6px short; CYU and Interactives share the
identical Finder height code, so patch all three. The fix is a convergence loop
(`fitFrame()`) plus a `ResizeObserver`, because a CYU popup and late-decoding
images both change the height after `load` — full code and the verification
procedure in `hawkes-other-technologies-widget`, "A frame 5px short is a MOBILE
bug". A desktop browser cannot reproduce it at any width: a mouse wheel over an
iframe chains to the parent, touch does not.

### Never put `about:blank` in `srcdoc`

All three Finders shipped this in `closeEx`:

```js
$('eframe').srcdoc='about:blank';     // WRONG
```

`srcdoc` takes its value as **HTML source**, so the frame renders a document whose
body is the literal text `about:blank` — and because **`srcdoc` outranks `src`**, every
later `$('eframe').src=WIDGETS[id]` in `openEx` became a no-op. The symptom is
distinctive: the first widget opens fine, then every widget after it shows a blank
panel reading "about:blank" until the page is reloaded. Use:

```js
f.removeAttribute('srcdoc'); f.src='about:blank';
```

`build_finders.py` already rewrites `$('eframe').srcdoc=WIDGETS[id]` to `.src=` on the
**open** path — the close path was missed, which is how this survived. If you add a
`srcdoc` anywhere in a Finder, clear it before setting `src`.

Reference builds: `CYU_3.2a_Choosing_a_Dispersion_Formula.html` and
`CYU_3.2b_Coefficient_of_Variation.html`. CYU never suffered the squeeze, because
its card floor was always `min-height: 460px` rather than a fixed height — which is
exactly why `min-height` is the rule above. All 21 CYU files sit at a 12px floor.

## Title bar (style C) -- CYU and Interactives (decided Oct 2026)

Both families open with the same title bar so they read as one feature, and
the PRINT margin note beside the example uses the same icon, label and title.
This replaces the old bars (a bare `Check Your Understanding` line on CYUs, and
the widget title alone, sometimes with an emoji or an `Interactive:` prefix,
on Interactives). Any older rule in this file that says the CYU header is
"literally Check Your Understanding" is superseded by this section.

| | CYU | Interactive |
|---|---|---|
| Bar colour | `#125A9B` (CYU family) | `#0E7C90` (Interactives family) |
| Badge icon | check mark | pointer with click rays |
| Line 1 (label) | `Check Your Understanding` | `Explore the Concept` |
| Line 2 (title) | the `<title>` text after `Check Your Understanding: ` | the widget's own title |

The print side menu shows a lighter teal (`#0F8EA6`). Do NOT use it on a bar:
white text on it is about 3.8:1 and fails AA at the title size. Keep `#0E7C90`.

**Layout.** A 40px white rounded-square badge (radius 9px) holds the icon in
the bar colour; to its right, the label at 17px bold over the title at 14px
semibold, both white, system sans. Bar padding `8px 16px 8px 10px` (CYU
`8px 18px 8px 10px`). Right-side items stay on the right: the CYU table and
Technology Instructions buttons, an Interactive's counter or score pill. The
bar never wraps on a computer: a long title wraps on the left, beside the
badge, and two buttons STACK in one column on the right, the same width
(decided Oct 2026; buttons that wrapped under a long title looked broken).
Only on a phone (560px and under) do the buttons drop below the title. The
reference-popup partial sets `.hdr.ti-flex{flex-wrap:wrap}`, which outranks a
plain `.hdr` rule, so the no-wrap rule must name `.hdr.ti-flex` too:

```css
#hw-cyu .hdr, #hw-cyu .hdr.ti-flex{ flex-wrap:nowrap; }
#hw-cyu .hdr-main{ flex:1 1 auto; min-width:0; }
#hw-cyu .hdr .ti-actions, #hw-cyu .hdr .ti-tools{ flex:0 0 auto; margin-left:auto; flex-direction:column; align-items:stretch; flex-wrap:nowrap; gap:6px; }
#hw-cyu .hdr .ti-actions .ti-btn, #hw-cyu .hdr .ti-tools .ti-btn{ justify-content:center; }
#hw-cyu .hdr > .ti-btn{ flex:0 0 auto; }
@media (max-width:560px){
  #hw-cyu .hdr, #hw-cyu .hdr.ti-flex{ flex-wrap:wrap; }
  #hw-cyu .hdr .ti-actions, #hw-cyu .hdr .ti-tools{ flex:1 1 100%; flex-direction:row; flex-wrap:wrap; justify-content:flex-start; margin-left:0; }
}
```

**CYU markup** (the bar keeps class `hdr`, so the reference-popup partial still
finds it and appends its buttons):

```html
<div class="hdr"><div class="hdr-main" aria-hidden="true"><span class="hdr-badge"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5.5 12.5l4.2 4.2 8.8-9.4"></path></svg></span><span class="hdr-text"><span class="hdr-label">Check Your Understanding</span><span class="hdr-title">Finding a z-Value from a Given Area</span></span></div></div>
```
```css
#hw-cyu .hdr{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; padding:8px 18px 8px 10px; }
#hw-cyu .hdr-main{ display:flex; align-items:center; gap:12px; min-width:0; }
#hw-cyu .hdr-badge{ flex:0 0 auto; width:40px; height:40px; border-radius:9px; background:#fff; color:#125A9B; display:flex; align-items:center; justify-content:center; }
#hw-cyu .hdr-text{ display:flex; flex-direction:column; gap:1px; min-width:0; }
#hw-cyu .hdr-label{ font-size:17px; font-weight:700; line-height:1.25; }
#hw-cyu .hdr-title{ font-size:14px; font-weight:600; line-height:1.3; }
```

**Interactive markup** (the title stays a real heading; only the label and badge
are hidden):

```html
<div class="hx-title"><span class="hx-badge" aria-hidden="true"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M9 9l10.5 4.2-4.6 1.6-1.6 4.6z"></path><path d="M5.5 5.5L3.8 3.8"></path><path d="M9.5 4.2V2"></path><path d="M4.2 9.5H2"></path><path d="M13.4 5.2l1.4-1.4"></path><path d="M5.2 13.4l-1.4 1.4"></path></svg></span><div class="hx-text"><span class="hx-label" aria-hidden="true">Explore the Concept</span><h3 class="hx-name">Inverse Normal Explorer</h3></div></div>
```
```css
#hw-x .hx-title{ display:flex; align-items:center; gap:12px; flex-wrap:wrap; padding:8px 16px 8px 10px; background:#0E7C90; color:#fff; font-family:var(--sans); margin:0; }
#hw-x .hx-badge{ flex:0 0 auto; width:40px; height:40px; border-radius:9px; background:#fff; color:#0E7C90; display:flex; align-items:center; justify-content:center; }
#hw-x .hx-badge svg{ width:24px; height:24px; max-width:none; flex:0 0 auto; }
#hw-x .hx-text{ display:flex; flex-direction:column; gap:1px; min-width:0; flex:1 1 0; }
#hw-x .hx-label{ font-size:17px; font-weight:700; line-height:1.25; }
#hw-x .hx-name{ margin:0; font:inherit; font-size:14px; font-weight:600; line-height:1.3; color:inherit; }
```

Three things the Oct 2026 rollout learned:

- **Lock the badge icon size.** Several widgets carry a broad `svg{width:100%}`
  rule for their figures, which blew the 24px icon up to fill the badge. The
  `.hx-badge svg` rule above prevents it; keep it in the CYU too if the widget
  has such a rule.
- **`flex:1 1 0` on the text block, not `auto`.** With `auto`, a long title at
  phone width pushes the text onto its own row under the badge. With `0` the
  text wraps beside the badge.
- **Screen readers.** Every widget opens with an sr-only `<h2>` that already
  says what it is, so the visible label (and, on CYUs, the whole visible block)
  is `aria-hidden` to avoid reading it twice. A CYU without that `<h2>` keeps the
  block visible to readers. Never hide an Interactive's title heading.

**Students never see the word "Interactive" (Oct 2026).** The family is called
Explore the Concept everywhere a student reads or hears it: an Interactive's
sr-only `<h2>` and `<title>` begin `Explore the Concept: `, the Interactives
Finder is titled Explore the Concept and calls each item an "activity" (the
CYU Finder's "Check Your Understanding activities" is the model), and the
Section pages, the icon legend and the print mockups label the button
"Explore the Concept" with "Hands-on explorers ..." under it. File names,
folder names, URLs, ids and CSS classes keep `Interactive` so no hosted link
or printed QR breaks. The Section pages are generated by
`scripts/build_sections.py`; change the label there, not only in the pages,
or the next auto-refresh puts the old word back.

The print icons are the same two badges as filled tiles: white check on
`#125A9B` and white pointer on `#0E7C90` (`icons/cyu.svg`, `icons/interactives.svg`
in the content repo). The icon legend, the print mockups and the section side
block picture use them; the retired versions were a teal check, a blue sliders
icon, a question bubble and a lightbulb.
In print, all three families (Check Your Understanding, Other Technologies,
Explore the Concept) appear as a full margin note: the badge, the name in the
family colour, and the title (or "Example x.y.z online" for Other
Technologies) underneath. Never a bare icon in the text, the gutter or on an
example tab.

## Hawkes learn-screen visual style (confirmed against live lessons)

Both BEG chapters checked (6.2 Standard Normal, 5.1 Discrete Random Variables) use the SAME learn-screen styling — match it.

**Chrome carries the family colour; figures do not.** This split is the whole rule. The header bar, active buttons and slider accents identify which of the three tool families a widget belongs to. The curve and its shading are *data*, and follow the textbook figure regardless of family.

- **Header bar / active controls / slider accent:** the family colour — Interactives `#0E7C90`, white text, sans-serif bold, laid out as the style C title bar (see **Title bar (style C)**), never an example number. White on `#0E7C90` is 4.88:1 (passes AA for normal text). Do NOT lighten this teal further — `#0f8ea6` and anything above it drops below 4.5:1 and fails.
- **Body / prompt / figure labels:** Georgia serif.
- **Controls / buttons / title:** system sans.
- **Curve & data figures — do NOT retheme:** blue stroke `#2c5f9e`; the main area shaded light blue `rgba(31,92,158,0.15)`; the **target/answer region shaded red/salmon** `rgba(192,57,43,0.30)` with a **red marker line** `#c0392b` at the boundary z-value(s). (This mirrors the textbook figure: blue complement + red target. It stays blue-and-red regardless of the Interactives chrome — a student comparing widget to textbook must see the same figure. The teal chrome is a deliberate non-match: red now appears only in the figure, where it means *target region*, instead of competing with a red header.)
- Accent-dark for emphasis text / result value: the family's deep shade, Interactives `#0A5C6C`. Neutral line/border: `#dfe2e6`. Page bg `#eef0ea`, card bg `#fff`.
- **Base colour fills, deep shade letters.** Use the chrome colour (`#0E7C90`) for header bars, active buttons, slider `accent-color` and other *fills*; use the deep shade (`#0A5C6C`) whenever the family colour is *text* on a light background. Base teal as text is 4.88:1 on white but only 4.25:1 on the page bg `#eef0ea` — it fails AA there. The deep shade is 7.61:1 on white and 6.63:1 on the page bg, so it is always safe.

Older explorers may still carry the retired chrome — the coral `#d65f6e` skeleton default (`Example_6.1.1_explorer.html`) or the brick red `#922E27`. Both are superseded by the teal above; repaint on next touch.

### Family colours

| Family | Chrome | Deep shade | Used by |
|---|---|---|---|
| Check Your Understanding | `#125A9B` | `#0E4478` | CYU MC widgets |
| Other Technologies | `#3A7664` | `#1F4A3C` | the nine-tool tab widget |
| Interactives | `#0E7C90` | `#0A5C6C` | explorers |

### Neutral greys (contrast-safe)

Use these for secondary text. Every one clears 4.5:1 on `#fff`; `#676c73` is the one to use on the `#eef0f2`/`#eef0ea` page bg.

| Role | Colour | On white |
|---|---|---|
| Caption under a screenshot | `#6d7681` | 4.61 |
| Instruction / prompt helper line | `#70757a` | 4.65 |
| Inactive glyph, chart axis stroke | `#71757a` | 4.64 |
| Placeholder text | `#7a7469` | 4.64 |
| Section label on tinted bg | `#676c73` | 4.63 on `#eef0f2` |
| Generic hint | `#757575` | 4.61 |

Two colours are never repainted to a family colour: **CYU correct/incorrect feedback** (green/red — they mean right and wrong) and **technology vendor swatches** on Other Technologies cards (Excel green, Hawkes red, Desmos blue — they identify the tool).

## ACCESSIBILITY — the eight things a widget must ship (BINDING)

Full rules: `hawkes-beg-authoring-rules/references/ACCESSIBILITY_MARKUP_STANDARDS.md`.
These six are the ones a self-contained interactive gets wrong most often.

**1. `.sr-only` must be DEFINED in the widget.** These files carry their own CSS,
so an undefined `.sr-only` does not hide anything — every spoken twin becomes
VISIBLE on the page. The skeleton ships the rule; do not delete it.

**2. Spoken twins, never `aria-label`.** `aria-label` is retired for content
(sec 0, 2026-08-13). Use:

```html
<span aria-hidden="true">VISUAL</span><span class="sr-only">SPOKEN</span>
```

Interactive controls (`<button>`, `<select>`, `role="tablist"`, `role="radio"`)
are OUT of scope and keep their `aria-label` — that is their accessible name,
not a visual/spoken pair.

**3. Canvas figures are named like SVGs, and they update.** A canvas is a real
graphic: `role="img"` + `aria-labelledby` pointing at real text.

```html
<canvas id="plot" role="img" aria-labelledby="plot-desc"></canvas>
<div class="sr-only" id="plot-desc" hidden>Starting description.</div>
```

Then call `hwDesc(canvas, '...')` from the draw function (the helper is in the
skeleton). This is the part that gets missed: **an explorer's description goes
stale the moment a slider moves.** A fixed name is only half a fix. `hwDesc`
debounces 250 ms so a redraw writes the settled value, not every pixel.

**The description is NEVER a live region and never page text** (round 2,
2026-10-06, issues 18, 22 and 42; replaces the `aria-live="polite"` this rule
used to ship). It is `hidden`: `aria-labelledby` still reads hidden text, so
the graph keeps its current name, but nothing announces it. As a live region
it was read over the part heading, after every answer choice, and before
"checked" on every press of Show normal curve; as visible sr-only text it was
read a second time after the graph when reading down the page. What a run or a
slider changes is said in ONE short line through the status message
("Run complete. Experiments run: 551."); the full description is heard when the
student reaches the graph.

Never write `canvas.setAttribute('aria-label', ...)`. If the canvas has been
converted to `aria-labelledby`, that call updates an attribute nothing reads,
and the description silently freezes at its initial value.

**4. Visible keyboard focus.** WCAG 2.4.7. The skeleton ships a scoped
`:focus-visible` rule. Widgets built before 2026-08 mostly lacked one.

**5. "New values" must be ANNOUNCED.** The control silently replaces the whole
question. A sighted student sees the swap; a screen-reader student hears nothing
and goes on answering a question that is no longer on the page — the same defect
class as the stale canvas description in 3. Re-announce in the live region, set
LAST so it queues after `clearFb()` and after focus has moved:

```js
elNewVals.addEventListener('click', function(){
  build(); elAns.value = ''; clearFb(); render(); elAns.focus();
  elFbLive.textContent = 'New values. ' + spoken(q.ctx) + ' ' + spoken(q.prompt) + ' ' + q.round;
});
```

MC widgets do the same with the scenario and the current part's prompt
(`'New question. ' + spoken(elPrompt.innerHTML)`).

**6. The rounding / selection instruction must be REFERENCED, not just printed.**
*(For a choice group this is replaced by rule 31, round 3: no hidden instruction; the group is named by its question.)*
`.instr` sits above the answer control, so a student who tabs straight to it hears
"Your answer" and nothing about how to round. Point at that real text — a
description living in the document, not an ARIA attribute carrying content:
`aria-describedby="instr"` on the `<input>`, or on the `role="radiogroup"` in an MC
widget.

**7. Arrow keys MOVE; Enter or Space COMMITS.** In a CYU the choice list is a
radiogroup, and the plain ARIA radio pattern selects on arrow. Do NOT use it
here: selecting reveals the answer, so a student arrowing through the options to
read them gets graded on whichever one they passed over. Use the APG variant for
a radiogroup whose selection carries a consequence — focus moves, the roving tab
stop follows, and Space/Enter selects.

```js
d.addEventListener("keydown", function (e) {
  var k = e.key, n = choices.length, j;
  if (k === " " || k === "Enter") { e.preventDefault(); pick(i); return; }   // commit
  if (k === "ArrowRight" || k === "ArrowDown") j = (i + 1) % n;
  else if (k === "ArrowLeft" || k === "ArrowUp") j = (i - 1 + n) % n;
  else return;
  e.preventDefault();
  for (var q = 0; q < elChoices.children.length; q++) {                      // move only
    elChoices.children[q].setAttribute("tabindex", q === j ? "0" : "-1");
  }
  elChoices.children[j].focus();
});
```

*History (Aug 2026): 31 widgets across chapters 2–6 shipped the selecting form.
It is the defect the reviewer logged as systematic issue 19.*

**8. A dialog takes focus, gives it back, and marks the rest INERT.** The
Technology Instructions partial does all three — if you paste it unmodified you
inherit them. Opening without moving focus leaves a reader on the question
behind the overlay with no way to reach Close; closing without restoring drops
them at the top of the widget.

`aria-modal="true"` only *promises* the background is unreachable; nothing
enforces it. **`inert` on the card is what enforces it** — it removes the
background from the tab order and the accessibility tree, and unlike a Tab trap
it also stops the mouse and the screen-reader virtual cursor and keeps holding
once focus is inside the Function Finder iframe (whose keydown events fire in
another document, where a trap cannot see them).

```js
function open(){ lastFocus = document.activeElement;
  ov.hidden = false;
  if (card) { card.inert = true; }
  document.getElementById('ti-close').focus(); }
function close(){ ov.hidden = true;
  if (card) { card.inert = false; }
  if (lastFocus) { lastFocus.focus(); } }
```

Put the overlay on the widget root, not inside `.card`, or `inert` hides the
dialog along with everything else.

## ACCESSIBILITY — the chapter 6 review (2026-10-05, BINDING)

The accessibility reviewers tested CYU 6.5a, the Technology Instructions window
it opens, and `Interactive_6.5_Simulating_a_Binomial` (sheet:
`BEG4_Ch6_Interactives_Accessibility_Test_1.xlsx`). Every finding below was a
real defect, fixed in those files (beg-evaluation 028a34d2). Build new widgets
this way from the start. Where a rule here touches an older rule in this skill,
the note says which one stands.

**9. Feedback is read ONCE.** Focus moves to the feedback panel (systematic 17)
and the status region does NOT also get the feedback text. CYU 6.5a did both, so
NVDA read every explanation twice. The status region carries only what nothing
else says aloud: "Part b is now unlocked.", "All five parts answered."
CYU 6.2b is the reference. (Restates "Do not also announce the focused text"
under **Focus must land on what was just revealed**; no change to that rule.)
The same holds for Next part, Next scenario, New values and Start over: when
focus moves to the prompt or the part heading, the status message carries only
what focus does not read ("New values.", "Part b of 3.", the scenario line),
never the prompt again. Rule 5 still stands: when focus goes to an answer box,
the prompt is not focused, so the status message does read it. The 2026-10-05
sweep found this repeat in 36 CYUs and 2 Interactives.

Round 2 (2026-10-06) settled the remaining cases:
- **Nothing is announced when the cover page or a part opens.** Focus goes to
  the heading (rule 11) and the status message is empty. Never leave a resting
  message such as "Experiments run: 0." on a page with nothing run: a reader
  arrowing down hears it as content.
- **A new question step in an Interactive:** the status message says only
  "New step."; focus goes to the first answer choice, and the choice group is
  `aria-labelledby` the step's question, so the question is read once, from
  there.
- **A part's summary** is read once, from focus. The status message says only
  "Part a complete." (the last part: "Part d complete. Great job!").
- **The unlock message also says how many parts are left**, the count the
  caption beside the mascot shows: "Part c is now unlocked. 3 to go."
- *(Replaced by rule 31, round 3: the group is named by its question, and nothing is announced on a tab switch.)*
- **In a CYU the answer group is named "Answer choices"**
  (`aria-label="Answer choices"` on the `role="radiogroup"`), never
  `aria-labelledby` the prompt: focus already went to the prompt, so naming the
  group after it read the whole question a third time. `aria-describedby="instr"`
  stays (rule 6). The group is named after the question only where focus skips
  the question, as in the Interactive step above.
- On a part TAB switch the tab keeps focus, so there the status message reads
  the new question once.

**10. Decorative symbols never go into a button's name.** NVDA reads the wrench
as "wrench", the play arrow as "play button", the circle arrow on Start over, the
bar chart icon, and the Back/Next arrows. Wrap every one:

```html
<button class="ti-btn"><span class="ti-ic" aria-hidden="true">&#128295;</span>Technology Instructions</button>
<button class="next">Next part <span aria-hidden="true">&#9654;</span></button>
<button class="next"><span aria-hidden="true">&#8635; </span>Start over</button>
```

This includes labels set from script (`elNext.innerHTML = "Next part <span aria-hidden=\"true\">&#9654;</span>"`).
`assets/tech_instructions_button.html` ships the hidden wrench.

**11. When a part or screen opens, focus goes to its HEADING, never to a whole
panel, and the text is not ALSO sent to the status region.** Focusing the left
column made NVDA read the whole column as plain text ("Got it" was not announced
as a button) inside a large red focus box, and the same text was also written to
the hidden status message, so it was read twice. Give the heading
`tabindex="-1"`, call `heading.focus()`, and put the part letter in a spoken twin
so the heading names the part: `<span class="sr-only">Part a: </span>p = 0.5`. The
heading takes a visible `:focus` ring (the rule under **Focus must land** stands;
only the panel loses its ring, because the panel is no longer focused). Back to a
cover page focuses the cover's heading the same way.

The heading ADDS to its tab; it never repeats it (round 2, issue 41). A tab
"a. p = 0.5" over a heading "p = 0.5" was read twice. Write the heading as the
part's setting: a. Flipping a fair coin, p = 0.5; b. Rolling a die: p moves away
from 0.5. The part panel (`role="tabpanel"`) carries NO `aria-labelledby` /
`aria-label` naming it after its tab, or the tab name is read again on entry.
*(Replaced by rule 30, round 3: with short tab names, the part panel is
`aria-labelledby` its tab.)*

**12. A locked tab says why.** *(Replaced by rule 30, round 3: "Part c, locked".)* "Part b, Move p, tab, unavailable" tells a student
nothing. Name the reason in the tab's label and remove it the moment the part
unlocks:

```js
tab.setAttribute('aria-label', baseName + (unlocked ? '' : ', locked until Part ' + prevLetter + ' is complete'));
```

**13. A control with nothing to do is disabled, and focus never falls to the page.**
- "Reset part" is disabled when a part opens and enabled after the student's
  first action (Got it), the same as "Next".
- A Run button whose step is finished is disabled and leaves the Tab order;
  Reset part enables it again. Exception: a free-exploration step whose text
  invites repeating ("repeat as often as you'd like") keeps its Run buttons live.
- If the control that has focus becomes disabled, move focus to the newest
  step's first live control in the same render, or focus drops to the page.
- If disabling leaves a plot-clearing button with no way to refill the plot
  while questions about the plot are on screen, hide that button too.
- Style it: `button.hx-btn[disabled]{opacity:.42; cursor:not-allowed;}`.

**14. Going back to a part restores it.** The steps stayed checked while the plot
reset to "Experiments run: 0", so a student was asked about an empty plot. Save a
part's run state (counts, total, last experiment, n, p, per-n progress) when
leaving it, flush any batch still animating first, and restore it on return,
the same as Back/Next keep every answer. Only "Reset part" clears it.

**15. Notation.** Probability is a capital P, written in MathML from the
builder: `M.eq(M.mi('P'), M.par(M.txt('heads')), M.op('='), M.num(0.5))`, and a
fraction is `M.frac(M.num(1), M.num(6))`, never the text "1/6" (read "1 slash 6").
Never put `text-transform:uppercase` on any label that can hold a variable or a
symbol: it turned "p = 0.5" into "P = 0.5", which means probability. (Extends the
uppercase note under **14px, not 12px**: that one drops caps for size, this one
for meaning.)

Round 2 (issues 24, 28, 30 to 32), everywhere maths appears, feedback included:
- A minus is the MathML minus from the builder (`M.op('-')`, spoken "minus"),
  never a typed hyphen: "n(1 - p)" in feedback was shorter than the label above
  it and could be read "dash".
- Every fraction is set at display size:
  `<mstyle displaystyle="true"><mfrac>...</mfrac></mstyle>`, or the 1 and the 6
  shrink below the text around them.
- An expression never breaks across two lines: wrap the visible `<math>` in
  `<span class="hx-nw">` with `white-space:nowrap; display:inline-block;`.

**16. Straight apostrophes only.** `'` in HTML and `\'` in JavaScript strings.
Never `&#8217;`, `&rsquo;` or `\u2019`. Same decision as the Other Technologies
widgets.

**17. Numbers in a figure description match the page.** "probability of success
0.50" next to a page that says 0.5 reads as a different value. Format the
description the way the visible text writes it (0.5, 0.167; a slider's own
two-place reading, 0.30, where the slider shows that).

The same goes for WORDING (round 2, issues 37 and 39). The result line above the
graph uses the description's phrase: "Experiment 551 (the last of the 500 just
run)", never "Experiment #551 (last of 500 run)". The hidden page heading
(`<h2 class="sr-only">`) names the widget by its VISIBLE title, never a draft
title or a claim the first part contradicts.

**18. Cover and intro text: one body size, one ink colour, the full card width.**
The objective sentence, the intro line and the question list share one size
(15px) and the dark ink `#1F2A37`; a list in the grey helper colour looks fainter
than the line introducing it. Headings and labels a student reads stay at the
14px floor. No `max-width` narrower than the card on a cover block.

**19. A scrolling container leaves room for the focus outline.** A list with
`overflow-y:auto` clips anything past its edge, which cut off the left side of
the focus ring on "Got it". Give it at least `padding:4px 10px 4px 5px`.
A segmented button group (`overflow:hidden` with rounded ends) clips the ring
the same way; draw its ring inside the button: `.seg button:focus-visible{outline-offset:-4px;}`.

**20. A dot plot turns into bars before the dots merge, and it always has a count
axis.** After 500+ experiments the stacks became thin solid lines with no scale.
Draw dots while each one shows (a dot step of 4px or more); past that, draw each
column as one bar at the height its dots would have had, so the normal curve and
any exact-probability bars stay on the same scale. Always draw a count axis on
the left ("Number of experiments"; shrink to fit, then "Experiments" on a phone)
and keep its top label clear of the caption. Say "adds 1 at x = k" in the caption
and "bar graph" in the canvas description once the bars show, and never write
"dots" in text a student reads at a stage where the plot shows bars.

Round 2 (issues 17, 33 and 36):
- The count axis always ends on a LABELLED number above the tallest bar AND the
  top of the normal curve (and any exact-probability bar); the dashed mean line
  stops at that number. An axis ending at 200 under a 220 bar has no scale for it.
- Leave room under an axis title for descenders: the p in "flips" was cut off.
- A normal curve is drawn smoothly (a point every 2 pixels) and only from 0 to
  n, with room on the right: past n it shows impossible values.

## ACCESSIBILITY — the chapter 6 review, round 2 (2026-10-06, BINDING)

The reviewers re-tested the same three screens after rules 9 to 20 went in
(sheet: `BEG4_Ch6_Interactives_Accessibility_Test_2.xlsx`). Rules 3, 9, 11, 15,
17 and 20 above were extended from it; these are new. Build every widget this
way.

**21. The status message carries spoken WORDS only, and anything shown to praise
is also said.** Never send `innerHTML` to it: NVDA read raw
`<span aria-hidden="true"><math ...` and doubled "approximately". Send the
spoken form (`spoken(...)`, the sr-only twin), never the visual markup. A
visible "Great job!" beside the mascot goes into the last part's message.

**22. A step list says which steps are finished.** A tick and grey text tell
only a sighted student. A finished step starts with hidden text, and the
current step is marked:

```html
<li><span class="sr-only">Completed: </span>Watch 5 flips become one dot.</li>
<li aria-current="step">Run 50 experiments.</li>
```

**23. A control appears only when it first does something, and its arrival is
announced.** "Show normal curve" and the plot's Reset sat under an empty graph,
doing nothing. Show them after the first run of the part (from the start only
where the graph already has something to act on, such as part d's exact bars),
and add one line to the run's announcement: "You can now turn on Show normal
curve under the graph." A control that appears away from the current step is
otherwise never found by a screen-reader student. (Same rule as the house
preference: controls appear one at a time, only on the step that needs them.)

**24. A wrong or empty answer box stays marked until it is right.** On Check,
set `aria-invalid="true"` and `aria-describedby="hx-fb"` on each box that is
wrong or empty; remove both when it is right. Going back to the box then reads
the problem again, not just the name and value. Keep the box's own description
first (`aria-describedby="<step text id> hx-fb"`), point at the message that
explains THIS fault (the "Enter a number" line for an empty box, the feedback
for a wrong one), and re-apply the mark whenever the step re-renders: a box
built in script (`createElement('input')`) needs it as much as one in the markup.

**25. A number box accepts only digits and one decimal point**, in every
browser: filter on `beforeinput` and on paste (`inputmode="decimal"` alone does
not stop letters on a computer), and keep the caret where it was. A box whose
parser takes a fraction or a percent (`1/3`, `75%`) must still take those
characters: mark it `data-frac` and keep one slash. Check the parser before
filtering, or the filter blocks an answer the hint itself suggests.

**26. Count words agree with the count.** 1 head, 2 heads; 1 one, 2 ones;
1 success. Build the word from the number (`k === 1 ? 'head' : 'heads'`) in the
result line, the caption and the status message alike, and write digits that
are outcomes as words where the sentence needs it ("count ones", "Number of ones
in 5 rolls").

**27. A graph description says what the graph SHOWS, not only what is drawn.**
After listing the parts, it ends with where most results fall and the tallest
bar: "Most experiments fall between 1 and 4. The tallest bar is at 2." (name two
bars when they are within 10 percent of each other). In free exploration it
also gives the shape: "The bars follow the normal curve closely." Without it a
screen-reader student hears the same text for every graph and cannot answer the
questions about it. It updates after every run and slider change (rule 3).

**28. Control labels look like the page.** Slider and checkbox labels use the
page font and ink (`font-family:var(--serif); color:var(--ink)`) and stay on one
line (`white-space:nowrap`); a light grey sans-serif label breaking into
"Probability of / success p" reads as a different, fainter kind of text.

## ACCESSIBILITY — the chapter 6 review, round 3 (2026-10-07, BINDING)

The reviewers tested CYU 6.2b, CYU 6.5a again, the Technology Instructions
window, and `Interactive_6.4_Inverse_Normal` (sheet:
`BEG4_Ch6_Interactives_Accessibility_Test_3.xlsx`). The fixes are in
beg-evaluation e2a7b51b, e7d04d57, dbd3697e, 450afa15 and 88e644e4; the visible
ones were decided by Hala on 2026-10-07. Where a rule here replaces part of an
older rule, both say so. Build every widget this way.

**29. Part tabs move with Left/Right only.** A Part tab strip is horizontal, so
Left/Right Arrow and Home/End move between tabs and Up/Down are NOT handled:
they belong to the screen reader, so Down Arrow reads on into the part. The
choice list (rule 7) keeps all four arrows; only the tab strip changes.

```js
if (k === "ArrowRight") { j = (i + 1) % n; }
else if (k === "ArrowLeft") { j = (i - 1 + n) % n; }
else if (k === "Home") { j = 0; }
else if (k === "End") { j = n - 1; }
else { return; }
```

**30. A tab's name is what the tab shows plus its state, and the part is named by
its tab.** `"Part c"`, `"Part c, answered correctly"`, `"Part c, locked"`. No
topic words that are not on the tab ("Part a, area to the left" was heard but
never shown), and no "locked until Part b is answered correctly" (every pass
over the strip was slow). The topic goes in the visible part heading under the
tabs (an `<h3>` with `tabindex="-1"`, so H jumps to it). The part area
(`role="tabpanel"`) is `aria-labelledby` the current tab, set on every render.
*Replaces rule 12's "a locked tab says why" and rule 11's "the part panel
carries NO aria-labelledby": with the short tab names the panel name is one
word, not a repeat.*

**31. A choice group has no hidden instruction, and it is named by its
question.** Never ship a visually hidden "Select the best answer from the
choices provided below." (or "Select the graph..."): the question already says
what to do, the options are announced as a group of choices, and sighted and
screen-reader students must get the same text. (The reviewers asked once to show
it and once to remove it; removed, decided 2026-10-07.) Name the
`role="radiogroup"` by the question (`aria-labelledby="prompt"`, or the part
heading and the prompt: `aria-labelledby="ph pq"`), so tabbing into the options
reads what is asked. On a tab switch nothing is sent to the status message.
*Replaces rule 6 for choice groups (a rounding instruction above an answer BOX
is visible text and stays referenced) and, in rule 9 round 2, the "Answer
choices" name and "on a part TAB switch the status message reads the new
question".*

**32. The feedback says which answer was chosen.** The options are rebuilt on a
pick, so "checked" is never announced. Start the feedback with hidden text, read
once with the result:

```js
elFb.innerHTML = '<span class="sr-only">You selected ' + choiceName + '. </span><b>Correct.</b> ' + reason;
```

**33. The next part unlocks on the correct answer, and the part then locks.**
- A correct answer unlocks the next part at once (not when Next part is
  pressed), and the status message says once: "Part c is now unlocked. 3 to go."
  (the count is the parts not yet answered correctly).
- Once a part is answered correctly its choices lock: each option gets
  `aria-disabled="true"` (still read, cannot be changed) and `pick()` returns at
  once when the part is solved. "Try this part again" clears the part and
  unlocks them. Wrong answers never lock: a student can try every option and
  read why each one is wrong until the right one is picked. (Before this, a
  wrong pick after the right one showed "Not quite" beside a tab that said
  "answered correctly".)

```css
#hw-cyu .choice[aria-disabled="true"] { cursor: default; }
#hw-cyu .choice[aria-disabled="true"]:not(.sel) { opacity: .6; }
```

- **Every CYU with answer choices has the reset link, the same way** (decided
  2026-10-07, so all CYUs match): a `class="link"` button `id="reset"`, first in
  the bottom `.actions` row (left; Next part / Start over stay right), `hidden`
  until an answer is chosen. The label is **"Reset / try again"** for a single
  question and **"Try this part again"** for a part ("Try this step again" only
  where the widget's own parts are called steps). It clears the current answer
  (and the part's solved state), unlocks the choices, and moves focus to the
  first answer choice; it sends no status message, because the choices are named
  by the question (rule 31) and read it again.

```js
elReset.addEventListener("click", function () {
  state[cur].sel = -1; state[cur].solved = false;   // single question: sel = -1
  render();                                          // render() shows the link only when st.sel >= 0
  var first = elChoices.querySelector('[role="radio"][tabindex="0"]') || elChoices.querySelector('[role="radio"]');
  if (first) { first.focus(); }
});
```

**34. Counts and names are built from the data, never typed.** "All five parts
answered" was "All four" after a fifth part was added. Build the number word
from `parts.length`. The same holds for the table's name: one name everywhere.
The question says "Use the Standard Normal Table to find ...", the button says
"Standard Normal Table", and the pop-up title is "Standard Normal Table" with the
subtitle "Cumulative area to the left of z".

**35. Generated values must fit the words of the question.** A "two tails" part
drew two negative z-values, so its "right tail" held most of the curve. When a
part's wording carries a meaning (tails, below the mean, at least), the
generator enforces it: two tails take one bound below the mean and one above it
(each 0.50 to 2.50 from 0, never the same distance unless the part is about
equal tails). Test the generator over 500 builds before shipping.

**36. The Standard Normal Table pop-up** (and any table pop-up like it):
- one Tab stop: the first value cell is `tabindex="0"`, the rest `-1`; the arrow
  keys move cell to cell, Page Up/Down ten rows, Home/End the row's ends; the
  current value is highlighted (`td:focus{outline:3px solid #1f5fa6;
  outline-offset:-3px; background:#fff3c4}`) and its z row and column headers
  get a `.hl` tint;
- the table is `role="grid"` and `aria-labelledby` the pop-up title and the
  subtitle; the scrolling area is `role="region"` with
  `aria-label="Standard normal table, scrollable"`;
- it fits without a sideways scrollbar: pop-up `max-width:720px`, cell padding
  `3px 5px` (the 10-column table is 657 px in a 678 px area); vertical scrolling
  stays.

**37. Minus signs.** Every negative number a student reads, in a graph label
too, uses the minus sign (U+2212), never a hyphen
(`zs(z).replace('-', '−')`). In MathML the minus is held to its number:
`<mo form="prefix" lspace="0" rspace="0">&#8722;</mo><mn>1.60</mn>`, or
"x = − 1.60" shows a gap. (Extends rule 15.)

**38. A single letter in prose is `<var>`, never MathML.** z, x, μ, σ in
instructions, titles and box labels are `<var>z</var>`, `<var>&#956;</var>`: it
looks the same and is read inside the sentence. MathML is for expressions.

**39. Number boxes: `step="any"`, their own arrow steps, and no silent fixes.**
- `step="0.1"` with `min="0.0001"` made the browser call σ = 1 and an area of
  0.7357 "invalid entry". Use `step="any"` and handle Up/Down Arrow in script with
  a useful step (0.01 for an area, 0.1 for a mean or standard deviation).
- A value that cannot be used is never changed or replaced in silence (an area
  of 95 became 0.9999; an empty mean was used as 0; σ = 0 was used as 1). Mark
  the box `aria-invalid="true"`, show a message linked to it with
  `aria-describedby` ("Enter an area between 0 and 1, for example 0.95.",
  "Enter a mean.", "Standard deviation must be greater than 0."), keep the
  previous result, and show no value that depends on the bad box.
- Labels match one another: "μ =", "σ =", "Area =".
- An optional box says what it is for, in one line beside it ("Optional: enter
  μ and σ to change z into an x-value (x = μ + zσ).").

**40. A result is read once.** When a status line mirrors the visible result in
words and stays on the page, the visible result line is `aria-hidden="true"`;
otherwise NVDA reads both. A second result that is part of the answer (x beside
z) has the same size, weight and colour as the first: smaller grey text reads as
a side note.

**41. A draggable line is also a keyboard slider.** The plot gets
`role="slider"`, `tabindex="0"`, a visible `:focus-visible` outline,
`aria-label` ("Red line position, z"), `aria-valuemin/max/now`, and an
`aria-valuetext` with what the student needs ("z = 0.63, area 0.7357"); the
figure description moves to `aria-describedby`. Left/Right Arrow move 0.01,
Shift + arrow or Page Up/Down 0.1, Home/End to the ends. Without it the line
moved only with a mouse, and Enter on the "clickable" graphic made it jump.

**42. Labels on a plot stay inside it and never collide.** Clamp each label's x
so the whole label fits (leave the axis letter its corner); give the axis room
for the largest value (±3.8 for z up to 3.72); write labels in one format on both
sides ("z = −3.60", "z = 3.60"); when two lines are too close for two labels,
show one ("z = ±0.06"); hide a tick label a value label covers.

**43. Descriptions say what is shown, in plain words.** "...and it is the area
0.9000 that was entered" was wrong when the line was dragged. End with the fact:
"The shaded area is 0.9000." (Extends rule 17.)

**44. The title is read once.** A widget has ONE accessible title: either the
visible `<h3 class="hx-name">` (the skeleton's form, with the label
"Explore the Concept" `aria-hidden`), or a hidden `<h2 class="sr-only">` with
the whole visible title block `aria-hidden`. Never both readable.

**45. Esc closes the Technology Instructions window from anywhere in it.** Esc
pressed inside the Finder (an iframe) never reached the dialog. The Finder posts
`{hwFinder:'close'}` to its parent when Esc is pressed with none of its own
pop-ups open; every widget with the dialog listens and closes it, returning
focus. `assets/tech_instructions_button.html` ships the listener:

```js
window.addEventListener('message', function(e){
  if (!ov.hidden && e.source === frame.contentWindow && e.data && e.data.hwFinder === 'close') close();
});
```

### The Technology Instructions window (Function Finder) the CYU opens

The reviewers tested it inside the CYU, so its rules are recorded here. They are
built into `stat-tools/BEG_Function_Finder.html`; keep them when editing it.

- **The technology buttons are a full tab set** (round 2, issues 3, 16 and 42;
  replaces the toggle-button pattern of round 1, which NVDA and JAWS did not
  switch into focus mode for, so the arrow keys never reached it, and which read
  "not pressed" then "pressed" on every click): `role="tablist"` named
  "Technology", each button `role="tab"` with `aria-selected` and
  `aria-controls`, the instructions list `role="tabpanel"` labelled by the
  selected tab. Only the selected tab is a Tab stop; Left/Right and Home/End
  move; one Tab press from the selected tab goes into its instructions. Never
  `aria-pressed` on a tab.
- **Every dialog makes the page behind it inert and keeps Tab inside.** That
  covers the "Which textbook are you using?" pop-up (focus goes to the first
  textbook; Up/Down also move; after a choice focus goes to the title) and the
  Steps viewer (Esc or Close returns focus to the Steps button). A Tab trap's
  list of stops must include `summary`, or Tab escapes from a "Be aware!"
  heading. Never make the video dialogs inert: they open from inside Steps.
- **A step with no picture has no `<figure>`** (`fig.hidden = !step.img`), or
  NVDA reads an empty figure.
- **A button a tool does not have is not shown** (`visibility:hidden`, which keeps
  the column alignment), never a grey "unavailable" button with no reason.
- **Every step screenshot gets alt text that says what is on it**, checked
  against the picture itself, not the step text.
- **Decorative dashes around method titles** are wrapped in `aria-hidden`.

Round 2 (2026-10-06; issue numbers from the CYU sheet):
- **The Steps viewer:** the hidden step message is cleared once it has been
  announced, or Down Arrow finds a second copy of the step (17). A card with one
  step hides the "Step 1 of 1" counter and the Back and Next buttons (36). The
  video's Pause/Play button has no `aria-pressed`; its label alone says Pause or
  Play (37).
- **A badge never stands alone in a name.** Minitab's "2" is `aria-hidden` and
  the button is named "Steps, 2 versions: Desktop and Web app" (28); a tooltip
  is not read.
- **The title is not repeated** in the compact window: the dark-mode button
  moves into the toolbar (12).
- **Search** has a visible label, "Search operations"; the result count is
  announced once typing stops ("Showing 3 of 120 operations."), and an empty
  result says why and how to widen the search (13).
- **Dark mode** sets `color-scheme: dark`, and the open dropdown lists use the
  dark colours, with a blue highlight and white text on the selected option (10).
- **Captions and pictures:** a caption starts with a short title of what the
  picture shows, then the credit ("TI-84 DISTR menu. Screenshot: Hawkes
  Learning"); a Desmos recording is credited as a screen recording (11). A
  picture sits on the step whose result it shows, never on the step before (18,
  19, 30).
- **How the steps are marked up:** a single letter is one `<var>`, with no
  MathML and no second spoken copy (23, 32, 39). OK and other on-screen buttons
  are `<kbd class="kbd">` (31). An inequality's letters are italic with real
  subscripts, spoken "q sub 1" (21).
- **How the steps sound:** a menu arrow `›` is hidden and spoken "then" (33). A
  tool's short label keeps its form and is spoken with the full one: "stdev, the
  standard deviation", "Std. Dev., the standard deviation", "SD, the standard
  deviation" (20, 24, 34). A closing bracket right before a colon is hidden, or
  ")" and ":" are read as "sad face" (22). TI-84 command names are spoken letter
  by letter where the letters are an abbreviation: "normal C D F", "binom P D F",
  "inverse norm" (40).
- **Line breaks:** an option stays on one line with its expression ("Left for
  P(X<x)"), and a command such as `normaldist(mean, SD).cdf(lower, upper)` never
  breaks (35).

Round 3 (2026-10-07; issue numbers from the 6.5a CYU sheet):
- **After choosing a technology, Tab lands on the instructions:** the tab panel
  (`#list`) is focusable (`tabindex="0"`, with a focus outline), so the screen
  reader switches to reading the cards (51).
- **Each card title is a heading** (`<h4 class="cname">`, under the page's h3),
  so H jumps card to card; Copy and Steps are `aria-describedby` the card title
  and the row's syntax or menu path, so a bare "Steps" says which operation it
  is for (51).
- **Focus moves before a button is disabled.** On the last step focus goes to
  Back BEFORE Next is disabled (and to Next before Back on the first step), or
  NVDA says "Next, button, unavailable" in the middle of the step (46).
- **Dark mode:** a brand colour too close to the dark chips is replaced there
  (TI-84's grey becomes `#c8ccd2` with dark text on the selected chip and the
  row label) (47); every button sets its own text colour (Pause and Enlarge were
  white on white) (52).
- **Nothing looks focused when it is not.** The Textbook dropdown has a thin
  border like the other dropdowns; its focus ring is a separate 3 px outline (50).
- **Esc** with none of the Finder's own pop-ups open asks the host to close its
  dialog (rule 45).
- **A choice set on a merged card is named by what it chooses** (`reglab`:
  "Which tail for Chi-Square Probability").

## QR code

Run the bundled script (it makes PNG + SVG at error-correction H and round-trip-verifies the decode):

```bash
pip install "qrcode[pil]" opencv-python-headless --break-system-packages
python scripts/make_qr.py Example_X.Y.Z_descriptor.html --outdir /mnt/user-data/outputs
```

- The QR encodes the full URL = host + the file's folder path + filename, e.g. `https://<host>/BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`. Default host is the current Azure Static Web Apps site. **This is moving to a company URL** — pass `--base https://NEW-HOST` (or `--url FULL_URL`) once migrated. Keep one base, change it in one place.
- Hand the **SVG** to print layout (vector, scales cleanly); PNG is the raster backup. Print ≥ ~2 cm wide, keep the quiet-zone border, test-scan a printed proof.

## Hosting

The files are served as static assets from **Azure Static Web Apps**, currently at
`https://thankful-meadow-030410610.7.azurestaticapps.net/`. Each interactive is reachable at
its **folder path + filename** — e.g.
`https://<host>/BEG/BEG4/learn-screen/Interactives/ch06/Example_6.1.1_explorer.html`. The
folder path and filename must stay **stable**: the hosted URL, the QR code, and the GT CMS
embed snippet are all derived from them. On migration only the `<host>` changes — every
sub-path stays the same. Renaming/moving a file after the QR is printed breaks the scan.

To publish a new or updated interactive:
1. Save the final HTML into its designated content-repo folder (`<FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/`,
   see **Output location & naming**) and deploy.
2. Confirm it loads at `https://<host>/<folder-path>/<filename>` and that `grep -nP '[^\x00-\x7F]'` was clean
   before upload (mojibake only shows once it's served as Windows-1252).
3. Generate the QR **after** the file is live so a test scan resolves to a real page
   (`scripts/make_qr.py`, which round-trip-verifies the decode).

**This host is moving to a company URL.** When it migrates, change the base in ONE place —
pass `--base https://NEW-HOST` to `scripts/make_qr.py` (see the QR section) — so the QR, the
embed snippet, and any printed references all stay in sync. Keep a single canonical base; never
hardcode the full Azure URL in more than one spot.

## Embed snippet

Paste into a GT CMS **Custom HTML / iframe** block (NOT the fixed-size Embed/HTML block — see
the frame-height limit above). The widget posts its height so a listening iframe can size itself:

```html
<iframe src="https://<host>/<FAMILY>/<VERSION>/learn-screen/<TYPE>/ch<NN>/<filename>.html"
        style="width:100%; border:0;" scrolling="no" title="Example X.Y.Z"></iframe>
<script>
  window.addEventListener('message', function (e) {
    if (e.data && e.data.type === 'hw-resize') {
      document.querySelectorAll('iframe[src*="Example_X.Y.Z"]').forEach(function (f) {
        f.style.height = e.data.height + 'px';
      });
    }
  });
</script>
```

Remember: the GT **Embed/HTML** blocks do not act on this resize message — the iframe height comes
from the block's own **Dimensions** control instead. So set that height to match the widget's
`min-height` floor, and keep the postMessage for embeds that do listen (see **Embed frame** above).
