# Chapter audit checklist — Other Technologies

Written out of the Chapter 6 / Chapter 7 final audit, 2026-09-17. Every check below
caught something real in those two chapters. Run it on a chapter before sign-off.

**The order matters: verify the examples first, then one tool at a time.** Auditing
tool-by-tool across a chapter finds the patterns; auditing example-by-example finds
the same defect thirty times and calls it thirty findings.

---

## 0. Two rules that decide every argument below

**The screenshot is the source of truth, digits included.** A panel's steps and its
answer describe the picture beside them. If the words and the picture disagree, one
of them changes — and which one is an editorial call, not a technical one.

**Check the claim against the artefact that can prove it.** A capture proves what is
on screen. Vendor documentation proves what the vendor says. Neither proves the
other, and a conclusion drawn from the wrong one is the failure mode this corpus has
recorded five times now.

---

## 1. Verify the examples before looking at any tool

Recompute every stated answer from the stem, independently. Do not check the panels
against each other — they share a source and will agree while being wrong together.

Confirm each answer against the BOOK's value, and note where the book rounds. That
difference is the only thing a panel is allowed to mention about another method.

- [ ] **The model's conditions hold for THESE numbers.** Recomputing an answer does not
      test whether the model was allowed. Check the condition the book states for that
      section -- SKILL.md carries the table -- and write the arithmetic down. Chapter 7's
      7.3.3 and 7.3.4 had np = 6.14 and 7.55 against a required 10, and every existing
      check passed them because every existing check asked about arithmetic.
- [ ] **Chi-square: one rule, both sections.** 10.6 and 10.7 state the same three
      requirements -- data randomly selected, calculations use frequency counts and not
      percentages, and every category's EXPECTED frequency at least 5 (E_i = n * p_i, so
      "np >= 5" says the same thing). No 20% allowance, no 80% rule, no two-category case:
      those come from the wider literature, and the book governs.
- [ ] **A condition failure stops the build and is flagged**, with the numbers and the
      smallest n that would satisfy it. It changes the printed example and its printed
      answer, so it is an author decision, not a fix.

---

## 2. Steps against screenshots — one tool at a time

Open every capture. Not a sample; every one. For each, read off the screen:

- [ ] **The value in the parameter field is the value the step says to type.** Chapter 6
      told students to type numbers into an Excel formula while all 30 captures showed
      labelled input cells and cell references. Nobody had looked.
- [ ] **Trailing zeros.** A step saying `0.9000` against a sheet showing `0.9` is a
      mismatch. Excel, Minitab and JMP each normalise differently.
- [ ] **The menu path and the dialog TITLE are both named**, and both match the capture.
      Minitab's menu item is `Cumulative Distribution Function…`; the window that opens
      is titled `Cumulative Probability`. Naming only one leaves the student looking at
      a title that matches no step.
- [ ] **Every control the capture shows is named in a step.** Rguroo's seven inverse
      examples showed a `Probability ⇒ Values` radio and a `Lower Tail` drop-down that
      no step mentioned.
- [ ] **The window in the capture is the window the alt text claims.** 21 panels
      described the Data Editor as the Viewer.
- [ ] **The answer in the panel is the answer on screen, to the digit shown.** Read it
      off; never carry a value over from a previous run and never compute it.
- [ ] **The column/field decimal width matches the precision the step quotes.** A step
      saying "read 0.53764" beside a column reading `0.537640` names a number that
      cannot be read off the picture.
