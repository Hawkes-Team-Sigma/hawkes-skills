# OT walk common brief: <examples or chapter>, <date>

Run folder: `<path>`
Widgets: frozen in `widgets/` (beg-evaluation commit in `widgets/SOURCE.txt`)
Reviewers: excel, desmos, minitab, r, rguroo, spss, jmp, hawkes; then merger.

## 1. Consistency list (check every item in your panel)

Things that must be the same in every tool's panel of these examples. Fill from the examples and the house style; keep it short.

- Result line: starts "Result:", lower case after it, names the same quantities across tools (e.g. t, critical value, p-value)
- Values the book uses: <the example's givens, alpha, tail>
- Rounding the book shows: <...>; a tool that shows fewer or more decimals says how to set them, or a top note explains it
- Top notes ("Be aware!") used in this example so far: <list per tool>; a tool with the same issue uses the same wording
- Method headings: <Rejection Region Method / P-value Method / ...> with lettered sub-steps
- Key box for typed text and finishing buttons; menu path one bold run; no comparison with other tools
- Hawkes panel: the availability note (hawkes-tool-availability-note)
- Excel is Excel 365 only (Hala 2026-12-05): the panels are written and checked for Microsoft 365. No finding or idea asks for a form, a note or a test for Excel 2021, 2019 or older; such an item is dropped (OT walk 1.3 idea I7).
- <anything Hala named for this run>

## 2. The book example

<pdftotext -layout of the example from the BEG4 chapter PDF (BEG3 PDF + edition map; memory book-chapter-pdfs), the givens, the answer and its rounding>

## 3. Decisions already made (a finding that reverses one is dropped)

- git log of each widget: `git -C beg-evaluation log --format="%h %cs %s" -- <widget path>`
- `_build/HANDOFF_2026-09-15.md`, `FF_CH08_SYNC_HANDOFF.md`, the chapter's `CHn_TECH_INSTRUCTIONS_AUDIT.md`
- `QB-source/Claude outputs/OT_steps_consistency_audit_2026-11-15.html` and its decisions (memory ot-consistency-audit: e.g. Minitab Ch 3-11 paste values only into row 1 on purpose; Ch 2 is patched, never rebuilt)
- Earlier OT walk folders: <list>
- Memories: ot-no-tool-comparisons, ff-step-house-style, ot-data-blocks, no-tech-steps-in-widgets, minitab-22-6-welch-df, tool-checks-use-existing-evidence, no-guessing-tool-steps
- <decisions Hala gave in this session, quoted>

## 4. Tool watch

- Current versions (`tool_manifest.py current`): <...>
- Stale panels in this run (`tool_manifest.py stale`): <list, or none>
- Last canary report: <path and date, DRIFT rows if any>

## 5. Findings rules

Checklist first. Every finding quotes its rule, is checked against section 3, carries evidence (vendor URL + quote, or live screenshot), gives one exact fix. Severity MUST / SHOULD / NIT. You cannot write files: return everything in your final message.
