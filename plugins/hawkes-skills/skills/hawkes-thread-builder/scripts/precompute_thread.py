#!/usr/bin/env python3
"""Lock a thread's numbers BEFORE authoring (SKILL.md item 1 / gate 9).

Given the thread's real series, compute every answer a question will ask for — at
FULL precision and at the DISPLAYED rounding — so the author builds against locked
values and by-hand work matches technology. Also flags distractor collisions.

Input: a JSON file describing named series and analyses. Minimal schema:
{
  "displayDecimals": 2,
  "series":   { "nyc2010s": [57.9, 56.8, ...] },
  "paired":   { "diffs": {"a":[...1990s...], "b":[...2010s...]} },   # or {"d":[...]}
  "twoSample":{ "decades": {"g1":[...], "g2":[...]} }
}
Any block is optional. Distractor check: add "answers":[{"label":..,"value":..}].

    python precompute_thread.py <data.json>

Requires numpy + scipy. Prints a report; exit 0.
"""
import json, sys, math
import numpy as np
from scipy import stats

def rnd(x, d): return round(float(x), d)

def one_sample(name, x, d):
    x = np.array(x, float); n = len(x)
    m, s = x.mean(), x.std(ddof=1)
    se = s / math.sqrt(n); df = n - 1
    tcrit = stats.t.ppf(0.975, df)
    lo, hi = m - tcrit * se, m + tcrit * se
    return {
        "series": name, "n": n,
        "mean": rnd(m, d), "sd": rnd(s, d), "se": rnd(se, d), "df": df,
        "t_crit_.975": rnd(tcrit, 3),
        "ci95": [rnd(lo, d), rnd(hi, d)],
    }

def paired(name, a=None, b=None, d_series=None, dec=2, mu0=0.0):
    if d_series is not None:
        diffs = np.array(d_series, float)
    else:
        diffs = np.array(b, float) - np.array(a, float)
    n = len(diffs); dbar = diffs.mean(); sd = diffs.std(ddof=1)
    se = sd / math.sqrt(n); df = n - 1
    t = (dbar - mu0) / se
    p_two = 2 * stats.t.sf(abs(t), df); p_right = stats.t.sf(t, df)
    tcrit = stats.t.ppf(0.975, df)
    return {
        "paired": name, "n": n,
        "d_bar": rnd(dbar, dec), "s_d": rnd(sd, dec), "se": rnd(se, dec), "df": df,
        "t_stat": rnd(t, 2), "p_two_sided": f"{p_two:.2e}", "p_right_tailed": f"{p_right:.2e}",
        "ci95": [rnd(dbar - tcrit * se, dec), rnd(dbar + tcrit * se, dec)],
    }

def two_sample(name, g1, g2, dec=2):
    a, b = np.array(g1, float), np.array(g2, float)
    t, p = stats.ttest_ind(a, b, equal_var=False)  # Welch
    n1, n2 = len(a), len(b)
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    df = (s1**2/n1 + s2**2/n2)**2 / ((s1**2/n1)**2/(n1-1) + (s2**2/n2)**2/(n2-1))
    return {
        "twoSample": name, "n1": n1, "n2": n2,
        "mean1": rnd(a.mean(), dec), "mean2": rnd(b.mean(), dec),
        "sd1": rnd(s1, dec), "sd2": rnd(s2, dec),
        "welch_t": rnd(t, 2), "welch_df": rnd(df, 1), "p_two_sided": f"{p:.2e}",
    }

def check_collisions(answers, dec):
    """Warn if any two answers round to the same displayed value (distractor collision)."""
    seen = {}; warns = []
    for a in answers:
        v = a.get("value")
        if isinstance(v, (int, float)):
            key = round(float(v), dec)
            if key in seen:
                warns.append(f"collision: '{a.get('label')}' and '{seen[key]}' both display as {key}")
            seen[key] = a.get("label")
    return warns

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    cfg = json.load(open(sys.argv[1]))
    dec = int(cfg.get("displayDecimals", 2))
    out = []
    for name, x in (cfg.get("series") or {}).items():
        out.append(one_sample(name, x, dec))
    for name, spec in (cfg.get("paired") or {}).items():
        out.append(paired(name, spec.get("a"), spec.get("b"), spec.get("d"), dec))
    for name, spec in (cfg.get("twoSample") or {}).items():
        out.append(two_sample(name, spec["g1"], spec["g2"], dec))
    print(json.dumps(out, indent=2))
    if cfg.get("answers"):
        w = check_collisions(cfg["answers"], dec)
        print("\nDISTRACTOR CHECK:", "OK — no collisions" if not w else "")
        for x in w: print("  -", x)

if __name__ == "__main__":
    main()
