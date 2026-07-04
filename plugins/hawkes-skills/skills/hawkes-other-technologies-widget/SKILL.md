---
name: hawkes-other-technologies-widget
description: >
  Build the "Other Technologies" tab widget for a Hawkes GT Learn-Screen example — a
  self-contained, GT-frame-sized HTML picker of the non-TI technologies (Excel, Desmos,
  Minitab, R, Rguroo, SPSS, JMP, Hawkes), each with step-by-step instructions; Excel,
  Desmos, R, and Minitab also carry a screenshot, base64-inlined for the GT CMS. Use WHENEVER building or
  refreshing the third "Other Technologies" tab (next to Tables and TI-83/84 Plus) for a
  learn-screen example, a technology-instructions tool picker, or the
  Example_X.Y.Z_other_technologies HTML. Triggers: "other technologies tab", "tech picker
  widget", "learn screen technology instructions", "inline screenshots for GT", "build the
  other-technologies HTML", "Example X.Y.Z other technologies", "tool picker with steps and
  screenshots".
---

# Hawkes "Other Technologies" Learn-Screen widget

A single, self-contained HTML widget for the **"Other Technologies"** tab of a GT
Learn-Screen example (the third tab beside **Tables** and **TI-83/84 Plus**). It is a
flat technology **picker**: a "Show:" chip row of the non-TI tools; each chip opens a
panel with step-by-step instructions. **The Excel, Desmos, R, and Minitab panels also show a
screenshot** — every other tool is instructions only.

Sibling skill: `hawkes-interactive-html` (general learn-screen interactives + QR). Use
THIS skill specifically for the Other-Technologies tab picker.

## Tools

Show the non-TI tools only — TI-83/84 and Tables have their own GT tabs:
**Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes**.

- Syntax tools (Excel, Desmos, R) carry authoritative copy-ready syntax.
- Menu-path tools (Minitab, Rguroo, SPSS, JMP, Hawkes) are menu breadcrumbs + a short
  "how" — **verify these against the official Hawkes step pages** before shipping.
- **Screenshot rule: Excel, Desmos, R, and Minitab.** Those panels show a screenshot below
  their steps; every other tool (Rguroo, SPSS, JMP, Hawkes) is step-by-step
  instructions only — no screenshot, no mock SVG, no PNG slot.
- **Minitab uses the web menu path.** Steps read `Calc > Probability Distributions >
  Cumulative Distribution Function / Inverse Cumulative Distribution Function / Probability
  Density Function`, then set Form of input (A single value), Distribution (Normal), Mean,
  Standard deviation, and Value in the dialog. The `_mt.png` capture is verified live against
  Minitab web (see `Minitab_screenshot_automation_runbook.md`) and regenerated offline by the
  content repo's `_build/minitab_shots.py` (reading `_build/minitab_ch<NN>.csv`), which renders
  Minitab's output pane and re-checks every value with `statistics.NormalDist`.
- **Desmos instructions source — don't write from scratch.** Pull the Desmos panel's
  syntax + steps from the verified Function Finder content: `syn.ds` (copy syntax),
  `STEPS.ds` (numbered steps), and `DS_LINK` (official Desmos help link) inside
  `BEG/BEG4/tools/BEG_Function_Finder.html`, mirrored in the reference doc
  `BEG/BEG4/docs/Desmos_Technology_Instructions.docx`. All 46 operations are covered.
  (32 also have a Desmos help-center screenshot/GIF under `BEG/BEG4/tools/img/desmos/`
  if you ever lift the Excel-only frame rule for Desmos.)

## Frame + layout (locked, non-negotiable)

- GT Embed/HTML block renders in a fixed iframe ~**712 × 418 px** and ignores height
  fields / postMessage resize. Design to **700 wide × 414 tall**.
- Outer `#hw-otech`: `max-width:700px; height:414px; display:flex;
  flex-direction:column; overflow:hidden`.
- **Prompt + chip row are pinned** (`flex:0 0 auto`). The **panel area scrolls**
  (`.panels{flex:1; min-height:0; overflow-y:auto}`) so the tabs stay visible and the GT
  frame itself never scrolls.
