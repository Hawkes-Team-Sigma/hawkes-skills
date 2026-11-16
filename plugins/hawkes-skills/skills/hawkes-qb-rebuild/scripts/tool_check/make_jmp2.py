"""JMP part 2: minimum sample sizes (the card's If condition, evaluated for n = 2..5000) and the Distribution
platform for every raw-data version. Saves after every item; errors are recorded, not fatal."""
import re, os
import panels as P

HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.environ.get('TOOL_CHECK_OUT') or os.getcwd()
OUT = os.path.join(OUTDIR, 'jmp_out2.txt').replace('\\', '/')
SAVE = 'Save Text File("%s", out);' % OUT
js = ['out = "";']
for name in P.TECH:
    q, S, panels = P.load(name)
    for (blk, tool), t in panels.items():
        if tool != 'jmp':
            continue
        if blk == 'tmss':
            f = re.search(r'⟦(Col Minimum[^⟧]*)⟧', t).group(1)
            for i in range(len(S)):
                g = re.sub(r'\{(\w+)\}', lambda m: P.val(S, i, m.group(1)), f)
                cond = g[len('Col Minimum(If('):-len(', :n, .))')].replace(':n', 'nn')
                js.append('Try(res = .; For(nn = 2, nn <= 5000, nn++, If(%s, res = nn; Break())); '
                          'out = out || "M|%s|%d|" || Char(res) || "\\!N";, out = out || "ERR|M|%s|%d|" || Char(exception_msg) || "\\!N");'
                          % (cond, P.label(name), i + 1, P.label(name), i + 1))
            js.append(SAVE)
        elif blk in ('t3sd', 'tsv') or 'red triangle' in t:
            dcol = None
            for (b2, t2), tt in panels.items():
                if t2 == 'xl' and b2 in ('t3sd', 'tsv'):
                    dcol = re.search(r'A1:A\s*⟦\d+⟧: ⟦\{(\w+)\}', tt).group(1)
            for i in range(len(S)):
                c = ''
                if 'Confidence Interval' in t:
                    c = P.val(S, i, re.search(r'Confidence Interval , then ⟦\{(\w+)\}', t).group(1))
                vals = ', '.join(x.strip() for x in P.val(S, i, dcol).split(','))
                opts = 'Customize Summary Statistics(Variance(1))' + (', Confidence Interval(%s)' % c if c else '')
                js.append('Try(dt = New Table("d", New Column("x", Numeric, Continuous, Set Values({%s}))); '
                          'dist = dt << Distribution(Y(:x), %s); rpt = Report(dist); '
                          't1 = rpt[Outline Box("Summary Statistics")] << Get Text; '
                          't2 = If(%s, rpt[Outline Box("Confidence Intervals")] << Get Text, ""); '
                          'out = out || "D|%s|%s|%d|" || Substitute(t1 || " #CI# " || t2, "\\!N", " ~ ", "\\!t", " ") || "\\!N"; '
                          'dist << Close Window; Close(dt, NoSave);, '
                          'out = out || "ERR|D|%s|%s|%d|" || Char(exception_msg) || "\\!N");'
                          % (vals, opts, '1' if c else '0', P.label(name), blk, i + 1, P.label(name), blk, i + 1))
                js.append(SAVE)
open(os.path.join(OUTDIR, 'run_jmp2.jsl'), 'w', encoding='utf-8').write('\n'.join(js))
print(len(js), 'lines')
