#!/usr/bin/env python3
"""Answer-craft linter for thread question JSONs (SKILL.md rules 5-8).

Flags the nitpicks that otherwise bounce back in review:
  * MC correct-answer vs distractor LENGTH imbalance (rule 6) and a correct
    answer that is the clear outlier / over-explains (rule 7).
  * GIVE-AWAY phrasing in hints, per-distractor EE, and step prompts (rule 5) —
    solutions are exempt (they are meant to state the answer).
  * OVER-LENGTH hints / EE that over-explain (rule 5).
  * STEP PROMPTS that do more than ask (rule 5, TCR D3): over 40 words, a lead-in
    ("Recall that ..."), or a run of 6+ words repeated from the stem.

    python lint_answers.py <thread_dir_or_file> [--max-hint 900] [--parity 2.2]

Warnings only (exit 0) unless --strict (exit 1 if any finding).
"""
import json, os, re, sys, glob, argparse, html as _html

TAG = re.compile(r"<[^>]+>")
WS = re.compile(r"\s+")
def txt(s):
    s = TAG.sub(" ", str(s or ""))
    s = s.replace("&nbsp;", " ").replace("&mdash;", "-").replace("&minus;", "-")
    return WS.sub(" ", s).strip()

# phrases that hand over the answer if they appear OUTSIDE a solution
GIVEAWAY = [
    r"\bthe correct answer is\b", r"\bthe answer is\b",
    r"\btherefore,? the answer\b", r"\bthe right answer is\b",
    r"\bso the answer is\b", r"\bcorrect choice is\b",
]
GIVEAWAY = [re.compile(p, re.I) for p in GIVEAWAY]

def strip_header(s):
    # tutor fields open with "You were asked to … <SEP> body"; lint the body only
    parts = re.split(r"<br />\s*\n\s*<br />", str(s or ""), maxsplit=1)
    return parts[1] if len(parts) == 2 else str(s or "")

def lint_file(path, max_hint, parity_ratio, findings):
    d = json.load(open(path, encoding="utf-8"))
    f = os.path.basename(path)
    for i, s in enumerate(d.get("steps") or [], 1):
        ans = s.get("answers") or []
        mc = [a for a in ans if "text" in a]
        if mc:
            corr = [txt(a.get("text")) for a in mc if a.get("isCorrect")]
            dist = [txt(a.get("text")) for a in mc if not a.get("isCorrect")]
            if corr and dist:
                cmax = max(len(c) for c in corr)
                dmax = max(len(x) for x in dist)
                davg = sum(len(x) for x in dist) / len(dist)
                # rule 6/7: the CORRECT answer is the length outlier (a tell / over-explaining).
                # A short correct answer among longer distractors is fine — only flag long ones.
                if cmax > dmax and (cmax > dmax * parity_ratio or cmax - dmax > 40):
                    findings.append(f"{f} step{i}: correct answer is the longest by a margin ({cmax} vs distractor max {dmax}) — rules 6/7 (length tell / over-explains)")
                elif cmax > davg * 1.6 and cmax - davg > 45:
                    findings.append(f"{f} step{i}: correct answer much longer than the average distractor ({cmax} vs {int(davg)}) — rule 7")
            # give-aways + over-length in per-distractor EE and hint (not solution)
            for a in mc:
                ee = strip_header(a.get("explainError", ""))
                for g in GIVEAWAY:
                    if g.search(ee):
                        findings.append(f"{f} step{i}: distractor EE contains give-away '{g.pattern}' — rule 5")
        # step prompt asks the question only (rule 5; TCR D3): no stem repeat, no lead-in, short
        lint_prompt(f, i, d, s, findings)
        # hint give-aways / length
        for field, label, cap in (("hint", "hint", max_hint),):
            body = strip_header(s.get(field, "")) if field == "hint" else s.get(field, "")
            b = txt(body)
            for g in GIVEAWAY:
                if g.search(b):
                    findings.append(f"{f} step{i}: {label} contains give-away '{g.pattern}' — rule 5")
            if len(b) > cap:
                findings.append(f"{f} step{i}: {label} is {len(b)} chars (>{cap}) — may over-explain, rule 5")

