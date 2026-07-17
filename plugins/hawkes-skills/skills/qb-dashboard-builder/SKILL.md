---
name: qb-dashboard-builder
description: >-
  Turn a Hawkes question-bank JSON export into two polished, shareable HTML dashboards
  (a Structural-LOD showcase and a System-LOD showcase). Use whenever the user pastes or
  uploads a question-bank JSON and wants an interactive overview/report for a product
  (e.g., "BEG 3"), with difficulty (LOD), cognitive level, question type, Bloom, GAISE,
  academic field, and objectives. The skill asks for the product name, auto-detects the
  JSON schema (enriched audit-style OR raw scraped text), computes a transparent
  Structural LOD, and produces two branded HTML files. Triggers: "build the question bank
  dashboard", "make the LOD report", "turn this question bank into a showcase",
  "QB dashboard", "evaluation dashboard html".
---

# Question-Bank Dashboard Builder

> Both output dashboards are fully self-contained HTML files, so they can be opened directly in a browser and shared without any server.

Produce two interactive, Hawkes-branded HTML dashboards from a question-bank JSON:
1. `<Product>_Showcase_Structural.html` — difficulty led by the **Structural LOD** (formula).
2. `<Product>_Showcase_System.html` — difficulty led by the **System LOD** (manual/curriculum), when that data is present.

## Workflow
1. **Get the JSON.** If pasted, save it verbatim to `outputs/qb_input.json`; if uploaded, use the file directly. Accept a single object or an array.
2. **Ask for the product name** (e.g., "BEG 3", "CLC 2e"). This brands the header and names the files. Do not proceed without it.
3. **Build both dashboards:**
   ```bash
   python3 scripts/build_dashboards.py --input outputs/qb_input.json --product "BEG 3" --outdir outputs
   ```
   The script auto-detects the schema, normalizes every question, computes the Structural LOD, carries the System LOD if available, and writes both HTML files plus `outputs/evaluations.json`.
4. **Present both HTML files** with `present_files`. Mention which is structural vs. system, and note if System LOD was unavailable (then the System file falls back to Structural and is flagged).

## Input — auto-detected (either works)
- **Enriched / audit-style:** rows carry real `LOD`, `MaxPart` (steps), `ObjectiveName`, `Question type`, `Kowledge Type`/`Knowledge Type`, `Bloom's level`, `GAISE`, `Scenario Field`. These real values are used directly.
- **Raw scraped:** rows carry only `question_name`/`question_text`/`iterations` (or `steps`/`difficulty`). Missing fields are classified from the question text. Less precise; Structural LOD is an estimate and is flagged in the footer.
See `reference/lod_formula.md` (the Structural LOD) and `reference/taxonomy.md` (field mappings).

## Output fields per question
Chapter, Section, Item label, Objective (+ Objective ID, Main/Sub objective when present), Field (Major), Cognitive type, Question type, Bloom (1-6), GAISE, Steps, **Structural LOD** (+ C/S*/M*/K), **System LOD** (when present).

## Notes
- The Structural LOD is transparent and item-level (see formula); the System LOD is the manual/topical tag. Both are shown so reviewers can see where they diverge.
- Each dashboard has KPI tiles, filters (chapter/section/field/cognitive/type/difficulty), donut charts (difficulty, cognitive, question type, Bloom), per-question cards with the difficulty bar, and a provenance footer.
