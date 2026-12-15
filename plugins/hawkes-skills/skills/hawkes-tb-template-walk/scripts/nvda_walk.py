"""NVDA ear test of a tech block as students see it (library q page), built from nv13.py (1.3 walk).
Checks: (1) Tab from the question picker: does Tab ever reach a tool tab? (2) browse-mode read down
through the block: are the tool names read, and as what (clickable? radio? plain text)? (3) the TI-84
panel read in full: numbers and math spoken right; (4) after switching to Excel by click, the Excel
panel read. Usage (from the run folder): python nvda_walk.py <template>.html [question index] [Tab count]
The Tab count is the number of Tab stops before focus leaves the page (FOCUS_NOW lines tell you); the run
stops tabbing when focus reaches the browser toolbar. Needs an idle screen (waits up to 5 min for 20 s idle)."""
import time, subprocess, pathlib, shutil, ctypes, datetime, sys
from pywinauto import keyboard
from playwright.sync_api import sync_playwright
HERE = pathlib.Path.cwd() / "nvda"; HERE.mkdir(exist_ok=True)   # run from the run folder
NVDA = r"C:\Users\hassaf\Downloads\NVDA\nvda.exe"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
SRC_INI = pathlib.Path(__file__).parent / "nvda.ini"   # silent synth, ClearSpeak math, no update prompts
PAGE = sys.argv[1]; QI = sys.argv[2] if len(sys.argv) > 2 else "0"
URL = "http://127.0.0.1:8807/q/" + PAGE
CFG = HERE / "nvcfg"; PROF = HERE / "chromeprof"; LOG = HERE / f"nvda_q{QI}.log"; MARKS = HERE / f"marks_q{QI}.txt"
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

def key(k):
    t = fg_title()
    if cur["t"] not in t:
        front(cur["t"]); t = fg_title()
    if cur["t"] not in t:
        mark(f"ABORT foreground is {t!r}"); raise SystemExit(2)
    keyboard.send_keys(k)

class LII(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]
def idle_s():
    l = LII(); l.cbSize = ctypes.sizeof(LII); u32.GetLastInputInfo(ctypes.byref(l))
    return (ctypes.windll.kernel32.GetTickCount() - l.dwTime) / 1000
t0 = time.time()
while idle_s() < 20:
    if time.time() - t0 > 300: print("screen never idle 20 s; stopped"); raise SystemExit(3)
    time.sleep(2)
print("idle", round(idle_s()), "s", flush=True)

for f in (LOG, MARKS):
    if f.exists(): f.unlink()
nv = subprocess.Popen([NVDA, "-c", str(CFG), "--log-level=12", f"--log-file={LOG}"])
time.sleep(8)
shutil.rmtree(PROF, ignore_errors=True)
ch = subprocess.Popen([CHROME, f"--user-data-dir={PROF}", "--remote-debugging-port=9342", "--no-first-run",
                       "--no-default-browser-check", "--new-window", "--window-size=1100,1000", URL])
time.sleep(6)

def active(pg):
    return pg.evaluate("() => { var a = document.activeElement; return a.tagName + ' ' + (a.id || '') + ' ' + (a.getAttribute('aria-label') || a.textContent || '').trim().slice(0, 60); }")

try:
    with sync_playwright() as p:
        b = p.chromium.connect_over_cdp("http://127.0.0.1:9342")
        pg = b.contexts[0].pages[0]
        pg.wait_for_timeout(3000)
        pg.select_option("#pick", QI); pg.wait_for_timeout(2500)
        T = pg.title() + " - Google Chrome"
        front(pg.title())
        pg.evaluate("() => document.getElementById('pick').focus()"); time.sleep(4)
        mark("TAB x6 from the question picker (expect a tool tab, its name and 'selected', to be reached)")
        NT = int(sys.argv[3]) if len(sys.argv) > 3 else 6
        for _ in range(NT):
            key("{TAB}"); time.sleep(3.5); mark("FOCUS_NOW " + active(pg))
            if active(pg).startswith("BODY"):
                mark("focus left the page (browser toolbar); Esc + Shift+Tab back"); key("{ESC}"); key("+{TAB}"); time.sleep(2); break
        mark("BROWSE start of block, read down x45 (expect each tool name read as a tab or radio, then the TI-84 steps)")
        pg.evaluate("() => { var e = document.querySelector('#ex [class^=qbx-w-]') || document.getElementById('ex'); e.setAttribute('tabindex','-1'); e.focus(); }")
        time.sleep(3)
        for i in range(45):
            key("{DOWN}"); time.sleep(2.6)
        # Each tool panel in turn (Hala 2026-12-14: the read-down above spends itself on the Table panel's rows, so the
        # TI-84 and SPSS steps were never heard): click the tool's label as a mouse user, read down from the block start.
        for tool, name in (("ti", "TI-84"), ("sp", "SPSS"), ("xl", "Excel")):
            mark("SWITCH click the %s tab label (mouse user), read down x25 from the block start" % name)
            pg.evaluate("(t) => { var l = document.querySelector('#ex label[class$=\"-' + t + '\"]'); if (l) l.click(); var e = document.querySelector('#ex [class^=qbx-w-]'); e.focus(); }", tool)
            time.sleep(3)
            for i in range(25):
                key("{DOWN}"); time.sleep(2.6)
        mark("END")
        b.close()
finally:
    try: ch.terminate()
    except Exception: pass
    subprocess.run([NVDA, "-q"]); time.sleep(3)
    print("done")
