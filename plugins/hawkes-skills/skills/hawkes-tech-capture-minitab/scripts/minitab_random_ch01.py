#!/usr/bin/env python3
r"""
minitab_random_ch01.py -- Minitab web pictures for Example 1.3.3 (10 store IDs from 1
to 325), two methods (author, 2026-10-29):

  Method 1  Calc > Random Data..., Distribution Integer. WITH replacement: if an ID
            repeats, generate one more number into the next empty column until there
            are 10 different IDs (the book's rule from the 1.3.3 Note).
  Method 2  Calc > Make Patterned Data > Simple Set of Numbers (C1 = 1..325), then
            Calc > Sample From Columns with Sample with replacement UNCHECKED.

    python -u minitab_random_ch01.py [--headed]

MINITAB WEB, PROBED 2026-10-29 (probe_minitab_random.py -> minitab_random_map.txt):
  * Sample From Columns... is ON THE CALC MENU itself in the web app, not under
    Random Data as the desktop help files it. Random Data... is ONE dialog with a
    Distribution list (26 entries, Integer among them).
  * Random Data ids: #number-rows-to-generate, #store-in-columns (textarea),
    #form-view (Distribution), #minimum-value, #maximum-value.
  * Sample From Columns ids: #number-of-rows-to-sample, #from-columns (textarea),
    #store-samples-in (textarea), #sample-with-replacement (checkbox).
  * Simple Set of Numbers ids: #store-in, #from-first, #to-last, #in-steps,
    #list-each, #list-sequence.

Every picture is checked before it is kept: the dialog fields are read back, and
the worksheet must hold whole numbers from 1 to 325 (Method 2: 10 different ones).

WRITES minitab_shots/ex_1_3_3_m1_dialog.png, _m1_output.png, _m2_dialog.png,
_m2_output.png, and minitab_random_ch01_log.json (the IDs each output shows).
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import minitab_capture as MC          # noqa: E402
import minitab_graph_capture as MG    # noqa: E402
import minitab_desc_capture as MD     # noqa: E402

OUT_DIR = os.path.join(HERE, "minitab_shots")
LOG = os.path.join(HERE, "minitab_random_ch01_log.json")
SLUG, LO, HI, N = "ex_1_3_3", 1, 325, 10


def dlg(page):
    return page.frame_locator('iframe[src*="mssdialogs"]')


def put(page, sel, value):
    """Real keystrokes (Minitab registers typed values only), then read it back."""
    box = dlg(page).locator(sel)
    box.click()
    box.fill("")
    box.press_sequentially(str(value))
    got = box.input_value().strip()
    if got != str(value):
        raise RuntimeError("%s holds %r, expected %r" % (sel, got, value))


def ints(texts):
    out = []
    for t in texts:
        t = t.replace(",", "").strip()
        if t:
            out.append(int(float(t)))
    return out


def ok(page):
    dlg(page).locator("#ok-button").click()
    page.wait_for_timeout(2500)


def random_integer(page, rows, col):
    MG.open_menu_path(page, "Calc", ["Random Data"])
    page.wait_for_timeout(1200)
    dlg(page).locator("#form-view").select_option(label="Integer")
    page.wait_for_timeout(600)
    put(page, "#number-rows-to-generate", rows)
    put(page, "#store-in-columns", col)
    put(page, "#minimum-value", LO)
    put(page, "#maximum-value", HI)


def sheet_shot(page):
    """The worksheet the way the Excel picture shows a sheet (author, 2026-10-29): the
    "Worksheet 1" tab, column heads C1 to C11 and rows 1 to 10, about 1134 x 417 -- wide
    and short, so every tool's picture has a similar shape. minitab_desc_capture's
    worksheet_shot crops to the USED cells only, which left a narrow strip of one column."""
    from PIL import Image
    page.keyboard.press("Control+Home")
    page.mouse.move(4, 4)
    page.wait_for_timeout(500)
    box = page.locator("table.mtb-data-pane-table").first.bounding_box()
    vp = page.viewport_size or {"width": 1568, "height": 860}
    top = max(0, box["y"] - 44)                     # include the Worksheet 1 tab
    clip = {"x": box["x"], "y": top, "width": min(680, vp["width"] - box["x"]),   # C1-C6: text stays readable at 500px
            "height": min(404, vp["height"] - top)}   # ends at row 10
    raw = page.screenshot(clip=clip)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def method1(page):
    MC.open_analytics(page)
    try:
        random_integer(page, N, "C1")
        d = MC.dialog_shot(page)
        ok(page)
        ids = ints(MD.read_column(page, 0)[0])
        cols = [ids]
        # The book's rule: while fewer than 10 different IDs, generate one more
        # number into the next empty column.
        extra = 1
        while len(set(i for c in cols for i in c)) < N:
            if extra > 5:
                raise RuntimeError("no 10 different IDs after 5 extra numbers")
            col = "C%d" % (1 + extra)
            random_integer(page, 1, col)
            ok(page)
            cols.append(ints(MD.read_column(page, extra)[0]))
            extra += 1
        flat = [i for c in cols for i in c]
        if len(cols[0]) != N or not all(LO <= x <= HI for x in flat):
            raise RuntimeError("Method 1 worksheet holds %s" % cols)
        o = sheet_shot(page)
        return d, o, cols
    finally:
        MC.close_project(page)


def method2(page):
    MC.open_analytics(page)
    try:
        MG.open_menu_path(page, "Calc", ["Make Patterned Data", "Simple Set of Numbers"])
        page.wait_for_timeout(1200)
        put(page, "#store-in", "C1")
        put(page, "#from-first", LO)
        put(page, "#to-last", HI)
        put(page, "#in-steps", 1)
        ok(page)
        first = ints(MD.read_column(page, 0)[0])
        if first[:5] != [1, 2, 3, 4, 5]:
            raise RuntimeError("C1 should start 1, 2, 3, 4, 5 and holds %s" % first[:5])
        MG.open_menu_path(page, "Calc", ["Sample From Columns"])
        page.wait_for_timeout(1200)
        put(page, "#number-of-rows-to-sample", N)
        put(page, "#from-columns", "C1")
        put(page, "#store-samples-in", "C2")
        box = dlg(page).locator("#sample-with-replacement")
        if box.is_checked():
            box.uncheck()
        if box.is_checked():
            raise RuntimeError("Sample with replacement is still checked")
        d = MC.dialog_shot(page)
        ok(page)
        ids = ints(MD.read_column(page, 1)[0])
        if len(ids) != N or len(set(ids)) != N or not all(LO <= x <= HI for x in ids):
            raise RuntimeError("C2 should hold 10 different IDs and holds %s" % ids)
        o = sheet_shot(page)
        return d, o, ids
    finally:
        MC.close_project(page)


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT_DIR, exist_ok=True)
    log, bad = [], 0
    with sync_playwright() as p:
        ctx = MC._ctx(p, headed="--headed" in sys.argv)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for name, fn in (("m1", method1), ("m2", method2)):
            try:
                d, o, ids = fn(page)
                d.save(os.path.join(OUT_DIR, "%s_%s_dialog.png" % (SLUG, name)))
                o.save(os.path.join(OUT_DIR, "%s_%s_output.png" % (SLUG, name)))
                log.append(dict(slug=SLUG, method=name, ok=True, ids=ids))
                print("%s OK  dialog %s  output %s  ids %s" % (name, d.size, o.size, ids))
            except Exception as e:
                bad += 1
                log.append(dict(slug=SLUG, method=name, ok=False, error=str(e)[:300]))
                print("%s FAILED (picture NOT kept): %s" % (name, e))
        ctx.close()
    io.open(LOG, "w", encoding="utf-8").write(json.dumps(log, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
