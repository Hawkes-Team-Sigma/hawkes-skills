"""Elite's OT accessibility notes, kept as checks (Hala 2026-12-15).

Madhavi and Hiteesha reviewed Example_6.2.10a on 2026-09-29/30 (18 notes) and marked them
"verified and fixed" on 2026-10-01. A re-check on 2026-12-15 found two of them only half done
(JMP method titles not headings; math in sentences still plain text). Every note is now a rule
here, run on EVERY OT widget, so a walk sees a regression or a half-done fix.

Rule ids match references/ELITE_OT_NOTES.md.

    python check_elite_ot_notes.py                 # static rules, every widget
    python check_elite_ot_notes.py ch06 ch07       # some chapters
    python check_elite_ot_notes.py --live          # + keyboard / focus rules in headless Chromium
    python check_elite_ot_notes.py --out walk/checks/elite_notes.txt
    python check_elite_ot_notes.py --ff            # E5, E10, E18 on the Function Finder and INSTR pages

Exit code 1 when any rule fails.
"""
import argparse, glob, json, os, re, sys, collections

OT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"
STAT = os.path.normpath(os.path.join(OT, "..", "..", "..", "..", "stat-tools"))
FINDER = os.path.join(STAT, "BEG_Function_Finder.html")
INSTR_TOOL = {"Excel": "xl", "Desmos": "ds", "Minitab": "mt", "R": "r", "Rguroo": "rg", "SPSS": "sp",
              "JMP": "jmp", "Hawkes": "hk", "TI84": "ti"}

# E5 (OT walk 6.3 T4): only a finishing button the step clicks or presses. "the dialog's <b>Preview</b>"
# (a JMP pane name) and "Before Preview, click Details" are not hits.
# OT walk ch09 P7 / S32 (Hala 2026-12-21 "Yes, all as recommended"): JMP's "Update Results" is a finishing
# button too (12 ch09 panels, 3 Finder cards and 3 INSTR sections had <b>Update Results</b>).
E5_RX = re.compile(r'\b(?:[Cc]lick|[Pp]ress)\s+(?:the\s+)?<b>(OK|Calculate|Create Distribution|Preview|Update Results)</b>')
GREEK = re.compile(r'&(mu|sigma);|[\u03bc\u03c3]')

GENERIC_ALTS = {"excel screenshot", "minitab dialog", "minitab output", "r console", "spss data editor output",
                "jmp formula column", "screenshot", "picture", "image", "rguroo output", "rguroo dialog",
                "spss dialog", "jmp output", "hawkes screenshot"}


def strip_b64(s):
    return re.sub(r'data:[a-z/+]+;base64,[A-Za-z0-9+/=]+', '', s)


def visible(html):
    """Text a sighted student reads: no scripts, styles, MathML, sr-only twins, aria-hidden is KEPT
    (it is on screen), attributes dropped."""
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', html, flags=re.S)
    t = re.sub(r'<math\b.*?</math>', ' [MATH] ', t, flags=re.S)
    t = re.sub(r'<span class="sr-only">.*?</span>', ' ', t, flags=re.S)
    t = re.sub(r'<h4 class="sr-only".*?</h4>', ' ', t, flags=re.S)
    return t


def panels(html):
    return re.findall(r'id="otpan-([a-z]+)"(.*?)(?=id="otpan-|<details|$)', html, flags=re.S)


def panels_full(html):
    """(tool, chunk) for every tool panel, each running to the next panel or the Sources block.
    panels() stops at the first <details>, so a panel with a data block lost every step and Result
    after it: E14 saw 9 of the 18 plain-text sigma Results (OT walk 6.3 T4)."""
    starts = [(m.start(), m.group(1)) for m in re.finditer(r'id="otpan-([a-z]+)"', html)]
    q = html.find('<details class="qsrc"')
    out = []
    for i, (s, k) in enumerate(starts):
        e = starts[i + 1][0] if i + 1 < len(starts) else (q if q > s else len(html))
        out.append((k, html[s:e]))
    return out


def screen_label(m, t, tool):
    """E10: "Labels copied from a tool's screen and typed text stay as shown" (OT walk 6.3 T4,
    the 44 hits the 6.3 merger dropped)."""
    s = m.group(0)
    if tool == 'hk' and re.fullmatch(r'P\(\d[\d,]*, ?\d[\d,]*\)', s):
        return True          # Hawkes Permutations: the tool's own P(n, r) read, toggle and caption
    if s == 'P(Success)':
        return True          # JMP Distribution Calculator field
    if s == 'P(x)' and (t[:m.start()].endswith('into ') or t[m.end():].startswith(' in the Frequency')):
        return True          # the Hawkes P(x) list box and the Rguroo Frequency dropdown
    if tool == 'ds' and re.fullmatch(r'P \( [a-z] \)', s):
        return True          # Desmos F distribution template names, P(x) and P(c)
    return False


