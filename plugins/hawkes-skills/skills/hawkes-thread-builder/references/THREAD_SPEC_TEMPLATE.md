# Thread spec — fill this before building thread TH<n>

The small author-facing input that drives the whole build. Fill it, get the
design-check sign-off (SKILL.md gate 9/11), then generate.

## Identity
- **Thread #**: TH<n>
- **Name**: <memorable title, e.g. "Warming or Weather?">
- **Emoji**: <optional>
- **Field / discipline**: <one of the QB `field` values, e.g. Environmental Science>

## The investigation
- **Driving question (the decision)**: <what real decision does this answer?>
- **Why it's a REAL investigation (backbone)**: <why inspection fails for a single
  unit; why the aggregate/inference is load-bearing>

## Data spine (verified + cited)
- **Dataset(s)**: <name each>
- **Primary source + URL**: <e.g. NOAA NCEI GHCN-Daily, https://…>
- **Access date**: <YYYY-MM-DD>
- **Values used**: <which columns/series, decade averages, n, etc.>
- _All figures verified against the source before build; cited in scenario, JSON
  (`realData:"Yes"`, `dataSource`), and the Excel._

## Section → GAISE map (CaseSort = GAISE order)
| CaseSort | Section | GAISE stage | What the question does (purpose) | Answer type |
|---|---|---|---|---|
| 1 | <e.g. 1.1> | Formulate | <…> | MC/FR |
| 2 | <1.2> | Collect | <…> | MC/FR |
| … | … | Analyze | <…> | … |
| k | <11.x> | Interpret | <the decision — final purpose-bearing Q> | FR |

## GAISE coverage check (HARD)
- Formulate ≥1 ▢  Collect ≥1 ▢  Analyze ≥1 ▢  Interpret ≥1 ▢  (ends on Interpret ▢)

## Objectives
- Per section: <existing ObjectiveID if known, else "resolve via hawkes-qb-objectives">
