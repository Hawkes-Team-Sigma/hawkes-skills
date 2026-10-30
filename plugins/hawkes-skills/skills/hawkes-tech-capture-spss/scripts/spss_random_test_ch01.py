#!/usr/bin/env python3
r"""
spss_random_test_ch01.py -- TEST (not a capture) of the two SPSS methods for Example
1.3.3, 2026-10-29. Launches SPSS once, builds IDs 1..325, runs both methods as syntax,
and saves each result as CSV for checking:

  Method 1  COMPUTE Pick = TRUNC(RV.UNIFORM(1,326))  -> first 10 rows (with replacement)
  Method 2  Select Cases, random sample, exactly 10 from the first 325, copied to a new
            dataset (the syntax the dialog pastes: DATASET COPY + SAMPLE 10 FROM 325)

    python -u spss_random_test_ch01.py

WRITES .spss_sps/ch01_m1.csv, ch01_m2.csv. Closes every running SPSS first.
"""
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spss_capture as sc    # noqa: E402

M1 = os.path.join(sc.SPS_DIR, "ch01_m1.csv")
M2 = os.path.join(sc.SPS_DIR, "ch01_m2.csv")

SEED = """NEW FILE.
INPUT PROGRAM.
LOOP #i = 1 TO 325.
COMPUTE StoreID = #i.
END CASE.
END LOOP.
END FILE.
END INPUT PROGRAM.
FORMATS StoreID (F3.0).
DATASET NAME Stores.
EXECUTE.
"""

TEST = """DATASET ACTIVATE Stores.
COMPUTE Pick = TRUNC(RV.UNIFORM(1,326)).
FORMATS Pick (F3.0).
EXECUTE.
SAVE TRANSLATE OUTFILE='%s' /TYPE=CSV /FIELDNAMES /REPLACE.
DATASET COPY Sample.
DATASET ACTIVATE Sample.
FILTER OFF.
USE ALL.
SAMPLE 10 FROM 325.
EXECUTE.
SAVE TRANSLATE OUTFILE='%s' /TYPE=CSV /FIELDNAMES /REPLACE /KEEP=StoreID.
""" % (M1, M2)


def main():
    os.makedirs(sc.SPS_DIR, exist_ok=True)
    for f in (M1, M2):
        if os.path.exists(f):
            os.remove(f)
    seed = os.path.join(sc.SPS_DIR, "ch01_seed.sps")
    open(seed, "w").write(SEED)
    sc.kill_all_spss()
    from pywinauto.application import Application
    from pywinauto import Desktop
    app = Application(backend="uia")
    app.start('"%s" "%s"' % (sc.find_exe(None), seed), timeout=120)
    time.sleep(sc._launch_wait() + 4)
    desk = Desktop(backend="uia")
    sc.dismiss_stray_dialogs(desk)
    host = sc.find_win(desk, sc.HOST_RE, timeout=90)
    sc.run_syntax_paste(host, SEED + TEST)
    for _ in range(40):
        if os.path.exists(M1) and os.path.exists(M2):
            break
        time.sleep(1)
    time.sleep(1)
    m1 = [int(float(r["Pick"])) for r in csv.DictReader(open(M1))]
    m2 = [int(float(r["StoreID"])) for r in csv.DictReader(open(M2))]
    first10 = m1[:10]
    print("Method 1: %d rows; first 10 Pick = %s; all whole 1..325: %s; repeats in first 10: %d"
          % (len(m1), first10, all(1 <= x <= 325 for x in m1), 10 - len(set(first10))))
    print("Method 1: smallest %d, largest %d, distinct values over 325 rows: %d"
          % (min(m1), max(m1), len(set(m1))))
    print("Method 2: %d rows %s; all different: %s; all 1..325: %s"
          % (len(m2), m2, len(set(m2)) == len(m2), all(1 <= x <= 325 for x in m2)))


if __name__ == "__main__":
    main()
