#!/usr/bin/env python3
r"""
make_jmp_ch04_jsl.py -- generate jmp_ch04.jsl, the Chapter 4 (counting) JMP captures.

    python make_jmp_ch04_jsl.py            # writes jmp_ch04.jsl
    python make_jmp_ch04_jsl.py --show     # print the formulas, write nothing

WHY JSL AND NOT GUI AUTOMATION
------------------------------
JMP is the one tool in the family that is not driven by synthetic clicks -- see the
capture playbook. A formula-column example is a table, a column with a Formula, a
Save Picture of the table, and a Save Picture of the Column Info dialog. That is
exactly the route jmp_ch06.jsl already uses for its Method 2, and this reuses its
shape, including SaveShot's delete-then-verify.

WHAT JMP ACTUALLY HAS, read from its own Transcendental Functions reference:

    Factorial( n )        "the product of all numbers 1 through the argument"
    NChooseK( n, k )      "n things taken k at a time ... n!/(k!(n-k)!)"

There is NO permutation function, so a permutation is written Factorial(n) /
Factorial(n-r) -- the same shape R needs, and for the same reason. Only Excel and
Minitab have a native one in the whole eight-tool set.

THE ONE CAVEAT, AND WHY EVERY VALUE IS CHECKED
----------------------------------------------
JMP's own documentation says of NChooseK: "is implemented by using LGamma
functions. The result is not always an exact integer. If the result is close to an
integer, it is rounded up by using the Floor function." So JMP computes a
combination through logs internally, much as SPSS does openly.

The formulas are therefore left BARE -- no Round() wrapper, no display format that
would hide a drift -- and every example writes a MATCH / *** CHECK *** line into
jmp_ch04_verify.txt against a value computed independently in Python. A combination
that comes back as 134595.9999 photographs perfectly; only the check catches it.
READ THE VERIFY FILE, not the pictures.
"""
import argparse
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import make_excel_csv as XL  # noqa: E402

SPEC = os.path.join(HERE, "spec_ch04.csv")
OUT = os.path.join(HERE, "jmp_ch04.jsl")

# THE PATHS INSIDE THE JSL MUST BE WINDOWS PATHS, and they cannot be derived from
# this script's own location: the generator may run anywhere (including a Linux
# build sandbox, where HERE is /sessions/.../mnt/dev/...), while the JSL is
# always executed by JMP on Windows. Deriving them wrote every Save Picture to a
# path that does not exist on the machine running it -- silently, because
# SaveShot only reports that the file is missing, not that the folder was wrong.
# jmp_ch06.jsl carries the same absolute root for the same reason.
# The batch file passes its own folder (JMP_BUILD_ROOT=%~dp0), so the pictures land in
# this checkout wherever it lives. The fixed C:/dev path was an older machine's: on
# C:/Users/.../GitHub/beg-evaluation it would write every picture somewhere else.
WIN = (os.environ.get("JMP_BUILD_ROOT") or
       "C:/dev/beg-evaluation/BEG/BEG4/learn-screen/Other_Technologies/_build"
       ).replace("\\", "/").rstrip("/")
SHOTS = WIN + "/jmp_shots"
VERIFY = WIN + "/jmp_ch04_verify.txt"


def _F(x):
    return "Factorial(%s)" % x


def _term(kind, args):
    if kind == "lit":
        return str(args[0])
    if kind == "comb":
        return "NChooseK(%d,%d)" % args
    if kind == "perm":
        return "Factorial(%d)/Factorial(%d)" % (args[0], args[0] - args[1])
    return _F(args[0])


def formula(slug, fn, p):
    if fn == "factorial_expr":
        n, r = p["n"], p.get("r")
        raw = (p.get("over") or "").strip()
        if not raw:
            return _F(n)
        terms = []
        for t in raw.replace("|", ",").split(","):
            t = t.strip()
            if not t:
                continue
            low = t.lower().replace(" ", "")
            terms.append(_F(r if low == "r"
                            else "%s-%s" % (n, r) if low == "n-r" else t))
        return "%s/%s" % (_F(n),
                          terms[0] if len(terms) == 1 else "(%s)" % "*".join(terms))

    if fn == "permutation":
        return "%s/Factorial(%s-%s)" % (_F(p["n"]), p["n"], p["r"])
    if fn == "combination":
        return "NChooseK(%s,%s)" % (p["n"], p["r"])
    if fn == "factorial":
        return _F(p["n"])
    if fn == "special_permutation":
        gs = [g.strip() for g in p["groups"].replace("|", ",").split(",") if g.strip()]
        return "%s/(%s)" % (_F(p["n"]), "*".join(_F(g) for g in gs))

    if fn == "counting":
        op_n, num = XL._counting_terms(p.get("num"), slug, "num")
        # A permutation term is ITSELF a quotient. Inside a product that would bind
        # left to right and still be right, but it reads as ambiguous -- bracket it.
        e = op_n.join(("(%s)" % _term(k, a) if op_n == "*" and k == "perm"
                       else _term(k, a)) for k, a in num)
        raw_den = p.get("den")
        if not raw_den:
            return e
        op_d, den = XL._counting_terms(raw_den, slug, "den")
        d = op_d.join(_term(k, a) for k, a in den)
        if len(num) > 1:
            e = "(%s)" % e
        return "%s/(%s)" % (e, d)

    raise SystemExit("%s: no JMP formula for function %r" % (slug, fn))


