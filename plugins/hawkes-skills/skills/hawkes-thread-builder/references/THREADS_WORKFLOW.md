# BEG 4e Threaded Datasets — Structure & Build Workflow

_Anchor doc for the thread files and naming. Reflects TH7, the 2026 GAISE exemplar; the Thread 1 notes are legacy (GAISE II labels until remapped)._

## Folder structure

```
QB-source/BEG4/json writer/Threads/
├─ BEG_4e_Threaded_Datasets_Instructor_Guide.docx   # general guide, all 12 threads (edited in place; matches SharePoint)
├─ _build/
│    datasets2.json            # the threads' source of truth (Showcase, progress dashboard, general guide)
│    gaise_2026_process.json   # the 2026 GAISE College Report's five stages and bullets
│    build_general_guide.js    # RETIRED 2026-10-13, do not run
│    names.json
├─ TH1/  … TH12/                                     # one folder per thread
```

Each `THn/` contains exactly:
- `BEG_4e_<section>_THn.json` — one writer-format (Format B) question per lesson (e.g. `BEG_4e_1_1_TH1.json`)
- `BEG_4e_THn_Student_Thread_Guide.docx`
- `BEG_4e_THn_Instructor_Guide.docx`
- `BEG_4e_THn_Dataset.xlsx` — Summary tab + one tab per dataset used
- `BEG_4e_THn_GAISE_Map.html` — built by `build_thread_gaise_maps.py` from the map below
- `_build/` — `thn_gaise_map.json` (the thread's GAISE map, `GAISE_MAP.md`) and the per-thread builders + shared data (`displayed_data.json`, `exprlib.py`, `widgets.py`, `rules.py`, `ttable.py`, `build_<sec>.py`, `build_guides.js`). When the builders are older than the guides (TH7), the guides are edited in place (`GUIDE_RULES.md` §6).
- optional narrative/Blueprint docx

## Naming
- Case name **and** TOC `BaseCase`: `BEG 4e <section>.THn`  → e.g. `BEG 4e 1.1.TH1`
- QB folder: `BEG 4e Thread n`

## Thread 7 (the exemplar) — "Absolute Zero, Relative Delay" · Transportation · BTS on-time data
Twelve lessons, 1.1–4.3, every 2026 GAISE stage reached (see `GAISE_MAP.md`). A census
of the 14 reporting airlines' 2025 domestic completed arrivals, so it has no inference.

## Thread 1 (built, GAISE II labels until remapped) — "Warming or Weather?" · Climate · NOAA GHCN-Daily
Sections in GAISE II order (= CaseSort 1–7):
1.1 Formulate · 1.2 Collect · 2.3 Display · 8.2 Estimate (t) · 9.2 Compare (independent) · 9.3 Aggregate (dependent) · 11.3 Decide (paired test).

Datasets used:
- **12 U.S. cities**, 1990s vs 2010s decade averages (°F), paired → §1.1, 1.2, 9.3, 11.3. d̄=1.05, s_d=0.45.
- **NYC annual 1990–2019** (30-yr series) → §2.3.
- **NYC by decade** (1990s vs 2010s, 10 yrs each) → §8.2 (2010s), §9.2 (compare).

## Dataset Excel conventions
- **Summary** tab: thread name, the thread's primary source, lesson→dataset map, key stats (as live formulas referencing the data tabs).
- One tab per distinct dataset. **Blue** cells = source values (from the primary source), **black** = formulas. Use the legacy names (LibreOffice-safe): `AVERAGE`, `STDEV` for a sample, `STDEVP` for a population (TH7's 52 complete weeks are every week of the year, a population). Column labels and lesson numbers must match the current lessons. Cite the primary source, with its access date, on each tab. Gridlines off, Arial.

## TOC rows (`QB-source/beg4_toc.json`, sheet "BEG4 New TOC", 33 columns)
Append one row **per case** at the bottom:
- `Chapter`="TH" · `Lesson Prefix`="TH.n" · `LessonName`=thread name · `Lesson`="TH.n <name>" · `LessonID`="" (blank for now) · `CaseSort`=1..k · `BaseCase`="BEG 4e <section>.THn"
- Also filled from the JSON when present: `ObjectiveID`, `ObjectiveName`, `GAISE`, `Scenario Field`, `Real data`=Yes, `Data Source`.
- Objectives are otherwise managed through the **objective manager** (objectives_seed.json / harvest_objectives.py / stamp_objective_ids.py).
- Thread rows are maintained by the repo's `sync_toc_threads.py`, which the publish pipeline runs after `sync_toc.py`; GAISE comes from each question's own `gaise` field (THREAD_AUTHORING_RULES rule 20), one of the five 2026 stage names.

## Per-thread build pipeline
Follow SKILL.md *The pipeline* (design check, JSONs, GAISE map, review, approval,
objectives, guides and workbook, general guide and trackers, push). The `_build`
builders (`build_<sec>.py`, `build_guides.js`) are tools for steps 2 and 7 when a
thread's content model is current; when the guides are newer than the model (TH7),
edit the guides in place (`GUIDE_RULES.md` §6).

## Backups
- Pre-thread TOC snapshot: `beg4_toc.json.bak9`.

## SharePoint doc publishing

Each thread's Student Guide, Instructor Guide and dataset Excel go to the thread's
SharePoint folder, `Projects/BEG4/Threads ACs and Docs/<folder>/`, with the same
filenames; the author uploads them. Folders carry the title ("TH7; Absolute Zero,
Relative Delay"). The tracker links each file through `DOC_LINK_OVERRIDE` (a per-file
link, updated whenever the author replaces the file) or, failing that, through
`THREAD_FOLDER` + the filename. See SKILL.md *SharePoint links*.
