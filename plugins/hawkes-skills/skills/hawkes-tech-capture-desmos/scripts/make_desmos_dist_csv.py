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
slug,dist,op,n,p,lam,x,lo,hi,expected,label,summary,values,weights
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

DISCRETE (dist=disc) -- ch5.1's expected value / variance / standard deviation
-----------------------------------------------------------------------------
    slug,dist,op,...,values,weights
    ex_5_1_3,disc,summary,...,"1500 800 -100 -250 -690","0.3 0.1 0.2 0.2 0.2"

The builder's "Discrete distribution" takes a Values / Weights table and produces
`discretedist([values],[weights])`, whose **Summary** section gives the mean (= the
expected value E(X)), median, standard deviation and variance outright. So 5.1 needs
no region at all: op=summary builds it and opens Summary.

`expected` is checked against the mean; `expected_var` and `expected_sd`, when given,
against the variance and standard deviation -- and giving them also makes the row
EXPORT those Summary values (Summary only displays 4 significant figures, so 745036
would otherwise read 7.5x10^5). Override with an explicit `export` column, e.g.
`export=Variance;Standard Deviation`.

API VERSION -- NOT OPTIONAL
---------------------------
Record these rows with `--api v1.12`. The v1.11 default that every other recording
in this repo uses renders NO Summary section, so `summary=1` (and op=table) cannot
work there. Verified 2026-07-29: v1.11 shows Cumulative Probability only; v1.12
shows Cumulative Probability AND Summary, and is otherwise pixel-identical.
"""
import argparse, csv, math, os, re, sys

SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")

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
DIST_LABEL = {"binom": "Binomial distribution", "pois": "Poisson distribution",
              "disc": "Discrete distribution", "norm": "Normal distribution"}
# ch6/ch7 use the EXISTING spec_ch<NN>.csv shape (function/region/profile/params),
# not this file's discrete columns -- there is no reason to re-key 21 verified rows.
NORM_REGION = {"lt": "left", "le": "left", "gt": "right", "ge": "right",
               "between": "inner", "outside": "outer"}
REGION = {"pmf": "inner", "cdf": "left", "ge": "right", "comp": "right",
          "inner": "inner", "outer": "outer"}
NO_REGION = ("table", "summary")     # build it and open Summary; no P( .. ) row


class SpecError(Exception):
    pass


def _binom_pmf(k, n, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def _pois_pmf(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def _lists(spec):
    """values / weights as floats. Weights are normalised, exactly as Desmos does --
    they are WEIGHTS, not necessarily probabilities summing to 1."""
    vals = [float(v) for v in re.split(r"[\s,;]+", (spec.get("values") or "").strip()) if v]
    ws = [float(v) for v in re.split(r"[\s,;]+", (spec.get("weights") or "").strip()) if v]
    if not vals:
        raise SpecError("%s: dist=disc needs a values column" % spec.get("slug"))
    if not ws:
        ws = [1.0] * len(vals)
    if len(ws) != len(vals):
        raise SpecError("%s: %d value(s) but %d weight(s)"
                        % (spec.get("slug"), len(vals), len(ws)))
    s = sum(ws)
    return vals, [w / s for w in ws]


def _disc_moments(spec):
    vals, ps = _lists(spec)
    mean = sum(v * p for v, p in zip(vals, ps))
    var = sum((v - mean) ** 2 * p for v, p in zip(vals, ps))
    return mean, var, math.sqrt(var)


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
    if (spec.get("function") or "").strip():
        return build_normal_row(spec)
    slug = (spec.get("slug") or "").strip()
    if not slug:
        raise SpecError("blank slug")
    out_slug = slug + "_dist" if EX_SLUG.match(slug) else slug
    dist = (spec.get("dist") or "binom").strip().lower()
    if dist not in DIST_LABEL:
        raise SpecError("%s: dist %r is not binom/pois" % (slug, dist))
    op = (spec.get("op") or "").strip().lower()
    if op not in REGION and op not in NO_REGION:
        raise SpecError("%s: op %r is not %s/%s"
                        % (slug, op, "/".join(sorted(REGION)), "/".join(NO_REGION)))

    if dist == "disc":
        return _build_discrete(spec, slug, out_slug, op)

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
        # ORDER MATTERS, learned the hard way: the distreveal popover sits over the
        # Summary header, so a distsummary AFTER it clicks the popover instead and
        # silently does nothing (a whole ch5 pass shipped with Summary collapsed).
        # Summary goes FIRST -- it is visible for most of the video -- and the reveal
        # is the finale, holding on the full-precision answer.
        if (spec.get("summary") or "").strip() == "1":
            actions += ["distsummary", "wait:1200"]
        actions += ["distregion:" + region, "distbounds:" + ",".join(bounds),
                    "wait:1400", "distreveal", "wait:2000"]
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


def _build_discrete(spec, slug, out_slug, op):
    """dist=disc: type the Values / Weights table, Create, open Summary.

    No region: 5.1 asks for the expected value, the variance and the standard
    deviation, and Summary carries all three. A region row would only get in the way.
    """
    if op not in NO_REGION:
        raise SpecError("%s: dist=disc supports op=summary (Summary only); %r asks "
                        "for a region, which 5.1 does not need" % (slug, op))
    vals, _ps = _lists(spec)
    raw_w = [w.strip() for w in re.split(r"[\s,;]+", (spec.get("weights") or "").strip()) if w]
    raw_v = [v.strip() for v in re.split(r"[\s,;]+", (spec.get("values") or "").strip()) if v]
    mean, var, sd = _disc_moments(spec)

    def _chk(col, got, what):
        want = (spec.get(col) or "").strip()
        if not want:
            return
        try:
            w = float(want)
        except ValueError:
            raise SpecError("%s: %s=%r is not a number" % (slug, col, want))
        # relative tolerance: a variance of 745036 cannot be compared at 5e-4
        if abs(w - got) > max(5e-4, abs(got) * 1e-4):
            raise SpecError("%s: %s says %s but the %s computes %.6g"
                            % (slug, col, want, what, got))

    _chk("expected", mean, "mean")
    _chk("expected_var", var, "variance")
    _chk("expected_sd", sd, "standard deviation")

    table = ";".join("%s=%s" % (v, w) for v, w in zip(raw_v, raw_w or ["1"] * len(raw_v)))
    actions = ["distmenu", "distpick:" + DIST_LABEL["disc"],
               "disttable:" + table, "distcreate", "wait:1000",
               "distsummary", "wait:2000"]

    # SUMMARY SHOWS 4 SIGNIFICANT FIGURES. 745036 renders as 7.5x10^5 and 863.155 as
    # 863.2, so a row whose answer is the variance or the SD must EXPORT it: the row's
    # insert icon drops var(D_1) / stdev(D_1) into an expression at full precision.
    # Explicit `export` column wins; otherwise it follows the expected_* columns.
    exports = [e.strip() for e in (spec.get("export") or "").split(";") if e.strip()]
    if not exports:
        if (spec.get("expected_var") or "").strip():
            exports.append("Variance")
        if (spec.get("expected_sd") or "").strip():
            exports.append("Standard Deviation")
    if exports:
        # Desmos inserts each exported value directly BELOW the distribution, so the
        # last one clicked ends up first in the panel. Click in reverse to make the
        # panel read in the order the example asks for (5.1.4: variance, then SD).
        actions += ["distexport:" + ",".join(reversed(exports)), "wait:1600"]
    actions.append("wait:1200")

    note = ("discrete %s: mean %.6g, variance %.6g, sd %.6g%s"
            % (spec.get("label") or "E(X)", mean, var, sd,
               "; exported " + "+".join(exports) if exports else ""))
    # graph=0: the Summary table is the answer here. A plot of five bars spanning
    # -690..1500 says nothing, and no viewport can help it.
    # Frame: the panel content plus one row per exported expression.
    vh = 380 + 90 * len(exports)
    return [out_slug, "0", " | ".join(actions), "", "", "", "", "native", str(vh), note]


def g6(v):
    """6 significant figures -- the form the recorder's CSVs use."""
    return "%.6g" % float(v)


