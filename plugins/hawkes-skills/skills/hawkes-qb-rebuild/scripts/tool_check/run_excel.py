"""Excel check: type each card's inputs and formulas, version by version, in real Excel (hidden, via COM),
and compare what the cell shows (.Text, default column width) with the value the card stores for Excel."""
import re, json, sys
import win32com.client as W
import panels as P

FORM = re.compile(r'⟦(=[^⟧]*)⟧')
INP = re.compile(r'in (B\d) type ⟦([^⟧]*)⟧')
DATA = re.compile(r'Type the data into cells A1:A\s*⟦(\d+)⟧: ⟦\{(\w+)\}⟧')
RES = re.compile(r'(?:≈|=|= ⟦|\(⟦|, ⟦)\{(\w+)\}')


def places(x):
    return len(x.split('.')[1]) if '.' in x else 0


def classify(shown, full, want):
    from decimal import Decimal as D, ROUND_HALF_UP as H
    if shown == want:
        return 'same'
    try:
        fv, wv = D(repr(float(full))), D(want)
    except Exception:
        return 'WRONG'
    q = lambda v, k: v.quantize(D(1).scaleb(-k), rounding=H)
    if places(want) < places(shown) and q(fv, places(want)) == wv:
        return 'rounded'          # the card gives the value rounded (an "approximately" line)
    if q(wv, places(shown)) == D(shown) or (D(shown) == wv):
        return 'narrow'           # the cell shows fewer digits than the card (column width / trailing zero)
    if places(want) > places(shown) and q(fv, places(want)) == wv:
        return 'narrow'
    return 'WRONG'


def sub(s, S, i):
    return re.sub(r'\{(\w+)\}', lambda m: P.val(S, i, m.group(1)), s)


try:
    xl = W.DispatchEx('Excel.Application')
except AttributeError:   # a damaged pywin32 type cache (gen_py, seen 2026-11-16): clear it and try once more
    import shutil, win32com
    shutil.rmtree(win32com.__gen_path__, ignore_errors=True)
    for m_ in [m_ for m_ in sys.modules if m_.startswith('win32com.gen_py.')]:
        del sys.modules[m_]
    xl = W.dynamic.Dispatch(W.pythoncom.CoCreateInstance(W.pythoncom.MakeIID('{00024500-0000-0000-C000-000000000046}'), None,
                            W.pythoncom.CLSCTX_LOCAL_SERVER, W.pythoncom.IID_IDispatch))
xl.Visible = False
xl.DisplayAlerts = False
xl.ScreenUpdating = False
wb = xl.Workbooks.Add()
ws = wb.Worksheets(1)
print('Excel', xl.Version)
report = {}
try:
    for name in P.TECH:
        q, S, panels = P.load(name)
        sol = q['steps'][0]['solution']
        lo = re.search(r'\[(\w+)\]$', [x for x in q['steps'][0]['answers'] if x.get('isCorrect')][0]['value']).group(1)
        hi = P.colname(P.colidx(lo) + 1)
        tech = [lo, hi]
        dp = int(q['steps'][0]['metadata'].get('DecimalAccuracy', 0))
        for (blk, tool), t in panels.items():
            if tool != 'xl':
                continue
            resline = t[t.rfind('Result'):]
            cols = RES.findall(resline)
            forms = FORM.findall(t)
            inputs = INP.findall(t)
            data = DATA.search(t)
            if not inputs and not data:
                forms = [f for f in forms if '{' in f]
            else:
                forms = [f for f in forms if '{' not in f]
            if len(forms) != len(cols):
                print('  SKIP', name, blk, 'formulas', forms, 'cols', cols)
                continue
            bad, n, kinds = [], 0, {}
            for i in range(len(S)):
                ws.Cells.Clear()
                if data:
                    vals = [v.strip() for v in P.val(S, i, data.group(2)).split(',')]
                    for r, v in enumerate(vals):
                        ws.Cells(r + 1, 1).Value = float(v)
                for cell, v in inputs:
                    ws.Range(cell).Value = float(sub(v, S, i))
                for f, c in zip(forms, cols):
                    target = 'B4' if inputs and 'B4' not in f else 'D1'
                    if inputs and not data and 'B3' in t and 'Click B3' in t:
                        target = 'B3'
                    ws.Range(target).Formula2 = sub(f, S, i)
                    shown = ws.Range(target).Text.strip()
                    full = ws.Range(target).Value
                    want = P.val(S, i, c).strip()
                    n += 1
                    kind = classify(shown, full, want)
                    kinds[kind] = kinds.get(kind, 0) + 1
                    if kind not in ('same', 'rounded'):
                        bad.append((i + 1, c, shown, want, kind))
                    if tech and blk in ('tvi', 'tsdi') and len(forms) == 2:
                        from decimal import Decimal as D, ROUND_HALF_UP as H
                        key = P.val(S, i, tech[forms.index(f)])
                        got = str(D(shown).quantize(D(1).scaleb(-dp), rounding=H))
                        kinds['keychecked'] = kinds.get('keychecked', 0) + 1
                        if D(got) != D(key):
                            bad.append((i + 1, 'KEY', shown, key, 'WRONG'))
                            kinds['KEY'] = kinds.get('KEY', 0) + 1
            report['%s %s' % (P.label(name), blk)] = dict(checked=n, kinds=kinds, mismatches=bad)
            print('%-7s %-5s %3d values' % (P.label(name), blk, n), kinds, [b for b in bad if b[4] == 'WRONG'][:4] or bad[:2])
finally:
    wb.Close(False)
    xl.Quit()
json.dump(report, open('excel_report.json', 'w'), indent=1)
