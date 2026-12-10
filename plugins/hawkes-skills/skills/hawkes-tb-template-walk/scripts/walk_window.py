"""python walk_window.py  (run in the background; stop it when the walk is done)
ONE browser window for the sign-in tools (Minitab web + Rguroo), kept open with a debugging port
(9333) so the walk can drive it as a student. Clipboard access is granted, so Copy Data pastes work.
Hala signs in once per tab. Run in the background; stop it when the walk is done. Never reload it."""
import time
from playwright.sync_api import sync_playwright

PROFILE = r"C:\Users\hassaf\GitHub\beg-evaluation\BEG\BEG4\learn-screen\Other_Technologies\_build\.rguroo_profile"
with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        PROFILE, headless=False, viewport={"width": 1400, "height": 900},
        args=["--remote-debugging-port=9333"])
    for origin in ("https://app.minitab.com", "https://app.rguroo.com"):
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=origin)
    mt = ctx.pages[0] if ctx.pages else ctx.new_page()
    mt.goto("https://app.minitab.com", wait_until="domcontentloaded", timeout=120000)
    rg = ctx.new_page()
    rg.goto("https://app.rguroo.com", wait_until="domcontentloaded", timeout=120000)
    print("window open: tab 1 Minitab, tab 2 Rguroo", flush=True)
    while True:
        time.sleep(10)
        try:
            print("tabs:", [pg.url[:60] for pg in ctx.pages], flush=True)
        except Exception as e:
            print("err", str(e)[:120], flush=True); break
