# Taxonomy & field mappings

## Cognitive type (audit "Question type")
understanding | application | reasoning  -> C = 0 | 1 | 2

## Question type (audit "Knowledge Type")
"Conceptual Understanding" -> conceptual ; "Procedural Fluency" -> procedural ; "Mixed" -> mixed

## Bloom's level (text -> 1-6)
Remember 1 | Understand 2 | Apply 3 | Analyze 4 | Evaluate 5 | Create 6

## GAISE (audit text -> label)
The five stages of the 2026 GAISE College Report (Recommendation 1), used as written:
Understand Research Context ; Data Gathering ; Data Investigation ; Data Analysis ; Communicating Results.
An older audit with the four 2016 stages maps to the nearest stage: "Formulate statistical questions" -> Understand Research Context ;
"Collect data" -> Data Gathering ; "Analyze data" -> Data Analysis ; "Interpret results" -> Communicating Results.

## Field / Major (audit "Scenario Field")
Used verbatim when present (Business, Education, Public Health, Medicine / Pre-Med,
Nursing / Allied Health, Engineering, Computer Science, Finance, Economics, Biology,
Psychology, Sociology, Political Science, Environmental Science, Agriculture / Food Science,
Communications / Journalism, Criminal Justice / Criminology, Data Science / Analytics,
Transportation, General, Mixed (Iterated scenario)).

Transportation covers aviation, rail, transit, freight, and road-traffic scenarios. It is
matched ahead of Environmental Science so that a flight-delay item mentioning weather is not
misfiled — weather appears in both keyword sets, and Transportation carries more distinctive
terms for these scenarios.
When absent, inferred from scenario text by keyword; "General" is the default for bare,
context-neutral items.

## When raw text is the only input
Cognitive type, question type, field, Bloom, GAISE, and the objective are inferred from
the question text. Steps default to 1 unless a step structure is present. Structural LOD
is then an estimate and is flagged in the dashboard footer.
