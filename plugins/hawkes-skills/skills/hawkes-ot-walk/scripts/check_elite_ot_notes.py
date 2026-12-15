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

Exit code 1 when any rule fails.
"""
import argparse, glob, os, re, sys, collections

OT = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies"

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
    # E2b method titles must be headings
    n = len(re.findall(r'<p class="mhdr"', raw))
    if n:
        out.append(('E2b', 'jmp', '%d method title(s) are <p class="mhdr">, not headings' % n))
    # E11 panel title is a heading
    for m in re.finditer(r'<(\w+) class="badge"', raw):
        if not re.match(r'h[1-6]$', m.group(1)):
            out.append(('E11', '', 'panel title is <%s>, not a heading' % m.group(1)))
    # E5 OK / finishing buttons in key boxes
    for m in re.finditer(r'<b>(OK|Calculate|Create Distribution|Preview)</b>', raw):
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
    # E14 Greek letters marked as math
    for pid, pan in panels(vis):
        body = re.sub(r'<var\b.*?</var>', ' ', pan, flags=re.S)
        body = re.sub(r'(alt|aria-label|title|data-[a-z-]+)="[^"]*"', '', body)
        t = text_of(body)
        for m in re.finditer(r'&(mu|sigma);|[μσ]', t):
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
        a = m.group(1).strip().lower().rstrip('.')
        if a in GENERIC_ALTS or (a and not re.search(r'\d', a) and len(a) < 40):
            out.append(('E18', '', 'generic alt: "%s"' % m.group(1)[:60]))
    # E10 math in sentences: P(...) written as plain text in a lead or step
    for pid, pan in panels(vis):
        body = re.sub(r'<kbd\b.*?</kbd>', ' ', pan, flags=re.S)
        body = re.sub(r'<b><span aria-hidden="true">.*?</b>', ' ', body, flags=re.S)  # UI labels with a twin
        body = re.sub(r'(alt|aria-label|title|data-[a-z-]+)="[^"]*"', '', body)
        t = text_of(body)
        for m in re.finditer(r'\bP\s*\(\s*[^)]{0,40}\)', t):
            out.append(('E10', pid, 'plain-text math: %s' % m.group(0)))
    # E10b hidden page title: symbols a screen reader may not say
    h = re.search(r'<h4 class="sr-only"[^>]*>(.*?)</h4>', raw, flags=re.S)
    if h and re.search(r'&lt;|&gt;|&le;|&ge;|&asymp;|[<>≤≥≈]|\bP\(', h.group(1)):
        out.append(('E10b', '', 'hidden title has symbols, not words: %s' % text_of(h.group(1))[-60:]))
    return out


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
    ap.add_argument('--out')
    a = ap.parse_args()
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
        for ex, tool, d in rows[:40]:
            lines.append('  %s %s %s' % (ex, tool, d))
        if len(rows) > 40:
            lines.append('  ... %d more' % (len(rows) - 40))
    if not by_rule:
        lines.append('all rules pass')
    txt = '\n'.join(lines)
    if a.out:
        open(a.out, 'w', encoding='utf-8').write(txt + '\n')
    print(txt)
    sys.exit(1 if by_rule else 0)


if __name__ == '__main__':
    main()
