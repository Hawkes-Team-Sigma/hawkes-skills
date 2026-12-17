---
name: "hawkes-qb-bulk-upload"
description: "Turn finished Hawkes Format B writer JSONs into one file for the QB Bulk Upload button: a writer ZIP from the QB Collector (Crawl folder or Crawl list), loose writer files, or a repo folder (a thread, a lesson batch, a rebuilt lesson including rebuilt versions of live questions). Self-contained: the converter and the Writer engine are bundled in scripts/, so it works without the QB-source repo. Triggers: bulk upload, make the bulk upload file, convert the writer ZIP, convert these writer files, upload these questions to QB. One question, or a quick fix to a live question, still goes through the HQ Writer."
---

# Hawkes QB Bulk Upload

An **extra option** next to the HQ Writer (Tampermonkey). It does not replace the Writer.

| Situation | Use |
|---|---|
| A whole folder of NEW questions (a thread, a lesson batch) | **This skill**: one bulk file, uploaded with QB's Bulk Upload button |
| A **rebuilt lesson** (BEG3 / DBS2 / DIS4 rebuild), including the rebuilt versions of questions that are already live in QB | **This skill**: the whole lesson in one bulk file, once every question is done. The uploaded copies are tested first; once they pass, they replace the live questions (author's workflow, 2026-11-06) |
| One new question | The HQ Writer, as usual |
| A quick change to one live question outside a rebuild (difficulty, a wording fix) | The HQ Writer, which updates it in place |

> **Do not raise the duplicate caveat for a rebuilt lesson** (author, 2026-11-06:
> "we know that once we finish testing we can reupload as those are live
> questions why do I have to keep repeating this"). The author knows the upload
> creates new copies next to the live ones and swaps them in after testing. Do not
> suggest saving the rebuilt live questions with the HQ Writer instead, and do not
> warn about retiring the old ones; just include them in the lesson's file.

## What you get (team workflow, author 2026-11-13)

Every build gives the person two kinds of files. Hand back both, and say how to use them:

1. **A bulk upload file.** In QB, open Bulk Upload, choose a folder, and pick the file. For new questions, choose the folder where they belong. For rebuilt or scraped questions, start a new folder for testing. The upload always creates new questions and never changes questions already in QB, so upload each file once. Set each question's objective in QB afterwards.
2. **A writer JSON for each question.** Keep these. They document the question and are used to sync the approved version back.

**To re-upload a folder later** (for example, after the questions are fixed in QB), use the QB Collector in Tampermonkey: open the folder, click Crawl folder, and upload the bulk upload file it makes. It builds the file from the questions as they are in QB now, with every edit made since.

## What to know about Bulk Upload

- **It always creates new questions.** It ignores every ID in the file, so uploading the same file twice makes duplicates. Upload each file once.
- **HARD ERROR: every free-response step must set BOTH `DecimalAccuracy` and `ShowPreviousStepAnswer`** in its own `metadata` in the writer JSON (author, 2026-11-06). Bulk upload does not apply the defaults the editor's Save applies:
  - **No `DecimalAccuracy`** (proven in WebTest and Learn, 2026-11-05): QB shows "Accurate To: 6 Decimal Places" but grades by WHOLE NUMBERS, so any answer that rounds to the key's whole number gets full credit (4.40 accepted for 3.76).
  - **No `ShowPreviousStepAnswer`** (reported by Elite, 2026-11-06): the uploaded question shows the previous step's answer to students although Question Builder shows the setting as off. It matters on a step after the first; set it on every free-response step anyway, `true` or `false` as the question needs.

  `make_bulk.js` checks the SOURCE before the engine runs (the Writer would otherwise fill silent defaults, "6" and false) and writes NO file if any free-response step lacks either setting; it lists each question and step. Fix the writer JSON, never the output. It also checks the finished file still carries both on every free-response step and Step-By-Step sub-step, and prints a NOTE for any free-response sub-step with no Decimal Accuracy of its own (it takes the main step's; check that is the right number of places). Tested 2026-11-06: BEG 3e 9.1 (16 questions) passes; copies with either setting removed stop with the error. A file built any other way (by hand, by another team) must be checked for both before upload. A question already uploaded without them is fixed by opening it in QB and clicking Edit, then Save. The decimal places should be the question's rounding (`hawkes-qb-tech-answers`).
- **It does not read the writer (Format B) JSON.** It wants a JSON **array** of the server format (Format C, PascalCase fields), with each step's answers in `Steps[].Answers`, and **no Folder field** (the folder is chosen in the upload dialog).
- **Measured by test uploads, 2026-11-06** (the converter and QB Collector 4.38.2 both follow these):
  - **Each answer goes once, in `Answers`.** An upload with `MultipleChoiceAnswers` / `FreeResponseAnswers` emptied stored every answer, credit and value exactly; the converter empties them, so the file is smaller and an edit cannot leave two copies disagreeing.
  - **Settings go as text** (`"false"`, `"6"`, `"0.01"`), the way the editor stores them. A JSON `false` is stored as `"False"`; the text `"false"` is stored as `"false"` like a question saved in the editor. Whether `"False"` is behind Elite's Show Previous Step Answer report is not yet proven on the student side.
  - **`SetMathML` must be the same size as `Set`** ("SetMathML dimensions (50x49) must match Set (50x43)"). The converter builds it from `Set`, so it always matches; a file built from QB's own copy must trim it (QB keeps display values for deleted columns).
  - **A cell an expression shows through `<mtext>` needs its own `SetMathML`, or Learn shows a BLANK** (Learn walk, DIS 4e Arkansas Tech Bonus, 2026-11-18). Learn puts the cell's `SetMathML` in place of `<mtext>@Variable.X[C]</mtext>`, not the cell text. Seen blank: a word ("Of the 80 penalty kicks, [ ] were missed" for "eight"), a thousands number (`27{,}000`: "between [ ] pounds and [ ] pounds"), a sign cell (`=`/`≈`: "28.4444 ÷ 2 [ ] 14.2222"), a sum cell (the empty numerator of x̄ = (6+16+…)/n; in a bare `mfrac` it showed MathJax's yellow "mfrac"). The same cells in `<mo>`, `<mi>` or in prose show their text and were fine. The converter (1.71.25+) fills `SetMathML` for every cell a shown expression holds in `<mtext>` (signs, words, `27{,}000`, sums, `Q_{3}`) and **writes no file** if a cell has no MathML form. A question pasted with the HQ Writer gets it from QB's Save. After any upload, the Learn walk reads every number of one version's stem and Solution: a gap where a number or sign belongs is a failure.
  - **Space-separated digits (stem-and-leaf leaves "0 0 3 4 5") go in `<mn>@Variable.X[C]</mn>`, never `<mtext>`** (BEG 4e 9.1.TB5, Learn walk 2026-12-05). Through `<mtext>` the SetMathML wins: bulk wrote `<mn>00345</mn>`, and the Writer/QB Save wrote digits joined by invisible times, so the row showed "00345" even with `\text{\variable[..][C]}`. `<mn>` shows the cell text; Learn's MathJax keeps the spaces and reads "0 0 3 4 5". The converter refuses such a cell in `<mtext>`. Table class: `stem-and-leaf` (hawkes-beg-authoring-rules, QB table Style Classes).
  - **`CheckUnsimplifiedCoefficientInFractions` (plural) is rejected** ("Metadata key ... is not recognised"). Some questions store this old misspelling next to the right key, `CheckUnsimplifiedCoefficientInFraction`, and a scrape carries it into the writer JSON (BEG 3e 2.R.1-2, 2.R.9-15). The converter drops it.
- **Copying questions that are already in QB, unchanged or with small edits?** The QB Collector (4.38+) makes the Bulk Upload file itself at the end of a list or folder crawl, from QB's own copy of each question, and its **Check bulk file** button prepares an edited file. This skill is for writer JSONs.
- **Difficulty** is read as `Low`, `Medium` or `High`.
- **QB Question Tags** (released 2026-12-17; tested that day: an upload with all 21 tags kept every one). In a writer file, put the
  tags in `qbTags` as names (`["Applications", "Business"]`) and Test Only in `_testOnly`. QB Collector 4.39.5+ scrapes them that
  way. The converter writes them as `Tags: [{"Tag": N}]`. A name it doesn't know stops the build. The names and numbers are in
  `references/QB_Question_Tags.md`. The installation must have the tags option turned on.
- **A file may be at most 5 MB.** The converter writes compact JSON and, when a batch is still too big, splits it into `_part1`, `_part2`, ... each under 4.8 MB (BEG 3e 9.2: 18 questions came to 7 MB pretty-printed). Upload every part once, into the same folder.
- **The objective is not carried.** Bulk upload has no field for it; set each question's objective in QB after uploading (it is in the question's file).

The converter below handles all of that, using the same engine the Writer uses, so a bulk-uploaded question matches what the Writer would save.

## Steps

1. **Confirm the questions are finished.** Bulk upload is for questions that already passed the usual authoring checks (hawkes-qb-authoring and hawkes-beg-authoring-rules). Do not use it to skip review.
   **Content gate (author, 2026-11-17, BINDING):** `make_bulk.js` refuses to build unless `<folder>/_content_gate/report.json` is a fresh PASS from `hawkes-qb-rebuild/scripts/content_gate/gate.py run <folder>` (every version of every question checked by a topic calculator, validator ERRORs and generic checks clean, exceptions approved). Run the gate first; see "The content gate" in hawkes-qb-rebuild. `--gate-override "<reason>"` exists for an explicit decision by the author only; it is printed and saved next to the output.
   **New questions (author, 2026-11-18):** the gate is for rebuilds of questions that are live. A folder of NEW questions (written by a writer, not a rebuild of a live question) is built with `--new-questions`: the gate is skipped and instead every writer file must pass `hawkes-beg-authoring-rules/scripts/validate_format_b.py` with 0 errors, or no file is written. Never use `--new-questions` for a rebuild or for questions copied from QB. The converter finds the gate and the validator in a sibling plugin of an installed marketplace too (`HAWKES_CONTENT_GATE` / `HAWKES_VALIDATOR` set a path by hand).
2. **Get the writer files into one folder.**
   - A **ZIP from the QB Collector** (`hawkes_writer_<folder or list>_<date>.zip`, made by *Crawl folder → Writer ZIP* or *Crawl list → Writer ZIP*): unzip it into a new, empty folder. Its `_manifest.json` is skipped by the converter; read it to report how many questions the crawl captured and whether any were missing.
   - **Loose writer JSON files**: put them in one new folder.
   - **A folder in the QB-source repo** (for example `BEG4/json writer/Threads/TH1`): use it as it is.
   Only files with a `steps` list are converted; other JSON files are skipped and listed.
3. **Run the converter bundled with this skill** (Node, no packages needed):
   ```
   node "<this skill's folder>/scripts/make_bulk.js" "<folder of writer files>" -o "<output folder>/<name>_bulk_upload.json"
   ```
   - Name the output after the batch, for example `DBS_2e_Ch3_list_bulk_upload.json`. Write it where the person can download it (the outputs folder in Claude, or their Downloads when working on their computer).
   - Several folders or single files can be listed; all go into one file, in name order.
   - Each question prints one line: name, number of steps, difficulty. The last line names the Writer engine used. Check the count and difficulties before handing it over.
   - **In the QB-source repo**, run `tools/bulk_upload/make_bulk.js` instead: it takes the newest Writer in `tools/`, so a Writer release is picked up there before this skill's copy is refreshed. (Either copy takes the newest Writer it finds next to itself or one folder up.)
4. **If it stops with ERROR** (a free-response step without Decimal Accuracy or Show Previous Step Answer), no file was written. Name each question and step it lists. The fix is in the question, not the output:
   - Someone who works in Question Builder: open the question, set **Accurate To** (the question's rounding) and **Show Previous Step Answer** on each listed step, Save, collect it again with the QB Collector, and convert again.
   - Someone who authors the writer JSON: add both to that step's `metadata` (for example `"DecimalAccuracy": "2", "ShowPreviousStepAnswer": false`) and convert again.
5. **Hand back the file and say how to upload it**, in plain words: in QB, open **Bulk Upload**, choose the destination folder in the dialog, pick the file. QB should report "N of N uploaded". When the converter split the batch (`_part1`, `_part2`, ...), upload each part once, into the same folder. Remind them that the upload creates new questions (questions already in QB stay where they are) and that each question's objective is set in QB afterwards.
6. **If some fail**, QB offers a failed-questions file. Read it for the error and fix the cause in the converter or the source JSON, not by hand-editing the output. Known errors and their causes:
   - "root element must be an array": the file is a single question, not an array.
   - A Folder type error: a Folder field was left in the file.
   - An answers count of 0: `Steps[].Answers` is missing.
7. **After uploading**, a quick change to one uploaded question goes through the Writer; a rebuilt lesson that changes again is fixed in its files and uploaded again for testing. Verify a batch by scraping it with the QB Collector and comparing with the source JSONs. Note: opening a tutor tab in the QB editor rewrites its HTML (sorts attributes, lowercases viewBox, empties SVG `<title>` text). That comes from the editor, not from the upload.

## Files

- `scripts/make_bulk.js`: the converter (`node make_bulk.js <folder or file> [...] [-o output.json] [--new-questions]`; without `-o` it writes `<folder>_bulk_upload.json` next to the input).
- `scripts/seed_step.json`: the blank step template the engine fills.
- `references/QB_Question_Tags.md`: QB's 21 tags (number and name), the `Tags` format and how `qbTags` maps to it.
- `scripts/Hawkes_QB_Writer_v2.11.59.user.js`: the Writer whose save logic is the engine, so a bulk-uploaded question matches what the Writer would save.

The canonical copies live in the QB-source repo (`tools/bulk_upload/` and `tools/Hawkes_QB_Writer_v*.user.js`). **When the Writer gets a new version, or the converter changes, copy them here** (replace the old Writer file, do not keep two), rebuild the shared skill file with `python make_skill_zips.py hawkes-qb-bulk-upload`, and hand out the new file: a copy already shared keeps the old engine.

## Talking to the person

Plain language: say "one file with all the questions" and "upload it with the Bulk Upload button", not format or field names. Say what was converted (how many questions, any skipped and why) and where the file is.