def e10_hits(chunk, tool):
    """Plain-text P(...) in a lead or step (chunk: visible() html of one panel or step)."""
    body = re.sub(r'<kbd\b.*?</kbd>', ' ', chunk, flags=re.S)
    body = re.sub(r'<b><span aria-hidden="true">.*?</b>', ' ', body, flags=re.S)  # UI labels with a twin
    body = re.sub(r'(alt|aria-label|title|data-[a-z-]+)="[^"]*"', '', body)
    t = text_of(body)
    # OT walk 6.4 T4: up to 200 characters inside (the 40 cap missed 4.6.2b's 46-character event).
    return ['plain-text math: %s' % m.group(0) for m in re.finditer(r'\bP\s*\(\s*[^)]{0,200}\)', t)
            if not screen_label(m, t, tool)]


def generic_alt(alt):
    a = alt.strip().lower().rstrip('.')
    return a in GENERIC_ALTS or (a and not re.search(r'\d', a) and len(a) < 40)


def ff_generic_alt(alt):
    """E18 on the Finder and INSTR: a short alt naming a small control picture ("Sort A to Z icon",
    "Details menu button") says what it shows; only the house generic list and other short alts count."""
    return generic_alt(alt) and not re.search(r'\b(icon|button|arrow|menu|window|tab)\b', alt, flags=re.I)


def text_of(chunk):
    t = re.sub(r'<[^>]+>', ' ', chunk)
    return re.sub(r'\s+', ' ', t)


