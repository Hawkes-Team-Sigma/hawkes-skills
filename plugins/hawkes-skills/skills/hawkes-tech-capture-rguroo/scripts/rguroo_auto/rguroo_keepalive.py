#!/usr/bin/env python3
"""rguroo_keepalive.py -- open ONE headed Rguroo window and keep it open, with a
DevTools port (9333) other scripts attach to (connect_over_cdp). Rguroo's sign-in is a
session cookie, so a new browser per step means a new sign-in per step; this way the
user signs in once. Close the window (or kill this process) to end.

    python -u rguroo_keepalive.py
"""
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent

with sync_playwright() as p:
    ctx = p.chromium.launch_persistent_context(
        str(HERE / "rguroo_profile"), headless=False,
        viewport={"width": 1568, "height": 900}, args=["--remote-debugging-port=9333"])
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://app.rguroo.com")
    print("Rguroo window open on port 9333. Sign in there.", flush=True)
    try:
        while ctx.pages:
            time.sleep(2)
    except Exception:
        pass
