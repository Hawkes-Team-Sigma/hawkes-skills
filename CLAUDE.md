# Working in this repo

## After changing any skill file, rebuild the rule summary

`plugins/hawkes-skills/RULES.json` and `plugins/hawkes-skills/RULE_COVERAGE.md`
are generated from the skill files, their checker scripts and the reviewer
checklist. Whenever a commit changes any of those, rebuild them and commit them in
the same commit:

```
cd plugins/hawkes-skills
python rule_registry.py
python rule_coverage_gate.py
```

The gate must print "gate passed". If it reports a rule WEAKENED or a new rule
with no enforcement, fix that before committing; do not lower the baseline
without being asked.

Build the summary from the committed tree when the working copy holds someone
else's uncommitted edits, so it never reflects files that are not in the commit.