HEAD = '''// AUTO-GENERATED by make_jmp_ch04_jsl.py -- do not hand-edit.
// Chapter 4 (counting) Other Technologies: JMP captures (dialog + output).
// Run: open in JMP and press Ctrl+R, or Include() this file.
//
// JMP has Factorial(n) and NChooseK(n,k) natively, but NO permutation function,
// so a permutation is Factorial(n)/Factorial(n-r) -- the same shape R needs.
//
// NChooseK IS COMPUTED THROUGH LGamma (JMP's own documentation), and "the result
// is not always an exact integer". The formulas below are deliberately BARE --
// no Round() -- so a drifted value is caught by the MATCH / *** CHECK *** line
// rather than hidden inside a perfect-looking screenshot. READ THIS VERIFY FILE.
//
// OT walk 4.5 (2026-12-12; F9, F10, F23, F24, F25): the table and column are what a
// student gets -- New Table() with no name ("Untitled N"), the column at JMP's default
// format (Best, width 12) and default display width. Picture 1 (<slug>_dialog.png) is
// the New Column window (Cols > New Columns...) with the name typed; picture 2
// (<slug>_output.png) is the data table. Column Info is still saved, as
// <slug>_columninfo.png, for the retake check only (it shows the formula).
Names Default To Here( 1 );

// A table with no name is "Untitled N"; Window( name ) does not always resolve a
// title, so the window is taken FROM Get Window List (capture-jmp skill, 1.3.3).
FindWin = Function( {{title}}, {{wl, i, hit = Empty()}},
	wl = Get Window List();
	For( i = 1, i <= N Items( wl ), i++,
		If( (wl[i] << Get Window Title) == title, hit = wl[i] ) );
	hit );
FindWinLike = Function( {{part}}, {{wl, i, hit = Empty()}},
	wl = Get Window List();
	For( i = 1, i <= N Items( wl ), i++,
		If( Contains( Lowercase( wl[i] << Get Window Title ), Lowercase( part ) ) & Is Empty( hit ),
			hit = wl[i] ) );
	hit );

// SaveShot -- never trust that Save Picture returned, and never take an existing
// file as proof it was just written. Both traps are recorded in jmp_ch06.jsl:
// Save Picture fires before a new report window is realised and writes nothing,
// and on a RE-RUN the previous PNG is still sitting there. Delete first.
VERIFY = "{verify}";
vlog = "jmp_ch04 -- {n} counting examples, formula-column route\\!n";
Save Text File( VERIFY, vlog );

SaveShot = Function( {{rep, path}},
	{{saved = 0, a = 0}},
	Try( Delete File( path ) );
	For( a = 1, a <= 6 & saved == 0, a++,
		Try( rep << Save Picture( path, "png" ) );
		If( File Exists( path ), saved = 1, Wait( 0.8 ) )
	);
	If( saved == 0,
		Print( "SAVE FAILED  -> " || path ),
		Print( "saved (" || Char( a - 1 ) || " try) -> " || path )
	);
	saved
);
'''

BLOCK = '''
// ---------------------------------------------------------------
// Example {num}   expect {expect}
// ---------------------------------------------------------------
Try( Close All( Reports ) );
Try( Close All( Data Tables, No Save ) );
// File > New > Data Table: no name, 1 row, Column 1 holds 1 (the panel's step 1).
dt = New Table();
dt << Add Rows( 1 );
Column( dt, 1 )[1] = 1;
tname = dt << Get Name;
Wait( 1 );
tw = FindWin( tname );
// Picture 1: Cols > New Columns..., the window the student fills in (F24).
Try( Column( dt, 1 ) << Set Selected( 0 ) );
Try( Main Menu( "New Columns" ) );
Wait( 2 );
nc = FindWinLike( "new column" );
named = 0;
If( !Is Empty( nc ),
	Try( teb = (nc << XPath( "//TextEditBox" ))[1];
		teb << Set Text( "{col}" );
		named = ((teb << Get Text) == "{col}") );
	SaveShot( nc, "{shots}/{slug}_dialog.png" );
	Try( nc << Close Window ),
	Print( "NO NEW COLUMN WINDOW -> {slug}_dialog.png not taken" )
);
Wait( 1 );
// The column itself, at JMP's defaults: no Format, no display width (F9, F25).
dt << New Column( "{col}", Numeric, Continuous, Formula( {formula} ) );
dt << Run Formulas;
Wait( 1 );
Try( tw << Size Window( 620, 240 ) );
Wait( 1 );
SaveShot( tw, "{shots}/{slug}_output.png" );
// Column Info, for the retake check only (shows the formula in JMP's notation).
Try( Column( dt, "{col}" ) << Set Selected( 1 );
	Main Menu( "Column Info" );
	Wait( 1 );
	ci = FindWinLike( "'{col}'" );
	If( Is Empty( ci ), ci = FindWin( "{col}" ) );
	If( !Is Empty( ci ), SaveShot( ci, "{shots}/{slug}_columninfo.png" ); Try( ci << Close Window ) ) );
val = Column( dt, "{col}" )[1];
ok  = Abs( val - {expect} ) <= {tol};
vlog = vlog || "{num}   table=" || tname || "  computed=" || Char( val, 20 ) ||
	"  shown(Best 12)=" || Format( val, "Best", 12 ) || "  expect={expect}  " ||
	If( ok, "MATCH", "*** CHECK ***" ) ||
	If( named, "", "  (New Column name not typed: *** CHECK *** picture 1)" ) || "\\!n";
Save Text File( VERIFY, vlog );
'''


