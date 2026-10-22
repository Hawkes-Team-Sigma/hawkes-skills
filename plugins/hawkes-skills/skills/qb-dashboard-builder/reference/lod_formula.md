# Structural LOD (Level of Difficulty) — formula reference

A transparent, item-level difficulty score. Scale 0-2: 0 Easy, 1 Medium, 2 Hard.

```
score = 0.25*C + 0.30*S* + 0.20*M* + 0.30*K
Easy  : score <= 0.45
Medium: 0.46 - 1.00
Hard  : score > 1.00
```

Components (from real data when present, else inferred from question text):
- **C — cognitive demand (0-2):** from the corrected cognitive type. Understanding = 0, Application = 1, Reasoning = 2.
- **S* — steps (0-2):** from the real step count (`MaxPart`, or number of `steps`). 1 step = 0, 2-3 = 1, 4+ = 2.
- **M* — computation load (0-2):** from knowledge type. Conceptual = 0, Procedural/Mixed = 1; raised to 2 in inference chapters (8-12).
- **K — interpret/conclude bonus (+0.30):** when a reasoning item interprets results or concludes (GAISE "Communicating Results", or the older "Interpret results", with reasoning, or a conclude/interpret/evaluate/justify verb).

This formula was calibrated against ~1,700 hand-tagged BEG 3e questions (real LOD + step counts). It is intentionally independent of lesson sequence: a single-step item can be Hard if it is reasoning-level and interpretive. The **System LOD** (manual/topical) is reported alongside but does NOT feed this score.