- [ ] **A Minitab card that reads a Stat output table has the Table Options step before the
      read step** whenever its capture shows fewer than two more places than the answer
      ("In the output, click the arrow at the top-right of the <table> table,
      choose Table Options, and under Column Options set Decimal places to Custom, N and press Enter."), and
      its output picture shows the table at N places. Minitab picks a table's places from the
      data, so the default can show fewer places than the answer (8.5.4 showed 0.018 for
      0.0175; Hala 2026-11-21). Rule and wording: hawkes-qb-tech-answers.
- [ ] **Duplicate frames.** Hash the captures. One image serving five examples is
      sometimes legitimate and always worth a deliberate note.
- [ ] **Stale captures.** Compare each shot's date against the spec that drives it. A
      capture older than its spec has not been re-run, whatever anyone remembers.

---

## 3. The standard error / standard deviation

- [ ] **Typed as the expression in every tool whose field accepts one**, so nothing is
      rounded before the probability is computed. Settled per tool by capture, not by
      documentation.
- [ ] **Number-only fields type the decimal in full, and their step says so.** Minitab's
      parameter boxes and JMP's Distribution Calculator refuse an expression. Without
      that sentence, a reader who has just typed `sqrt(...)` five times will round to
      something the box accepts — and that box is the one place in the panel where the
      value is not computed by the tool.
- [ ] **One quantity, one value.** Check the stem, every panel step, and the Desmos
      recording all carry the same figure. Chapter 6 shipped σ three ways in one
      example: `3.06` in the stem, `3.061862` in the steps, `3.06186` in the video.
- [ ] **If the expression changes, every capture that displays it must be re-run.** It
      is visible in Excel's cell, R's command, SPSS's expression box, Rguroo's SD field
      and graph title, Desmos's `normaldist(...)` and JMP's formula. Only Minitab and
      JMP's calculator are unaffected.

---

## 4. Language

- [ ] **No comparison between tools or methods.** "X is a direct option — nothing is
      subtracted from 1", "Method 2 accepts …", "this route keeps every digit" all came
      out. A panel says how to do it in that tool and how to read the screen.
- [ ] **A difference from the book's answer is the one exception**, and it is one clause
      on the step that reads the value — not a three-way tour of the table, the
      calculator and the column.
- [ ] **Statements are not numbered as instructions.** Facts that qualify a step belong
      in that step's sentence; cautions about what the screen shows belong under the
      list in the `.warn` callout.
- [ ] **Complete imperative sentences.** "Prefer to type it? Enter … instead" became
      "To enter the expression directly, type … in an expression line."
- [ ] **Never the word "rather".** House rule.
- [ ] **No generic filler in the lead.** "…combine two for an interval or subtract from
      1 for the other side" rode on 21 panels including single-tail ones where neither
      half applies.
- [ ] **Say the same thing the same way in both chapters.** Check any shared sentence
      is generated from one place, not copied.

---

## 5. What the tool prints that the student cannot read

- [ ] **Scientific notation.** Minitab, R and Rguroo print `3.03594E-05` where the
      example says 0.00003. One sentence per affected panel, generated from the exact
      value so it appears only where it is needed.
- [ ] **Display limits.** JMP prints `<.0001`; Desmos collapses to `1`; SPSS shows
      `.00` until Decimals is widened. Each needs a caution, and every such case in the
      chapter needs one — check none was missed.
- [ ] **Blank or unusable plots.** A curve whose density exceeds the auto-scaled axis
      draws nothing. Flag it per example from the capture; no rule predicts it.

---

## 6. Sources

- [ ] **Every chapter carries a Sources block.** Wire `ot_sources` into the builder;
      cite per panel from a `_refs(k, e)` table.
- [ ] **Every quote was read off the vendor page**, not off a search result.
- [ ] **A claim with no vendor page is recorded as resting on our own capture** — a
      `tool_docs` entry with no url renders as plain text, which is the honest
      rendering. Minitab's web menu and Rguroo's formula field are both in that
      position.
- [ ] **A claim supported by neither is not cited at all**, and is listed as such.

---

## 7. Before saying a capture is broken

- [ ] **Re-extract from the master**, not from a scratch frame. A truncated PNG in a
      working folder produced a "the recording is unusable" finding that was false.
- [ ] **Check the driver, not just the spec.** SPSS takes its expression from the
      shared chapter spec, not from its own capture CSV — editing the wrong file
      changes nothing and looks like the tool refusing.
- [ ] **Check the generated script's paths against the machine it runs on.** JMP's
      chapter 6 script carried `C:/dev/...` from another machine, so every save failed
      on a path that does not exist. JMP accepts a bad path, logs nothing, saves no
      file, and the run looks like it worked. Regenerate with the repo root set; never
      hand-edit a file whose header says it is generated.
- [ ] **A generated spec beats a hand-built one.** Chapter 7's specs are derived from
      its panel table and cannot disagree with it; chapter 6's are typed by hand, which
      is how six digits got entered where seven were meant.

---

## 8. Closing out

- [ ] Rebuild, and run the drift check for both chapters.
- [ ] Re-read every answer that changed from its NEW capture.
- [ ] Record what was withdrawn. Four claims in the Chapter 6/7 audit did not survive
      checking; each is written down with the evidence that overturned it, because a
      finding quietly dropped is one somebody re-raises next quarter.
- [ ] Anything the book itself should change goes to the authors as its own query,
      with suggested replacement text and the numbers worked out.