PROMPT_WORDS = 40          # a part question longer than this is checked by hand (rule 5)
REPEAT_RUN = 6             # this many words in a row shared with the stem = a restatement
LEAD_IN = re.compile(r"^(recall that|remember that|note that|the type of data determines)\b", re.I)
_TOK = re.compile(r"@Expression\[\d+\]|@Variable\S*|[A-Za-z’']+|\d+(?:\.\d+)?")
_EXEMPT = re.compile(r"using your answer to the previous part|round (?:your answers?|the endpoints) to", re.I)

def _words(html):
    h = re.sub(r"<svg.*?</svg>|<div[^>]*sr-only[^>]*>.*?</div>|<span class=\"sr-only\">.*?</span>", " ",
               str(html or ""), flags=re.S)
    return [w.lower() for w in _TOK.findall(_html.unescape(txt(h)))]

def lint_prompt(f, i, d, s, findings):
    """Rule 5 (THREAD_AUTHORING_RULES): step prompts are brief, non-redundant and give nothing away.
    Added 2026-12-02 after TH9 shipped prompts that restated the stem and carried the deciding fact
    while this linter reported nothing: the old check had no length cap on prompts at all."""
    q = s.get("questionStatement") or ""
    q = re.sub(r"<svg.*?</svg>|<div[^>]*sr-only[^>]*>.*?</div>|<span class=\"sr-only\">.*?</span>", " ", q, flags=re.S)
    plain = _EXEMPT.sub(" ", _html.unescape(txt(q)))
    w = _words(plain)
    # values and quoted sentences are the object of the question, not extra telling: not counted
    counted = [x for x in _words(re.sub(r"“.*?”|&ldquo;.*?&rdquo;", " ", plain))
               if not x.startswith("@") and not x[0].isdigit()]
    if len(counted) > PROMPT_WORDS:
        findings.append(f"{f} step{i}: step prompt is {len(counted)} words (>{PROMPT_WORDS}) -- ask the question only; "
                        "keep only a value the step needs (rule 5; TCR D3)")
    if LEAD_IN.match(plain.strip()):
        findings.append(f"{f} step{i}: step prompt opens with a lead-in ('{LEAD_IN.match(plain.strip()).group(0)}') "
                        "-- ask the question only (rule 5)")
    stem = " ".join(str(d.get(k) or "") for k in ("scenario", "questionHeader"))
    sw = _words(stem)
    runs = {tuple(sw[k:k + REPEAT_RUN]) for k in range(len(sw) - REPEAT_RUN + 1)}
    for k in range(len(w) - REPEAT_RUN + 1):
        if tuple(w[k:k + REPEAT_RUN]) in runs:
            findings.append(f"{f} step{i}: step prompt repeats the stem ('{' '.join(w[k:k + REPEAT_RUN])} ...') "
                            "-- the stem already says it (rule 5)")
            break

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--max-hint", type=int, default=900)
    ap.add_argument("--parity", type=float, default=1.4)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    files = ([a.target] if a.target.endswith(".json")
             else sorted(glob.glob(os.path.join(a.target, "BEG_4e_*_TH*.json"))))
    findings = []
    for p in files:
        try: lint_file(p, a.max_hint, a.parity, findings)
        except Exception as e: findings.append(f"{os.path.basename(p)}: lint error {e}")
    if findings:
        print(f"ANSWER-CRAFT FINDINGS ({len(findings)}):")
        for x in findings: print("  -", x)
    else:
        print("No answer-craft findings.")
    sys.exit(1 if (findings and a.strict) else 0)

if __name__ == "__main__":
    main()
