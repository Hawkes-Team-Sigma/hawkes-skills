#!/usr/bin/env python3
"""sd_ratio_check.py — flag iterations where SD > mean/3 in a normal-model question.

House guideline: for a normal model of a NON-NEGATIVE quantity (time, weight,
blood pressure, balances, ...), keep the standard deviation at or under one-third
of the mean. When SD > mean/3, the value 0 sits fewer than 3 SD below the mean, so
P(X < 0) stops being negligible (>~0.13%) and the model assigns real probability to
impossible negative values (and the drawn curve pokes past zero).

The check is N/A when:
  - no explicit mean/SD is stated (e.g. the z-score is handed to the student), or
  - the quantity can legitimately be negative (returns, temperature changes,
    z-scores) — that judgment is the reviewer's.

Auto-detects mean and SD from the "mean of @Expression[..]" / "standard deviation
of @Expression[..]" wording and resolves each to a variable column or a constant.
Override with --mean-col / --sd-col (spreadsheet letters) if detection misses.

Usage:
  python sd_ratio_check.py question.json
  python sd_ratio_check.py question.json --mean-col A --sd-col B
  python sd_ratio_check.py bank.json --threshold 0.3334
Exit code 1 if any iteration is flagged (handy in CI), else 0.
"""
import argparse, json, math, re, sys

def phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))

def letter_to_idx(L):
    n = 0
    for ch in L.upper(): n = n * 26 + (ord(ch) - 64)
    return n - 1

def load_questions(path):
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict): d = d.get("questions") or d.get("items") or [d]
    return [q for q in d if isinstance(q, dict) and q.get("variables")]

def expr_map(q):
    m = {}
    for e in q.get("expressions", []) or []:
        m[e.get("index", e.get("Index"))] = e.get("value", e.get("Value", "")) or ""
    return m

def detect(q):
    """Return (mean_spec, sd_spec); each is ('col', idx) | ('const', value) | None."""
    em = expr_map(q)
    text = " ".join(filter(None, [q.get("questionHeader"), q.get("questionStatement")]))
    for st in q.get("steps", []) or []:
        text += " " + (st.get("questionStatement") or "") + " " + (st.get("questionTemplate") or "")
    def spec(eidx):
        val = str(em.get(int(eidx), ""))
        m = re.search(r"\\variable\[[^\]]+\]\[([A-Z]{1,2})\]", val)
        if m: return ("col", letter_to_idx(m.group(1)))
        m = re.search(r"-?\d+(\.\d+)?", val)
        if m: return ("const", float(m.group(0)))
        return None
    mean = sd = None
    mm = re.search(r"mean of @Expression\[(\d+)\]", text)
    sm = re.search(r"standard deviation of @Expression\[(\d+)\]", text)
    if mm: mean = spec(mm.group(1))
    if sm: sd = spec(sm.group(1))
    return mean, sd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mean-col"); ap.add_argument("--sd-col")
    ap.add_argument("--threshold", type=float, default=1/3)
    a = ap.parse_args()
    thr = a.threshold
    any_flag = False
    for q in load_questions(a.path):
        name = q.get("name", "(unnamed)")
        rows = q["variables"][0].get("set") or []
        if a.mean_col and a.sd_col:
            mean, sd = ("col", letter_to_idx(a.mean_col)), ("col", letter_to_idx(a.sd_col))
        else:
            mean, sd = detect(q)
        if not mean or not sd:
            print(f"{name}: no explicit mean/SD found — SD-ratio rule N/A.")
            continue
        const = mean[0] == "const" and sd[0] == "const"
        print(f"{name}: flag when sd/mean > {thr:.3f}" + ("  [mean & SD fixed for all iterations]" if const else ""))
        flags = 0
        for i, row in enumerate(rows):
            try:
                mu = float(row[mean[1]]) if mean[0] == "col" else mean[1]
                sg = float(row[sd[1]])  if sd[0]  == "col" else sd[1]
            except (ValueError, IndexError, TypeError):
                continue
            if mu == 0: continue
            ratio = sg / mu
            if ratio > thr + 1e-9:
                flags += 1; any_flag = True
                print(f"  iter{i+1}: mean={mu:g} sd={sg:g} sd/mean={ratio:.2f}  P(X<0)~={phi(-mu/sg)*100:.1f}%  FLAG")
            if const: break
        if const and flags == 0:
            r0 = (float(rows[0][sd[1]]) if sd[0]=="col" else sd[1]) / (float(rows[0][mean[1]]) if mean[0]=="col" else mean[1])
            print(f"  sd/mean={r0:.2f} <= {thr:.3f}  OK")
        elif not const and flags == 0:
            print(f"  all {len(rows)} iterations OK (sd/mean <= {thr:.3f})")
    sys.exit(1 if any_flag else 0)

if __name__ == "__main__":
    main()
