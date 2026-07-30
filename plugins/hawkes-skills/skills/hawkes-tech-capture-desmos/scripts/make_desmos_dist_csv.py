#!/usr/bin/env python3
r"""
make_desmos_dist_csv.py -- METHOD 2 for the discrete distributions: turn a spec
into the Distribution-builder actions CSV that desmos_live_shots.py records.

    python make_desmos_dist_csv.py spec_dist_ch05.csv          -> desmos_dist_ch05.csv
    python make_desmos_dist_csv.py spec_dist_ch05.csv --show    -> print, write nothing

WHY THIS IS A SEPARATE GENERATOR
--------------------------------
make_desmos_csv.py is verified line-for-line against the 29 recorded ch6/ch7
normal-curve rows; every actions string it emits reproduces a shipped recording.
Method 2 is a different SHAPE (menu clicks, no typed command, no shaded curve),
so it lives beside that generator instead of inside it. Nothing here can change
what method 1 emits.

WHAT METHOD 2 IS
----------------
Method 1 (make_desmos_csv.py / desmos_ch5.csv):   type binomialdist(15,0.1).cdf(2)
Method 2 (this file):                             + menu > distribution >
                                                  Binomial distribution >
                                                  trials 15, success prob 0.1 >
                                                  Create Distribution >
                                                  Cumulative Probability > region >
                                                  bounds > read P

Method 2 earns its video: six of those controls are HIDDEN behind menus and a
still frame cannot show a reader that they exist. It also removes the 1 - cdf
complement trick -- the Right region gives P(X >= a) directly.

REGIONS, and why the bound sometimes moves
------------------------------------------
| Book asks       | op   | region | bounds fed to Desmos      |
|-----------------|------|--------|---------------------------|
| P(X = k)        | pmf  | inner  | k, k       (inclusive)    |
| P(X <= k)       | cdf  | left   | k                         |
| P(X >= k)       | ge   | right  | k                         |
| P(X > k)        | comp | right  | k+1  <- discrete shift    |
| P(a <= X <= b)  | inner| inner  | a, b                      |
| outside a..b    | outer| outer  | a, b                      |

Desmos's Inner region is INCLUSIVE at both ends -- verified against the SME
recording: n=15, p=0.1, Inner 1..2 shows 0.61, and P(1)+P(2)=0.3432+0.2669
=0.6101. Every other region here follows from that, and the `expected` column
is what the first run must be checked against.

SPEC COLUMNS
------------
slug,dist,op,n,p,lam,x,lo,hi,expected,label,summary
  slug      ex_5_2_4  (per-example)  or  binom_dist_le  (a Function Finder row)
  dist      binom | pois
  op        pmf | cdf | ge | comp | inner | outer | table
  n,p       binomial parameters      lam: Poisson mean
  x         the single bound (pmf/cdf/ge/comp)
  lo,hi     the two bounds (inner/outer)
  expected  the hand-computed probability -- printed into the note column
  summary   1 to open the Summary panel (mean / median / SD / variance) too
  op=table  no region at all: build the distribution, open Summary, hold on the
            plot. That is the "(table)" Function Finder op.

API VERSION -- NOT OPTIONAL
---------------------------
Record these rows with `--api v1.12`. The v1.11 default that every other recording
in this repo uses renders NO Summary section, so `summary=1` (and op=table) cannot
work there. Verified 2026-07-29: v1.11 shows Cumulative Probability only; v1.12
shows Cumulative Probability AND Summary, and is otherwise pixel-identical.
"""
import argparse, csv, math, os, re, sys

# An example's METHOD-1 recording is desmos_live_shots/ex_5_2_2.gif. Method 2 is a
# different video of the SAME example, so it MUST NOT reuse that slug -- one run
# would silently overwrite the other. Per-example rows get a _dist suffix; the
# Function Finder rows (binom_dist_le, ...) are already distinct and keep theirs.
EX_SLUG = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")

