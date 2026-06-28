#!/usr/bin/env python3
"""Regenerate a paired iteration .xlsx from a writer (Format B) JSON.

Reads variables[].set (the iteration source) and writes a human-readable table:
header = iter, A, B, C, ... ; one row per iteration. Giant SVG/HTML columns are
written as [svg] / [style] / [html] placeholders (matching the existing tables).

Usage:  python3 json_to_iteration.py question.json [out.xlsx]
If out is omitted, writes to the parallel 'iteration tables/...' path so it pairs
in the library automatically.
"""
import os, re, sys, json
import openpyxl

def L(i): return chr(65 + i)

def cell(v):
    if v is None: return ''
    s = str(v); t = s.lstrip()
    if t.startswith('<svg'):   return '[svg]'
    if t.startswith('<style'): return '[style]'
    if '<' in s and len(s) > 120: return '[html]'
    return v

def sheet_name(name):
    m = re.search(r'(?:CQ|RD|TB|PR|CB|QB)\w*', name or '')
    nm = m.group(0) if m else (name or 'iter').split('.')[-1].strip()
    return re.sub(r'[\[\]:*?/\\]', '', nm)[:31] or 'iter'

def out_path(json_path):
    base = re.sub(r'(_writer)?\.json$', '', os.path.basename(json_path), flags=re.I)
    d = os.path.dirname(os.path.abspath(json_path)).replace(os.sep + 'json writer' + os.sep,
                                                            os.sep + 'iteration tables' + os.sep)
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, base + '_iterations.xlsx')

def build(json_path, out=None):
    d = json.load(open(json_path, encoding='utf-8'))
    if isinstance(d, list): d = d[0]
    vs = d.get('variables', [])
    if not vs: raise SystemExit('no variables[] in ' + json_path)
    multi = len(vs) > 1
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = sheet_name(d.get('name'))
    # header
    header = ['iter']
    for v in vs:
        ncol = max((len(r) for r in v.get('set', [])), default=0)
        for i in range(ncol):
            header.append((f"{v['name']}.{L(i)}" if multi else L(i)))
    ws.append(header)
    # rows
    nrows = max((len(v.get('set', [])) for v in vs), default=0)
    for ri in range(nrows):
        row = [ri]
        for v in vs:
            r = v['set'][ri] if ri < len(v.get('set', [])) else []
            row += [cell(c) for c in r]
        ws.append(row)
    out = out or out_path(json_path)
    wb.save(out)
    return out, nrows, header

if __name__ == '__main__':
    o, n, h = build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f'wrote {o}  ({n} iterations, {len(h)-1} columns)')
