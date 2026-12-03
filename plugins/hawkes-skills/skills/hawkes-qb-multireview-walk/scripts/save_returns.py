"""Save each reviewer's returned text as findings_<role>.md (and the merger's report as MERGED_FINDINGS.md).

  python save_returns.py WALK_DIR JOURNAL.jsonl

Workflow subagents may not be allowed to write report files (7.1 pilot: "Subagents should return findings as
text"). So every reviewer RETURNS its checklist and findings in its structured result, and the orchestrator saves
them here before the merger starts. Reads the workflow run's journal.jsonl (one {"type":"result"} line per agent).
"""
import json, os, sys

walk, journal = sys.argv[1], sys.argv[2]
saved = []
for line in open(journal, encoding="utf-8"):
    d = json.loads(line)
    if d.get("type") != "result":
        continue
    v = d.get("result") or d.get("value")
    if not isinstance(v, dict):
        continue
    if "role" in v and "findings_md" in v:
        role = v["role"]
        if v.get("checklist_md"):
            open(os.path.join(walk, "checklist_%s.md" % role), "w", encoding="utf-8").write(v["checklist_md"])
        open(os.path.join(walk, "findings_%s.md" % role), "w", encoding="utf-8").write(v["findings_md"])
        saved.append(role)
    elif "markdown" in v and "items" in v:
        open(os.path.join(walk, "MERGED_FINDINGS.md"), "w", encoding="utf-8").write(v["markdown"])
        json.dump(v["items"], open(os.path.join(walk, "merged_findings.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        saved.append("merger")
print("saved:", ", ".join(saved) or "nothing")
