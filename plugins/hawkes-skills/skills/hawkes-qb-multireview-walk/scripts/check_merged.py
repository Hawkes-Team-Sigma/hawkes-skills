"""Check the merger's fix list before it goes to Hala.

  python check_merged.py WALK_DIR

Reads WALK_DIR/merged_findings.json (written by save_returns.py) and fails when a proposed text breaks a
rule that can be counted. Added 2026-12-05 (Hala: "wth is the point of the merger"): in the 8.1 walk the merger
wrote "(125)" beside a new Explain Error, cited the 120 limit, and still recommended it; it went live.
A sentence in MERGER.md did not stop that, so the count is now a script that blocks Step 3.

Checks:
  C10 length  every quoted "Remember ..." / "Recall ..." / "Keep in mind ..." text in an item's "after" is at
              most 120 characters (rule C10, hawkes-beg-authoring-rules). Plain-text count of the quoted
              words; the validator's check_wrong_choice_length counts the rendered file after the fix.
Exit 1 when anything fails; fix the item (shortest change that keeps its meaning) and rerun.
"""
import json, os, re, sys

C10_MAX = 120
QUOTE = re.compile(r"""['"‘“]((?:Remember|Recall|Keep in mind|Note that)\b.*?[.?!])['"’”]""", re.S)


def main(walk):
    items = json.load(open(os.path.join(walk, "merged_findings.json"), encoding="utf-8"))
    bad = []
    for it in items:
        for m in QUOTE.finditer(str(it.get("after") or "")):
            t = re.sub(r"<[^>]+>", "", m.group(1)).strip()
            if len(t) > C10_MAX:
                bad.append((it.get("id"), it.get("question"), len(t), t))
    for i, q, n, t in bad:
        print("FAIL item %s %s: Explain Error %d characters, over %d (C10): %s" % (i, q, n, C10_MAX, t))
    print("%d item(s) checked, %d text(s) over the C10 length" % (len(items), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