HEADER = ["slug", "graph", "actions", "xmin", "xmax", "ymin", "ymax", "pw", "vh", "note"]
PW = "native"       # MEASURED: Desmos's graph pane is fixed at left=397 and its
                    # native panel is 396 px, so any forced width covers the graph
                    # by (pw-396) px. 620 hid 224 px of it, y-axis included. The
                    # Summary table still fits at native (card ink ends at 398).
VH = "560"          # Cumulative Probability + Summary fit in ~320 CSS px of panel;
                    # 760 left the bottom third of the first recording blank
DIST_LABEL = {"binom": "Binomial distribution", "pois": "Poisson distribution"}
REGION = {"pmf": "inner", "cdf": "left", "ge": "right", "comp": "right",
          "inner": "inner", "outer": "outer"}


class SpecError(Exception):
    pass


def _binom_pmf(k, n, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def _pois_pmf(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def _pmf(spec, k):
    if (spec.get("dist") or "binom").strip() == "pois":
        return _pois_pmf(k, float(spec["lam"]))
    return _binom_pmf(k, int(spec["n"]), float(spec["p"]))


def _upper(spec):
    """Largest value the variable can take -- n for a binomial, a practical
    cutoff for a Poisson (whose support is unbounded)."""
    if (spec.get("dist") or "binom").strip() == "pois":
        lam = float(spec["lam"])
        return int(lam + 10 * math.sqrt(lam) + 12)
    return int(spec["n"])


def compute(spec, op, bounds):
    """The probability Desmos should display -- so the note carries a target."""
    top = _upper(spec)
    if op in ("pmf", "inner"):
        lo, hi = int(bounds[0]), int(bounds[-1])
        return sum(_pmf(spec, k) for k in range(lo, hi + 1))
    if op == "left":
        return sum(_pmf(spec, k) for k in range(0, int(bounds[0]) + 1))
    if op == "right":
        return sum(_pmf(spec, k) for k in range(int(bounds[0]), top + 1))
    if op == "outer":
        lo, hi = int(bounds[0]), int(bounds[-1])
        return 1 - sum(_pmf(spec, k) for k in range(lo, hi + 1))
    return None


def build_row(spec):
    slug = (spec.get("slug") or "").strip()
    if not slug:
        raise SpecError("blank slug")
    out_slug = slug + "_dist" if EX_SLUG.match(slug) else slug
    dist = (spec.get("dist") or "binom").strip().lower()
    if dist not in DIST_LABEL:
        raise SpecError("%s: dist %r is not binom/pois" % (slug, dist))
    op = (spec.get("op") or "").strip().lower()
    if op not in REGION and op != "table":
        raise SpecError("%s: op %r is not %s/table"
                        % (slug, op, "/".join(sorted(REGION))))

    params = ([spec["n"].strip(), spec["p"].strip()] if dist == "binom"
              else [spec["lam"].strip()])

    actions = ["distmenu", "distpick:" + DIST_LABEL[dist],
               "distparam:" + ",".join(params), "distcreate", "wait:900"]

    note_bits = []
    if op == "table":
        actions += ["distsummary", "wait:2200"]
        note = "%s distribution %s -- plot + Summary (no region)" % (
            dist, ",".join(params))
    else:
        region = REGION[op]
        if op in ("inner", "outer"):
            bounds = [spec["lo"].strip(), spec["hi"].strip()]
        elif op == "pmf":
            bounds = [spec["x"].strip(), spec["x"].strip()]
        elif op == "comp":
            # P(X > k) is P(X >= k+1). Shifting the bound is what lets method 2
            # answer a "more than" question with NO complement arithmetic.
            bounds = [str(int(spec["x"]) + 1)]
            note_bits.append("P(X>%s) entered as right region at %s"
                             % (spec["x"], bounds[0]))
        else:
            bounds = [spec["x"].strip()]
        actions += ["distregion:" + region, "distbounds:" + ",".join(bounds),
                    "wait:1400"]
        if (spec.get("summary") or "").strip() == "1":
            actions += ["distsummary", "wait:1600"]
        got = compute(spec, region, bounds)
        want = (spec.get("expected") or "").strip()
        if want:
            try:
                if abs(float(want) - got) > 5e-4:
                    raise SpecError("%s: expected %s but %s region %s computes %.6f"
                                    % (slug, want, region, ",".join(bounds), got))
            except ValueError:
                raise SpecError("%s: expected %r is not a number" % (slug, want))
        note_bits.insert(0, "%s %s: %s region %s -> %.4f"
                         % (dist, spec.get("label") or op, region,
                            "..".join(bounds), got))
        note = "; ".join(note_bits)

    actions.append("wait:1200")            # the hold the reader reads the answer on

    # THE VIEWPORT. The first ex_5_2_4 recording had none: Desmos auto-framed it,
    # the panel covered the y-axis labels and the 15 bars sat squashed against the
    # left edge with empty grid out to x=20. A discrete plot needs pinning like a
    # normal curve does.
    #   x: -0.5 .. top+0.5   every outcome on screen, one half-step of margin
    #   y: -0.10*peak .. 1.25*peak   peak = the tallest bar (the mode)
    top = _upper(spec)
    if dist == "pois":                       # unbounded support: stop where it dies
        lam = float(spec["lam"])
        top = max(int(lam + 4 * math.sqrt(lam)) + 1, 5)
    peak = max(_pmf(spec, k) for k in range(0, top + 1))
    xmin, xmax = -0.5, top + 0.5
    ymin, ymax = -0.10 * peak, 1.25 * peak

    # `bounds` goes in TWICE: expanding a section can re-zoom the graph (playbook
    # rule 6), so the pin has to be re-applied after the last section click.
    acts = " | ".join(actions).replace("distcreate | wait:900",
                                       "distcreate | wait:900 | bounds")
    if acts.rstrip().endswith("wait:1200"):
        acts = acts[:acts.rindex("wait:1200")] + "bounds | wait:1200"

    def g6(v):
        return "%.6g" % v

    return [out_slug, "1", acts, g6(xmin), g6(xmax), g6(ymin), g6(ymax), PW, VH, note]


def read_spec(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("slug") or "").strip()]
    if not rows:
        raise SpecError("%s: no rows" % path)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("-o", "--out")
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    if not args.spec:
        print(__doc__)
        return 2
    try:
        specs = read_spec(args.spec)
    except (SpecError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 1

    rows, errors = [], []
    for s in specs:
        try:
            rows.append(build_row(s))
        except (SpecError, KeyError) as e:
            errors.append(str(e) if isinstance(e, SpecError)
                          else "%s: missing column %s" % (s.get("slug"), e))
    if errors:
        print("%d problem(s) in %s:" % (len(errors), args.spec), file=sys.stderr)
        for e in errors:
            print("  " + e, file=sys.stderr)
        print("\nNothing written.", file=sys.stderr)
        return 1

    if args.show:
        for r in rows:
            print("--- %s   %s" % (r[0], r[9]))
            for a in r[2].split(" | "):
                print("      " + a)
        return 0

    base = os.path.basename(args.spec)
    m = re.search(r"(\d+)", base)
    out = args.out or ("desmos_dist_ch%s.csv" % (m.group(1).zfill(2) if m else "XX"))

    def field(v):
        v = str(v)
        return '"' + v.replace('"', '""') + '"' if any(c in v for c in ',"\n') else v

    with open(out, "w", newline="", encoding="utf-8") as fh:
        fh.write(",".join(HEADER) + "\n")
        for r in rows:
            fh.write(",".join(field(c) for c in r) + "\n")
    print("wrote %s  (%d rows)" % (out, len(rows)))
    print("\nFirst time on this machine, pin the selectors:")
    print("  python probe_desmos_dist.py --headed")
    print("Then record, convert, embed:")
    print("  python desmos_live_shots.py %s --headed --api v1.12" % out)
    print("     ^^^^^^^^^^^^ REQUIRED: v1.11 has no Summary section")
    print("  python convert_live_videos.py")
    print("  python embed_dist_videos.py          # widget: Command | Distribution builder")
    print("\nVerify every recording against the probability in the note column.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