def parse_params(raw, slug):
    """`mean=250;sd=60;x=150` -> dict. Same shape make_desmos_csv.py reads, so the
    ch6/ch7 spec files are shared between the typed and builder generators."""
    out = {}
    for part in (raw or "").split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _phi_inv(p):
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if _phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _build_inverse(spec, slug):
    """ch6.4: the x (or z) with a given area to its LEFT.

    The builder does invert -- the Cumulative Probability row has a COMPUTE toggle,
    `Area | Bounds`. In Bounds mode the area is the input and the bound is the answer,
    so the actions are: Left region, COMPUTE Bounds, type the area.
    (Left, because the book states these as area-to-the-left, the same convention
    make_desmos_csv.py's inversecdf(area) uses.)"""
    p = parse_params(spec.get("params"), slug)
    area = float(p["area"])
    mean = float(p.get("mean", 0.0))
    sd = float(p.get("sd", 1.0))
    val = mean + sd * _phi_inv(area)

    want = (spec.get("expected") or "").strip()
    if want:
        try:
            if abs(float(want) - val) > max(5e-4, abs(val) * 1e-4):
                raise SpecError("%s: expected %s but area %s gives %.6f"
                                % (slug, want, g6(area), val))
        except ValueError:
            raise SpecError("%s: expected %r is not a number" % (slug, want))

    actions = ["distmenu", "distpick:" + DIST_LABEL["norm"],
               "distparam:%s,%s" % (g6(mean), g6(sd)), "distcreate", "wait:900",
               "bounds", "distregion:left", "distcompute:Bounds",
               "distarea:" + g6(area), "wait:1400", "bounds",
               "distreveal", "wait:2800"]

    xmin = min(mean - 4 * sd, val - 0.6 * sd)
    xmax = max(mean + 4 * sd, val + 0.6 * sd)
    peak = 1.0 / (sd * math.sqrt(2 * math.pi))
    label = (spec.get("label") or "").strip() or ("z" if "mean" not in p else "x")
    note = "inverse %s: area-left %s -> %s" % (label, g6(area), g6(val))
    return [slug + "_dist", "1", " | ".join(actions), g6(xmin), g6(xmax),
            g6(-0.10 * peak), g6(1.25 * peak), "native", "560", note]


