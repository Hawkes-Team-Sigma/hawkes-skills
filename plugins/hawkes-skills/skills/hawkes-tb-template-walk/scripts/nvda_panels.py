"""NVDA on EVERY panel of a tech block, with keyboard only (2026-12-14, after the walk missed the Tab gap).
For each tool, in order: arrow to it (NVDA says the tool), press Tab and keep tabbing through the panel's stops
(focus mode: what a keyboard + screen reader user hears), then Escape and read down from the chooser in browse
mode until the panel ends. Marks in marks_q<N>.txt; merge with nvda_merge.py, then judge with
nvda_judge.py (fixed rules, no judging by ear).
Usage (from the run folder): python nvda_panels.py <template>.html <question index> [downs per panel]
Needs the library server on 8807 and an idle screen (waits up to 5 min for 20 s idle)."""
import time, subprocess, pathlib, shutil, ctypes, datetime, sys
from pywinauto import keyboard
from playwright.sync_api import sync_playwright
HERE = pathlib.Path.cwd() / "nvda"; HERE.mkdir(exist_ok=True)
NVDA = r"C:\Users\hassaf\Downloads\NVDA\nvda.exe"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRC_INI = pathlib.Path(__file__).parent / "nvda.ini"
PAGE, QI = sys.argv[1], sys.argv[2]
DOWNS = int(sys.argv[3]) if len(sys.argv) > 3 else 22
URL = "http://127.0.0.1:8807/q/" + PAGE
stem = PAGE.replace(".html", "")
CFG = HERE / "nvcfg"; PROF = HERE / "chromeprof"
LOG = HERE / f"{stem}_q{QI}.log"; MARKS = HERE / f"{stem}_marks_q{QI}.txt"
u32 = ctypes.windll.user32
cur = {"t": ""}
if not CFG.exists():
    CFG.mkdir(parents=True); shutil.copy(SRC_INI, CFG / "nvda.ini")

def fg_title():
    h = u32.GetForegroundWindow(); n = u32.GetWindowTextLengthW(h)
    b = ctypes.create_unicode_buffer(n + 1); u32.GetWindowTextW(h, b, n + 1); return b.value

def mark(m):
    t = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    MARKS.open("a", encoding="utf-8").write(f"{t}\t{m}\n"); print(t, m, flush=True)

def front(title):
    cur["t"] = title
    try:
        from pywinauto import Desktop
        Desktop(backend="uia").window(title_re=".*" + title + ".*").set_focus()
    except Exception as e:
        mark(f"set_focus failed {e}")
    time.sleep(2)

def key(k, wait=1.6):
    t = fg_title()
    if cur["t"] not in t:
        front(cur["t"]); t = fg_title()
    if cur["t"] not in t:
        mark(f"ABORT foreground is {t!r}"); raise SystemExit(2)
    keyboard.send_keys(k); time.sleep(wait)

class LII(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
def idle_s():
    l = LII(); l.cbSize = ctypes.sizeof(LII); u32.GetLastInputInfo(ctypes.byref(l))
    return (ctypes.windll.kernel32.GetTickCount() - l.dwTime) / 1000
t0 = time.time()
while idle_s() < 20:
    if time.time() - t0 > 300: print("screen never idle 20 s; stopped"); raise SystemExit(3)
    time.sleep(2)

for f in (LOG, MARKS):
    if f.exists(): f.unlink()
nv = subprocess.Popen([NVDA, "-c", str(CFG), "--log-level=12", f"--log-file={LOG}"])
time.sleep(8)
shutil.rmtree(PROF, ignore_errors=True)
ch = subprocess.Popen([CHROME, f"--user-data-dir={PROF}", "--remote-debugging-port=9343", "--no-first-run",
                       "--no-default-browser-check", "--new-window", "--window-size=1100,1000", URL])
time.sleep(6)
A = """() => { const a = document.activeElement; const w = document.querySelector('#ex [class^="qbx-w-"]');
  return {tag: a.tagName, id: a.id, inBlock: !!(w && w.contains(a)), what: (a.getAttribute('aria-label') || a.textContent || '').replace(/\\s+/g,' ').trim().slice(0,50)}; }"""
try:
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9343")
        pg = b.contexts[0].pages[0]
        pg.wait_for_timeout(3000)
        pg.select_option("#pick", QI); pg.wait_for_timeout(3000)
        front(pg.title())
        tools = pg.eval_on_selector_all("#ex [class^='qbx-w-'] input[type=radio]",
            "r => r.map(x => (document.querySelector(`label[for='${x.id}']`)||{}).textContent.trim())")
        pg.evaluate("() => document.getElementById('pick').focus()"); time.sleep(3)
        mark("TAB from the question picker onto the chooser (focus mode)")
        key("{TAB}", 3)
        mark("ARROW test: Right then Left on the chooser (real keys, expect the next tool, then back)")
        key("{RIGHT}", 3); mark("ARROWED_TO " + pg.evaluate("() => (document.querySelector(`label[for='${document.activeElement.id}']`)||{}).textContent||''"))
        key("{LEFT}", 3); mark("ARROWED_TO " + pg.evaluate("() => (document.querySelector(`label[for='${document.activeElement.id}']`)||{}).textContent||''"))
        for i, tool in enumerate(tools):
            if i > 0:
                # after a browse-mode read-down NVDA's arrows move the reading cursor, not the radio, so the tool
                # is chosen by the page (as a click) and focus put on it; what is judged is what Tab does next
                mark(f"CHOOSE {tool} (by script)")
                pg.evaluate("i => { const r = document.querySelectorAll('#ex [class^=\"qbx-w-\"] input[type=radio]')[i]; r.checked = true; r.dispatchEvent(new Event('change', {bubbles: true})); r.focus(); }", i)
                time.sleep(3)
            if pg.evaluate("() => (document.querySelector(`label[for='${document.activeElement.id}']`)||{}).textContent||''").strip() != tool:
                mark(f"ABORT focus is not on {tool}"); raise SystemExit(4)
            rid = pg.evaluate("() => document.activeElement.id")
            mark(f"TABS in the {tool} panel (focus mode)")
            n_in = 0
            for _ in range(12):
                key("{TAB}", 2.6); a = pg.evaluate(A)
                if not a["inBlock"]:
                    mark(f"LEFT the block ({a['tag']}); Shift+Tab back"); key("+{TAB}", 2.0); break
                n_in += 1; mark(f"FOCUS {a['tag']} {a['what']}")
            # back to the chooser by Shift+Tab, so the browser keeps focus in the page
            for _ in range(n_in + 1):
                if pg.evaluate("() => document.activeElement.id") == rid: break
                key("+{TAB}", 1.2)
            if pg.evaluate("() => document.activeElement.id") != rid:
                mark("ABORT could not get back to the chooser by keys"); raise SystemExit(4)
            mark(f"BROWSE {tool}: from the chooser, read down x{DOWNS}")
            key("{ESC}", 1.5)
            for _ in range(DOWNS):
                key("{DOWN}", 1.9)
            mark(f"END {tool}")
            # NVDA browse cursor moved down; return focus to the chooser with Shift+Tab from the panel's first stop
            pg.evaluate("id => document.getElementById(id).focus()", rid); time.sleep(2)
            if pg.evaluate("() => document.activeElement.id") != rid:
                mark("ABORT focus not on the chooser after the read-down"); raise SystemExit(4)
        mark("END")
        b.close()
finally:
    try: ch.terminate()
    except Exception: pass
    subprocess.run([NVDA, "-q"]); time.sleep(3)
    print("done")
