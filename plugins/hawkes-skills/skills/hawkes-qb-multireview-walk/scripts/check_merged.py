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
  Hint verdicts  every id in WALK_DIR/HINTS.md (hint_table.py) has "Hnn PASS" or "Hnn FAIL" in
              findings_math.md (Hala 2026-12-07, BEG4 Ch7: 11 Hints passed two walks because no one had to give
              every Hint a verdict).
  Voice scan  the voice reviewer read every passage in WALK_DIR/voice and passed the hidden test passages, and no item
              is built on a test passage (hawkes-voice-scan voice_check.py; Hala 2026-12-30).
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
# a quote labelled Hint is never feedback, even when the item also names the Explain Error (BEG4 1.5 walk, 2026-12-22)
HINT_LABEL = re.compile(r'\bhint\b[^"“‘\']{0,40}$', re.I)


def feedback_quotes(item):
    after = str(item.get("after") or "")
    whole_item = bool(FEEDBACK_SCREEN.search(str(item.get("screen") or "")))
    for m in QUOTE.finditer(after):
        if HINT_LABEL.search(after[max(0, m.start() - 60):m.start()]):
            continue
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
    missing = hint_verdicts_missing(walk)
    for h in missing:
        print("FAIL %s: no PASS/FAIL verdict in findings_math.md (HINTS.md)" % h)
    if os.path.exists(os.path.join(walk, "HINTS.md")):
        print("%d hint(s) without a verdict" % len(missing))
    voice = voice_problems(walk, items)
    for v in voice:
        print("FAIL voice scan: %s" % v)
    return 1 if bad or missing or voice else 0


def voice_problems(walk, items):
    if not os.path.exists(os.path.join(walk, "voice")):
        return ["no voice folder: run prep_walk.py again"] if walk_date(walk) >= "2026-12-31" else []
    sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "hawkes-voice-scan", "scripts")))
    import voice_check
    return voice_check.check(walk)[0] + ["item %s quotes a hidden test passage: remove it" % i for i in voice_check.test_text_in(walk, items)]


def walk_date(walk):
    m = re.search(r"\d{4}-\d{2}-\d{2}", os.path.basename(os.path.normpath(walk)))
    return m.group(0) if m else "9999"


def hint_verdicts_missing(walk):
    hp = os.path.join(walk, "HINTS.md")
    if not os.path.exists(hp):
        return []
    ids = re.findall(r"^### (H\d+)", open(hp, encoding="utf-8").read(), re.M)
    fp = os.path.join(walk, "findings_math.md")
    found = open(fp, encoding="utf-8").read() if os.path.exists(fp) else ""
    return [h for h in ids if not re.search(r"(?<!\w)%s(?!\d)\W{0,6}(PASS|FAIL)" % h, found)]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
