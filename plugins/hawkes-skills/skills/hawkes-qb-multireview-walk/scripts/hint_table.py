"""Every Hint of a walk on its own row, for the hint-level test (Hala 2026-12-07).

  python hint_table.py WALK_DIR <writer files or folder> [--before DIR] [--qb-source PATH]

Writes WALK_DIR/HINTS.md: one block per Hint (question, part, id H01, H02, ...), with the Hint as version 1 shows
it, the formulas the part's Solution uses, and the part's key. The math reviewer gives EVERY id a verdict
(PASS, or FAIL with the rule it breaks); scripts/check_merged.py blocks the list when an id has none.

--before DIR: write HINTS_changed.md instead, with only the Hints whose text differs from the same file in DIR
(the walk's frozen questions/ copies). Step 4 runs it on the fixed files, and every changed Hint gets the test
again before the batch is reported.

Why: BEG4 Ch7, 2026-12-07. After the 7.1/7.2 walks, 11 Hints in 9 questions still broke the hint rule. The hint
check was spread over several lanes, no one had to give every Hint a verdict, and the walk's own fix of
7.2.TB31 Part 1 put a giveaway in that no one re-tested.
"""
import argparse, html, json, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("writer", nargs="+")
ap.add_argument("--before")
ap.add_argument("--qb-source", default=os.environ.get("HAWKES_QB_SOURCE", r"C:\Users\hassaf\GitHub\QB-source"))
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.join(a.qb_source, "tools", "learn_viewer"))
import writer_preview as wp  # noqa: E402


def strip(h):
    h = re.sub(r"<annotation[^>]*>.*?</annotation>", "", h or "", flags=re.S)
    # each math on one line: its tokens joined, rows split by ';' (the preview spreads tokens over many lines)
    h = re.sub(r"<math\b.*?</math>", lambda m: " " + re.sub(r"\s+", "", re.sub(r"</mtr>", "; ", re.sub(
        r"<(?!/mtr)[^>]+>", "", m.group(0).replace("</mtr>", "</mtr>")))).replace(";", "; ").strip("; ") + " ",
        h, flags=re.S)
    h = re.sub(r"<(br|/p|/div|/li|/tr|mtr)[^>]*>", "\n", h)
    h = re.sub(r"<(td|th|mtd)[^>]*>", " | ", h)
    h = re.sub(r"<[^>]+>", "", h)
    h = html.unescape(h).replace("\u00a0", " ")
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", h)).strip()


def cut_tech(h):
    """Drop <style> and the 9-tool technology block (from its first <style> or qbx widget to the end of the
    widget), so the Solution reads as the student's method, not the tool steps. Text after the block stays."""
    h = re.sub(r"<style.*?</style>", " ", h or "", flags=re.S)
    while True:
        m = re.search(r'<div class="qbx-w-', h)
        if not m:
            return h
        depth, end = 0, len(h)
        for t in re.finditer(r"<div\b|</div>", h[m.start():]):
            depth += 1 if t.group(0) != "</div>" else -1
            if depth == 0:
                end = m.start() + t.end()
                break
        h = h[:m.start()] + " [technology block] " + h[end:]


def raw_hints(path):
    if not path or not os.path.exists(path):
        return None
    return [s.get("hint") or "" for s in json.load(open(path, encoding="utf-8")).get("steps", [])]


files = [p for p in wp.expand(a.writer) if p.lower().endswith(".json")]
if not files:
    sys.exit("No writer files found.")
out, n = [], 0
for p in files:
    d = json.load(open(p, encoding="utf-8"))
    name = os.path.splitext(os.path.basename(p))[0]
    old = raw_hints(os.path.join(a.before, os.path.basename(p))) if a.before else None
    ex = {e["index"]: e["value"] for e in d.get("expressions", [])}
    seed = wp.as_scrape([p], 1)["pcns"][0]["seeds"][0]
    for i, (st, part) in enumerate(zip(d.get("steps", []), seed["parts"])):
        if not (st.get("hint") or "").strip():
            continue
        if a.before and old is not None and i < len(old) and old[i] == st.get("hint"):
            continue
        n += 1
        hint = "\n".join(strip(s.get("hintHTML", "")) for s in (part.get("hint") or {}).get("screens", []))
        forms = []
        for k in re.findall(r"@Expression\[(\d+)\]", st.get("solution") or ""):
            v = ex.get(int(k), "")
            if "=" in v and re.search(r"\\|[a-zA-Z]", v) and v not in forms:
                forms.append(v)
        sol = "\n".join(strip(cut_tech(s.get("solutionHTML", "")))
                        for s in (part.get("solution") or {}).get("screens", []))
        out.append("### H%02d  %s  Part %s%s\nHINT (version 1):\n%s\nSOLUTION (version 1, whole; tech block cut):\n%s\n"
                   "SOLUTION FORMULAS: %s\nKEY: %s\nSOLUTION USES: \nVERDICT: \n"
                   % (n, d.get("name", name), part["partNumber"], "  (changed)" if a.before else "",
                      hint, sol, " | ".join(forms) or "(none)", strip(part.get("correctAnswerHTML", ""))))
head = ("# Hints for the hint-level test\n\nRead the WHOLE Hint against the WHOLE Solution, not only its words.\n\n"
        "Test 1, complete (Hala 2026-12-14): under SOLUTION USES list every piece of knowledge the Solution uses for "
        "this part: the rule or definition, each condition it checks before the method (np >= 10 and n(1 - p) >= 10, "
        "n >= 30, ...), the distribution it uses, each formula with what its letters mean, and the table or "
        "technology link when the Solution has a technology block. Each piece must be in the Hint in general form "
        "(letters and cut-offs, never this question's numbers). One missing piece is a FAIL: 'FAIL missing <piece>'.\n"
        "Test 2, level (hint-level rule): with only the question and this Hint, can a student type or pick the "
        "answer without doing the step? Also: no steps in order, no applied instruction, no deciding fact or key "
        "wording.\n\nGive every id PASS (both tests) or FAIL + the rule + the exact fix.\n\n")
target = os.path.join(a.out, "HINTS_changed.md" if a.before else "HINTS.md")
open(target, "w", encoding="utf-8").write(head + "\n".join(out))
print("%d hint(s) -> %s" % (n, target))
