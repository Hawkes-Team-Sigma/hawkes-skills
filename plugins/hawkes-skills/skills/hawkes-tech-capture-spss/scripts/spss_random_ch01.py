#!/usr/bin/env python3
r"""
spss_random_ch01.py -- SPSS pictures for Example 1.3.3 (10 store IDs from 1 to 325),
two methods (author, 2026-10-29). Desktop SPSS, pywinauto, keyboard accelerators only.

  Method 1  Transform > Compute Variable, Pick = TRUNC(RV.UNIFORM(1,326)), WITH
            replacement (IBM lists no random-integer function; TRUNC of a uniform on
            [1,326) gives each whole number 1..325 the same chance). Rows 1-10 are read.
  Method 2  Data > Select Cases > Random sample of cases > Sample... > Exactly 10 cases
            from the first 325 cases, output "Copy selected cases to a new dataset"
            named StoreSample. IBM: "Sampling is performed without replacement".

    python -u spss_random_ch01.py          (closes any running SPSS first)

ACCELERATORS, read off the rendered labels at 6x zoom on 2026-10-29
(probe_spss_selectcases.py; never guessed):
  Data menu Alt+D, Select Cases = S
  Select Cases:  Random sample of cases Alt+D | Sample... Alt+S |
                 Copy selected cases to a new dataset Alt+O | Dataset name: underlines
                 an "s" too, which clashes with Sample..., so it is reached with TAB
                 after Alt+O | OK = Enter (default button)
  Random Sample: Approximately Alt+A | Exactly Alt+E, then TAB to the count box,
                 TAB to the "from the first" box | Continue Alt+C
  Compute Variable: Alt+T, C to open; Alt+T Target, Alt+E Numeric Expression (rig's).

Select Cases keeps the file order, so StoreSample lists its 10 IDs smallest to largest.

WRITES spss_shots/ex_1_3_3_m1_dialog.png, _m1_output.png, _m2_sample.png,
_m2_dialog.png, _m2_output.png and spss_random_ch01_log.json.

OT WALK 1.3 (Hala "Yes, apply all", 2026-12-05): the driver follows the panel. No FORMATS
(F3.0) on StoreID or Pick (F16: no step sets the decimals); SET SEED=RANDOM after the data,
the syntax of the panel's set-up step Transform > Random Number Generators > Set Starting
Point > Random (D1 = E; every session otherwise starts at seed 2,000,000); Method 2 runs on
the same file, with no second data load (F14); the grid crop keeps the top rows (y = 0).
"""
import csv
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spss_capture as sc            # noqa: E402
import spss_shots_capture as S       # noqa: E402

OUT = os.path.join(HERE, "spss_shots")
LOG = os.path.join(HERE, "spss_random_ch01_log.json")
SLUG, LO, HI, N = "ex_1_3_3", 1, 325, 10
EXPR = "TRUNC(RV.UNIFORM(1,326))"
CSV1 = os.path.join(sc.SPS_DIR, "ch01_cap_m1.csv")
CSV2 = os.path.join(sc.SPS_DIR, "ch01_cap_m2.csv")

DATA = """NEW FILE.
INPUT PROGRAM.
LOOP #i = 1 TO 325.
COMPUTE StoreID = #i.
END CASE.
END LOOP.
END FILE.
END INPUT PROGRAM.
EXECUTE.
SET SEED=RANDOM.
"""


def keys(k, wait=1.0):
    from pywinauto.keyboard import send_keys
    send_keys(k, pause=0.25, with_spaces=True)
    time.sleep(wait)


def find_dialog(desk, pid, title, timeout=15):
    """A top-level SPSS window whose title is exactly `title` (by process id, as the rig's
    find_compute_dialog does: a title search alone once matched a browser tab)."""
    end = time.time() + timeout
    while time.time() < end:
        for w in desk.windows(title=title, top_level_only=False):
            try:
                if w.process_id() == pid:
                    return w
            except Exception:
                pass
        time.sleep(0.5)
    raise RuntimeError("no %r window" % title)