def static_rules(f):
    raw = strip_b64(open(f, encoding='utf-8').read())
    out = []  # (rule, tool, detail)
    # E2a dashes around method titles spoken
    for m in re.finditer(r'(&mdash;&mdash;|——)', raw):
        before = raw[max(0, m.start() - 30):m.start()]
        if 'aria-hidden="true">' not in before:
            out.append(('E2a', '', 'decorative dashes not aria-hidden'))
    # E2b method titles must be headings. OT walk 6.3 T4: the tool is the panel the title sits in
    # (every row said jmp; 40 of the 144 titles are Excel, Rguroo, Minitab or R).
    for tool, chunk in panels_full(raw):
        n = len(re.findall(r'<p class="mhdr"', chunk))
        if n:
            out.append(('E2b', tool, '%d method title(s) are <p class="mhdr">, not headings' % n))
    # E11 panel title is a heading
    for m in re.finditer(r'<(\w+) class="badge"', raw):
        if not re.match(r'h[1-6]$', m.group(1)):
            out.append(('E11', '', 'panel title is <%s>, not a heading' % m.group(1)))
    # E5 OK / finishing buttons in key boxes (only where the step clicks or presses it)
    for m in E5_RX.finditer(raw):
        out.append(('E5', '', '<b>%s</b> should be a key box' % m.group(1)))
    vis = visible(raw)
    vtext = text_of(vis)
    # E6 "?s" wording
    for m in re.finditer(r'\?s\b|Change the \?', vtext):
        out.append(('E6', '', 'question-mark wording: ...%s...' % vtext[max(0, m.start() - 30):m.end() + 20]))
    # E6b typed text with ? , ( ) that has no spoken twin
    for m in re.finditer(r'<kbd class="kbd">([^<]*[?(),][^<]*)</kbd>', raw):
        if raw[max(0, m.start() - 40):m.start()].endswith('<span aria-hidden="true">'):
            continue  # twin sits beside the hidden key box
        out.append(('E6b', '', 'key box "%s" has no spoken twin' % m.group(1)[:50]))
    # E4 spaces inside parentheses of typed formulas
    for m in re.finditer(r'<kbd[^>]*>(?:<span[^>]*>)?([^<]*\(\s+[^<]*)<', raw):
        out.append(('E4', '', 'space inside parentheses: %s' % m.group(1)[:50]))
    # E8 copy button: short name, status message in the script
    for m in re.finditer(r'(<button[^>]*class="copybtn[^"]*"[^>]*>)([^<]{0,40})', raw):
        tag, shown = m.group(1), m.group(2).strip()
        lab = re.search(r'aria-label="([^"]*)"', tag)
        name = lab.group(1) if lab else shown   # no aria-label: the visible text is the name
        if not name.startswith('Copy') or len(name) > 45:
            out.append(('E8', '', 'copy button name: %s' % (name or 'none')))
    if 'class="copybtn' in raw and "aria-live" not in raw:
        out.append(('E8', '', 'copy button but no live status message'))
    # E12 video: description + pause
    if '<video' in raw:
        if 'aria-describedby' not in raw:
            out.append(('E12', 'ds', 'video has no description'))
        if "'Pause'" not in raw and '"Pause"' not in raw:
            out.append(('E12', 'ds', 'video has no Pause button'))
    # E14 Greek letters marked as math. OT walk 6.3 T4: typed text in a key box stays as typed
    # (9.1.1-9.1.3 type sigma1 in a formula, with a spoken twin); the whole panel is read (a Result
    # after a data block was missed); a Result line is one hit however many letters it has.
    for pid, pan in panels_full(vis):
        body = re.sub(r'<kbd\b.*?</kbd>', ' ', pan, flags=re.S)
        body = re.sub(r'<var\b.*?</var>', ' ', body, flags=re.S)
        body = re.sub(r'(alt|aria-label|title|data-[a-z-]+)="[^"]*"', '', body)
        res = list(re.finditer(r'<(?:span|p|div) class="result">.*?</span>', body, flags=re.S))
        for m in res:
            rt = text_of(m.group(0)).strip()
            if GREEK.search(rt):
                out.append(('E14', pid, 'Greek letter not in <var> in the Result: %s' % rt[:70]))
        for m in reversed(res):
            body = body[:m.start()] + ' ' + body[m.end():]
        t = text_of(body)
        for m in GREEK.finditer(t):
            out.append(('E14', pid, 'Greek letter not in <var>: ...%s...' % t[max(0, m.start() - 25):m.end() + 10]))
    # E1b SD abbreviation explained
    for pid, pan in panels(raw):
        for m in re.finditer(r'\bSD\b', text_of(re.sub(r'(alt|aria-label|title|data-[a-z-]+)="[^"]*"', '', pan))):
            pass
        for m in re.finditer(r'>SD\b', pan):
            if 'standard deviation' not in pan[m.start():m.start() + 300]:
                out.append(('E1b', pid, 'SD with no spoken "standard deviation"'))
    # E15 curly apostrophes on screen
    if re.search(r'’|&rsquo;', vtext):
        out.append(('E15', '', 'curly apostrophe on screen'))
    # E17 file-name captions
    for m in re.finditer(r'[A-Za-z0-9_.]+\.(png|jpg|gif|mp4)\b', vtext):
        out.append(('E17', '', 'file name on screen: %s' % m.group(0)))
    # E18 generic alts
    for m in re.finditer(r'<img\b[^>]*\balt="([^"]*)"', raw):
        if generic_alt(m.group(1)):
            out.append(('E18', '', 'generic alt: "%s"' % m.group(1)[:60]))
    # E10 math in sentences: P(...) written as plain text in a lead or step; screen labels stay
    for pid, pan in panels(vis):
        for d in e10_hits(pan, pid):
            out.append(('E10', pid, d))
    # E10b hidden page title: symbols a screen reader may not say. OT walk 6.3 T4: what is SAID is
    # read -- MathML or a span hidden with aria-hidden beside its sr-only twin is not said, and the
    # tags themselves ("<sub>", "<i>") are not symbols (9 false hits).
    h = re.search(r'<h4 class="sr-only"[^>]*>(.*?)</h4>', raw, flags=re.S)
    if h:
        said = re.sub(r'<math\b[^>]*aria-hidden=["\']true["\'][^>]*>.*?</math>(?=\s*<span class=["\']sr-only)',
                      ' ', h.group(1), flags=re.S)
        said = re.sub(r'<span aria-hidden=["\']true["\']>.*?</span>(?=\s*<span class=["\']sr-only)', ' ', said,
                      flags=re.S)
        said = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', said))
        if re.search(r'&lt;|&gt;|&le;|&ge;|&asymp;|[<>≤≥≈]|\bP\(', said):
            out.append(('E10b', '', 'hidden title has symbols, not words: %s' % said.strip()[-60:]))
    return out