- Each panel is **stacked**: instructions on top (`.steps-col`); the Excel panel adds a
  screenshot centered below (`.shot`). The Excel, Desmos, R, and Minitab panels carry the
  `.shot` block; the remaining panels (Rguroo, SPSS, JMP, Hawkes) omit it and are
  instructions only. (Side-by-side squished the text; a height-capped stack shrank
  the image — stacked + scroll is the answer.)
- Screenshot display: `img{max-width:520px; width:100%; margin:0 auto}` — "big but not
  extreme."
- Keep the `postMessage` `hw-resize` (helps a Custom-HTML/iframe embed that listens) but
  never rely on it for the GT Embed block.

## Screenshots (the part that bites)

- **Excel, Desmos, R, and Minitab carry screenshots.** The widget ships four captures —
  `Example_X.Y.Z_xl.png` (Excel), `Example_X.Y.Z_ds.gif` (Desmos, an animated GIF),
  `Example_X.Y.Z_r.png` (R), and `Example_X.Y.Z_mt.png` (Minitab). No other tool gets a
  capture. Until a real capture exists, a
  drawn mock stands in (see `scripts/other_technologies_mock_screenshots.py`).
- **Regenerating captures (content repo).** Each screenshot tool has an offline generator
  plus a per-chapter CSV under `_build/`: `excel_func_shots.py` (`functions_ch<NN>.csv`),
  `r_console_shots.py` (`r_ch<NN>.csv`), `desmos_func_shots.py` (`desmos_ch<NN>.csv`), and
  `minitab_shots.py` (`minitab_ch<NN>.csv`). Minitab's script renders the output pane from
  the CSV and re-checks each value with `statistics.NormalDist` — no hand-drawn mock. Rerun a
  tool's script to rebuild its `<tool>_shots/` folder, then `build_ch<NN>_otech.py` inlines them.
- **Inline the images as base64 into ONE HTML for GT.** GT (and its CDN/browser) caches
  image URLs by filename, so re-uploading a changed PNG under the same name serves the
  stale one. Baking images into the HTML removes the separate cached URL — one upload,
  never stale. Deliver `..._other_technologies_inline.html` for GT; keep a `..._v2.html`
  (external images) for local editing.
- **Crop tight + recapture small to stay sharp.** A full app window (~1300px wide) scaled
  into the panel looks blurry. Crop to the function + result (trim toolbars, on-screen
  keyboard, zoom buttons). Best: recapture with the app window narrow/zoomed so the source
  is ~700px wide and barely scales.
- **OneDrive "Files On-Demand" gotcha:** placeholder files report the right size but the
  shell reads back empty bytes (PIL "image file is truncated"), so crops/inlines silently
  fail. Fixes: the file tool's Read materializes the file; or right-click the PNGs →
  "Always keep on this device." Fallback when cropping a partly-materialized file:
  `from PIL import ImageFile; ImageFile.LOAD_TRUNCATED_IMAGES = True`.

## The answer value — rounding rule (non-negotiable)

The answer shown in the prompt headline, the sr-only `<h2>`, and every panel's
`Result:` line is the **technology** answer: the tool's **full-precision** value
rounded **HALF-UP** to the example's display precision. It is **NOT** the table
value. (The Table GT tab keeps the table rounding; this widget must not.)

- Classic failure: an exact half like binomial `P(X>2)`, n=6, p=0.5 = `0.65625`.
  Table -> `0.6562`; technology -> `0.6563`. Show `0.6563`. (This is exactly the
  Example 5.2.6 bug that was fixed repo-wide.)
