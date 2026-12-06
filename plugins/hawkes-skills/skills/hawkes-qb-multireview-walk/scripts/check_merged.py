"""Check the merger's fix list before it goes to Hala.

  python check_merged.py WALK_DIR

Reads WALK_DIR/merged_findings.json (written by save_returns.py) and fails when a proposed text breaks a
rule that can be counted. Added 2026-12-05 (Hala: "wth is the point of the merger"): in the 8.1 walk the merger
wrote "(125)" beside a new Explain Error, cited the 120 limit, and still recommended it; it went live.
A sentence in MERGER.md did not stop that, so the count is now a script that blocks Step 3.

Checks:
  C10 length  every quoted "Remember ..." / "Recall ..." / "Keep in mind ..." Explain Error (wrong-answer feedback)
              text in an item's "after" is at most 120 characters (rule C10, hawkes-beg-authoring-rules).
              Plain-text count of the WHOLE quoted text, up to its closing quote mark (a full stop inside a
              number, "0.05", does not end it). Only feedback is counted: an item whose screen names the Explain
              Error or feedback, or a quote labelled "EE" / "Explain Error" / "feedback" just before it. A Hint
              that starts "Recall ..." is not an Explain Error and is not counted (BEG4 Ch6 walk, 2026-12-05).
              The validator's check_wrong_choice_length counts the rendered file after the fix.
Exit 1 when anything fails; fix the item (shortest change that keeps its meaning) and rerun.
"""
import json, os, re, sys

C10_MAX = 120
OPEN = r"(?:Remember|Recall|Keep in mind|Note that)\b"
# the whole quoted text, closed by the matching quote mark; a straight single quote closes only when no letter
# follows it (so "student's" stays inside)
QUOTE = re.compile(r'"(' + OPEN + r'[^"]*)"|“(' + OPEN + r'[^”]*)”|‘(' + OPEN + r'[^’]*)’|'
                   r"'(" + OPEN + r".*?)'(?![A-Za-z])", re.S)
FEEDBACK_SCREEN = re.compile(r'explain\s*error|\bEE\b|feedback', re.I)
FEEDBACK_LABEL = re.compile(r'(?:\bEEs?\b|explain\s*errors?|feedback)[^"“‘\']{0,40}$', re.I)


def feedback_quotes(item):
    after = str(item.get("after") or "")
    whole_item = bool(FEEDBACK_SCREEN.search(str(item.get("screen") or "")))
    for m in QUOTE.finditer(after):
        if whole_item or FEEDBACK_LABEL.search(after[max(0, m.start() - 60):m.start()]):
            yield next(g for g in m.groups() if g is not None)


def main(walk):
    sys.stdout.reconfigure(encoding="utf-8")   # quoted texts hold ≥ and −; the Windows console code page cannot print them
    items = json.load(open(os.path.join(walk, "merged_findings.json"), encoding="utf-8"))
    bad = []
    for it in items:
        for q in feedback_quotes(it):
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", q)).strip()
            if len(t) > C10_MAX:
                bad.append((it.get("id"), it.get("question"), len(t), t))
    for i, q, n, t in bad:
        print("FAIL item %s %s: Explain Error %d characters, over %d (C10): %s" % (i, q, n, C10_MAX, t))
    print("%d item(s) checked, %d text(s) over the C10 length" % (len(items), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
