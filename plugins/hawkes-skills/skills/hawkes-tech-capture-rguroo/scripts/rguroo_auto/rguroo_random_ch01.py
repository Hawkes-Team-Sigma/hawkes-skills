#!/usr/bin/env python3
r"""
rguroo_random_ch01.py -- Rguroo pictures for Example 1.3.3 (10 store IDs from 1 to 325),
two methods (author, 2026-10-29), both in Probability-Simulation > Probability >
Random Selection (the "Dataset Random Selection" dialog):

  Method 1  Replace = With     (an ID can repeat; the book's rule applies)
  Method 2  Replace = Without  (10 different IDs)

    python -u rguroo_random_ch01.py

WHAT WAS LEARNED DRIVING IT (2026-10-29, written back here per the playbook):
  * Random Selection samples from a DATASET, so the IDs 1..325 must be a dataset first.
  * Data > Data Import > Create New Dataset (No. of Rows RC, No. of Columns CC, button
    "Create Dataset") opens an empty grid, BUT Save As keeps only rows that hold
    values: an empty grid does not save at all, and one value in row 1 saves ONE row.
  * Data > Functions > Transform cannot add rows: 1:325 on a 7-row dataset gives 1..7.
  * A column PASTE works: click Var1 row 1, Ctrl+V a newline-separated 1..325, and the
    grid fills all 325 rows. Save As (name box Z169) then keeps them. That is the
    student route, with the IDs on the card's copy button.
  * Random Selection fields: I1 Dataset, R170 Sample Size, R178 Replications, R171 Seed,
    R172 Replace (valueMap NULL = With, FALSE = Without). Output is a grid "Var1".
  * Rguroo's sign-in is a session cookie: a fresh browser asks again. This script first
    tries the window rguroo_keepalive.py holds open (port 9333), else opens one and waits.

WRITES ../rguroo_shots/ex_1_3_3_m1_dialog.png, _m1_output.png, _m2_dialog.png,
_m2_output.png and ../rguroo_random_ch01_log.json (the IDs each output shows).
"""
import json
import random
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from try_ids_ch01 import SET_JS, click_title, open_create, make_325  # noqa: E402

DRIVER = (HERE / "rguroo_driver.js").read_text(encoding="utf-8")
OUT = HERE.parent / "rguroo_shots"
LOG = HERE.parent / "rguroo_random_ch01_log.json"
APP = "https://app.rguroo.com"
SLUG, LO, HI, N, DS = "ex_1_3_3", 1, 325, 10, "StoreIDs"

GRID_JS = r"""() => {
  // The output is a ListGrid whose data field is V1 (headed "Var1"); found through
  // window's widget objects, as rguroo_driver.js does.
  for (const g of Object.values(window)) {
    if (!g || g.Class !== 'ListGrid' || !g.getTotalRows || !g.getFields) continue;
    try { if (!g.isDrawn() || !g.isVisible()) continue; } catch (e) { continue; }
    const f = (g.getFields() || []).map(x => x.name).filter(n => n && n[0] !== '$');
    if (!f.length) continue;
    const out = [];
    for (let i = 0; i < g.getTotalRows(); i++) { const r = g.getRecord(i); if (r) out.push(r[f[0]]); }
    const rc = g.getPageRect();
    return {vals: out, rect: {x: rc[0], y: rc[1], w: rc[2], h: rc[3]}};
  }
  return null;
}"""

WIN_JS = r"""(t) => {
  // The dialog = its header (RG.titledRect) unioned with the forms that hold its
  // first field (I1 Dataset) and its last (BG4 Stacked with the Sample IDs).
  const h = RG.titledRect(t); if (!h) return null;
  let x0 = h.x, y0 = h.y, x1 = h.x + h.width, y1 = h.y + h.height;
  for (const el of document.querySelectorAll('[eventproxy]')) {
    const f = window[el.getAttribute('eventproxy')];
    if (!f || typeof f.getItems !== 'function') continue;
    try { if (!f.isDrawn() || !f.isVisible()) continue; } catch (e) { continue; }
    if (!(f.getItems() || []).some(i => ['I1', 'R170', 'R173', 'BG4'].indexOf(i.name) >= 0)) continue;
    const r = f.getPageRect();
    x0 = Math.min(x0, r[0]); y0 = Math.min(y0, r[1]);
    x1 = Math.max(x1, r[0] + r[2]); y1 = Math.max(y1, r[1] + r[3]);
  }
  const pad = 14;
  return {x: x0 - pad, y: y0 - pad, w: x1 - x0 + 2 * pad, h: y1 - y0 + 2 * pad};
}"""


def attach_or_open(p):
    try:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
        return None, b.contexts[0].pages[0]
    except Exception:
        ctx = p.chromium.launch_persistent_context(str(HERE / "rguroo_profile"), headless=False,
                                                   viewport={"width": 1568, "height": 900})
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(APP)
        print(">>> Sign in to Rguroo in the window that opened (waiting up to 5 minutes)...", flush=True)
        return ctx, page


def ready(page):
    for _ in range(150):
        page.wait_for_timeout(2000)
        try:
            page.evaluate(DRIVER)
            if page.evaluate("RG.ready()"):
                page.wait_for_timeout(1500)
                page.evaluate(DRIVER)
                return
        except Exception:
            pass
    raise RuntimeError("not signed in to Rguroo")


