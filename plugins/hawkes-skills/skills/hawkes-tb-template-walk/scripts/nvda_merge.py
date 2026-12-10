import re, pathlib, sys
"""python nvda_merge.py marks_q<N>.txt nvda_q<N>.log heard_q<N>.txt (from the run folder): what NVDA said, between the walk marks."""
H = pathlib.Path.cwd() / "nvda"
ev = []
for l in H.joinpath(sys.argv[1] if len(sys.argv)>1 else 'marks.txt').read_text(encoding='utf-8', errors='replace').splitlines():
    m = re.match(r'(\d\d):(\d\d):(\d\d\.\d+)\s+(.*)', l)
    if m:
        ev.append((int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), '>>> ' + m[4]))
ts = None
for l in H.joinpath(sys.argv[2] if len(sys.argv)>2 else 'nvda.log').read_text(encoding='utf-8', errors='replace').splitlines():
    m = re.search(r'\((\d\d):(\d\d):(\d\d\.\d+)\)', l)
    if m:
        ts = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    if l.startswith('Speaking') and ts is not None:
        s = [a or b for a, b in re.findall(r"""'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)\"""", l)]
        ev.append((ts, '   ' + ' | '.join(x for x in s if x != 'en')))
ev.sort(key=lambda e: e[0])
start = next(t for t, x in ev if x.startswith('>>>'))
H.joinpath(sys.argv[3] if len(sys.argv)>3 else 'heard.txt').write_text('\n'.join(x for t, x in ev if t >= start - 1), encoding='utf-8')