def build_normal_row(spec):
    """A ch6/ch7 row from spec_ch<NN>.csv, done with the Distribution builder.

    Continuous, so no discrete bound shift: Left IS P(X < x) and Right IS P(X > x).
    """
    slug = (spec.get("slug") or "").strip()
    if not SLUG_RE.match(slug):
        raise SpecError("%s: slug should look like ex_6_2_10a" % (slug or "(blank)"))
    fn = (spec.get("function") or "").strip().lower()
    if fn == "norminv":
        return _build_inverse(spec, slug)
    if fn != "normal":
        raise SpecError("%s: function %r is not normal/norminv" % (slug, fn))
    region_in = (spec.get("region") or "").strip().lower()
    if region_in not in NORM_REGION:
        raise SpecError("%s: region %r is not %s"
                        % (slug, region_in, "/".join(sorted(NORM_REGION))))
    region = NORM_REGION[region_in]
    p = parse_params(spec.get("params"), slug)
    mean = float(p.get("mean", 0.0))
    sd = float(p.get("sd", 1.0))

    if region in ("inner", "outer"):
        lo, hi = float(p["lo"]), float(p["hi"])
        bounds = [g6(lo), g6(hi)]
        inside = _phi((hi - mean) / sd) - _phi((lo - mean) / sd)
        got = inside if region == "inner" else 1 - inside
        edges = [lo, hi]
    else:
        x = float(p["x"])
        bounds = [g6(x)]
        left = _phi((x - mean) / sd)
        got = left if region == "left" else 1 - left
        edges = [x]

    want = (spec.get("expected") or "").strip()
    if want:
        try:
            if abs(float(want) - got) > 5e-4:
                raise SpecError("%s: expected %s but %s region %s computes %.6f"
                                % (slug, want, region, ",".join(bounds), got))
        except ValueError:
            raise SpecError("%s: expected %r is not a number" % (slug, want))

    actions = ["distmenu", "distpick:" + DIST_LABEL["norm"],
               "distparam:%s,%s" % (g6(mean), g6(sd)), "distcreate", "wait:900",
               "bounds", "distregion:" + region,
               "distbounds:" + ",".join(bounds), "wait:1400", "bounds",
               # the row shows 0.012 where the lesson says 0.0124 -- reveal it, and
               # HOLD: the popover is the answer, and at 120 ms/frame playback a
               # 1600 ms capture is only ~2.7 s on screen. ch5 got ~8 s because a
               # trailing `bounds` step kept the popover up; match that here.
               "distreveal", "wait:2800"]

    # viewport: mu +/- 4 sigma, widened when a bound sits at or past the edge, and
    # y up to 1.25 x the peak of the density -- the same shape make_desmos_csv.py
    # uses for the typed rows, so the two look like the same chapter.
    xmin = min([mean - 4 * sd] + [b - 0.6 * sd for b in edges])
    xmax = max([mean + 4 * sd] + [b + 0.6 * sd for b in edges])
    peak = 1.0 / (sd * math.sqrt(2 * math.pi))
    var = {"z": "z", "x": "X", "cc": "X", "xbar": "X-bar",
           "phat": "p-hat"}.get((spec.get("profile") or "").strip().lower(), "X")
    note = "normal %s: %s region %s -> %.4f" % (var, region, "..".join(bounds), got)
    return [slug + "_dist", "1", " | ".join(actions), g6(xmin), g6(xmax),
            g6(-0.10 * peak), g6(1.25 * peak), "native", "560", note]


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
    ap.add_argument("--skip-unsupported", action="store_true",
                    help="leave the rows this generator cannot do yet (ch6.4's "
                         "inverse rows) out, instead of failing the whole file")
    args = ap.parse_args()
    if not args.spec:
        print(__doc__)
        return 2
    try:
        specs = read_spec(args.spec)
    except (SpecError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 1

    rows, errors, skipped = [], [], []
    for s in specs:
        try:
            rows.append(build_row(s))
        except (SpecError, KeyError) as e:
            msg = (str(e) if isinstance(e, SpecError)
                   else "%s: missing column %s" % (s.get("slug"), e))
            (skipped if args.skip_unsupported and "not supported yet" in msg
             else errors).append(msg)
    for m in skipped:
        print("  skipped: %s" % m.split(" -- ")[0])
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
    # embed_dist_videos.py is RETIRED: the widget builders inline the recording
    # themselves, so a rebuild is the embed step. ch5.1 goes through the ch3 renderer.
    ch = re.search(r"ch0?(\d+)", os.path.basename(out))
    n = ch.group(1) if ch else "NN"
    builder = {"5": "build_ch5_otech.py  (5.1: build_ch5_1_otech.py)",
               "6": "build_ch6_otech.py",
               "7": "build_ch7_otech.py"}.get(n, "build_ch%s_otech.py" % n.zfill(2))
    print("  python %s" % builder)
    print("  python ..\\..\\..\\..\\..\\stat-tools\\automation\\"
          "wire_desmos_dist_finder.py   # finder steps + videos")
    print("\nVerify every recording against the probability in the note column.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
