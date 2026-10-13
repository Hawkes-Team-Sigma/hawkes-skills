# Thread spec — fill this before building thread TH<n>

The small author-facing input that drives the whole build. Fill it, get the
design-check sign-off (SKILL.md gate 9/11), then generate.

## Identity
- **Thread #**: TH<n>
- **Name**: <memorable title, e.g. "Warming or Weather?">
- **Emoji**: <optional>
- **Field / discipline**: <one of the QB `field` values, e.g. Environmental Science>

## The investigation
- **Decision (the goal stated up front)**: <what real decision does the thread end on?>
- **Research question (1.1 Step 1's answer)**: <the question the data can answer
  directly; keep it out of the goal sentence>
- **Why it's a REAL investigation (backbone)**: <sample data: why inspection fails
  for a single unit and the aggregate/inference is load-bearing; census data: which
  correct summaries disagree and why only the analysis shows which one the decision
  may use>

## Data spine (verified + cited)
- **Dataset(s)**: <name each>
- **Primary source + URL**: <e.g. NOAA NCEI GHCN-Daily, https://…>
- **Access date**: <YYYY-MM-DD>
- **Values used**: <which columns/series, decade averages, n, etc.>
- _All figures verified against the source before build; cited in scenario, JSON
  (`realData:"Yes"`, `dataSource`), and the Excel._

## Sample or census?
- **The data are**: <a sample | every member of the group (census)>
- _A census thread has no inference (no CI, no test, no chapter 12 regression); it
  reaches Data Analysis through hypotheses and predictions (THREAD_AUTHORING_RULES
  rule 26)._

## Lesson → 2026 GAISE stage map (CaseSort = stage order, then section)
| CaseSort | Section (BEG4 title) | Main stage | Bullets its steps meet | What the question does (purpose) | Answer type |
|---|---|---|---|---|---|
| 1 | <1.1 Getting Started: The Language of Statistics> | Understand Research Context | research question | <Step 1: which question the data can answer> | MC |
| 2 | <1.2 …> | Data Gathering | variables, provenance | <…> | MC/FR |
| … | <1.4, 1.5 …> | Data Gathering | wrangle/clean; provenance | <…> | … |
| … | … | Data Investigation | explore, transform, summaries | <…> | … |
| … | … | Data Analysis | hypotheses, assumptions, predictions (and test/estimate for sample data) | <…> | … |
| k | <last lesson> | Communicating Results | synthesize; fully answered; new questions | <the decision, then the whole-picture check> | MC |

## GAISE coverage check (HARD; 2026 GAISE College Report)
- Understand Research Context ≥1 ▢  Data Gathering ≥1 ▢  Data Investigation ≥1 ▢
  Data Analysis ≥1 ▢  Communicating Results ≥1 ▢
- Opens with the research question ▢  Ends on the decision + whole-picture check ▢
- Bullets the design rules out, and why: <…>

## Objectives
- Per section: <existing ObjectiveID if known, else "resolve via hawkes-qb-objectives">
