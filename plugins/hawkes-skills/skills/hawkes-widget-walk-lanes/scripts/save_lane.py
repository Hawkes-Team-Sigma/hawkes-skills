"""Save a lane (or merger) agent's final report word for word, from its subagent transcript.

Subagents cannot write .md files, and the Agent task .output file is empty, so the report is
read from the session's subagent transcript:
  C:\\Users\\<user>\\.claude\\projects\\<project>\\<session id>\\subagents\\agent-<agent id>.jsonl
The agent id is the one the Agent tool returned when the lane was launched.

usage:
  python save_lane.py <run folder> <lane> <agent jsonl>
      writes findings_<lane>.md (whole report) and checklist_<lane>.md (its Checklist section)
  python save_lane.py <run folder> --merged <agent jsonl> [--draft]
      writes MERGED_FINDINGS.md (or MERGED_FINDINGS_draft.md)
"""
import json, sys, pathlib, re


def last_report(src):
    last = None
    for line in pathlib.Path(src).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            o = json.loads(line)
        except Exception:
            continue
        msg = o.get("message") or {}
        if o.get("type") == "assistant" or msg.get("role") == "assistant":
            c = msg.get("content")
            txt = c if isinstance(c, str) else "".join(
                b.get("text", "") for b in (c or []) if isinstance(b, dict) and b.get("type") == "text")
            if txt.strip():
                last = txt
            for b in (c if isinstance(c, list) else []):      # a report handed back through a tool call
                if isinstance(b, dict) and b.get("type") == "tool_use" and "andback" in b.get("name", ""):
                    s = max((v for v in (b.get("input") or {}).values() if isinstance(v, str)), key=len, default="")
                    if s.strip():
                        return s
    return last


def main(argv):
    if len(argv) < 4:
        print(__doc__); return 2
    run, what, src = pathlib.Path(argv[1]), argv[2], argv[3]
    text = last_report(src)
    if what == "--merged":
        assert text and "Fix list" in text, "no merged list found in " + src
        name = "MERGED_FINDINGS_draft.md" if "--draft" in argv else "MERGED_FINDINGS.md"
        (run / name).write_text(text.strip() + "\n", encoding="utf-8")
        print(name, len(text), "chars", "| 'To measure' left:", "To measure" in text)
        return 0
    lane = what
    assert text and "## Findings" in text, "no lane report found for " + lane
    (run / ("findings_%s.md" % lane)).write_text(text.strip() + "\n", encoding="utf-8")
    m = re.search(r"## Checklist.*?(?=\n## Findings)", text, re.S)
    (run / ("checklist_%s.md" % lane)).write_text((m.group(0) if m else "") + "\n", encoding="utf-8")
    print(lane, len(text), "chars;", text.count("\n| "), "table lines")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
