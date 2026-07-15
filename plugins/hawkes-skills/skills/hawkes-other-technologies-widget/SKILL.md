---
name: hawkes-other-technologies-widget
description: >
  Build the "Other Technologies" tab widget for a Hawkes GT Learn-Screen example — a
  self-contained, GT-frame-sized HTML picker of the non-TI technologies (Excel, Desmos,
  Minitab, R, Rguroo, SPSS, JMP, Hawkes), each with step-by-step instructions; Excel,
  Desmos, R, Minitab, Rguroo, and SPSS also carry a screenshot, base64-inlined for the GT CMS. Use WHENEVER building or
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
flat technology **picker**: a one-line chip row of the non-TI tools; each chip opens a
panel with step-by-step instructions. **The Excel, Desmos, R, Minitab, Rguroo, and SPSS panels also show a
screenshot** — every other tool is instructions only.

Sibling skill: `hawkes-interactive-html` (general learn-screen interactives + QR). Use
THIS skill specifically for the Other-Technologies tab picker.

## Tools

Show the non-TI tools only — TI-83/84 and Tables have their own GT tabs:
**Excel, Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes**.

- Syntax tools (Excel, Desmos, R) carry authoritative copy-ready syntax.
- Menu-path tools (Minitab, Rguroo, SPSS, JMP, Hawkes) are menu breadcrumbs + a short
  "how" — **verify these against the official Hawkes step pages** before shipping.
- **Screenshot rule: Excel, Desmos, R, Minitab, Rguroo, and SPSS.** Those panels show a screenshot
  below their steps; every other tool (JMP, Hawkes) is step-by-step
  instructions only — no screenshot, no mock SVG, no PNG slot.
- **Minitab shows the REAL web dialog + output, behind a Dialog/Output toggle.** The Minitab
  panel carries two live screenshots switched by a small "Dialog / Output" toggle: the filled
  `Calc > Probability Distributions > Cumulative Distribution Function / Inverse Cumulative
  Distribution Function / Probability Density Function` dialog, and the resulting output pane.
  Steps set Form of input, Distribution (Normal), Mean, Standard deviation, and Value. These
  are captured LIVE from Minitab web (app.minitab.com) by `_build/minitab_capture.py`
  (Playwright + a persistent login profile) — NOT drawn (see "Regenerating captures").
- **Between / sum-of-tails use Minitab's "column of values" method.** Minitab's "A single
  value" box rejects two numbers, so for P(lo &lt; X &lt; hi) or a two-tail answer the capture
  types BOTH bounds into worksheet column **C1**, sets **Form of input = "A column of values"**
  and **Values in = C1**, and Minitab prints ONE table with a row per bound (both on one page).
  The panel text then states the combine: between = `P(upper) - P(lower)`; tails =
  `P(lower) + (1 - P(upper))`. This is Minitab's own documented method (the support.minitab.com
  CDF example does exactly this with a two-value column).
- **Rguroo ALSO shows the REAL dialog + output, behind the same Dialog/Output toggle.** The
  Rguroo panel carries two live screenshots switched by the same "Dialog / Output" toggle: the
  filled **Probability Calculator** input panel (distribution + params + region + value) and the
  resulting shaded normal curve or discrete bar chart. Captured LIVE from Rguroo web
  (app.rguroo.com) by `_build/rguroo_capture.py`, which drives the app through its OWN
  SmartClient objects (the `isc` API) rather than clicking pixels (see "Regenerating captures").
  Rguroo covers Normal (ch6/ch7, the **Continuous** calculator) AND the discrete distributions
  binomial / Poisson / hypergeometric (ch5, the **Discrete** calculator). Was instructions-only
  before; now it is a full dialog+output tool like Minitab.
