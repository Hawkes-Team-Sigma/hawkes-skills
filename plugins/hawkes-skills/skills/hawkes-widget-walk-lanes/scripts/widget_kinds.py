"""Group the BEG4 learn-screen widgets by kind, for the consistency lane.

Usage:
    python widget_kinds.py [learn-screen folder] [--json out.json]

Explore widgets: kind = the type tag (Play, Discover, Practice, Think Statistically, Calculate).
CYUs: kind = single / multi-part, MC / typed / mixed, and whether parts are linked
(a "From part" carry line) or drill style (New values for Part).
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT = Path(r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen")


def explore_kind(html: str) -> str:
    m = re.search(r'class="hx-type"[^>]*>\s*([^<]+?)\s*<', html)
    return m.group(1) if m else "no type tag"


def cyu_kind(html: str) -> str:
    tabs = len(re.findall(r'role="tab"', html))
    dyn_tabs = bool(re.search(r"""['"]tab['"]""", html)) and "tablist" in html
    multi = tabs > 1 or dyn_tabs
    typed = bool(re.search(r'<input[^>]+type="(text|number)"|inputmode="decimal"', html))
    mc = bool(re.search(r'role="radiogroup"|radiogroup|type="radio"', html))
    answer = "mixed" if typed and mc else "typed" if typed else "MC"
    if not multi:
        return f"single, {answer}"
    linked = bool(re.search(r"From [Pp]art [a-e]", html))
    style = "linked" if linked else "drill"
    return f"multi-part {style}, {answer}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=str(DEFAULT))
    ap.add_argument("--json")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    root = Path(a.root)
    groups = defaultdict(list)
    for f in sorted((root / "Interactives").glob("ch*/*.html")):
        groups["Explore: " + explore_kind(f.read_text(encoding="utf-8"))].append(f.name)
    for f in sorted((root / "Check_Your_Understanding").glob("ch*/*.html")):
        groups["CYU: " + cyu_kind(f.read_text(encoding="utf-8"))].append(f.name)
    for k in sorted(groups):
        print(f"\n{k} ({len(groups[k])})")
        for n in groups[k]:
            print("  " + n)
    if a.json:
        Path(a.json).write_text(json.dumps(groups, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