def step_rules(h, tool):
    """E5 and E10 on one step's html (Finder card step or INSTR <li>)."""
    out = [('E5', '<b>%s</b> should be a key box' % m.group(1)) for m in E5_RX.finditer(h)]
    out += [('E10', d) for d in e10_hits(visible(re.sub(r'<img[^>]*>', ' ', h)), tool)]
    return out


def ff_rules():
    """OT walk 6.3 T4 (P6): E5, E10 and E18 on the Function Finder cards (STEPS: step text and alts)
    and the INSTR pages, whose copies of the steps lag the walked OT forms.
    Rows: (rule, where, detail)."""
    rows = []
    src = open(FINDER, encoding='utf-8').read()
    k = src.index('var STEPS = ') + len('var STEPS = ')
    steps, _ = json.JSONDecoder().raw_decode(src[k:])
    for tool, cards in steps.items():
        for card, v in cards.items():
            routes = [('', v)] if isinstance(v, list) else [(r, x) for r, x in v.items() if isinstance(x, list)]
            for route, lst in routes:
                for n, st in enumerate(lst, 1):
                    if not isinstance(st, dict):
                        continue
                    where = 'Finder %s [%s]%s step %d' % (tool, card, (' ' + route) if route else '', n)
                    rows += [(r, where, d) for r, d in step_rules(st.get('t') or '', tool)]
                    if st.get('img') and ff_generic_alt(st.get('alt') or ''):
                        rows.append(('E18', where, 'generic alt: "%s"' % (st.get('alt') or '')[:60]))
    for f in sorted(glob.glob(os.path.join(STAT, 'instructions', '*_Instructions.html'))):
        name = os.path.basename(f)[:-len('_Instructions.html')]
        tool = INSTR_TOOL.get(name, name.lower())
        s = strip_b64(open(f, encoding='utf-8').read())
        heads = [(m.start(), text_of(m.group(1)).strip()) for m in re.finditer(r'<h2\b[^>]*>(.*?)</h2>', s, flags=re.S)]
        for i, m in enumerate(re.finditer(r'<li\b[^>]*>(.*?)</li>', s, flags=re.S), 1):
            op = [h for at, h in heads if at < m.start()]
            where = 'INSTR %s [%s]' % (name, op[-1] if op else '?')
            rows += [(r, where, d) for r, d in step_rules(m.group(1), tool)]
            for a in re.findall(r'<img\b[^>]*\balt="([^"]*)"', m.group(1)):
                if ff_generic_alt(a):
                    rows.append(('E18', where, 'generic alt: "%s"' % a[:60]))
    return rows


# OT walk 6.4 F39: the console shows 40 hits per rule; --out gets every hit (the 6.3 --ff list stopped
# at '... 120 more', so the Finder and INSTR hits could not be read in full).
CAP, MORE = '\x00', '\x01'


def _emit(lines, out):
    if out:
        full = [l[1:] if l.startswith(CAP) else l for l in lines if not l.startswith(MORE)]
        open(out, 'w', encoding='utf-8').write('\n'.join(full) + '\n')
    print('\n'.join(l[1:] if l.startswith(MORE) else l for l in lines if not l.startswith(CAP)))


def ff_main(a):
    rows = ff_rules()
    by_rule = collections.defaultdict(list)
    for rule, where, d in rows:
        by_rule[rule].append((where, d))
    lines = ['Elite OT notes check, --ff: Function Finder cards + %d INSTR pages (E5, E10, E18)'
             % len(glob.glob(os.path.join(STAT, 'instructions', '*_Instructions.html')))]
    for rule in sorted(by_rule, key=lambda r: (len(r), r)):
        rr = by_rule[rule]
        lines.append('\n%s: %d hit(s) (Finder %d, INSTR %d)' % (rule, len(rr), sum(1 for w, _ in rr if w.startswith('Finder')),
                                                           sum(1 for w, _ in rr if w.startswith('INSTR'))))
        for k, (where, d) in enumerate(rr):
            lines.append((CAP if k >= 40 else '') + '  %s %s' % (where, d))
        if len(rr) > 40:
            lines.append(MORE + '  ... %d more (every hit is in --out)' % (len(rr) - 40))
    if not by_rule:
        lines.append('all rules pass')
    _emit(lines, a.out)
    sys.exit(1 if by_rule else 0)


LIVE_JS = r"""async () => {
  const q = s => [...document.querySelectorAll(s)];
  const R = {};
  const tabs = q('.bar [role=tab]');
  R.tabsRole = tabs.length > 0;
  R.viewTabs = q('.mttab').every(t => t.getAttribute('role') === 'tab' && t.id && t.getAttribute('aria-controls'));
  R.viewPanels = q('.mtview').every(v => v.getAttribute('role') === 'tabpanel' && v.getAttribute('aria-labelledby'));
  R.shotsInButtons = q('.shot img').every(i => i.closest('button'));
  return R; }"""


