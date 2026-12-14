# Tech block accessibility checklist (2026-12-14)

Built from: all 244 Elite notes in `elite_a11y_notes.json` (134 question keys, 2026-08-03 to 2026-12-14; read
paragraph by paragraph after de-duplication, 606 distinct paragraphs); `hawkes-widget-accessibility` SKILL.md
(rules 1-87, Finder rounds 2-3, QA round 6); `hawkes-beg-authoring-rules` SKILL.md (§4c, "Build for the QB
editor and the screen reader", Elite notes of 2026-11-19, the Technology Instructions card) and
`references/ACCESSIBILITY_MARKUP_STANDARDS.md` headings; `hawkes-tb-template-walk` KNOWN_FINDINGS.md, SKILL.md,
`scripts/keyboard_walk.py`, `scripts/nvda_walk.py`; the template `tools/tech_block_templates/7.3_sample_proportion_left.html`
and the live Solution block of `BEG4/json writer/Chapter 7/BEG_4e_7_3_RD1.json` (step 2, `qbx-w-rd1s2`).

Marking: **[measured]** = seen in a file, a log or a script's output today; **[inferred]** = my reading, not tested.

---

## A. Elite's notes by kind

Counts are notes (of 244) and question keys whose note text matches the kind's keywords [measured, keyword match;
a note can count in several kinds; kinds E and J spot-checked by reading every match]. Many notes repeat across copies
(4.5.TB35-40, 4.4.TB1-9, 5.3.TB7-16), so counts overstate distinct defects. 85 notes (55 questions) name the
Technology Instructions directly.

| Kind | Notes / Qs | Example (Elite, short) | In a tech block? |
|---|---|---|---|
| A. Function or command name read wrong (one word, part dropped) | 51 / 26 | "screen reader is reading only "Poisson" instead of the full term" (5.3.TB) ; "dbinom ... read as a single word" (5.2.CQ10) | **Yes, core** (card header twins, typed commands) |
| B. "." in a function name read "period" | 19 / 9 | "NORM.S.DIST is currently read as "NORM period S period DIST"" (6.3.CQ3) | **Yes, core** (Excel, SPSS, Desmos `.cdf`) |
| C. Symbol or operator read wrong or silent (x-bar, A1:A4, /, *, parentheses, ›, !, "times") | 18 / 17 | "the multiplication symbol is read as "star" instead of "times"" (3.1.CQ6) ; "invNorm(0.2500) ... read as "inv norm times 0.2500"" (6.4.RD4) | **Yes, core** |
| D. Negative number read "minus ... period" | 20 / 17 | "read as "minus 1 period 5 5" instead of "negative 1 point 55"" (6.3.TB5) | **Yes** ("(occurred in technology instructions > all technologies)", 6.3.RD1) |
| E. Math notation spoken wrong (complement, nCr, mu "macro", hyphen as minus) | 26 / 18 | "nCr should be read as "n choose r" not "sub n C sub r"" (4.5.TB35) | Yes (nCr cards, unit mu, labels with hyphens) |
| F. Acronym, abbreviation, Roman numeral or ordinal read wrong | 11 / 9 | ""stdev" is not being read properly" (3.2.RD1) ; ""SQL" is being read as a single word" | Yes (SD, stdev, .jsl, ordinals in percentile cards) |
| G. Words run together / label runs into its value | 5 / 5 | ""Value 1 7 Value 2 9."" hard to tell which value goes with which label (6.3.CQ6) | **Yes** (JMP, Minitab field labels; sr-only joins) |
| H. Highlighted table value: announced, in the right order | 37 / 30 | "first announce the table information and then identify the highlighted row" (5.3.TB) | **Yes** (Table panel) |
| I. Figure alt text (missing, incomplete, repeated, shown on screen) | 57 / 41 | "The same information should not be mentioned more than once in the alt text" | No figures in a block today; yes if a panel ever holds an image |
| J. Extra or doubled speech (phantom text, both readings, "clickable") | 30 / 11 | "screen reader reads both "P of open parenthesis A to the c-th power..."" (4.4.TB1) | Yes (twin read twice, MathJax "clickable") |
| K. Math as plain text, or one expression split across text and math | 80 / 63 | "Code each function and its arguments as one whole math expression" (6.2.RD1) | **Yes, core** |
| L. Single letter not in `<var>` (incl. tool columns and role boxes) | 64 / 51 | "the letter "A" and for "R", the letter "R" ... are not enclosed" (3.3.TB8) | **Yes** |
| M. List markup and punctuation in steps (reader says "dot") | 21 / 13 | "the screen reader should not read "dot" at the end of each item" (5.3.TB) | **Yes** (every panel is an `<ol>`) |
| N. Links: new tab, visible in the portal, present in Hint/feedback | 29 / 26 | "Hyperlinks in the question or tutor screens should open in a new tab" | Adjacent: the Technology link that points to the block |
| O. Keyboard focus / navigation into the instructions | **2 / 2** | "focus moves only to each technology's name and does not go to that technology's instructions" (7.3.RD1/RD2, 2026-12-14) | **Yes, core** |
| P. Visual display: size, overlap, clipping, missing render | 31 / 27 | "Technology instructions: Expression is not visible" (5.2.CQ3) ; infinity "smaller font size" (6.3.CQ4) | Yes |
| Q. sr-only markup form (inline style on sr-only) | 2 / 2 | "use this format instead of adding inline CSS styles to the sr-only span" | Yes |
| R. Contrast / colour as the only signal | 0 / 0 | (none in 244 notes) | Yes (team rule, F2/A1 found it) |
| S. Tables: structure, caption vs summary, width, values as math | 36 / 28 | "When all values in the table are highlighted ... mention at the end" | Yes (Table panel) |
| Non-a11y: answer settings | 37 / 35 | tolerance, decimal accuracy, box size, order lock | No |
| Non-a11y: content and pedagogy | 121 / 92 | hint/solution flow, conclusion line, tutor header, GEE | No (the word "technology" once: adjacent) |
| Non-a11y: HTML spacing | 48 / 41 | `<br/>&nbsp;` before a div | Adjacent (spacing around the block) |
| Non-a11y: variable manager | 32 / 32 | empty/unused columns | No |
| Non-a11y: units, %, $ | 23 / 23 | `\unit{}`, `\percent` | Yes inside card values |

