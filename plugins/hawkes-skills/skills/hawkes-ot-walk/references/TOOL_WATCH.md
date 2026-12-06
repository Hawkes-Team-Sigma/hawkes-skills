# Tool watch: keeping the screenshots honest when a tool changes

Why (Hala, 2026-12-03): Minitab 22.6 (21 Oct 2026) started showing Welch's df with decimals. The screenshots were good evidence for the old version only, and the change was found by accident. Screenshots count as evidence only while the tool hasn't changed. Three layers keep track.

## Layer 1: version manifest (`scripts/tool_manifest.py`)

File: `beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies\_build\tool_manifest.json` (commit it with the widgets).

For every panel (`<example>|<tool>`): the hash of its pictures, the date they last changed (from git history), the tool version that made them, and where that came from.

| Command | When |
|---|---|
| `tool_manifest.py build` | after any widget commit that changes pictures (about 3 minutes; reads git history) |
| `tool_manifest.py current` | start of every OT walk, canary run or capture batch; reads SPSS, JMP, Excel, TI-SmartView from the installed files |
| `tool_manifest.py record TOOL VERSION EX ... --source "..."` | right after a capture run: which version made these pictures |
| `tool_manifest.py release TOOL VERSION DATE "what changed" --affects REGEX` | when the monthly watch (layer 2) or a canary (layer 3) finds a change; REGEX = the procedure names it touches, matched against the panel text |
| `tool_manifest.py stale [TOOL]` | lists panels older than a logged release that touches their procedure, or captured on a version that isn't the current one |

Web tools (Minitab Web, R on posit.cloud, Rguroo, Desmos, Hawkes) have no installed file to read. Their version comes from the capture or canary run that saw it (Help > About, `R.version.string`), passed through `versions.json` or `record`.

History before 2026-12-03 is "unknown (before manifest)": git dates the pictures, not the version. The manifest gets exact as panels are re-captured.

Seeded 2026-12-03: Minitab Web 22.6.0, 2026-10-21, affects "2-Sample t". Stale check: 0 panels (the five 2-Sample t panels, 9.2.1-9.2.3 and 11.2.1-11.2.2, were re-captured after it).

## Layer 2: monthly release-notes check (scheduled task "ot-tool-release-watch")

On the 1st of each month, a scheduled task:
1. reads each vendor's release notes since the last check (list below; the state file `_build/tool_watch_state.json` keeps the last version and date seen per tool)
2. keeps only changes to procedures our panels use (statistics output, distributions, tests, intervals, descriptive statistics, menus and dialogs those routes pass through)
3. logs each with `tool_manifest.py release ... --affects ...`, then runs `tool_manifest.py stale`
4. writes `QB-source/Claude outputs/tool_watch/<YYYY-MM>.md`: a short list (tool, version, what changed, panels at risk) and nothing more
5. **Excel, all three surfaces (2026-12-06):** saves the Excel release-note text it read to `tool_watch/<YYYY-MM>_excel_notes.txt` and runs `hawkes-tool-excel/scripts/excel_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_excel_impact.md`; the monthly report links it and gives its totals (OT panels, QB files, FF cards). **Minitab** the same (2026-12-06): `tool_watch/<YYYY-MM>_minitab_notes.txt` and `hawkes-tool-minitab/scripts/minitab_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_minitab_impact.md`. **R** the same (2026-12-06): R NEWS plus the CRAN pages of BSDA, mosaic, randtests, tseries and choroplethr to `tool_watch/<YYYY-MM>_r_notes.txt`, then `hawkes-tool-r/scripts/r_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_r_impact.md`. **Desmos** the same (2026-12-06): the new What's New at Desmos Studio entries (help-center API, article 4405017454477) to `tool_watch/<YYYY-MM>_desmos_notes.txt`, then `hawkes-tool-desmos/scripts/desmos_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_desmos_impact.md`. **Rguroo** (2026-12-06) has no release notes: when a capture or canary run shows a new version, or Rguroo news names a change, save the text and run `hawkes-tool-rguroo/scripts/rguroo_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_rguroo_impact.md`. **SPSS** the same (2026-12-06): the IBM SPSS Statistics release and fix-pack notes to `tool_watch/<YYYY-MM>_spss_notes.txt`, then `hawkes-tool-spss/scripts/spss_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_spss_impact.md`. **TI-84** the same (2026-12-06): the TI-84 Plus CE OS and TI-SmartView CE release notes to `tool_watch/<YYYY-MM>_ti84_notes.txt`, then `hawkes-tool-ti84/scripts/ti84_impact.py --notes <that file> --out tool_watch/<YYYY-MM>_ti84_impact.md` (book screens, QB and Finder cards; there is no TI OT panel). The other tools get the same step when their expert skill exists.
6. **Instructor guides (Hala 2026-12-06):** each `beg-evaluation/stat-tools/instructor-guides/BEG4_<Tool>_Instructor_Guide.html` has a "Changes and updates" section, newest first. Its oldest row names the version the steps and screenshots were first made with, and the month: the version current in the vendor's release history on the date of the tool's first screenshots (first `<tool>_shots` commit in OT `_build`; Minitab: "July 2026 | All | Minitab 22.5"); tools with no public version (Desmos, Hawkes) say "as of <month>". Each later tool release that made us change steps, results or grading gets one row: the month of the release, the sections, what changed for the instructor (model: "October 2026 | 9.2, 11.2 | Minitab 22.6 keeps the decimals of Welch's df ..."). A release that changes nothing we teach gets no row. When step 3 logs a release that touches our routes, propose its row together with the OT/FF/QB fixes. Nothing goes in the guide without Hala's OK, and our own production edits never go there: log every guide edit in `references/guide_changes.md` (Excel: `hawkes-tool-excel/references/guide_changes.md`; Minitab: `hawkes-tool-minitab/references/guide_changes.md`, audited with `audit_minitab_guide.py`; R: `hawkes-tool-r/references/guide_changes.md`, audited with `audit_r_guide.py`; Desmos: `hawkes-tool-desmos/references/guide_changes.md`, audited with `audit_desmos_guide.py`; Rguroo: `hawkes-tool-rguroo/references/guide_changes.md`, audited with `audit_rguroo_guide.py`; SPSS: `hawkes-tool-spss/references/guide_changes.md`, audited with `audit_spss_guide.py`; TI-84: `hawkes-tool-ti84/references/guide_changes.md`, audited with `audit_ti84_guide.py`). PDF reprinted with Edge headless `--print-to-pdf --no-pdf-header-footer` after each edit.
It changes no widget and runs no GUI tool.