- **R shows a REAL RStudio console screenshot (single image, no toggle).** The R panel's
  screenshot is the ACTUAL RStudio console -- the typed `&gt; cmd` and R's `[1] result` --
  captured LIVE from Posit Cloud's browser RStudio by `_build/r_capture.py` (Playwright + a
  persistent `.posit_profile/` login), NOT drawn. R stays a SINGLE screenshot (one command, one
  value), so it uses the plain `.shot` slot, not the Dialog/Output toggle. The old drawn
  `r_console_shots.py` reconstruction is kept only as an offline fallback (see "Regenerating
  captures").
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
- **No visible top line at all.** The prompt/answer/question line is removed entirely -- the
  question is already shown above the widget in the GT lesson, and the answer sits on each panel's
  `Result:` line, so a top line just wastes the short frame. The widget starts directly at the
  chip row. (The full description still lives in the sr-only `<h2>` for screen readers; drop the
  `.prompt` `<p>` from the template AND `prompt` from the format tuple.)
- **Chip row: no "Show:" label, all tools on one line, no box.** Just the tool chips (Excel,
  Desmos, Minitab, R, Rguroo, SPSS, JMP, Hawkes) with compact `.chip` padding so all eight fit one
  row. The `.bar` is transparent (no grey fill or border) and `#hw-otech` has `background:#fff`, so
  the widget blends seamlessly into the white GT box (only the white chip pills show).
- **Prose font is Times New Roman.** `.prompt/.lead/.steps/.result` use
  `"Times New Roman",Times,Georgia,serif` to match the GT lesson body text; the chips and the
  green tool-header badges stay system-ui (they are widget UI, not prose).
- **Screenshots are click-to-enlarge.** Clicking any `.shot img` opens it FULL-SIZE in a new
  browser tab (dark backdrop + an "x Close" button that calls `window.close()`). A new tab is the
  ONLY way to beat GT's ~712x418 embed -- an in-iframe overlay (`position:fixed`) is clipped to
  the frame and just fills it. If a browser blocks the pop-up, it falls back to an in-frame
  overlay (closable via x / Esc / clicking the backdrop). The handler lives in the widget's inline
  script inside `build_ch<NN>_otech.py` (attached to `.shot img` after the Dialog/Output toggle).
- Each panel is **stacked**: instructions on top (`.steps-col`); the Excel panel adds a
  screenshot centered below (`.shot`). The Excel, Desmos, R, Minitab, Rguroo, and SPSS panels carry
  the `.shot` block; the remaining panels (JMP, Hawkes) omit it and are
  instructions only. (Side-by-side squished the text; a height-capped stack shrank
  the image — stacked + scroll is the answer.)
- **Minitab's, Rguroo's, AND SPSS's screenshots are a Dialog/Output toggle.** Each tool's two captures
  sit in a `.mtwrap` with a `.mttoggle` pill row (`.mttab` buttons `data-mt="dlg"|"out"`) that
  shows/hides the two `.shot.mtview` images (`data-mtview`). JS toggles display + `aria-selected`
  and calls `postHeight()`. The toggle CSS lives in the shared `style_block.css`
  (`.mttoggle/.mttab/.mtview`), so ch5/ch6/ch7 all pick it up — and Rguroo reuses the exact same
  classes/markup as Minitab, so the one toggle script drives both panels independently
  (each `.mttab` scopes to its own `.mtwrap` via `closest`). Two tall images in one frame got
  cut — the toggle is why (one image visible at a time).
- Screenshot display: `img{max-width:520px; width:100%; margin:0 auto}` — "big but not
  extreme."
- Keep the `postMessage` `hw-resize` (helps a Custom-HTML/iframe embed that listens) but
  never rely on it for the GT Embed block.

## Screenshots (the part that bites)

- **Excel, Desmos, R, Minitab, Rguroo, and SPSS carry screenshots.** The widget ships
  `Example_X.Y.Z_xl.png` (Excel), `Example_X.Y.Z_ds.gif` (Desmos, an animated GIF),
  `Example_X.Y.Z_r.png` (R), and — for Minitab, Rguroo, and SPSS — a `_dialog.png` +
  `_output.png` pair (plus a combined `<slug>.png`). JMP/Hawkes get no capture. Until a real
  capture exists, a drawn mock stands in (see `scripts/other_technologies_mock_screenshots.py`).
- **Regenerating captures (content repo).** Excel and Desmos each have an OFFLINE generator +
  per-chapter CSV under `_build/`: `excel_func_shots.py` (`functions_ch<NN>.csv`) and
  `desmos_func_shots.py` (`desmos_ch<NN>.csv`). Rerun a tool's script to rebuild its
  `<tool>_shots/` folder, then `build_ch<NN>_otech.py` inlines them. **R, Minitab, and Rguroo
  are LIVE browser captures, not offline generators -- see the three bullets below.**
- **R is a LIVE RStudio capture via Posit Cloud -- real console, not drawn.** `_build/r_capture.py`
  (Playwright, persistent `.posit_profile/` login) reads `r_ch<NN>.csv` (columns `slug, cmd, note`;
  `cmd` = plain R, e.g. `pnorm(1.45)`, `qnorm(0.7357)`, `dbinom(6,10,0.5)`). RStudio is a server
  IDE, not a plain web page, so the script drives **posit.cloud's browser RStudio**; the console
  lives in a CROSS-ORIGIN iframe (`<id>.app.posit.cloud`). Per example it focuses the console,
  `Ctrl+L` clears it, then **`page.keyboard.insert_text(cmd)` -- NOT `type()`** -- pastes the
  command, presses Enter, waits, and screenshots. The `insert_text` rule is critical: typing
  key-by-key triggers RStudio's auto-close of `(`, doubling the parens on nested commands like
  `1 - (pnorm(2.5) - pnorm(-2.5))` and yielding `Error: unexpected ')'`; `insert_text` pastes as
  one event so no auto-close fires. The shot is a `page.screenshot` clip derived from the iframe's
  bounding box (menu bar + Console tab header `R x.y.z . /cloud/project/` + the `> cmd` /
  `[1] result`), so it reads clearly as RStudio, displays big, and is window-size independent (no
  tight trim -- the menu/header context is wanted). Writes `<slug>.png` (+ `<slug>.b64.txt`) into
  `r_shots/`. R is a SINGLE screenshot (one command, one value) -- no Dialog/Output toggle. Runs
  on Windows via `Capture R (double-click me).bat`: sign in to posit.cloud, OPEN your RStudio
  project so the console shows, press Enter, and it captures every example then rebuilds. The old
  drawn `r_console_shots.py` is kept only as an offline fallback.
- **Minitab is a LIVE capture, not offline.** `_build/minitab_capture.py` drives Minitab web
  with Playwright, reading `minitab_capture_ch<NN>.csv` (columns: `slug, function, distribution,
  params, value, value2`; set `value2=hi` only for a between / sum-of-tails example so it uses
  the column-of-values method). It writes `<slug>_dialog.png`, `<slug>_output.png`, and a
  combined `<slug>.png` into `minitab_shots/`. Because it needs a real browser + your Minitab
  login, it runs **only on a Windows machine**, via the double-click `.bat` files in `_build/`
  (`Capture Minitab Ch<NN>`, and `Fix Between-Tails Ch<NN>` for just the between/two-tail rows):
  each installs Playwright, does a one-time login into a gitignored `.minitab_profile/`,
  captures, then **rebuilds the widgets ON THAT MACHINE** — the Linux sandbox truncates large
  PNGs on read, so the base64 must be baked on Windows. The old `minitab_shots.py`
  reconstruction renderer is kept only as an offline fallback.
- **Rguroo is a LIVE capture driven through the SmartClient `isc` API — NOT pixel-clicking.**
  `_build/rguroo_capture.py` (Playwright, persistent `.rguroo_profile/` login) reads
  `rguroo_capture_ch<NN>.csv`. Rguroo's app has auto-generated, per-load element ids, so
  clicking fields (or coordinates) is hopeless; instead the script finds each `DynamicForm`
  by its **stable internal field name** and sets values through the app's own objects, firing
  each item's `changed` handler: `IValProp` (mode cdf/inversecdf), `IDist`
  (`norm`/`binom`/`pois`/`hyper`), `IParam1`/`IParam2`/`IParam3` (Mean/SD; or n/p; or mean
  lambda; or Success/Failures/Draws), `IType` (`Below`/`Above`/`Between`/`Outside`; `Equal`
  for a discrete pmf), `IValue1`/`IValue2`, `Include1`/`Include2` (discrete inclusive toggle:
  `Below`+Include = `<=`, `Above` without Include = `>`), `BGraph`. It captures the **DIALOG**
  by showing the input panel (native-click the toolbar's `basics2` ImgButton) and
  `page.screenshot`-cropping a clip measured live from the fields' bounding boxes, and the
  **OUTPUT** by clicking the Preview `ToolStripButton` and downloading the server PNG at
  `<img class="reportImage">` inside the calculator iframe. Writes `<slug>_dialog.png`,
  `<slug>_output.png`, `<slug>.png` into `rguroo_shots/`. Two robustness rules are baked in:
  (1) the dialog shot is taken **after** Preview so the result box shows THIS example's answer
  (not `0`/stale); (2) it retries if the first dialog frame comes back blank. Runs on Windows
  via `Capture Rguroo Ch<NN> (double-click me).bat` — sign in, open ONE Probability Calculator
  (**Continuous** for normal ch6/ch7; **Discrete** for ch5), and it captures every example then
  rebuilds. CSV columns: continuous = `slug,mode,region,mean,sd,value,value2`; discrete =
  `slug,dist,param1,param2,param3,region,value,include1`.
- **SPSS is a LIVE capture of the DESKTOP app (not web) — verified per value.**
  `_build/spss_shots_capture.py` drives real IBM SPSS Statistics with **pywinauto**, reading the
  same `spss_capture_ch<NN>.csv` as the other tools (ch5 discrete = `slug,target,expr` with a
  literal expression like `PDF.BINOM(6,10,0.5)`; ch6/ch7 normal = `slug,mode,mean,sd,value,value2`,
  `mode` = `cdf`/`idf`, `value2` set only for a between/two-tail case). It writes `<slug>_dialog.png`
  (the filled **Transform &rsaquo; Compute Variable** dialog — the INPUT), `<slug>_output.png`
  (the Data Editor showing the computed answer — the RESULT), and a stacked `<slug>.png` into
  `spss_shots/`. SPSS launches **once** for the whole run. Five hard-won rules are baked in, each
  from a real failure:
  1. **Verify every value before shipping it.** The per-example syntax also does
     `SAVE TRANSLATE … /TYPE=CSV`; the script reads that back and compares it to the SAME answer
     computed in pure Python (`expected_values`, mirroring `PDF/CDF/IDF`; two values for a
     between case). A mismatch means the syntax paste silently didn't take (the bug that once
     showed ex_5_2_6 as ex_5_2_4's 0.26690) — it re-runs and never captures a wrong number.
  2. **Screenshot BY WINDOW HANDLE (PrintWindow), never `capture_as_image()`.** SPSS's UIA
     `CurrentBoundingRectangle`/`CurrentWindowVisualState` throw `COMError -2147220991`, so both
     the capture and every menu/field click (`click_rel`: Win32 `SetForegroundWindow` + absolute
     mouse click) avoid pywinauto's UIA path entirely.
  3. **Grab the NEWEST Data Editor.** `NEW FILE` spawns a fresh `*UntitledN` window; picking the
     highest N (skipping any 0×0/closing window) avoids screenshotting a stale window (the bug
     that showed ex_5_4_5 with ex_5_4_3's value). Reuse ONE dataset when the source var + data
     values are unchanged (ch5's constant `v=1`) so no new window is spawned at all.
  4. **The dialog fields are Java-painted** (a UIA probe finds 0 Edit controls), so they're filled
     by clicking measured, DPI-correct coords in the already-open dialog and typing. The dialog is
     opened ONCE via a self-correcting sweep over candidate `Transform`/`Compute Variable` coords
     that stops as soon as the dialog appears. A same-expression dialog repeating across examples
     (e.g. all `CDF.NORMAL(z,0,1)`) is EXPECTED, not a failed retype.
  5. **Output crop** is a fixed top-left box (`OUTPUT_BOX`, physical px) on the Win32-maximized
     Data Editor — the `z`/`v` and target columns plus a few rows of grid context (not a zoomed
     single row). Re-measure it from `probe_windows.py`'s `_probe_win_*.png` if the DPI changes.
  Runs on Windows via the double-click `.bat` files (`Capture SPSS Ch<NN>`): install pywinauto,
  prove one example, capture all, `spss_audit_outputs.py` re-checks every value, then rebuild.
  Diagnostics: `probe_edit_fields.py` (are the dialog fields typeable?) and `probe_windows.py`
  (which window holds the grid?). The `spss_shots/` captures also feed the **Function Finder**'s
  SPSS images (`BEG/BEG4/tools/img/spss/<func>_dlg.png` + `_out.png`) — copy a representative
  example per function (binom/poisson/hyper pdf+cdf, normal cdf, inverse normal). The old
  `spss_capture.py` / `spss_capture_clean.py` / `spss_batch.py` (per-example relaunch + the
  crashing UIA capture) are retired.
- **Minitab web selectors (verified live), for whoever maintains the capture:** the dialog
  lives inside `iframe[src*="mssdialogs"]`; fields are `#formOfInput` ("A single value" /
  "A column of values"), `#form-view` (distribution), `#mean`, `#standardDeviation`,
  `#valuesMainFormOfInput` (single value), `#valuesInMainFormOfInput` (the "Values in" column
  box); the worksheet is a real table `table.mtb-data-pane-table` (row 3 onward = data, first
  `role=gridcell` per row = C1); values only register on real keystrokes; close a project via
  the tab X then the **"Yes"** (discard unsaved) prompt to stay under the 10-open-project cap.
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
3. `Example_X.Y.Z_xl.png` (Excel) and `Example_X.Y.Z_r.png` (R) plus `Example_X.Y.Z_ds.gif`
   (Desmos). Minitab, Rguroo, AND SPSS each ship TWO captures behind the Dialog/Output toggle —
   `<slug>_dialog.png` and `<slug>_output.png` (plus a combined `<slug>.png`) — produced by
   `minitab_capture.py`, `rguroo_capture.py`, and `spss_shots_capture.py` respectively.
   JMP/Hawkes get no capture.

## Scripts

- `scripts/other_technologies_widget_generator.py` — builds the widget HTML from the
  per-tool panel spec (lead + numbered steps + result; screenshot slot for Excel, Desmos,
  R, and Minitab), then base64-inlines those images into the GT file.
- `scripts/other_technologies_mock_screenshots.py` — draws the placeholder app
  screenshots (landscape) used until real captures arrive.
- **Content-repo build pipeline (the operative one).** In `beg-evaluation`,
  `.../Other_Technologies/_build/build_ch<NN>_otech.py` is the builder actually used per
  chapter: it reads the per-tool shot folders (`excel_shots/`, `desmos_shots/`, `r_shots/`,
  `minitab_shots/`, `rguroo_shots/`) and base64-inlines them into the widgets. The per-tool
  shot generators + CSVs (see Screenshots) regenerate those folders. The Rguroo panel branch in
  `build_ch<NN>_otech.py` renders the Dialog/Output toggle when both `<slug>_dialog.png` and
  `<slug>_output.png` exist, a single image if only `<slug>.png` is present, else
  instructions-only. The `other_technologies_widget_generator.py`
  here is the skill's standalone reference builder — keep the two in sync when tools change.

See `references/Example_6.4.1_other_technologies.example.html` for a worked build
(inverse normal: area to the left 0.7357 -> z = 0.63).

## Related QB rule (for the picker baked into a QB question)

When this picker is used inside a Hawkes QB question (hawkes-qb-method-blocks), the
**Solution** shows plugged-in values and the answer; each **Step-By-Step** panel shows the
**generic** function (placeholder `z`, nothing pre-filled) plus a line naming which value
to plug in for that step ("replace z with z_1"). No result and no "combine" wording in the
per-step panels — combine belongs only to the final step. This protects SBS credit.