What Elite's notes show about **how** they test [inferred from the note text]: NVDA reading down the page in the
**student portal** and in the **QB preview** (the two differ: P(A^c) "is read correctly" in QB but not "in the student
portal", 4.4.TB1); every **Step-By-Step** screen separately (the SBS-only phantom "n, n, n", 4.5.TB35-40); a tool that
**shows alt text** on the page (6.2.CQ2: "When I open its alt text, the image moves out of view"); and, once, keyboard
**navigation of the technology section** (7.3.RD1/RD2). Elite also asks that an agreed style be applied to every
question, "not only the question where it was reported" (7.2.RD1).

---

## B. The checklist

Surfaces for every check unless it says otherwise: **Learn (student portal)**, on the Solution AND every
Step-By-Step step that carries the block; NVDA 2026.1.1 in **Chrome and Firefox** with the Speech Viewer log kept
(rule 77, round 6: "NVDA is tested in Firefox AND Chrome, with a Speech Viewer log for each speech finding").
"Each panel" means all of Table (when present), TI-84, Excel, Desmos, R, Minitab, Rguroo, SPSS, JMP, Hawkes.

### B1. Keyboard and focus

| # | Check | Source | How to test | PASS (strict) |
|---|---|---|---|---|
| K1 | **Tab after choosing a tool lands at the START of that tool's instructions** | Elite O (2 notes, 7.3.RD1/RD2); Finder round 3: "After choosing a technology, Tab lands on the instructions"; rule 67 "Content the student must examine ... is reachable" | Real keys in Learn: Tab to the radio group; for EACH of the 10 tools: ArrowRight to it (and, separately, click its pill), then press Tab once. Record `document.activeElement` and NVDA speech | For every tool: the focused element is inside the visible panel AND is either the panel/card container itself or an element with no panel text before it (`panel.innerText` up to the focused node is empty after trimming the print header). NVDA's first words after Tab are the card title or step 1's first words. **FAIL** if focus is an `MJX-CONTAINER` (or anything) with step text before it in the same panel, or outside the panel |
| K2 | The tool chooser is one Tab stop and the arrows switch tools | rule 67 "A grouped control ... is one Tab stop, with arrow keys inside it"; F1 | From the element before the block: Tab once; ArrowRight and ArrowLeft through all 10, then past the ends | Tab lands on the CHECKED radio; Shift+Tab from it leaves the block in one press; each arrow checks the next radio and wraps at both ends; after every arrow exactly one panel has `offsetParent != null` and it matches the checked radio |
| K3 | Focus ring visible on the chosen pill | rule 4; F1; WCAG 2.4.7, 1.4.11 | Same run; computed style of the label of the focused radio; screenshot | Outline ≥ 2 px on the label of the focused radio (not only on the 1 px hidden input), contrast ≥ 3:1 against the bar `#f2f5f8` and against the pill; visible at 100% and 200% zoom |
| K4 | Hidden panels hold no Tab stops and nothing focusable is aria-hidden | rule 67 "nothing focusable inside hidden, display:none or aria-hidden"; W6 A3 | Tab from the radio until focus leaves the block, for each tool; axe rule `aria-hidden-focus`; query `[aria-hidden=true] mjx-container, [aria-hidden=true] [tabindex]` | Every Tab stop between the radio and the first element after the block is inside the selected panel; count = 0 for the query; axe `aria-hidden-focus` 0 |
| K5 | Tab order inside a panel follows reading order and every stop earns its place | rule 67; L1 (logged: "every math expression is a Tab stop") | Count Tab stops per panel; Shift+Tab back to the radio | Stops are in DOM order; Shift+Tab from the first panel stop returns to the checked radio. Record the count per panel (L1 is a Learn matter, logged, not a block FAIL) |
| K6 | Switching with a mouse does not lose keyboard position | rule 13 "focus never falls to the page" | Click a pill, then press Tab | Focus after the click is the radio of that pill (label click focuses its input), so K1 holds from there |
| K7 | Browse-mode switching works | rule 77 (screen reader test); F1 | NVDA browse mode: Down arrow to "Excel radio button not checked", press Space, then Down arrow ×15 | NVDA says "checked"; reading down reaches the Excel card title and steps; no TI-84 or Table text is read |
| K8 | Table panel scroll area: one stop, named once | rule 51 round 6 "The table is named ONCE, by its caption. The scroll area has no role or aria-label of its own"; WCAG 2.1.1 | Tab into the Table panel; NVDA Speech Viewer | The `.qbx-ztwrap` is reachable by Tab and scrolls with arrows; the caption sentence ("Rows are the z-score ...") is spoken once before row 1 (the live 7.3.RD1 block has `role="region" aria-labelledby` the caption [measured], so twice is the expected FAIL to look for) |

### B2. Screen-reader speech (NVDA, every panel)

Run each panel in **browse mode** (read down from the card title to the Result line) AND in **focus mode**
(Tab through its stops). Keep the Speech Viewer log; judge from the log, not from memory.

| # | Check | Source | PASS (strict, on the Speech Viewer log) |
|---|---|---|---|
| S1 | Function and command names spoken in full | Elite A (51); §4c "Run-together function names must be spoken in full"; Finder round 2 "TI-84 command names are spoken letter by letter"; R-style split rule (ACCESSIBILITY §0 "R-style names split after the LEADING LETTER") | Every name on the card is heard as its expected form (normal C D F, inverse norm, binom P D F, p norm, q norm, d binom, p pois, inverse C D F, NORM dot S dot DIST, CDF dot NORMAL, Distribution Calculator dot J S L ...). FAIL on any name heard as one word, or with a part missing |
| S2 | "." in a name is "dot" | Elite B (19) | No "period" inside a function name anywhere in the log |
| S3 | No implied "times" after a function name | authoring "Build for the QB editor" 4: "A function name in pieces ... reads "inv norm times 0.25""; `check_function_speech` | The word "times" appears only where the card shows a multiplication sign |
| S4 | Every symbol the card shows is spoken, as a word | §4c "The spoken half says EVERY symbol the visible half shows, empty parentheses included"; rule 87 "An operator is spoken once, in words"; Elite C (18) | For each `<code>`/twin: parentheses, commas, colon ranges ("A1 to A4"), "/" ("divided by"), "*" ("times", never "star" or "asterisk times"), "sqrt" ("the square root of"), "!" (factorial) are all heard; none is silent |
| S5 | Menu arrow › spoken "then", never "greater" | Finder round 2 "a menu arrow › is hidden and spoken "then""; Elite C (5.2.CQ3) | Every › on the card is heard as "then" exactly once |
| S6 | Negative numbers are "negative" | Elite D (20); §4c braces / sign column; rule 37 | Every negative value heard as "negative ..."; FAIL on "minus" before a number that is not a subtraction, or "period" for a decimal point |
| S7 | Single letters and short labels read inside the sentence | §4c "Single-character variables go in `<var>`" (incl. "a spreadsheet column", "a dialog's role box"); rule 38 "A letter with a mark is a spoken twin"; Elite L (64), F | Every lone letter is heard as the letter (x bar, p hat as words); abbreviations heard with their meaning or letter by letter as the twin says (S D, S T dev) |
| S8 | No two words run together | rule 32 / 49 (`r32-join`, `r49-join`); W5 N1 ("thenn P r"); Elite G (5) | No token in the log that is two dictionary words joined ("parenthesisdenver", "thenn"); every twin that ends mid-sentence ends in `&nbsp;` inside the span |
| S9 | A label and its value are linked by a word | authoring "Build for the QB editor" 3: "No card field runs into its value"; Elite G | Every field is heard as "<label> is <value>" or "set <label> to <value>"; no "<label> <number>" back to back |
| S10 | Nothing read twice; no phantom text | Elite J (30); rule 2 (twins, never aria-label); S6 (bar captions) | Each step's text is heard once; the bar captions "Show:"/"Technology Instructions:" are not heard; the hidden "Choose the table or the technology instructions for one tool:" is heard once; no text heard that is not on the card or in its twin |
| S11 | Only the chosen panel is read | panels `display:none` [measured in template] | Reading down from the bar to the element after the block gives text from exactly one panel |
| S12 | List items end the way the rule says, and the reader does not say "dot" | Elite M (21: "should not read "dot" at the end of each item"; "semicolon (;) at the end of each item, except for the last"); §5a.4 | Every `<li>` but the last ends with ";", the last with "."; the log has no stray "dot" at an item end |
| S13 | The Result line says what it is in words | WCAG 1.4.1; rule 74 "Colour is never the only signal" | The green value is preceded by words naming it ("the area to the left is ..."); heard as such |
| S14 | The chooser's purpose is heard in focus mode | Finder round 2: the tool set is "named "Technology""; WCAG 1.3.1 [inferred applies] | Tabbing onto the radio from above, NVDA says what the group is for before or with "Table radio button checked 1 of 10". F1's Learn run heard only the radio name [measured in KNOWN_FINDINGS]: today this is an open question, not a known pass |
| S15 | Same speech in QB preview and Learn | Elite J/E (4.4.TB1: right in QB, wrong in the portal) | S1-S12 give the same log in both, or the Learn log is the one judged |
| S16 | A number at a sentence end is heard right | rule 77 round 6: "z = 2.18." was read "2 point 1 eh" | Result values before "." heard as the number, not with a trailing letter |

### B3. Table panel (lookup table)

| # | Check | Source | PASS |
|---|---|---|---|
| T1 | Highlighted cell announced, in Elite's order | §4c: "Table information; Table caption; Highlighted values or rows; All values in the table"; highlight sentence appended at the END of the `<caption>`; Elite H (37) | Browse mode log order: `.ztcap` title → caption structure sentence → highlight sentence → row 1. FAIL if the highlight is heard before the structure, as row 1, or after the grid |
| T2 | No math in lookup cells or the highlight sentence | §4c "NEVER put `<math>` in a lookup-table cell or a highlight announcement" | 0 `<math>`/`mjx-container` inside the table; negative row labels heard "negative 1.9" |
| T3 | Cells read with their headers | rule 71 "Test with NVDA's table keys (Ctrl+Alt+arrows): each cell is read with its headers" | Ctrl+Alt+Down/Right on 3 cells incl. the highlighted one: each announces its row z and column header |
| T4 | All-highlighted tables say it once | §4c "When every row is highlighted, say it once" | One sentence, no per-cell "highlighted" |

### B4. Markup checks a script can run (on the stored HTML and the rendered DOM)

| # | Check | Source | PASS |
|---|---|---|---|
| M1 | A function with its arguments is ONE expression | Elite 2026-11-19 rule 10: "A technology card writes a function with its arguments as ONE expression"; Elite K | `check_card_function_one_expression` 0 |
| M2 | Expressions speak right in Learn's engine | `check_function_speech` (MathJax 4.1.0) | 0 findings; the check actually ran (not "skipped with a note") |
| M3 | Twins are class-only | authoring "Build for the QB editor" 6: "sr-only is class-only"; Elite Q | `check_sronly_no_inline_style` 0 (the table's class-free caption is the noted exception) |
| M4 | No `aria-label` on content | rule 2; ACCESSIBILITY §0 (carve-out §0b for `<mrow>`) | Only controls and the §0b `<mrow>` labels carry aria-label |
| M5 | Unique radio names and ids per block | [inferred] two blocks on one screen with one `name` merge into one group | `name` and every `id` unique across the Solution and all SBS steps of the question |
| M6 | Every `@Expression` renders | Elite P ("Expression is not visible") | In Learn, every panel: no literal "@Expression", no empty `mjx-container`, for every version used |
| M7 | Labels and letters | Elite L; §4c | validator `<var>` checks 0 in the block |

### B5. Visual: zoom, reflow, contrast, forced colours

| # | Check | Source | How | PASS |
|---|---|---|---|---|
| V1 | Contrast | **Contrast** section: text 4.5:1, "icons, chart axes, meaningful strokes and control borders need 3:1"; F2, W6 A1 | axe `color-contrast` per panel + computed check of pills, `.qbx-lbl`, card header text on brand colours, Result green `#1e7e34`, captions | axe 0; every text pair ≥ 4.5:1; selected-pill fill vs bar ≥ 3:1; focus ring ≥ 3:1 |
| V2 | 200% zoom | rule 74; rule 49 "Check at 320 px wide and at 200% zoom" | Chrome zoom 200% at 1280×1024, each panel | All 10 pills visible and not clipped; no text, ring or expression cut off; no overlap |
| V3 | Reflow at 320 CSS px (400% zoom) | rule 49 "No sideways scrolling at 320 px (WCAG 1.4.10)"; rule 74 | Viewport 320 px wide, each panel | `document.documentElement.scrollWidth <= 320`; every panel `scrollWidth <= clientWidth`; only the z-table region scrolls sideways (allowed for a data table). [inferred risk: long typed commands such as `=NORM.DIST(B1,B2,SQRT(B2*(1-B2)/B3),TRUE)` do not wrap] |
| V4 | Text spacing | WCAG 1.4.12 [not in team rules] | Apply line-height 1.5, letter 0.12em, word 0.16em, paragraph 2em | No clipped or overlapping text in pills or steps |
| V5 | Forced colours (Windows High Contrast) | rule 74 "Colour is never the only signal" | Windows contrast theme, or Chrome DevTools "Emulate forced-colors: active" | The selected tool is distinguishable from the other nine, and the focus ring is visible. [inferred likely FAIL: the selected state is a background fill only, and the radio is `opacity:0`] |
| V6 | Target size | WCAG 2.5.8 [not in team rules] | Measure pill boxes | Each pill ≥ 24×24 CSS px |
| V7 | Expressions sized like the text | Elite P (infinity "smaller font size"; expressions "smaller than the expected size") | Screenshot each panel | No expression or symbol visibly smaller than its line |

### B6. Around the block (not the template, but met on the same screen)

| # | Check | Source | PASS |
|---|---|---|---|
| A1 | The Technology link (Hint, feedback) opens in a new tab and says so | Elite N (29); rule 85: "A link with `target="_blank"` ends with hidden text ... (opens in a new tab)" | `target="_blank"` present; NVDA reads "(opens in a new tab)"; the link is visible in the portal |
| A2 | The word "technology" once in the lead-in | authoring "The Technology Instructions card": "the word *technology* appears **once** in the prose" | One mention before the block |

---

## C. Gaps: what our walk did not test (most important first)

Our three checks: (1) `keyboard_walk.py`, (2) axe per panel, (3) NVDA browse read-down. What the scripts do
[measured, read today]: `keyboard_walk.py` opens the **library q page** (not Learn), Tabs once from the question
picker, ArrowRight once per radio, then Tabs 4 times, and records focus; it has **no pass condition** on where focus
lands. `nvda_walk.py` opens the library page, Tabs N times from the picker, then reads down 45 times from the block
start (the default-checked panel: Table where the block has one, per the template's `checked`) and, after a **mouse
click** on Excel, 25 times.

1. **K1, Tab after choosing each tool.** Not judged, and only after the wrap back to the first tool. The data already
   showed the defect: the 5.4 hypergeometric run [measured, `TB_walk_5.4_hypergeometric_ot_2026-12-12/keyboard.json`]
   records Tab from TI-84 landing on `MJX-CONTAINER` "P(X=x)=..." while the panel starts "The TI-84 has no
   hypergeometric command, so enter". The script recorded it; nothing failed it. Fix the check before the block.
2. **Surface: Learn and QB preview, every SBS step.** The scripted walk runs on the library page. Elite found
   portal-only and SBS-only speech (kinds E, J). KNOWN_FINDINGS shows some Learn runs (F1, S6, L2), not each walk.
3. **NVDA on 8 of 10 panels.** Only the default panel and Excel are heard; Desmos, R, Minitab, Rguroo, SPSS, JMP,
   Hawkes and (where Table is default) TI-84 are not. These panels carry most of Elite's top kinds (A, B, C, D, G, M).
   `check_function_speech` covers the math expressions but not sr-only twins or plain text as NVDA reads them.
4. **Focus-mode speech and keyboard switching with NVDA running** (K7, S14, S10 in focus mode). The NVDA run
   switches tools by mouse click and never Tabs inside a panel.
5. **Firefox + NVDA** (rule 77 round 6). Chrome only.
6. **Table panel order and naming** (T1, T3, K8): no table-key navigation; the region name plus caption may be heard
   twice [inferred].
7. **Reflow and zoom** (V2, V3, V4): not run. Long typed commands are the likely overflow [inferred].
8. **Forced colours** (V5): not run; likely FAIL [inferred].
9. **Unique group names when two blocks share a screen** (M5): not checked [inferred risk].
10. **Speech-log judging rules** (S1-S12 as regexes on the log): the walk reads the log by eye; a written list of
    expected names and forbidden words ("period" in a name, "star", "times" after a name, "minus" before a digit,
    joined words) would make the pass strict.
11. **Adjacent items** (A1, A2): outside the template walk's scope today.

Already covered by the walk or by validators [measured in KNOWN_FINDINGS/skill text]: contrast (F2, A1 applied),
aria-hidden math (A3), sr-only joins (W5 N1), bar captions (S6), radios reachable (F1), function-name speech
(`check_function_speech`), label-value (`check_card_label_value`), function one expression
(`check_card_function_one_expression`).
