# Tool check: each card's steps, every version, in the real tool

Built for the BEG3 8.5 rebuild (2026-11-16). Step 1 of "Finishing a lesson" in `../../SKILL.md`.
The OT and Function Finder captures prove each ROUTE; this checks every VERSION's numbers: it reads
each question's technology panels (the tool's typed inputs and formulas, and the Result values the card
says the tool shows), runs them in the tool, and compares.

Run every script from an empty output folder (results are written to the current folder, or to
`TOOL_CHECK_OUT`). Give the writer files as arguments (files, globs or a folder).

| Tool | How it runs | Screen | Scripts |
|---|---|---|---|
| Excel | COM, hidden window: types the card's inputs and formulas, reads the cell's `.Text` at default width and its full value | none | `run_excel.py <files>` -> `excel_report.json` |
| SPSS | SPSS's own batch Python (`statisticspython3.bat`): Compute Variable expressions, the card's syntax, Frequencies printed via OMS | none | `TOOL_CHECK_FILES` = one path per line, then `statisticspython3.bat run_spss.py`; `spss_compare.py <files>` |
| R | the R bundled with SPSS (`.../SPSS Statistics/R/bin/Rscript.exe`) | none | `student_ci.R`, `student_sd_ci_6place.R` (the live student walk's calculator) |
| Desmos | desmos.com in the browser pane, page `Calc` object | pane VISIBLE | `make_desmos_jobs.py <files>`, `desmos_request.py` -> `desmos_run.js` (run with the browser javascript tool, save the returned list as `desmos_all.txt`), `desmos_compare.py` |
| JMP | automation (`JMP.Application`, `RunJSLFile`) | JMP open, no dialog | `make_jmp_jsl.py <files>` -> `run_jmp.jsl` (quantiles); `make_jmp2.py <files>` -> `run_jmp2.jsl` (minimum sample sizes, Distribution); `jmp_drive.py run_jmp.jsl jmp_out.txt`, `jmp_drive.py run_jmp2.jsl jmp_out2.txt`; `jmp_compare.py <files>` |

Minitab, Rguroo, TI-84 and the Hawkes tool need Hala's sign-in; use the capture batch files in
`beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build` (for example
"Check Minitab QB 8.5 intervals (double-click me).bat", which reads Minitab's interval at full precision).

## What the comparisons say

- **same / rounded**: the tool gives the card's value (the card may give it rounded, an "approximately" line).
- **narrow / shows fewer places**: the tool shows fewer digits than the card. Cosmetic, but fix the card, or
  add the tool's step to show more (SPSS: Pivot Table window > Cell Format tab > Decimals).
- **SPSS Frequencies** is read at SPSS's default display. When the card adds the Cell Format decimals step
  (Decimals 6), 'spss shows fewer places' is expected; confirm the step once with `SpssClient`
  (set the cell's decimals, read the cell text).
- **KEY**: the tool's value rounds to the answer key at the question's places. **KEY WRONG / WRONG** is a real defect.

## Traps found on the first run (2026-11-16)

- Desmos only evaluates while the browser pane is visible; a local page with the public API key does not know
  `chisqdist`; desmos.com blocks fetches to localhost.
- JMP: a script started with `jmp.exe file.jsl` sat behind an unseen dialog; `||=` broke a JSL script with no
  log; a 4,999-row formula table hung under automation (make_jmp2 loops instead). Ask Hala to clear any JMP
  dialog first.
- SPSS: the `stats.exe` GUI is not needed; `SpssClient` (in the GUI's Python) can set a pivot cell's
  decimals, which is what the Cell Format tab's Decimals does, to confirm a card step.
- Panels are parsed from the solution HTML (`panels.py`): the interval, critical-value, minimum-sample-size and
  raw-data descriptive cards of 8.5. A new card shape needs its parser added before its numbers can be trusted;
  a SKIP line in the output means a panel was not understood.

## Distribution cards (BEG4 5.3 Poisson, 6.2 normal area; 2026-11-18)

`dist_cards.py` reads any card set marked `(qbx-)p-<set>-<tool> (qbx-)pan-<set>`, takes each card's own
command (Excel formula, R command, SPSS expression; a SPSS `?,?` template is filled from "the first ? is ..."
and "lambda = ..."; `CDF.NORMAL(z,..)` with two rows is run twice, shown at 6 places and subtracted) and runs
it per version: `jobs <files>`, `excel`, R via `dist_r.R`, `statisticspython3.bat dist_cards.py spss`,
`compare`. `narrow` = the card's value is the tool's value, but Excel at its default column width shows fewer
digits (cosmetic). Do not write tool_check.json until every tool has run: a file with only some tools passes
the gate's coverage count.

**Chapter 7 shapes (BEG4 7.2/7.3, 2026-11-18).** Cards the 5.3/6.2 parser does not take (the
`pan-<set> p-<set>-<tool>` class order, or a card in any part after Part 1) are read per version from the
rendered card text (`kind: prog` jobs; the 5.3/6.2 jobs are byte-identical). Handled: questions with no
versions (`"variables": []`, literal numbers); the function name in the card text with only the arguments
in the expression (`type = NORM.DIST ⟦(...)⟧`, `type pnorm ⟦(...)⟧`, `Enter CDF.NORMAL ⟦(...)⟧`) or the
whole command in it (`1-pnorm(...)`); commands held in `@Variable` cells as MathML; Excel worksheets
("in B1 type ...", "... in row 2") typed into column B with each formula put in the cell the card names
(Click B5, type ...); and the follow-on step the card has the student do on the SHOWN value: subtract from
1, multiply by 2, subtract the second area from the first (SPSS: two Data View rows, `1-`/`2*` typed into
the expression, parts read at the card's decimals). Every 100% answer of that part is a key, at that part's
DecimalAccuracy. A card it cannot read (e.g. a typeset `\sqrt{}` in the command) prints one SKIP line per
card with the reason and is never counted. R writes `P<job>_<command>` lines to `dist_r.txt`.

## Confidence-interval cards (BEG4 Chapter 8, 2026-11-21)

`ci_cards.py` reads the Ch 8 cards, whose Result is an interval, `(n)=134` or `z ~ 1.6449` (dist_cards prints
SKIP for all of them and is unchanged, so Ch 5-7 job files are identical). Cards are rendered per version
(`dist_cards.render`), typed values come from the MathML-built tokens, and the data for raw-data cards from the
question's `data-table`. `jobs <writer folder>`, `excel`, `Rscript ci_r.R > ci_r.txt`,
`statisticspython3.bat ci_cards.py spss`, `ci_desmos_run.js` then `ci_desmos_collect.js` in the browser pane
(saved as `ci_desmos_out.json`), `jmp` (automation ran with no dialog on 2026-11-21), `compare`.
`ci_manual.json` holds the TI-84 / Minitab / Rguroo / Hawkes inputs for the batch-file specs.
Learned on the first run: Desmos reads a z / t interval as `T.conf(level).lower / .upper` (what the three-dot
button adds); a hidden pane is throttled, so the run goes in the background and is polled; SPSS gives a new
computed variable F8.2 (a card that reads Data View without the Decimals step shows 2 places), and Explore's
printed bounds come with the full value from OMS OXML.

## Chapter 6 shapes (BEG4 6.2-6.5, 2026-11-24)

The 11 Ch 6 card sets are read by the program reader in every part (6.3.TB5 Parts 1-3), with these added:
inverse normal cards (`=NORM.INV(..)` / `=NORM.S.INV(..)`, `qnorm(..)`, SPSS `IDF.NORMAL (?,?,?)` filled from
"the column a, the mean is m and the standard deviation is s", Desmos "switch COMPUTE from Area to Bounds ;
Type the area p" run as `normaldist(m,s).inversecdf(p)`); Excel "In a cell / In one cell / In another cell, type
=..."; "subtract it / that area from 1"; braced negatives and braced cells (`{-14}`) read as the typed number
(`render(..., unbraced=True)`, program reader only: ci_cards keeps the braces); `@Variable.<any name>[..]`;
Desmos card classes without `qbx-`, "enter the mean is m and the stdev is s", "enter b : Result".
**Multiple-choice keys** (`mc_info`, `mc_judge`): the tool's value must ROUND to the number in the keyed
choice (a probability read as a percent when the choice is a percent and the card is an area), or SELECT it
(the keyed choice is strictly the nearest choice: 6.2.RD1 table-value percents, 6.4.RD2 cutoffs to the
nearest 10); a keyed statement choice must have the Solution's carried value (`z ~ 1.645` after the cards),
and the tool's value must round to it. The row's `key_check` says which.
**JMP** (`jmpjobs <files>`, `jmp`, then `compare`): JMP's own functions by automation (`JMP.Application`
`RunJSLFile`, no dialog; separate `dist_jmp_jobs.json`, so `dist_jobs.json` is unchanged): Distribution
Calculator cards as `Normal Distribution()`, Normal Quantile cards as the card's formula. The calculator
window itself is not driven.
Regression (2026-11-24): Ch 7 dist / Desmos jobs and the Ch 8 ci_cards jobs are byte-identical to the
previous scripts.

## Stated-result cards (BEG4 thread TH9, 2026-12-03)

Cards with no `Result:` line that state what the tool shows and then "Rounding to N decimal places gives ..."
(`stated_of`): the per-step endpoints ("Lower endpoint: ... and press Enter : a ; Upper endpoint: ... : b") or
the one read token before the rounding line. Only these cards go to the new `*_stated` parsers, so cards with a
`Result:` line are read exactly as before. Shapes: one-proportion z interval, two-proportion z interval, pooled
two-proportion z statistic. Excel "v in B1" cells and "In B6 type =..." formulas; R "Type ... and press Enter"
(and "then z and press Enter"); SPSS Compute Variable chains in card order (read at the card's Decimals) and
One-Sample Proportions on two weighted rows (Wald, OMS OXML); Desmos `zproptest(...)` read as
`T.conf(level).lower/.upper` or `T.null(h).score` (the line Export Diagram adds); JMP Sample Index calculators
(ConfidenceIntervalsForProportion, CITwoProportions, TestTwoSampleProportions) are not driven: each calculator's
own formula, read from the shipped JMP 19 .jsl, is run with JMP's functions (shown at its Round(., 4) where the
calculator rounds). R lines holding a vector (`a; b`) are now read in `compare`.
Regression (2026-12-03): Ch 8 ci_jobs.json, ci_manual.json, ci_r.R and the Desmos files byte-identical
(ci_jmp.jsl differs only in its output path line); Ch 8 compare on tool_run_2026-12-02 gives an identical ci_report.json.

## Two-sample t cards (BEG4 9.2, 2026-12-05)

`two_sample_cards.py` reads the cards ci_cards SKIPs as "card states no Result value": the pooled interval chain
(Excel B1-B11, R x1/s1/n1 ... c(..), SPSS Compute chain sp2, E, L, U) and the Welch critical-t card
(Excel T.INV.2T(1-B1,B2), R qt(..), SPSS IDF.T). `jobs <file>=<block>:<step>:cols:<c1,c2>` (tool's values round to
these set columns) or `...:times:<c>` (tool's t times this column rounds to the step's technology key); then
`excel`, `r`, `statisticspython3.bat two_sample_cards.py spss`, `compare`. It flags SPSS cards that state more
places than Data View's F8.2 without a Decimals step, and Excel values wider than the default column.
JMP and Desmos (same day): `jmp` runs each card's calculator formula by automation (CITwoMeans.jsl pooled or
Welch branch, Distribution Calculator central probability; both Round(., 4) as the calculators show);
Desmos values come from the browser pane (`tdist(df[, shift, scale]).inversecdf(..)` as HelperExpressions),
saved as [[job index, [values]], ...] and read with `desmos <file>`. For a critical t the key check multiplies the
value the tool SHOWS (the card's places) by the standard error column, since that is what the student types.


## Data-driven t cards (BEG4 thread TH1, 2026-12-13)

`data_t_cards.py` reads the cards ci_cards SKIPs because the Result label holds a token ("critical t for a [0.95]
confidence interval ~ [2.262157]"), the commands stand on the data table ("x <- c(...) with the 1990s values"), or
the procedure has no ci_cards runner: critical t, one-sample t interval from data, pooled two-sample t interval,
paired t interval, paired t statistic. Questions with no versions only. The card's value is the token after `~` on
the Result line or the value(s) read before "Rounding to N decimal places gives" / "The value of the test statistic
is"; which series goes where (and so the sign of a difference) is read from the card (columns, R assignments, SPSS
Variable1/Variable2 and group codes, JMP Column 1/2). `jobs <files>`, `excel` (card formulas; the ToolPak paired
t-test by ATPVBAEN Pttestm, hidden), `r`, `statisticspython3.bat data_t_cards.py spss` (EXAMINE, T-TEST GROUPS,
T-TEST PAIRS via OMS), `jmp` (the real Distribution, Oneway Pooled t and Matched Pairs platforms by automation,
columns cast in the card's order, report text read back), `compare`. TI-84 / Minitab / Rguroo / Hawkes / Desmos go
to `data_t_manual.json` with the card's value and the keys.
Learned on the first run: JMP Matched Pairs reports the SECOND Y column minus the first ("Difference: C2-C1"), and
shows the interval at 4-5 places (Best format), not 6; SPSS 31 puts Levene's test in its own table, so the
Independent Samples Test table holds two rows of 8 number cells.

## After the 2026-12 template wording (BEG4 Chapter 8 and threads, 2026-12-19)

The reader skipped 22 cards and half-read the R z-interval card because the template wording had changed. `ci_cards.py`
now reads: Excel data pasted in `B2:Bn`; R lines with `<-` in `<code>`, "Type" in either case, `install.packages`
passed over; SPSS Explore, One-Sample Proportions and Power Analysis, and the "set Decimals" step number; the Desmos
z / t tests and the Inner-bounds export; JMP's chi-square and proportion calculators; table cells held as
`@Expression`. Check that `jobs` reads every card: rows = card versions x tools, 0 SKIP. A skip means the wording
changed, not that the card is right.

- R package cards (`BSDA::nsize`, `BSDA::zsum.test`) need the package. Put it in its own library folder and set
  `TOOL_CHECK_RLIB` to it. Running the plain formula instead does not check the command the student types.
- Hawkes one-population proportion page: `which='x'`, and the count goes in `ci-stat`.
- `minitab_ch8_capture.py --check` drives the real dialogs; it is not a dry run. It runs hidden while the saved
  sign-in holds.
- An earlier run counts as evidence only when the question, tool and result are the same; list the rest and run them.