- Set the answer **once**: `ANSWER_EXACT` (paste the tool's full-precision output)
  and `ANSWER_DP` (display decimals) at the top of the generator. `ANS =
  fmt_answer(ANSWER_EXACT, ANSWER_DP)` is derived by `round_half_up`, and the
  headline / summary / all panels read `ANS`. **Never hand-type an answer into a
  panel** — the generator's build-time `assert`s fail if any displayed answer
  differs from `ANS`.
- After building or editing any widgets, run the auditor across the chapters:
  `python3 scripts/audit_other_technologies_rounding.py <Other_Technologies dir>`
  It recomputes every widget's answer from the Excel formula embedded in its own
  steps, rounds half-up, and reports (exit 1) any file whose shown value is wrong.

## Build rules

- Pure ASCII source (entities / `\uXXXX`); verify `grep -nP '[^\x00-\x7F]'` returns
  nothing.
- Scope all CSS under the unique id `#hw-otech`.
- Tabs via JS (`aria-selected` / `aria-hidden` swap) — fine for a hosted page (this is NOT
  the strict QB renderer). `node --check` the inline script before delivery.
- Start each widget with a visually-hidden `<h2 class="sr-only">` one-line summary.
- Web-safe fonts only: Georgia for prose/steps, system-ui for chips/badges.

## Deliverables & output location

**Finding the content repo:** save into the connected folder that contains the top-level
`BEG/`, `DBS/`, and `DIS/` product folders (the content repo, e.g. `beg-evaluation`). If no such
folder is connected, ask the user to connect it before saving — never leave the final file in the
scratch/outputs folder.

Save every Other-Technologies build into the content repo's learn-screen folder,
keyed by product family, version, and chapter — **never at the repo root**:

    <FAMILY>/<VERSION>/learn-screen/Other_Technologies/ch<NN>/

- `<FAMILY>/<VERSION>` = e.g. `BEG/BEG4`, `DBS/DBS2`, `DIS/DIS4`
- `ch<NN>` = `ch` + two-digit chapter from the example number (6.4.1 -> `ch06`; 5.1.2 -> `ch05`)
- Example 6.4.1 (BEG4)  ->  `BEG/BEG4/learn-screen/Other_Technologies/ch06/`

Always name files off the example number (`Example_<chapter.section.activity>_...`),
the identical pattern every time:

1. `Example_X.Y.Z_other_technologies_v2.html` — external-image version for local editing.
2. `Example_X.Y.Z_other_technologies_inline.html` — GT upload (images base64-inlined).
3. `Example_X.Y.Z_xl.png` (Excel), `Example_X.Y.Z_r.png` (R), and `Example_X.Y.Z_mt.png`
   (Minitab) plus `Example_X.Y.Z_ds.gif` (Desmos). Rguroo/SPSS/JMP/Hawkes get no capture.

## Scripts

- `scripts/other_technologies_widget_generator.py` — builds the widget HTML from the
  per-tool panel spec (lead + numbered steps + result; screenshot slot for Excel, Desmos,
  R, and Minitab), then base64-inlines those images into the GT file.
- `scripts/other_technologies_mock_screenshots.py` — draws the placeholder app
  screenshots (landscape) used until real captures arrive.
- **Content-repo build pipeline (the operative one).** In `beg-evaluation`,
  `.../Other_Technologies/_build/build_ch<NN>_otech.py` is the builder actually used per
  chapter: it reads the per-tool shot folders (`excel_shots/`, `desmos_shots/`, `r_shots/`,
  `minitab_shots/`) and base64-inlines them into the widgets. The per-tool shot generators +
  CSVs (see Screenshots) regenerate those folders. The `other_technologies_widget_generator.py`
  here is the skill's standalone reference builder — keep the two in sync when tools change.

See `references/Example_6.4.1_other_technologies.example.html` for a worked build
(inverse normal: area to the left 0.7357 -> z = 0.63).

## Related QB rule (for the picker baked into a QB question)

When this picker is used inside a Hawkes QB question (hawkes-qb-method-blocks), the
**Solution** shows plugged-in values and the answer; each **Step-By-Step** panel shows the
**generic** function (placeholder `z`, nothing pre-filled) plus a line naming which value
to plug in for that step ("replace z with z_1"). No result and no "combine" wording in the
per-step panels — combine belongs only to the final step. This protects SBS credit.
