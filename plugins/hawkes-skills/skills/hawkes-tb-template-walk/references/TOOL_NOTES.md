# How each tool behaves for a student (learned walking, 2026-12-10)

Measured in the pilots unless marked. A note here is a fact to check in each walk, not a rule; a change to a
panel still needs its vendor source (the tool expert's route list).

## Copy Data in every tool (the stem's button)
Learn copies the whole table: TAB between cells, CRLF between rows, the header row included, plus an HTML copy.
`scripts/setclip.py clip_<q>.txt` puts exactly that on the clipboard. What each tool did with a 2-column table
(Year | readings, header row), pasted where the 8.3 panel said:

| Tool | Result |
|---|---|
| Minitab web | Offers "If your data include column names … Move paste up?"; Move puts the names in the name row. C1 = first table column |
| SPSS | Paste under a named variable puts the FIRST table column there (years), the next in a new text variable; Explore then runs on the wrong column with no error. House rule: Edit › Paste with Variable Names |
| JMP | Paste With Column Names makes one column per table column, named from the header (with units). The launch dialog preselects the first column |
| Rguroo | The header lands as data row 1, so every column becomes text and the analysis Variable list is EMPTY. After Delete Row the column is STILL Nominal; set Type to Numerical in Variable Properties, then it is listed (P2-A, 2026-12-10) |
| Desmos (inference "list of data") | Joins everything ("YearMeanannualtemperature(°F)2010…"), error, Create Test stays grey. Pasted into an empty expression line instead, an all-number table becomes x₁ \| y₁ (names dropped) and `y_1` in "list of data" runs the test (P2-A) |
| Hawkes stat tool | Before 2026-12-10: "Every entry in the Data box must be a number." Since P2-A a pasted table fills the box with one number column and a Column menu appears under it; U+2212 reads as minus; 36,200 in a pasted table is one value |
| R | Panels type the values (`c(...)`); `read.delim(text = "…")` is the house route for a pasted table |
| Excel, TI-84 | Panels type the values |

## TI-84 (TI-SmartView CE, keypad by click; `ti_keys.py` in the 8.3 pilot folder has the keypad map)
- A calculator keeps its lists: STAT › Edit shows whatever was there. Typing fewer values leaves the rest (P2-B).
  ClrList (STAT 4, 2nd 1, ENTER) clears L1.
- Wizards ON/OFF change the screens (wizard prompts vs typed `poissoncdf(`): walk both when the panel covers both.
- DISTR item letters move between OS versions (poissoncdf( was E on the tested OS).
- Display: 10 significant digits (Sx 8.774964387; Sx² 77).
- A negative value is typed with (−); the subtraction key gives ERROR: SYNTAX (3.2 walk, T1).
- 1-Var Stats lists statistics in this order: x̄, Σx, Σx², Sx, σx, n, minX, Q1, Med, Q3, maxX. It never lists the
  data values; a card reads the statistic it needs by name (Ch3 walk, W4-1).
- invNorm (Ch6 walk 2026-12-14): the last digit often differs from the exact value (62 of 80 6.4 versions;
  1.644853626, 55.86600765). Read every value on SmartView (`ti_fill.py` in the Ch6 run folder), never compute it.
- SmartView has the stat wizards off, so invNorm( takes typed arguments; a card written in the wizard's form
  (area=, μ=, σ=, tail: LEFT; on by default on a TI-84 CE) is not a finding.
- invT (Ch8 walk 2026-12-15): agrees with the exact value only to about 8 significant digits; the last one or two of
  its 10 differ in most versions (190 of 233 8.2 versions; invT(0.95,9) = 1.833112923). Its error follows a pattern
  (grows with df inside each area, then falls), so it is TI's own routine: Newton-style reproductions in Python matched
  15 of 70 SmartView readings, only where TI equals the exact value. Read every value on SmartView, never compute it.
  invNorm(0.9) = 1.281551567, invNorm(0.925) = 1.439531471 (read 2026-12-15).

## Excel (365, own instance by COM `DispatchEx`; never touch Hala's open workbooks)
- Default column width shows about 8 characters in General format: 0.268897, 56.17535, 4502.641. The full
  value appears only after AutoFit (F3).
- After the widen step (double-click the column border) General shows up to 11 characters: 29107.14286,
  378.7238032. A card that quotes those numbers must carry the widen step (Ch3 walk, W4-3).

## Desmos (desmos.com, Playwright with clipboard permission)
- Inference results: the box shows rounded values; the three-dot table shows 6 significant digits, at most 5 decimals
  (56.1753, 4539.14, 0.01115). The icon beside each value, Export to the expression list, adds a line that shows it in
  full (T₁.conf(0.95).lower = 56.1753451733) (desmos.com, 2026-12-11, P2-C).
- `list of data` takes numbers only.

## R (webR or posit.cloud)
- Default print: 7 significant digits (56.17535, `[1] 0.2688967`; var() 77, sd() 8.774964).
- A vector prints with one shared format: c(mean, median) gave `541284.1 494000.0` and `1611650 1282500` (webR
  4.6.0, Ch3 walk); read each number from that line, not from a lone print.

## Minitab web (walk window tab 0; Hala signs in)
- Output tables round by default (95% CI (56.175, 57.945)); Table Options › Column Options › Custom N sets
  decimals. The browser pane blocks Minitab's clipboard and typing: use the walk window.
- Display Descriptive Statistics: 6 significant digits; a value rounded to 6 keeps its trailing zero (2.81940, 0.448760),
  an exact one shows plain (3.2, 77). Statistics…: Standard deviation is ticked by default (3.2 walk, M1).

## Rguroo (walk window tab 1; Hala signs in; team account: say what you created)
- Toolboxes (Data, Analytics, Probability-Simulation) must be opened before their menus.
- Typing data in the grid: Enter keeps the cursor in the same cell (the next value replaces it); press Enter, then
  the down arrow (Rguroo Dataset Editor guide; 3.2 walk, G1).
- Numerical Summaries: 7 significant digits (77, 8.774964); the box is "Sample Std. Dev.", the column "Sample Std.Dev." (G2).
- Probability calculator value updates only after Enter (F5b). One Population Mean Inference: picking a Variable
  fills "μ = Mean of" with the variable name (P2-E). The Dataset drop-down is long; pick by name.
- Display: Lower/Upper CL 6 significant digits, trailing zeros dropped, computed from what is typed (56.1753; 0.27329;
  0.032162; two-population z (9.94869, 15.4513); One Population SD/variance and One & Two Population, 2026-12-11).
- Path to the calculator (Rguroo 3.6): Probability-Simulation toolbox, then Probability (drop-down), then Probability
  Calculator, then Continuous (Ch6 C8). The inverse (area to value) keeps the old value until the preview icon is
  clicked (6.4.CQ2: 55.866). Shows 5 significant digits (0.040059).
- Sliders open at their own values, not the question's: Desired Margin of Error starts at 5, confidence at 0.95.
  A card says to set them ("use the slider (drag it, or click it and use the arrow keys) so that <b>Field</b> is v"),
  never "make sure" (Ch8 C1, 8.4.CQ3). The conservative approach (p = 0.5) is ticked by default.

## SPSS (desktop; needs the screen)
- Explore and Compute follow the variable's Decimals; values under 1 lose the leading zero (.26890).
- Frequencies and Descriptives: Std. Deviation shows the variable's Decimals + 3 (5 at the default 2); Variance always 3
  decimals (.001 for 0.00122). More digits: double-click the table, select the cell, Cell Format › Decimals (6 shows
  .001220). Measured 2026-12-11 by SPSS's own Python (OMS text) and on screen (3.2 walk, S1).
- Frequencies on typed data (F8.2): Mean and Median 4 decimals (82.7500, 1818830.0000), Std. Deviation 5
  (1.11270). No thousands separator. Measured by SPSS's Python + OMS (Ch3 walk).
- Dialogs that stop appearing on screen: Window › Reset Dialog Sizes and Positions brings them back.
- Variable View Decimals: click the cell, Ctrl+A, type, Enter (typing over the cell alone did not take). Decimals may be at most Width - 1: Compute gives Width 8, so 7 at most; 8 shows "The number of decimal places is too large for the field width". Data View still shows the whole value when it is longer than the Width (1317.47531 at Width 8) (2026-12-10, F7).
- Variable View: the first row's Name cell; typing a name in row 2 makes an extra VAR00001.
- Keystrokes go to the window in front: bring SPSS forward first (pywinauto `set_focus`).
- NVDA at its default symbol level (some) says no ( ) ? , in typed text: a typed command like IDF.NORMAL(?,?,?)
  needs the whole text hidden and a full spoken copy (NVDA `locale/en/symbols.dic`; configSpec symbolLevel 100; Ch6 S8).

## JMP (Student 19; needs the screen)
- Distribution Calculator shows the old probability until Tab (F6).
- Distribution report: the Confidence Intervals table shows 7 significant digits (56.17535); Summary Statistics shows
  6 decimals (56.175345). Read the table the panel names.
- Summary Statistics fits each number in 9 characters, trailing zeros dropped (77, 8.7749644, 46.666667, 0.0449444).
  Variance is not listed by default: red triangle › Customize Summary Statistics (3.2 walk, J1). After a data edit
  the report is stale: red triangle › Redo › Redo Analysis.
- Normal Quantile formula column: 10 significant digits (1.644853627; 55.866007691), not R's 7 (Ch6 C4).

## Hawkes stat tool (local build `beg-evaluation/stat-tools/stat-tool/dist`, http.server 8831)
- "Decimal places" input, default 6 (56.175345). Data box takes numbers only.
- One Variable Stats: 4 decimals, trailing zeros dropped (8.775, 77).

## NVDA runner
- Needs 20 s of idle screen; aborts when another window comes to the front (rerun, don't fight for the screen).
- After the last Tab stop focus leaves the page for Chrome's toolbar; give the Tab count (FOCUS_NOW lines show it).
- The script reads down from the block start, then clicks TI-84, SPSS and Excel and reads each panel (hawkes-skills
  2352ada). An open Table panel's rows use the read-down; the clicked panels are where tool steps are heard.
- Entering a table NVDA repeats the caption as its name with the math dropped (accepted, KNOWN_FINDINGS T2c).

## Digits each tool shows (Ch5 walk, measured 2026-12-13)
- TI-84 CE (SmartView): rounds to 10 decimal places, drops trailing zeros, shows the leading 0 (0.1215766546, 0.001288414, 0.998711586). Its last digit can differ from exact (poissoncdf); read the value on SmartView, never compute it.
- Minitab web PDF/CDF: 6 significant digits, keeps trailing zeros (0.270610). Worksheet Calculator: 193.75, 13.9194.
- Hawkes Discrete Distributions: 6 significant digits, drops trailing zeros (0.27061).
- Rguroo Probability Calculator: 5 significant digits, drops trailing zeros (0.0025948, 0.3839). Numerical Summaries: 7 significant (13.91941); Frequency accepts decimal probabilities.
- SPSS 32: Population Descriptives add-on exists (Analyze > Descriptive Statistics); Cell Format Decimals starts at 0. Means show 4 decimals (28.0000).
- JMP 19: a decimal Freq column works (N 1, Corrected SS = population variance).
- A column shared by two tools ("as Minitab and Hawkes show it") is wrong wherever their formats differ: check every shared label.
- Minitab web normal CDF: 6 significant digits (0.959941); a right tail by hand is 1 - 0.959941 = 0.040059 (Ch6 C1).
- Desmos normal area: 0.055 until the caret is clicked, then 12 digits (0.0547992916996) (Ch6 C3).

## Checks after a fix (Ch8 walk, 2026-12-15)
- `check_tech_block_numbers.py` reads the Result line and its note (it used to stop at the last step), keeps 1 and
  1.5 apart (it used to call a half-unit difference the same), and reads a TeX command next to a number
  (`\approx1.97`) as separate from it. A Result rewritten into one expression ("≈ value") still shows its number.
- A change that is only a font (a one-letter name x put in `<code>`) shows no row on the before/after page, because
  the words seen and heard are the same; say so in the page's notes.
- A data step that writes a new per-tool value must not write into a column another tool also reads: give the tool
  its own column (the Ch8 A4 TI values briefly changed Excel's Result in the BEG 2e/3e 8.5 questions).