def have_dataset(page):
    page.evaluate("RG.openDataSection()")
    page.wait_for_timeout(500)
    page.evaluate("RG.openFunction('Transform')")
    page.wait_for_timeout(2500)
    page.evaluate(DRIVER)
    names = page.evaluate("RG.listDatasets()") or []
    return DS in names


def make_dataset(page, ctx_owned):
    """The student route: Create New Dataset 325 x 1, paste the IDs, Save As StoreIDs."""
    try:
        page.context.grant_permissions(["clipboard-read", "clipboard-write"], origin=APP)
    except Exception:
        pass
    open_create(page)
    make_325(page)
    page.wait_for_timeout(1500)
    page.mouse.click(360, 157)                          # Var1, row 1
    page.wait_for_timeout(400)
    page.evaluate("t => navigator.clipboard.writeText(t)",
                  "\n".join(str(i) for i in range(LO, HI + 1)) + "\n")
    page.keyboard.press("Control+v")
    page.wait_for_timeout(2500)
    page.mouse.click(900, 600)
    page.evaluate(DRIVER)
    page.evaluate(SET_JS, ["Z169", DS])
    click_title(page, "Save As...")
    page.wait_for_timeout(5000)


def open_random_selection(page):
    page.evaluate(DRIVER)
    page.evaluate("RG.openSection('Probability-Simulation')")
    page.wait_for_timeout(800)
    page.evaluate("""() => { const mb = Object.values(window).find(w => w && w.Class && /Menu/.test(w.Class)
        && /^Probability$/i.test(((w.title||'')+'').replace(/<[^>]+>/g,'').trim()) && w.isDrawn && w.isDrawn());
        if (mb) mb.showMenu(); }""")
    page.wait_for_timeout(600)
    if not page.evaluate("RG.clickMenuItem('Random Selection')"):
        raise RuntimeError("could not open Random Selection")
    page.wait_for_timeout(3000)
    page.evaluate(DRIVER)


def run(page, name, replace):
    open_random_selection(page)
    if not (page.evaluate("RG.setDataset('%s')" % DS) or {}).get("ok"):
        raise RuntimeError("could not pick dataset %s" % DS)
    page.wait_for_timeout(2000)
    page.evaluate(DRIVER)
    seed = str(random.randint(1, 9999))
    got = [page.evaluate(SET_JS, ["R170", str(N)]), page.evaluate(SET_JS, ["R171", seed]),
           page.evaluate(SET_JS, ["R172", replace])]
    if got != [str(N), seed, replace]:
        raise RuntimeError("%s: fields hold %s" % (name, got))
    page.wait_for_timeout(600)
    win = page.evaluate(WIN_JS, "Dataset Random Selection")
    if not win:
        raise RuntimeError("%s: dialog not found" % name)
    page.screenshot(path=str(OUT / ("%s_%s_dialog.png" % (SLUG, name))),
                    clip={"x": win["x"], "y": win["y"], "width": win["w"], "height": win["h"]})
    click_title(page, "Preview")
    vals = None
    for _ in range(20):
        page.wait_for_timeout(1000)
        g = page.evaluate(GRID_JS)
        if g and len(g["vals"]) == N:
            vals = [int(float(v)) for v in g["vals"]]
            break
    if not vals:
        raise RuntimeError("%s: no 10-row output" % name)
    if not all(LO <= v <= HI for v in vals):
        raise RuntimeError("%s: values outside 1..325: %s" % (name, vals))
    if replace == "FALSE" and len(set(vals)) != N:
        raise RuntimeError("%s: Without gave a repeat: %s" % (name, vals))
    r = g["rect"]
    page.mouse.move(4, 4)
    # Like the Excel picture (author, 2026-10-29): the report toolbar (Sample, Statistic,
    # Preview, Save As) above the grid, wide and short, ending at row 10. The first crop
    # was the one column alone, 120 px wide, which read as a sliver.
    top = max(0, r["y"] - 40)
    page.screenshot(path=str(OUT / ("%s_%s_output.png" % (SLUG, name))),
                    clip={"x": r["x"], "y": top, "width": min(r["w"], 760),
                          "height": (r["y"] - top) + 246})
    return vals, seed


def main():
    OUT.mkdir(exist_ok=True)
    log, bad = [], 0
    with sync_playwright() as p:
        ctx, page = attach_or_open(p)
        ready(page)
        if not have_dataset(page):
            print("making %s (Create New Dataset, paste 1..325, Save As)" % DS)
            make_dataset(page, ctx)
            if not have_dataset(page):
                raise SystemExit("%s was not saved" % DS)
        for name, rep in (("m1", "NULL"), ("m2", "FALSE")):
            try:
                vals, seed = run(page, name, rep)
                log.append(dict(slug=SLUG, method=name, ok=True, ids=vals, seed=seed))
                print("%s OK seed %s ids %s" % (name, seed, vals))
            except Exception as e:
                bad += 1
                log.append(dict(slug=SLUG, method=name, ok=False, error=str(e)[:300]))
                print("%s FAILED (picture NOT kept): %s" % (name, e))
        if ctx:
            ctx.close()
    LOG.write_text(json.dumps(log, indent=1), encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