def shoot_window(w, path):
    img = S.trim_black(S.capture_printwindow(S.get_hwnd(w)))
    img.save(path)
    return img


def grid_crop(desk, path):
    """Data Editor rows 1-10 on the Data View tab, menus and toolbar above (y = 0)."""
    h = S.find_data_hwnd(desk)
    if not S.ensure_data_view(h):
        raise RuntimeError("Data View tab did not come to the front")
    # Park the mouse in the screen's far corner, or a toolbar tooltip lands in the picture.
    try:
        import ctypes
        u = ctypes.windll.user32
        u.SetCursorPos(u.GetSystemMetrics(0) - 2, u.GetSystemMetrics(1) - 2)
    except Exception:
        pass
    time.sleep(0.9)
    full = S.capture_printwindow(h)
    box = S.find_tab(full)
    if box is None or not S.tab_selected(full, box):
        full.save(path[:-4] + "_full.png")
        raise RuntimeError("frame is not on Data View")
    full = S.trim_black(full)
    full.save(path[:-4] + "_full.png")
    g = full.convert("L"); px = g.load(); w, hh = g.size
    xs = range(160, w - 10)
    top = None
    for y in range(60, min(hh, 400)):
        if sum(1 for x in xs if px[x, y] < 215) > 0.9 * len(xs):
            top = max(0, y - 75); break
    if top is None:
        img = S.output_crop(full)
    else:
        # Like the Excel picture (author, 2026-10-29): the Data Editor's menus and toolbar
        # above the grid, several columns wide, ending at row 10.
        img = full.crop((0, 0, min(full.width, 720), top + (S.OUTPUT_BOX[3] - S.OUTPUT_BOX[1]) + 48))   # 31: no title bar
    img.save(path)
    return img


def clear_launch_windows(desk, timeout=90):
    """Until the Syntax/Workbook window is up: cancel Error Reporting Service and Session
    Management (restore points) and close the Welcome window; all three block the run."""
    end = time.time() + timeout
    found_at = None
    while time.time() < end:
        sc.dismiss_stray_dialogs(desk)
        try:
            if list(desk.windows(title_re=sc.HOST_RE, top_level_only=True)):
                if found_at is None:
                    found_at = time.time()
                elif time.time() - found_at > 8:
                    return
        except Exception:
            pass
        time.sleep(1.5)


def load_data(desk, host, tries=3):
    """Paste and run the data syntax, then prove it ran: SPSS writes the 325 IDs to a CSV.
    When it did not (a launch window took the paste), clear the windows and paste again."""
    csv0 = os.path.join(sc.SPS_DIR, "ch01_cap_m0.csv")
    for t in range(tries):
        if os.path.exists(csv0):
            os.remove(csv0)
        sc.run_syntax_paste(host, DATA + "SAVE TRANSLATE OUTFILE='%s' /TYPE=CSV /FIELDNAMES /REPLACE.\n" % csv0)
        for _ in range(20):
            if os.path.exists(csv0):
                break
            time.sleep(1)
        time.sleep(0.8)
        if os.path.exists(csv0) and len(open(csv0).read().split()) == HI + 1:
            print("       data loaded (325 IDs)")
            return
        print("       data not loaded yet (try %d); clearing windows and pasting again" % (t + 1))
        clear_launch_windows(desk, timeout=20)
        host = sc.find_win(desk, sc.HOST_RE, timeout=30)
    raise RuntimeError("the 325 IDs did not load")