| Tool | Release notes |
|---|---|
| Minitab Web | https://www.minitab.com/en-us/support/minitab/minitab-software-updates/ |
| SPSS | IBM Docs "What's new" for SPSS Statistics (ibm.com/docs/en/spss-statistics) and the fix lists |
| JMP | JMP's "New in JMP" / release notes on jmp.com for the installed major version (JMP Student 19) |
| Excel | Microsoft 365 Apps release notes, Current Channel (learn.microsoft.com/officeupdates) |
| R | R NEWS (cran.r-project.org/doc/manuals/r-release/NEWS.html) and the R version posit.cloud runs |
| Rguroo, Desmos, Hawkes | no reliable public release notes: covered by layer 3 only |

If a URL has moved, the task finds the vendor's current page and writes the new URL in its report, so this table can be updated.

## Layer 3: test set ("canary", `scripts/canary.py`)

Five examples x eight tools = 40 rows, each a route where a tool update could change what students see:

| Example | Route |
|---|---|
| 3.3.3 | quartiles (each tool's percentile method) |
| 6.3.1 | normal probability |
| 8.3.3 | t confidence interval for a mean, from data |
| 10.6.1 | chi-square goodness-of-fit test |
| 11.2.1 | Welch two-sample t test (df decimals) |

`canary_set.json` (in `_build`) holds each row's Result line and numbers as frozen on 2026-12-03, plus the existing `_build` drivers that redo it (`canary.py routes`). 10 rows have no driver file yet (Excel 3.3.3/6.3.1/8.3.3, 6.3.1 for Desmos/Minitab/R/Rguroo/Hawkes, R 8.3.3/10.6.1): those are walked by hand in the tool from the panel's own steps.

When: every quarter (Jan, Apr, Jul, Oct), and whenever layer 2 logs a release that touches a canary route.

How:
1. `tool_manifest.py current`.
2. Tell Hala which tools need the screen and the sign-ins, and roughly how long (memory gui-captures-need-the-screen). Hidden-browser tools (Hawkes, Desmos) need neither.
3. Redo each row with its driver, or by the panel's steps. Save the new pictures in `<run>/<tool>/<ex>/`, every number the tool shows in `<run>/values.json` (`{"mt": {"11.2.1": "T-Value 1.2656 DF 28.9173 ..."}}`), and the versions seen in `<run>/versions.json`.
4. `canary.py compare <run>` writes `CANARY_REPORT.md`: SAME / DRIFT / NOT RUN per row, and records the web tools' versions in the manifest.
5. DRIFT: find the cause (release notes, Help > About), log it with `tool_manifest.py release ... --affects`, run `stale` to see every other panel on that route, and bring that list to Hala with an OT walk of the affected panels. A disproved claim is git-grepped and fixed in every copy the same day (memory minitab-22-6-welch-df). Re-freeze (`canary.py freeze`) only after the re-capture is approved.

Run folder: `QB-source/Claude outputs/OT_canary_<YYYY-MM-DD>/`.
