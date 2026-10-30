#!/usr/bin/env python3
r"""probe_spss_selectcases.py -- 1.3.3 (2026-10-29). Launch SPSS with IDs 1..325, then
step through Data > Select Cases one key at a time, saving a SCREEN grab after each so
the accelerators can be read off the rendered labels (skill rule: never guess them).

    python -u probe_spss_selectcases.py menu          # open the Data menu, grab it
    python -u probe_spss_selectcases.py keys "<keys>" # send keys to the front window, grab

Grabs go to .spss_sps/probe_sc_<n>.png. The first call launches SPSS; later calls reuse it.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spss_capture as sc            # noqa: E402
import spss_shots_capture as S       # noqa: E402
from spss_random_test_ch01 import SEED  # noqa: E402


_RECT = os.path.join(sc.SPS_DIR, "probe_sc_rect.txt")


def grab(tag):
    """Only the SPSS area: the Data Editor's rectangle, extended to the right and down so
    an open menu or dialog is included. Never the whole screen (other windows are private)."""
    from PIL import ImageGrab
    from pywinauto import Desktop
    p = os.path.join(sc.SPS_DIR, "probe_sc_%s.png" % tag)
    # The rectangle is measured BEFORE any menu opens (find_data_hwnd re-maximizes the
    # window, and that closes an open menu) and kept in a file for the later calls.
    l, t = [int(v) for v in open(_RECT).read().split()]
    ImageGrab.grab(bbox=(l, t, l + 1400, t + 1000), all_screens=True).save(p)
    print("grab", p)


def running():
    import subprocess
    out = subprocess.run('tasklist /FI "IMAGENAME eq stats.exe"', capture_output=True,
                         text=True, shell=True).stdout
    return "stats.exe" in out


def main():
    from pywinauto import Desktop
    from pywinauto.keyboard import send_keys
    os.makedirs(sc.SPS_DIR, exist_ok=True)
    desk = Desktop(backend="uia")
    if not running():
        seed = os.path.join(sc.SPS_DIR, "ch01_seed.sps")
        open(seed, "w").write(SEED)
        from pywinauto.application import Application
        Application(backend="uia").start('"%s" "%s"' % (sc.find_exe(None), seed), timeout=120)
        time.sleep(sc._launch_wait() + 4)
        sc.dismiss_stray_dialogs(desk)
        host = sc.find_win(desk, sc.HOST_RE, timeout=90)
        sc.run_syntax_paste(host, SEED)
        time.sleep(2)
    if sys.argv[1] == "menu":
        h = S.find_data_hwnd(desk)
        r = S._win_rect(h)
        open(_RECT, "w").write("%d %d" % (r.left, r.top))
        S.set_foreground(h)
        time.sleep(0.5)
        send_keys("%d", pause=0.2)
        time.sleep(0.6)
        grab("menu")
    else:
        send_keys(sys.argv[2], pause=0.25, with_spaces=True)
        time.sleep(1.5)
        grab(sys.argv[3] if len(sys.argv) > 3 else "keys")


if __name__ == "__main__":
    main()
