#!/usr/bin/env python3
r"""
jmp_random_ch01.py -- JMP pictures for Example 1.3.3 (10 store IDs from 1 to 325), two
methods (author, 2026-10-29). Writes a JSL script that JMP runs on open (//! on line 1),
launches JMP with it, waits for the DONE file, then checks the values JMP logged.

  Method 1  a 10-row table whose Store ID column has the formula Random Integer(1, 325)
            (JMP: "If you specify two arguments, the integers are between and include the
            values of the two arguments"). Independent draws, so it can repeat: the book's
            rule applies. Pictures: the table, and Column Info showing the formula.
  Method 2  a 325-row Stores table, then Tables > Subset, Rows "Random - sample size" = 10.
            Pictures: the Subset dialog, and the new "Subset of Stores" table.

    python -u jmp_random_ch01.py

LEARNED PROBING IT (2026-10-29, probe in .jmp_probe/probe_133.jsl):
  * Window( "Store ID" ) and Window( "Subset" ) resolve to NOTHING even though those are
    the exact titles in Get Window List(). Take the window from the LIST
    (wl[i] << Get Window Title == "Subset") and Save Picture / XPath work on it.
  * The Subset dialog's radios are 8 separate RadioBoxes of one item each; the 5th is
    "Random - sample size : ". Its NumberEditBoxes are [sampling rate, sample size,
    preview size]; the sample size box defaults to half the table (162 of 325).
  * The Column Info window for a column is titled with the column name only.
WRITES jmp_shots/ex_1_3_3_m1_table.png, _m1_colinfo.png, _m2_dialog.png, _m2_output.png and
jmp_random_ch01_log.json.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "jmp_shots")
JSL = os.path.join(HERE, "jmp_random_ch01.jsl")
DONE = os.path.join(HERE, "jmp_random_ch01_DONE.txt")
VALS = os.path.join(HERE, "jmp_random_ch01_values.txt")
LOG = os.path.join(HERE, "jmp_random_ch01_log.json")
JMPEXE = r"C:\Program Files\JMP\JMPSTUDENT\19\jmp.exe"
SLUG, LO, HI, N = "ex_1_3_3", 1, 325, 10


def fwd(p):
    return p.replace(chr(92), "/")


def jsl():
    out = fwd(SHOTS) + "/" + SLUG
    return """//!
Names Default To Here( 1 );
SaveShot = Function( {rep, path}, {saved = 0, a = 0},
	Try( Delete File( path ) );
	For( a = 1, a <= 6 & saved == 0, a++,
		Try( rep << Save Picture( path, "png" ) );
		If( File Exists( path ), saved = 1, Wait( 0.8 ) ) );
	saved );
FindWin = Function( {title}, {wl, i, hit = Empty()},
	wl = Get Window List();
	For( i = 1, i <= N Items( wl ), i++,
		If( (wl[i] << Get Window Title) == title, hit = wl[i] ) );
	hit );
lg = "";
Try( FindWin( "Store ID" ) << Close Window );
Try( FindWin( "Subset" ) << Close Window );
Try( Close All( Data Tables, No Save ) );

// ---------------- Method 1: Random Integer formula, with replacement
dt1 = New Table( "Random IDs", Add Rows( %(n)d ) );
dt1 << New Column( "Store ID", Numeric, Continuous, Format( "Fixed Dec", 5, 0 ),
	Formula( Random Integer( %(lo)d, %(hi)d ) ) );
Try( dt1 << Delete Columns( "Column 1" ) );
Wait( 1 );
Try( FindWin( "Random IDs" ) << Size Window( 760, 330 ) );
Wait( 1 );
s1 = SaveShot( FindWin( "Random IDs" ), "%(out)s_m1_table.png" );
v1 = Column( dt1, "Store ID" ) << Get Values;
Column( dt1, "Store ID" ) << Set Selected( 1 );
Main Menu( "Column Info" );
Wait( 1.5 );
s2 = SaveShot( FindWin( "Store ID" ), "%(out)s_m1_colinfo.png" );
Try( FindWin( "Store ID" ) << Close Window );
lg ||= "m1 " || Char( s1 ) || " " || Char( s2 ) || " " || Char( v1 ) || "\\!n";

// ---------------- Method 2: Subset, Random - sample size, without replacement
dt2 = New Table( "Stores", Add Rows( %(hi)d ),
	New Column( "Store ID", Numeric, Continuous, Format( "Fixed Dec", 5, 0 ),
		Set Values( %(lo)d :: %(hi)d ) ) );
