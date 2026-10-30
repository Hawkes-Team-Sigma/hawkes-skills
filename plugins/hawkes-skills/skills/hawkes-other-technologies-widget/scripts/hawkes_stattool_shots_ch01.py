#!/usr/bin/env python3
r"""
hawkes_stattool_shots_ch01.py -- the chapter 1 Hawkes panel: Example 1.3.3, a simple
random sample of 10 store IDs from 1 to 325, taken from the Stat Tool's Data Tools >
Random Samples page (stat-tools/stat-tool/dist/fn/data-tools-random-samples.html,
built 2026-10-29; src/calcs/random.js).

    python hawkes_stattool_shots_ch01.py            (captures again every run)
    python hawkes_stattool_shots_ch01.py --headed

The sample is random, so the picture cannot be checked against a fixed answer. It is
checked against what makes it a simple random sample instead: exactly 10 IDs, all
whole numbers from 1 to 325, no repeats. The IDs the picture shows are written to the
log, and the builder's picture description reads them from there, so the description
always names the numbers on screen.

WRITES hawkes_shots/ex_1_3_3.png (+ .b64.txt) and hawkes_stattool_ch01_log.json.
"""
import argparse
import io
import json
import os
import sys

import hk_look

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
FN = os.environ.get("HK_FN") or os.path.join(REPO, "stat-tools", "stat-tool", "dist", "fn")
OUT_DIR = os.path.join(HERE, "hawkes_shots")
LOG = os.path.join(HERE, "hawkes_stattool_ch01_log.json")
PAGE = "data-tools-random-samples.html"

EXAMPLES = [dict(slug="ex_1_3_3", lo=1, hi=325, n=10)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--headed", action="store_true")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT_DIR, exist_ok=True)
    url = "file:///" + os.path.join(FN, PAGE).replace("\\", "/")
    rows, bad = [], 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not a.headed)
        for e in EXAMPLES:
            ctx = browser.new_context(viewport=hk_look.VIEWPORT, device_scale_factor=1)
            page = ctx.new_page()
            page.goto(url)
            page.wait_for_selector("#rs-go")
            page.select_option("#rs-kind", "whole")
            page.fill("#rs-min", str(e["lo"]))
            page.fill("#rs-max", str(e["hi"]))
            page.fill("#rs-n", str(e["n"]))
            page.select_option("#rs-rep", "no")
            page.select_option("#rs-order", "drawn")
            page.click("#rs-go")
            page.wait_for_selector("#rs-body td")
            ids = [int(t.strip().replace(",", "")) for t in page.locator("#rs-body td").all_inner_texts()]
            ok = (len(ids) == e["n"] and len(set(ids)) == e["n"]
                  and all(e["lo"] <= x <= e["hi"] for x in ids))
            path = os.path.join(OUT_DIR, e["slug"] + ".png")
            if ok:
                hk_look.shoot(page, path, b64=True)
            else:
                bad += 1
            print("%s  %s  %s" % (e["slug"], "OK" if ok else "NOT OK", ids))
            rows.append(dict(slug=e["slug"], ok=ok, look=hk_look.LOOK, ids=ids,
                             files=[e["slug"] + ".png"]))
            ctx.close()
        browser.close()
    io.open(LOG, "w", encoding="utf-8").write(json.dumps(rows, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
