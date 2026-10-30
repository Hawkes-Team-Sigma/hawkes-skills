#!/usr/bin/env python3
r"""
excel_random_ch01.py -- the two Excel pictures for Example 1.3.3 (a simple random
sample of 10 store IDs from 1 to 325). Author's decision, 2026-10-29:

  Method 1  =RANDBETWEEN(1,325) filled down. It samples WITH replacement, so the
            book's rule applies (the 1.3.3 Note for randInt): ignore a repeat and
            generate another number until there are 10 different IDs.
  Method 2  =TAKE(SORTBY(SEQUENCE(325),RANDARRAY(325)),10), WITHOUT replacement:
            the 325 IDs in random order, first 10 kept.

    python excel_random_ch01.py

Layout: A1 holds the heading "Store ID", the formula sits in A2. Method 1 fills
A2:A11 and, while column A holds fewer than 10 different IDs, fills one more row
(as the panel tells the student to). Each picture is checked before it is kept.
The IDs on each picture go to excel_random_ch01_log.json for its description.

WRITES excel_shots/ex_1_3_3.png (Method 1) and excel_shots/ex_1_3_3_m2.png (Method 2).
"""
import base64
import io
import json
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
_saved = sys.argv
sys.argv = [_saved[0], "--clean"]
import excel_func_shots as X        # noqa: E402  (window capture, Excel start)
sys.argv = _saved
import excel_clean_frame as ECF     # noqa: E402
import win32gui                     # noqa: E402

OUT_DIR = os.path.join(_HERE, "excel_shots")
LOG = os.path.join(_HERE, "excel_random_ch01_log.json")
LO, HI, N = 1, 325, 10
F1 = "=RANDBETWEEN(%d,%d)" % (LO, HI)
F2 = "=TAKE(SORTBY(SEQUENCE(%d),RANDARRAY(%d)),%d)" % (HI, HI, N)


def col_a(ws, first, last):
    return [int(ws.Cells(r, 1).Value) for r in range(first, last + 1)
            if ws.Cells(r, 1).Value is not None]


def shoot(xl, ws, hwnd, name, last_row, formula):
    ws.Range("A2").Select()
    xl.ActiveWindow.ScrollRow = 1
    xl.ActiveWindow.ScrollColumn = 1
    need = max(ECF.formula_width_pt(F1), ECF.formula_width_pt(F2))  # one width for both pictures
    xl.Width = max(560, need)
    ECF.fit_window(xl, ws, last_row, 1, min_width_pt=need)
    if xl.Width < need:
        xl.Width = need
    X.focus(hwnd)
    time.sleep(0.6)
    png = os.path.join(OUT_DIR, name + ".png")
    X.capture_window(hwnd, png)
    if ECF.cut_below_copilot(png, xl, ws, last_row) is False:
        os.remove(png)
        raise RuntimeError("%s: the Copilot button covers the cells" % name)
    with io.open(os.path.join(OUT_DIR, name + ".b64.txt"), "w") as f:
        f.write("data:image/png;base64," + base64.b64encode(open(png, "rb").read()).decode())
    print("captured", name)


def main():
    try:                                   # physical pixels, as excel_func_shots --clean
        X.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            X.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
    os.makedirs(OUT_DIR, exist_ok=True)
    xl = X._start_excel()
    xl.Visible = True
    xl.DisplayFormulaBar = True
    xl.WindowState = -4143
    xl.Top, xl.Left, xl.Width, xl.Height = 0, 0, 560, 480
    wb = xl.Workbooks.Add()
    hwnd = win32gui.FindWindow("XLMAIN", None)
    ECF.tidy(xl)
    log = []
    try:
        ws = wb.Worksheets(1)
        ws.Columns("A").ColumnWidth = 12

        # Method 1: RANDBETWEEN filled down; one more row while a repeat leaves < 10.
        ws.Range("A1").Value = "Store ID"
        ws.Range("A1").Font.Bold = True
        last = 1 + N
        ws.Range("A2:A%d" % last).Formula = F1
        xl.Calculate()
        while len(set(col_a(ws, 2, last))) < N:
            last += 1
            ws.Range("A2:A%d" % last).Formula = F1   # the fill handle: Excel recalculates
            xl.Calculate()
            if last > 40:
                raise RuntimeError("Method 1: no 10 different IDs in 40 rows")
        ids1 = col_a(ws, 2, last)
        assert all(LO <= x <= HI for x in ids1)
        print("Method 1 rows A2:A%d -> %s" % (last, ids1))
        shoot(xl, ws, hwnd, "ex_1_3_3", last, F1)
        log.append(dict(slug="ex_1_3_3", method=1, ok=True, ids=ids1, rows=last - 1))

        # Method 2: one formula, spills A2:A11, no repeats.
        ws.Range("A2:A60").ClearContents()
        ws.Range("A2").Formula2 = F2
        xl.Calculate()
        ids2 = col_a(ws, 2, 1 + N)
        spill_end = ws.Cells(2 + N, 1).Value
        ok = (len(ids2) == N and len(set(ids2)) == N and spill_end is None
              and all(LO <= x <= HI for x in ids2))
        print("Method 2 A2:A%d -> %s %s" % (1 + N, ids2, "OK" if ok else "NOT OK"))
        if not ok:
            raise RuntimeError("Method 2 did not spill 10 different IDs")
        shoot(xl, ws, hwnd, "ex_1_3_3_m2", 1 + N, F2)
        log.append(dict(slug="ex_1_3_3", method=2, ok=True, ids=ids2))
    finally:
        ECF.restore(xl)
        wb.Close(SaveChanges=False)
        xl.Quit()
    io.open(LOG, "w", encoding="utf-8").write(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