Try( dt2 << Delete Columns( "Column 1" ) );
Current Data Table( dt2 );
dt2 << Bring Window To Front;
Wait( 1 );
Main Menu( "Subset" );
Wait( 2 );
w = FindWin( "Subset" );
rb = w << XPath( "//RadioBox" );
nb = w << XPath( "//NumberEditBox" );
rb[5] << Set( 1 );
nb[2] << Set( %(n)d );
Wait( 1.5 );
lg ||= "m2 radio " || Char( rb[5] << Get ) || " size " || Char( nb[2] << Get ) || "\\!n";
s3 = SaveShot( w, "%(out)s_m2_dialog.png" );
bb = w << XPath( "//ButtonBox" );
For( i = 1, i <= N Items( bb ), i++,
	If( (bb[i] << Get Button Name) == "OK", bb[i] << Click; Break() ) );
Wait( 3 );
dt3 = Data Table( "Subset of Stores" );
v2 = Column( dt3, "Store ID" ) << Get Values;
Try( FindWin( "Subset of Stores" ) << Size Window( 760, 330 ) );
Wait( 1 );
s4 = SaveShot( FindWin( "Subset of Stores" ), "%(out)s_m2_output.png" );
lg ||= "m2 " || Char( s3 ) || " " || Char( s4 ) || " " || Char( v2 ) || "\\!n";
Save Text File( "%(vals)s", lg );
Save Text File( "%(done)s", "done" );
""" % dict(n=N, lo=LO, hi=HI, out=out, vals=fwd(VALS), done=fwd(DONE))


def nums(s):
    return [int(float(x)) for x in s.strip().strip("[]").split(",") if x.strip()]


def main():
    os.makedirs(SHOTS, exist_ok=True)
    if "--no-run" not in sys.argv:          # --no-run: re-check the last run's values only
        open(JSL, "w").write(jsl())
        for f in (DONE, VALS):
            if os.path.exists(f):
                os.remove(f)
        subprocess.Popen([JMPEXE, JSL])
        for _ in range(150):
            if os.path.exists(DONE):
                break
            time.sleep(2)
        else:
            sys.exit("JMP did not finish (no DONE file after 5 minutes)")
    # An older run wrote a literal backslash-n (JSL's newline is backslash-!n); accept both.
    lines = open(VALS).read().replace(chr(92) + "n", chr(10)).splitlines()
    log, bad = [], 0
    m1 = [l for l in lines if l.startswith("m1 ")][0].split(" ", 3)
    ids1 = nums(m1[3])
    ok1 = m1[1] == "1" and m1[2] == "1" and len(ids1) == N and all(LO <= x <= HI for x in ids1)
    log.append(dict(slug=SLUG, method="m1", ok=ok1, ids=ids1, repeats=N - len(set(ids1))))
    radio = [l for l in lines if l.startswith("m2 radio")]
    m2 = [l for l in lines if l.startswith("m2 ") and not l.startswith("m2 radio")][0].split(" ", 3)
    ids2 = nums(m2[3])
    ok2 = (m2[1] == "1" and m2[2] == "1" and len(ids2) == N and len(set(ids2)) == N
           and all(LO <= x <= HI for x in ids2))
    log.append(dict(slug=SLUG, method="m2", ok=ok2, ids=ids2, dialog=radio[0] if radio else ""))
    for r in log:
        print(r["method"], "OK" if r["ok"] else "FAILED (do not ship)", r["ids"])
        bad += 0 if r["ok"] else 1
    if radio:
        print(radio[0])
    # The Subset dialog's Preview is its OWN random draw (it never matches the new table),
    # so the picture keeps only the settings on the left.
    try:
        from PIL import Image
        dp = os.path.join(SHOTS, SLUG + "_m2_dialog.png")
        im = Image.open(dp)
        if im.width > 600:
            im.crop((0, 0, 490, im.height)).save(dp)
        # Tables end at row 10 (y ~230); JMP keeps a minimum window height for its side
        # panels, so cut below row 10 to keep the wide, short shape of the other tools.
        for f in ("_m1_table.png", "_m2_output.png"):
            tp = os.path.join(SHOTS, SLUG + f)
            ti = Image.open(tp)
            if ti.height > 300:
                ti.crop((0, 0, ti.width, 252)).save(tp)
    except Exception as e:
        print("could not crop the Subset dialog:", e)
    json.dump(log, open(LOG, "w"), indent=1)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
