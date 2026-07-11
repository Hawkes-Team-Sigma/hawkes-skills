#!/usr/bin/env python3
"""Build a thread's dataset workbook (BEG_4e_THn_Dataset.xlsx) from a spec.

Spec-driven generalization of the TH1 builder: a Summary tab (thread name,
source, lesson->dataset map, key stats as live formulas) plus one tab per
dataset. Source values are blue; computed cells and stats are live formulas
(AVERAGE/STDEV — LibreOffice-safe). Every tab cites the source.

    python build_dataset_xlsx.py <workbook_spec.json> <out.xlsx>
    # then recalc with the xlsx skill's scripts/recalc.py

Spec schema: see references/known_good_thread/TH1.dataset.json for a worked
example. Tabs: {name,title,note, headers[], data[[...]], computed[{col,expr,fmt}],
stats[{label,col,expr,fmt}]}.  `expr` may use {r} (row) and {last} (last data row).
"""
import json, sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

NAVY, WHITE, BLUE, GREY = "1F4E78", "FFFFFF", "0000FF", "555555"
def F(**k): return Font(name="Arial", **k)
thin = Side(style="thin", color="BBBBBB"); BORD = Border(thin, thin, thin, thin)
def hdr(c): c.font = F(bold=True, color=WHITE, size=11); c.fill = PatternFill("solid", fgColor=NAVY); c.alignment = Alignment("center", "center", wrap_text=True); c.border = BORD

def build(spec, out):
    wb = openpyxl.Workbook()
    src = spec["source"] + (f"  {spec.get('url','')}" if spec.get("url") else "") + (f"  (accessed {spec['access']})" if spec.get("access") else "")

    # ---- Summary ----
    ws = wb.active; ws.title = "Summary"
    ws.column_dimensions["A"].width = 16
    for col, w in zip("BCDEF", [26, 22, 22, 14, 14]): ws.column_dimensions[col].width = w
    ws["A1"] = f"Thread {spec['thread']} — {spec['name']}  ·  Dataset"; ws["A1"].font = F(bold=True, color=NAVY, size=16)
    ws["A2"] = spec.get("field", ""); ws["A2"].font = F(italic=True, color=GREY, size=11)
    ws["A3"] = "Real data verified against the source below; carried through the whole thread."; ws["A3"].font = F(size=10, color=GREY); ws.merge_cells("A3:F3")
    r = 5; ws.cell(r, 1, "Lessons & the dataset each uses").font = F(bold=True, color=NAVY, size=12)
    r = 6
    for j, h in enumerate(["Section", "GAISE stage", "Lesson", "Dataset tab"]):
        hdr(ws.cell(r, 1 + j)); ws.cell(r, 1 + j, h)
    for i, row in enumerate(spec.get("lessonMap", [])):
        for j, v in enumerate(row): c = ws.cell(r + 1 + i, 1 + j, v); c.font = F(size=10); c.border = BORD
    sr = r + len(spec.get("lessonMap", [])) + 2
    ws.cell(sr, 1, "Key summary statistics").font = F(bold=True, color=NAVY, size=12)
    for i, st in enumerate(spec.get("summaryStats", [])):
        lab, expr, fmt = st
        c = ws.cell(sr + 1 + i, 1, lab); c.font = F(size=10, bold=True); c.border = BORD
        c = ws.cell(sr + 1 + i, 2, expr); c.font = F(size=10); c.border = BORD; c.number_format = fmt
    sc = sr + len(spec.get("summaryStats", [])) + 2
    ws.cell(sc, 1, "Source: " + src).font = F(size=9, italic=True, color=GREY); ws.merge_cells(start_row=sc, start_column=1, end_row=sc, end_column=6)

    # ---- data tabs ----
    for tab in spec["tabs"]:
        w = wb.create_sheet(tab["name"])
        heads = tab["headers"]; ncol = len(heads)
        w.column_dimensions["A"].width = 30
        for j in range(1, ncol): w.column_dimensions[chr(66 + j - 1)].width = 18
        w.cell(1, 1, tab["title"]).font = F(bold=True, color=NAVY, size=13)
        if tab.get("note"): c = w.cell(2, 1, tab["note"]); c.font = F(italic=True, size=10, color=GREY); w.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
        hr = 4
        for j, h in enumerate(heads): hdr(w.cell(hr, 1 + j)); w.cell(hr, 1 + j, h)
        data = tab["data"]; last = hr + len(data)
        for i, drow in enumerate(data):
            rr = hr + 1 + i
            for j, v in enumerate(drow):
                c = w.cell(rr, 1 + j, v); c.border = BORD
                c.font = F(size=10, color=(BLUE if (isinstance(v, (int, float)) and j >= tab.get("sourceFrom", 1)) else "000000"))
                if isinstance(v, (int, float)) and j >= tab.get("sourceFrom", 1): c.number_format = tab.get("numfmt", "0.0")
                if j == 0: c.alignment = Alignment(horizontal=tab.get("firstAlign", "left"))
            for comp in tab.get("computed", []):
                cc = w.cell(rr, 1 + comp["col"], comp["expr"].format(r=rr, last=last)); cc.font = F(size=10); cc.border = BORD; cc.number_format = comp.get("fmt", "0.0")
        for i, s in enumerate(tab.get("stats", [])):
            rr = last + 1 + i
            c = w.cell(rr, 1 + s["col"] - 1, s["label"]); c.font = F(size=10, bold=True); c.alignment = Alignment(horizontal="right"); c.border = BORD
            c = w.cell(rr, 1 + s["col"], s["expr"].format(last=last)); c.font = F(size=10, bold=True, color=NAVY); c.border = BORD; c.number_format = s.get("fmt", "0.00")
        w.cell(last + len(tab.get("stats", [])) + 2, 1, "Blue = source values. Black = formulas. Source: " + src).font = F(size=9, italic=True, color=GREY)

    for s in wb.worksheets: s.sheet_view.showGridLines = False
    wb.save(out)

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    build(json.load(open(sys.argv[1])), sys.argv[2]); print("built", sys.argv[2])
