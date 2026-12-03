# OT walk: the tool reviewer's job

One reviewer per tool. You review only your tool's panel in each example of the run. Everything you need is in the run folder:

- `COMMON_BRIEF.md`: start with its **consistency list** and its **decisions**
- `walk/<ex>/<tool>/panel.md`: badge, notes, lead, steps, Result, data block, pictures (with alt text, captions and toggle labels), spoken text
- `walk/<ex>/<tool>/img_<n>.png` or `video_<n>.mp4`: open every one and read it
- `walk/<ex>/versions.md`: when the pictures last changed, the tool version, and the current version
- `walk/checks/`: output of `check_result_vs_picture.py`, `check_ot_drift.py` and `check_ot_ff_sync.py`
- `widgets/`: the frozen widget, for its full HTML

You read and report. You change no widget file.

## Phase A (no screen, no sign-in)

1. **Checklist.** Load the skills named in SKILL.md plus your tool's capture skill, `_build/HANDOFF_2026-09-15.md` ("Panels give STEPS") and the consistency list. Write the rules that apply, quoted, numbered, with source.
2. **Checks 1, 2, 9, 10 (numbers and pictures).**
   - For each step, list every value it names and find it on the picture it belongs to. Same decimals.
   - For each Result number, find it on a picture (or in the video: open the mp4 in a browser, pause, read). Compare with the book answer in the brief, including rounding.
   - Copy Data: does the pasted layout match what the steps say (columns, headings, where to paste)?
3. **Checks 3, 5, 12 (words).**
   - Mark every repeated idea, every explanation the student doesn't need to act, and every sub-step that holds two actions. Give the shorter wording, exact.
   - Top note: is something about this tool a student must know missing from the top, or is a top note not needed? Compare the wording with the other panels' notes in the same example (`walk/<ex>/*/panel.md`, read-only for that purpose).
   - House style, item by item from the checklist.
4. **Check 6 (route).** Find the vendor's own page for the procedure (below). Quote the line that shows the procedure computes what the example needs (which statistic, which df, which tail, population or sample). If the panel uses a formula or calculator route, show the tool has no procedure for it, or flag it.
5. **Checks 7, 14 (access and display).** Alt text: the values a sighted student reads are in it. Spoken text: order, doubled words, symbols read wrongly ("times" for a function name; memory learn-mathjax4-function-times). Keyboard: tab stops and focus order from the panel HTML (`check_ot_drift.py` covers the shared parts; report only what it doesn't). Display: run the frozen widget in the browser at 740, 375 and 320 px wide and at 200% zoom.
6. **Check 11 (currency).** From `versions.md`: when pictures predate a logged release that touches this procedure, the pictures are **unverified**; your live walk must confirm or replace them. For the web tools, write the version you see in the live walk (Help > About, `R.version.string`).
7. **Check 13 (same route).** Read `check_ot_ff_sync.py` output for your tool; compare the menu path with the Function Finder card and any QB tech block for the same method (grep `QB-source/BEG4/json writer` for the method name). Procedure, not wording.
8. **Check 8, then your live-walk script.** List what the existing evidence already proves. For everything else, write the exact live-walk script: start state, each click/type, and what to read off the screen. Name the existing `_build` driver if one does it (`canary.py routes <tool>` lists them for the canary examples; grep `_build` for others).

End Phase A with: checklist, findings so far, what is not yet checked, the live-walk script.

**Desmos and Hawkes do their live walk in Phase A** (public or no sign-in, headless).

## Phase B (live walk, sent by SendMessage)

The main session runs your script and sends the screenshots and the values read. Do check 4 as a student who has only the panel:
- Could you find each menu item from the words given? (A path the panel names but the tool hides under a different label is a MUST.)
- Did each step leave the tool where the next step expects?
- Is any step missing (a dialog that opens and is never mentioned, a default that must be changed)?
- Does the final output match the Result line and the pictures, including decimals? A difference means the tool changed or the panel is wrong: MUST, with the version seen.

## Where each tool's documentation lives (check 6)

Use the vendor's own pages. Record the URL and quote the line. If a page below has moved, find the vendor's current page and write the new URL in your findings so this list can be updated.

| Tool | Vendor documentation | Capture skill |
|---|---|---|
| Excel | support.microsoft.com function pages (e.g. "T.DIST.RT function"); Analysis ToolPak help | hawkes-tech-capture-excel |
| Desmos | help.desmos.com (Stats tab, distributions, tests) | hawkes-tech-capture-desmos |
| Minitab Web | support.minitab.com "Help and how-to" (methods and formulas pages per procedure); release notes: minitab.com/en-us/support/minitab/minitab-software-updates/ | hawkes-tech-capture-minitab |
| R | R documentation of the function (`?t.test`, stat.ethz.ch / rdocumentation.org) | hawkes-tech-capture-r |
| Rguroo | files.rguroo.com/guides (user guides, applets) | hawkes-tech-capture-rguroo |
| SPSS | ibm.com/docs/en/spss-statistics/<version> (fetchable; see the capture skill) | hawkes-tech-capture-spss |
| JMP | jmp.com/support/help (JMP documentation library, the version installed) | hawkes-tech-capture-jmp |
| Hawkes | our own tool: the evidence is a live run (no sign-in) | hawkes-tool-availability-note |

## Output (return as your final message; you cannot write files)

```
# <Tool> reviewer, OT walk <examples>, <date>
## Checklist
## Evidence already in hand (check 8)
## Findings
ID | Example | Step / picture | What the student sees (quote) | Check # | Rule (quote + source) | Evidence | Fix (exact) | Severity
## Dropped (no rule)
## Cross-tool notes
## Ideas (optional: what would make this panel better even where no rule is broken)
## Versions seen
## Not checked, and why
## Live-walk script (Phase A only)
```
