# BEG 4e Threaded Datasets — Structure & Build Workflow

_Anchor doc for building Threads TH2–TH12 (and the forthcoming skill). Reflects the finished Thread 1._

## Folder structure

```
QB-source/BEG4/json writer/Threads/
├─ BEG_4e_Threaded_Datasets_Instructor_Guide.docx   # general guide, all 12 threads
├─ _build/                                           # general-guide build
│    build_general_guide.js · datasets2.json · names.json
├─ TH1/  … TH12/                                     # one folder per thread
```

Each `THn/` contains exactly:
- `BEG_4e_<section>_THn.json` — one writer-format (Format B) question per lesson (e.g. `BEG_4e_1_1_TH1.json`)
- `BEG_4e_THn_Student_Thread_Guide.docx`
- `BEG_4e_THn_Instructor_Guide.docx`
- `BEG_4e_THn_Dataset.xlsx` — Summary tab + one tab per dataset used
- `_build/` — per-thread builders + shared data (`displayed_data.json`, `exprlib.py`, `widgets.py`, `rules.py`, `ttable.py`, `build_<sec>.py`, `build_guides.js`)
- optional narrative/Blueprint docx

## Naming
- Case name **and** TOC `BaseCase`: `BEG 4e <section>.THn`  → e.g. `BEG 4e 1.1.TH1`
- QB folder: `BEG 4e Thread n`

## Thread 1 (built) — "Warming or Weather?" · Climate · NOAA GHCN-Daily
Sections in GAISE order (= CaseSort 1–7):
1.1 Formulate · 1.2 Collect · 2.3 Display · 8.2 Estimate (t) · 9.2 Compare (independent) · 9.3 Aggregate (dependent) · 11.3 Decide (paired test).

Datasets used:
- **12 U.S. cities**, 1990s vs 2010s decade averages (°F), paired → §1.1, 1.2, 9.3, 11.3. d̄=1.05, s_d=0.45.
- **NYC annual 1990–2019** (30-yr series) → §2.3.
- **NYC by decade** (1990s vs 2010s, 10 yrs each) → §8.2 (2010s), §9.2 (compare).

## Dataset Excel conventions
- **Summary** tab: thread name, NOAA source, lesson→dataset map, key stats (as live formulas referencing the data tabs).
- One tab per distinct dataset. **Blue** cells = source values (NOAA), **black** = formulas. Use the legacy names (LibreOffice-safe): `AVERAGE`, `STDEV` for a sample, `STDEVP` for a population (TH7's 52 complete weeks are every week of the year, a population). Column labels and lesson numbers must match the current lessons. Cite the NOAA source on each tab. Gridlines off, Arial.

## TOC rows (`QB-source/beg4_toc.json`, sheet "BEG4 New TOC", 33 columns)
Append one row **per case** at the bottom:
- `Chapter`="TH" · `Lesson Prefix`="TH.n" · `LessonName`=thread name · `Lesson`="TH.n <name>" · `LessonID`="" (blank for now) · `CaseSort`=1..k · `BaseCase`="BEG 4e <section>.THn"
- Also filled from the JSON when present: `ObjectiveID`, `ObjectiveName`, `GAISE`, `Scenario Field`, `Real data`=Yes, `Data Source`.
- Objectives are otherwise managed through the **objective manager** (objectives_seed.json / harvest_objectives.py / stamp_objective_ids.py).
- Thread rows are maintained by the repo's `sync_toc_threads.py`, which the publish pipeline runs after `sync_toc.py`; GAISE comes from each question's own `gaise` field (THREAD_AUTHORING_RULES rule 20).

## Per-thread build pipeline
1. Author the real data into `THn/_build` (`displayed_data.json` + builders).
2. `python build_<sec>.py` → each section JSON.
3. `node build_guides.js` → Student + Instructor guides.
4. Build `BEG_4e_THn_Dataset.xlsx` from the same real values.
5. Append TOC rows; register objectives in the objective manager.
6. Set `built:true` in `_build/datasets2.json`; rerun `build_general_guide.js`.

## Backups
- Pre-thread TOC snapshot: `beg4_toc.json.bak9`.

## SharePoint doc publishing

Each thread's Student Guide, Teacher Guide, and dataset Excel are also written to
the SharePoint synced folder so the tracker's doc links resolve automatically:
`…\Team Sigma - Documents\Projects\BEG4\Threads ACs and Docs\THn\` (same filenames).
The tracker (`build_library.py`, `SHAREPOINT_DOCS_BASE`) derives each link as
`<base>/THn/<filename>?web=1` — no per-file GUIDs or manual link sharing.