def read_csv(path, col):
    for _ in range(30):
        if os.path.exists(path):
            break
        time.sleep(1)
    time.sleep(0.8)
    return [int(float(r[col])) for r in csv.DictReader(open(path))]


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(sc.SPS_DIR, exist_ok=True)
    for f in (CSV1, CSV2):
        if os.path.exists(f):
            os.remove(f)
    seed = os.path.join(sc.SPS_DIR, "ch01_cap_seed.sps")
    open(seed, "w").write(DATA)
    from pywinauto.application import Application
    from pywinauto import Desktop
    desk = Desktop(backend="uia")
    sc.kill_all_spss()          # asks SPSS to exit first
    app = Application(backend="uia")
    app.start('"%s" "%s"' % (sc.find_exe(None), seed), timeout=120)
    pid = app.process
    time.sleep(sc._launch_wait() + 4)
    clear_launch_windows(desk)
    host = sc.find_win(desk, sc.HOST_RE, timeout=90)
    log, bad = [], 0

    # ---------------- Method 1: Compute Variable, with replacement
    try:
        load_data(desk, host)
        time.sleep(1.5)
        dlg = S.open_compute_dialog(desk, pid)
        S.fill_fields(S.get_hwnd(dlg), "Pick", EXPR)
        if not S.dialog_has_expression(S.get_hwnd(dlg)):
            raise RuntimeError("Compute dialog expression box is empty")
        shoot_window(dlg, os.path.join(OUT, SLUG + "_m1_dialog.png"))
        S.set_foreground(S.get_hwnd(dlg)); keys("{ESC}")
        sc.run_syntax_paste(host, "COMPUTE Pick = %s.\nEXECUTE.\n"
                            "SAVE TRANSLATE OUTFILE='%s' /TYPE=CSV /FIELDNAMES /REPLACE.\n"
                            % (EXPR, CSV1))
        picks = read_csv(CSV1, "Pick")
        first = picks[:N]
        if len(picks) != HI or not all(LO <= x <= HI for x in picks):
            raise RuntimeError("Pick column holds %d values, range %s..%s"
                               % (len(picks), min(picks), max(picks)))
        grid_crop(desk, os.path.join(OUT, SLUG + "_m1_output.png"))
        log.append(dict(slug=SLUG, method="m1", ok=True, ids=first,
                        repeats=N - len(set(first))))
        print("m1 OK rows 1-10 Pick %s" % first)
    except Exception as e:
        bad += 1
        log.append(dict(slug=SLUG, method="m1", ok=False, error=str(e)[:300]))
        print("m1 FAILED (pictures NOT kept): %s" % e)
        sc.dismiss_stray_dialogs(desk)

    # ---------------- Method 2: Select Cases, without replacement
    try:
        # OT walk 1.3 F14: Method 2 runs on the same file (the panel loads the IDs once)
        h = S.find_data_hwnd(desk)
        S.set_foreground(h); time.sleep(0.5)
        keys("%d", 0.6); keys("s", 1.5)
        main = find_dialog(desk, pid, "Select Cases")
        S.set_foreground(S.get_hwnd(main))
        keys("%d", 0.6); keys("%s", 1.5)
        sub = find_dialog(desk, pid, "Select Cases: Random Sample")
        S.set_foreground(S.get_hwnd(sub))
        keys("%e{TAB}10{TAB}325", 0.8)
        shoot_window(sub, os.path.join(OUT, SLUG + "_m2_sample.png"))
        keys("%c", 1.2)
        S.set_foreground(S.get_hwnd(main))
        keys("%o{TAB}StoreSample", 0.8)
        shoot_window(main, os.path.join(OUT, SLUG + "_m2_dialog.png"))
        keys("{ENTER}", 3.0)
        sc.run_syntax_paste(host, "DATASET ACTIVATE StoreSample.\n"
                            "SAVE TRANSLATE OUTFILE='%s' /TYPE=CSV /FIELDNAMES /REPLACE.\n" % CSV2)
        ids = read_csv(CSV2, "StoreID")
        if len(ids) != N or len(set(ids)) != N or not all(LO <= x <= HI for x in ids):
            raise RuntimeError("StoreSample holds %s" % ids)
        grid_crop(desk, os.path.join(OUT, SLUG + "_m2_output.png"))
        log.append(dict(slug=SLUG, method="m2", ok=True, ids=ids))
        print("m2 OK StoreSample %s" % ids)
    except Exception as e:
        bad += 1
        log.append(dict(slug=SLUG, method="m2", ok=False, error=str(e)[:300]))
        print("m2 FAILED (pictures NOT kept): %s" % e)

    json.dump(log, open(LOG, "w"), indent=1)
    sc.exit_spss_gently()            # the next run then starts without the crash windows
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
