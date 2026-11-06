---
name: "hawkes-qb-bulk-upload"
description: "Turn a folder of finished Hawkes Format B writer JSONs (a thread, a lesson batch, a rebuilt lesson including rebuilt versions of live questions) into one file for the QB Bulk Upload button. One question, or a quick fix to a live question, still goes through the HQ Writer."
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

## What to know about Bulk Upload

- **It always creates new questions.** It ignores every ID in the file, so uploading the same file twice makes duplicates. Upload each file once.
- **Every free-response step must carry `DecimalAccuracy` in the file** (proven in WebTest and Learn, 2026-11-05). A step bulk-uploaded with a tolerance but no `DecimalAccuracy` shows "Accurate To: 6 Decimal Places" in QB but grades by WHOLE NUMBERS: any answer that rounds to the key's whole number gets full credit (4.40 accepted for 3.76). The converter below always writes a value ("6" when the writer JSON sets none), so files it makes are safe (tested: Test C1); a file built any other way, for example by hand or by another team, must be checked before upload. A question already uploaded without it is fixed by opening it in QB and clicking Edit, then Save. The decimal places should still be the question's rounding, not the "6" fallback (`hawkes-qb-tech-answers`).
- **It does not read the writer (Format B) JSON.** It wants a JSON **array** of the server format (Format C, PascalCase fields), with each step's answers also copied into `Steps[].Answers`, and **no Folder field** (the folder is chosen in the upload dialog).
- **Difficulty** is read as `Low`, `Medium` or `High`.
- **A file may be at most 5 MB.** The converter writes compact JSON and, when a batch is still too big, splits it into `_part1`, `_part2`, ... each under 4.8 MB (BEG 3e 9.2: 18 questions came to 7 MB pretty-printed). Upload every part once, into the same folder.
- **The objective is not carried.** Bulk upload has no field for it; set each question's objective in QB after uploading (it is in the question's file).

The converter below handles all of that, using the same engine the Writer uses, so a bulk-uploaded question matches what the Writer would save.

## Steps

1. **Confirm the questions are finished.** Bulk upload is for questions that already passed the usual authoring checks (hawkes-qb-authoring and hawkes-beg-authoring-rules). Do not use it to skip review.
2. **Find the folder** of Format B JSONs in the QB-source repo (for example `BEG4/json writer/Threads/TH1`). Only files with a `steps` list are converted; other JSON files are skipped and listed.
3. **Run the converter** from the repo root. When this session is linked to her computer, run it there with the device shell (the repo is at `~/mnt/GitHub/QB-source`) and write the result to her Downloads:
   ```
   cd ~/mnt/GitHub/QB-source
   node tools/bulk_upload/make_bulk.js "BEG4/json writer/Threads/TH1" -o ~/mnt/Downloads/BEG_4e_TH1_bulk_upload.json
   ```
   - Several folders or single files can be listed; all go into one file, in name order.
   - It always uses the newest `tools/Hawkes_QB_Writer_v*.user.js`, so a new Writer version is picked up with no change here.
   - Each question prints one line: name, number of steps, difficulty. Check the count and difficulties before handing it over.
   - If her computer is not linked, stage the folder plus `tools/bulk_upload/` and the newest Writer file into the workspace (keep the same layout: the Writer in `tools/`, the converter in `tools/bulk_upload/`), run it there, and send the file with SendUserFile.
4. **Tell her how to upload**, in plain words: in QB, open Bulk Upload, choose the destination folder in the dialog, pick the file. QB should report "N of N uploaded".
5. **If some fail**, QB offers a failed-questions file. Read it for the error and fix the cause in the converter or the source JSON, not by hand-editing the output. Known errors and their causes:
   - "root element must be an array": the file is a single question, not an array.
   - A Folder type error: a Folder field was left in the file.
   - An answers count of 0: `Steps[].Answers` is missing.
6. **After uploading**, a quick change to one uploaded question goes through the Writer; a rebuilt lesson that changes again is fixed in its files and uploaded again for testing. Verify a batch by scraping it with the QB Collector and comparing with the source JSONs. Note: opening a tutor tab in the QB editor rewrites its HTML (sorts attributes, lowercases viewBox, empties SVG `<title>` text). That comes from the editor, not from the upload.

## Files

- `tools/bulk_upload/make_bulk.js`: the converter (`node make_bulk.js <folder or file> [...] [-o output.json]`; without `-o` it writes `<folder>_bulk_upload.json` next to the input).
- `tools/bulk_upload/seed_step.json`: the blank step template the engine fills.
- `tools/Hawkes_QB_Writer_v*.user.js`: the Writer; the newest one is the engine.

## Talking to her

Plain language: say "one file with all the questions in the folder" and "upload it with the Bulk Upload button", not format or field names. Say what was converted (how many questions, any skipped and why) and where the file is.