def build():
    out, rows = [], []
    for r in csv.DictReader(io.open(SPEC, encoding="utf-8-sig")):
        slug = (r.get("slug") or "").strip()
        if not slug:
            continue
        fn = (r.get("function") or "").strip().lower()
        p = XL.parse_params(r.get("params"), slug)
        f = formula(slug, fn, p)
        if "favorable" in p:
            f = "%s/(%s)" % (p["favorable"], f)
        want = XL._direct(fn, (r.get("region") or "").strip().lower(), p)
        num = ".".join(slug.split("_")[1:4])
        # A COUNT must land exactly; a probability gets a relative tolerance. A
        # loose tolerance on an integer is what would let an LGamma drift through.
        integral = abs(want - round(want)) < 1e-9 and abs(want) >= 1
        # NO FORMAT IS SET (OT walk 4.5 F9/F10/F50, 2026-12-12). Live 19.2.2: the
        # default Best 12 shows 4160, 2.7557319e-6 and 0.0021978022; no format is set.
        # (The old comment here said Best photographs 65!/63! as 4159.99999999997:
        # that is the STORED value; the default display rounds it to 4160.) The
        # stored value still carries the drift, which is why the check below is tight.
        # TIGHTENED TWICE. It was 0.5 for an integer -- wide enough to accept
        # 4159.99999999997 as 4160, the very drift it was meant to catch. A flat
        # 1e-6 relative then gave 4.6.2a a tolerance of 46.7 on a count of
        # 46,695,600, which would wave through a genuinely wrong number.
        #
        # A COUNT gets 1e-9 relative: still far above JMP's LGamma noise (the
        # worst here is 8e-7 on 46 million) but tight enough that being wrong by
        # even one is a failure. A PROBABILITY keeps 1e-6 relative, since it is
        # compared against a value the spec itself rounds.
        tol = ("%.3g" % max(abs(want) * 1e-9, 1e-6) if integral
               else "%.3g" % max(abs(want) * 1e-6, 1e-15))
        rows.append((slug, num, f, want, integral))
        # c for a count, p for a probability -- the same names the SPSS panel uses.
        out.append(BLOCK.format(num=num, slug=slug, col="c" if integral else "p",
                                formula=f,
                                expect=("%d" % round(want) if integral
                                        else "%.12g" % want),
                                tol=tol, shots=SHOTS))
    return rows, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    rows, blocks = build()

    bad = []
    for slug, num, f, want, integral in rows:
        py = (f.replace("NChooseK", "COMBIN").replace("Factorial", "FACT"))
        try:
            got = XL._from_formula("=" + py, [])
        except Exception as exc:                       # noqa: BLE001
            bad.append("%s: could not verify (%s)" % (slug, exc))
            continue
        if abs(got - want) > max(abs(want) * 1e-9, 1e-12):
            bad.append("%s: formula gives %.10g, spec says %.10g" % (slug, got, want))
    if bad:
        print("%d problem(s):" % len(bad))
        for b in bad:
            print("  " + b)
        return 1
    print("verified %d formula(s): each one computes the value it claims" % len(rows))

    if a.show:
        for slug, num, f, want, integral in rows:
            print("  %-12s %-74s = %s" % (slug, f, ("%d" % round(want)) if integral
                                          else "%.10g" % want))
        return 0

    io.open(OUT, "w", encoding="utf-8", newline="\r\n").write(
        HEAD.format(verify=VERIFY, n=len(rows)) + "".join(blocks))
    print("wrote %s  (%d examples)" % (os.path.basename(OUT), len(rows)))
    print("Open it in JMP and press Ctrl+R, then READ jmp_ch04_verify.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