def live_rules(files):
    from playwright.sync_api import sync_playwright
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 740, 'height': 900})
        for f in files:
            out = []
            pg.goto('file:///' + f.replace('\\', '/'))
            pg.wait_for_timeout(700)
            r = pg.evaluate(LIVE_JS)
            if not r['viewTabs']: out.append(('E7', '', 'Dialog/Result toggles are not tabs with aria-controls'))
            if not r['viewPanels']: out.append(('E3', '', 'views are not tabpanels labelled by their toggle'))
            if not r['shotsInButtons']: out.append(('E13', '', 'a picture is not in a button (no Tab stop)'))
            first = pg.locator('.bar [role=tab]').first
            first.focus(); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(150)
            s = pg.evaluate("()=>{const a=document.activeElement;return [a.getAttribute('role'),a.getAttribute('aria-selected')]}")
            if s != ['tab', 'false']:
                out.append(('E16', '', 'arrow key selected the tab (want focus only): %s' % s))
            pg.keyboard.press('Enter'); pg.wait_for_timeout(250)
            if pg.evaluate("()=>document.activeElement.getAttribute('aria-selected')") != 'true':
                out.append(('E16', '', 'Enter did not select the tab'))
            pg.keyboard.press('Tab'); pg.wait_for_timeout(100)
            where = pg.evaluate("()=>{const a=document.activeElement;return (a.closest('.pan')?'panel':a.tagName)}")
            if where != 'panel':
                out.append(('E19', '', 'Tab after choosing a tool goes to %s, not the panel' % where))
            z = pg.locator('.pan[aria-hidden=false] .shot button.zoom').first
            if z.count():
                z.focus()
                pops = []
                try:
                    with pg.context.expect_page(timeout=2500) as pi:
                        pg.keyboard.press('Enter')
                    pops.append(pi.value)
                except Exception:
                    pg.wait_for_timeout(300)
                if pops:   # the normal route: the picture opens in a new tab
                    for np in pops: np.close()
                else:      # new tab blocked: the in-page view must take focus and give it back
                    inside = pg.evaluate("()=>!!document.activeElement.closest('[role=dialog]')")
                    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
                    back = pg.evaluate("()=>document.activeElement.tagName==='BUTTON' && !!document.activeElement.closest('.shot')")
                    if not inside: out.append(('E13', '', 'in-page view does not move focus into the dialog'))
                    if not back: out.append(('E13', '', 'Escape does not return focus to the picture'))
            res[f] = out
        b.close()
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('chapters', nargs='*')
    ap.add_argument('--live', action='store_true')
    ap.add_argument('--ff', action='store_true', help='E5, E10, E18 on the Function Finder and INSTR pages')
    ap.add_argument('--out')
    a = ap.parse_args()
    if a.ff:
        return ff_main(a)
    chs = a.chapters or sorted(os.path.basename(d) for d in glob.glob(os.path.join(OT, 'ch*')))
    files = sorted(f for c in chs for f in glob.glob(os.path.join(OT, c, 'Example_*_other_technologies_inline.html')))
    found = {f: static_rules(f) for f in files}
    if a.live:
        for f, extra in live_rules(files).items():
            found[f] += extra
    by_rule = collections.defaultdict(list)
    for f, items in found.items():
        for rule, tool, d in items:
            by_rule[rule].append((os.path.basename(f)[8:-31], tool, d))
    lines = ['Elite OT notes check: %d widgets%s' % (len(files), ' (static + live)' if a.live else ' (static)')]
    for rule in sorted(by_rule, key=lambda r: (len(r), r)):
        rows = by_rule[rule]
        wid = len({r[0] for r in rows})
        lines.append('\n%s: %d hit(s) in %d widget(s)' % (rule, len(rows), wid))
        for k, (ex, tool, d) in enumerate(rows):
            lines.append((CAP if k >= 40 else '') + '  %s %s %s' % (ex, tool, d))
        if len(rows) > 40:
            lines.append(MORE + '  ... %d more (every hit is in --out)' % (len(rows) - 40))
    if not by_rule:
        lines.append('all rules pass')
    _emit(lines, a.out)
    sys.exit(1 if by_rule else 0)


if __name__ == '__main__':
    main()
