#!/usr/bin/env python3
r"""
validate_excel_csv.py -- Check an Excel capture CSV before you spend a run on it.

Usage:
    python validate_excel_csv.py functions_ch06.csv
    python validate_excel_csv.py functions_ch03_data.csv
    python validate_excel_csv.py *.csv

Auto-detects the form:
  PARAMETER  slug,label1,val1,...,label4,val4,result_label,formula      -> excel_func_shots.py
  DATA       slug,data1..data4,r1_label,r1_formula,exp1,...,exp5        -> excel_data_shots.py

Checks (ERROR = fix before running; WARN = look at it):

  ERROR  unknown / missing header columns
  ERROR  blank, duplicated, or malformed slug (want ex_<c>_<s>_<i>[letter])
  ERROR  formula missing, or not starting with '='
  ERROR  formula references a B-cell that has no label/value behind it
  ERROR  data-form range (A1:A7) does not match the number of values in that column
  ERROR  a value is not numeric where a number is required

  WARN   right-tail result_label whose formula is not a complement  <- the 6.2.10b guard
  WARN   left-tail result_label whose formula IS a complement
  WARN   data-form row with no expected value (expK) -- capture runs unverified
  WARN   parameter-form file has no 'expected' column at all (known gap)
  WARN   QUARTILE.INC used where the lesson standard is QUARTILE.EXC

Exit code 1 if any ERROR. WARNs never fail the run on their own.
"""

import csv
import glob
import os
import re
import sys

PARAM_REQUIRED = ["slug", "result_label", "formula"]
PARAM_OPTIONAL = [f"{k}{i}" for i in (1, 2, 3, 4) for k in ("label", "val")] + ["expected", "note"]
DATA_REQUIRED = ["slug"]
DATA_OPTIONAL = (
    [f"data{i}" for i in (1, 2, 3, 4)]
    + [f"r{i}_{k}" for i in range(1, 6) for k in ("label", "formula")]
    + [f"exp{i}" for i in range(1, 6)]
    + ["note"]
)

SLUG_RE = re.compile(r"^ex_\d+_\d+_\d+[a-z]?$")
BCELL_RE = re.compile(r"\bB([1-4])\b")
RANGE_RE = re.compile(r"\b([A-D])(\d+):([A-D])(\d+)\b")

# result_label phrasings that mean "area to the right"
RIGHT_RE = re.compile(r">|greater|above|at least|right", re.I)
LEFT_RE = re.compile(r"<|less|below|at most|left", re.I)


class Report:
    def __init__(self, path):
        self.path = path
        self.errors = []
        self.warns = []

    def error(self, slug, msg):
        self.errors.append((slug, msg))

    def warn(self, slug, msg):
        self.warns.append((slug, msg))

    def dump(self):
        name = os.path.basename(self.path)
        if not self.errors and not self.warns:
            print(f"  OK   {name}")
            return
        print(f"  ---- {name}")
        for slug, msg in self.errors:
            print(f"  ERR  {slug:14} {msg}")
        for slug, msg in self.warns:
            print(f"  warn {slug:14} {msg}")


def detect_form(fields):
    if any(f and f.startswith("data") for f in fields) or "r1_formula" in fields:
        return "data"
    return "param"


def is_number(s):
    try:
        float(str(s).strip())
        return True
    except (TypeError, ValueError):
        return False


def check_tail(rep, slug, label, formula):
    """The 6.2.10b guard: region in the label must agree with the formula."""
    f = formula.replace(" ", "").upper()
    complement = f.startswith("=1-") or "1-NORM" in f or "1-BINOM" in f or "1-POISSON" in f
    # Only meaningful for cumulative distribution formulas.
    if "DIST" not in f or "TRUE" not in f:
        return
    if RIGHT_RE.search(label) and not LEFT_RE.search(label) and not complement:
        rep.warn(slug, f"label reads as a RIGHT tail but formula is not a complement: {formula}")
    if LEFT_RE.search(label) and not RIGHT_RE.search(label) and complement:
        rep.warn(slug, f"label reads as a LEFT tail but formula IS a complement: {formula}")


def check_common_formula(rep, slug, formula, where="", label=""):
    tag = f"{where}" if where else ""
    if not formula:
        rep.error(slug, f"{tag}formula is empty")
        return False
    if not formula.strip().startswith("="):
        rep.error(slug, f"{tag}formula does not start with '=': {formula}")
        return False
    # QUARTILE.EXC is the lesson standard. INC is allowed only when the row is
    # deliberately showing both methods, which the label must say (ch3 does this).
    if "QUARTILE.INC" in formula.upper() and "INC" not in label.upper():
        rep.warn(
            slug,
            f"{tag}uses QUARTILE.INC but the label does not say so; "
            "the lesson standard is QUARTILE.EXC",
        )
    return True


def validate_param(rep, rows, fields):
    allowed = set(PARAM_REQUIRED + PARAM_OPTIONAL)
    for f in fields:
        if f and f not in allowed:
            rep.error("(header)", f"unexpected column '{f}'")
    for f in PARAM_REQUIRED:
        if f not in fields:
            rep.error("(header)", f"missing required column '{f}'")

    if "expected" not in fields:
        rep.warn("(file)", "no 'expected' column -- excel_func_shots.py will not verify values")

    for row in rows:
        slug = (row.get("slug") or "").strip()
        formula = (row.get("formula") or "").strip()
        label = (row.get("result_label") or "").strip()

        if not check_common_formula(rep, slug, formula, label=label):
            continue
        if not label:
            rep.error(slug, "result_label is empty")

        # how many B-cells are actually populated
        filled = 0
        for i in (1, 2, 3, 4):
            lab = (row.get(f"label{i}") or "").strip()
            val = (row.get(f"val{i}") or "").strip()
            if lab:
                filled = i
                if not val:
                    rep.error(slug, f"label{i} '{lab}' has no val{i}")
                elif not is_number(val):
                    rep.error(slug, f"val{i} is not numeric: {val!r}")
            elif val:
                rep.error(slug, f"val{i}={val!r} has no label{i} -- it will not be written")

        used = {int(m) for m in BCELL_RE.findall(formula)}
        for b in sorted(used):
            if b > filled:
                rep.error(slug, f"formula references B{b} but only {filled} input row(s) are filled")
        unused = {i for i in range(1, filled + 1)} - used
        if unused:
            rep.warn(slug, f"input row(s) {sorted(unused)} are written but unused by the formula")

        check_tail(rep, slug, label, formula)


def validate_data(rep, rows, fields):
    allowed = set(DATA_REQUIRED + DATA_OPTIONAL)
    for f in fields:
        if f and f not in allowed:
            rep.error("(header)", f"unexpected column '{f}'")

    for row in rows:
        slug = (row.get("slug") or "").strip()

        counts = {}
        for i, col in enumerate("ABCD", start=1):
            raw = (row.get(f"data{i}") or "").strip()
            if not raw:
                continue
            vals = [v for v in raw.split(";") if v.strip() != ""]
            counts[col] = len(vals)
            for v in vals:
                if not is_number(v):
                    rep.error(slug, f"data{i} contains a non-numeric value: {v.strip()!r}")

        any_formula = False
        for k in range(1, 6):
            label = (row.get(f"r{k}_label") or "").strip()
            formula = (row.get(f"r{k}_formula") or "").strip()
            exp = (row.get(f"exp{k}") or "").strip()
            if not (label or formula):
                continue
            any_formula = True
            if label and not formula:
                rep.error(slug, f"r{k}_label '{label}' has no r{k}_formula")
                continue
            if formula and not label:
                rep.error(slug, f"r{k}_formula has no r{k}_label")
            if not check_common_formula(rep, slug, formula, where=f"r{k} ", label=label):
                continue

            for c1, n1, c2, n2 in RANGE_RE.findall(formula):
                if c1 != c2:
                    continue
                have = counts.get(c1)
                if have is None:
                    continue  # references a result cell, not a data column
                want = int(n2) - int(n1) + 1
                if want != have:
                    rep.error(
                        slug,
                        f"r{k} range {c1}{n1}:{c2}{n2} covers {want} cells "
                        f"but column {c1} holds {have} values",
                    )

            if not exp:
                rep.warn(slug, f"r{k} '{label}' has no expected value -- captured unverified")
            elif exp.upper() != "NA" and not is_number(exp):
                rep.error(slug, f"exp{k} is not numeric: {exp!r}")

        if not any_formula:
            rep.error(slug, "row has no formulas at all")


def validate(path):
    rep = Report(path)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        fields = [f.strip() for f in (reader.fieldnames or [])]
        rows = [r for r in reader if (r.get("slug") or "").strip()]

    if not fields:
        rep.error("(file)", "no header row")
        return rep
    if not rows:
        rep.error("(file)", "no data rows")
        return rep

    seen = set()
    for row in rows:
        slug = (row.get("slug") or "").strip()
        if not SLUG_RE.match(slug):
            rep.error(slug or "(blank)", "slug should look like ex_6_2_10a")
        if slug in seen:
            rep.error(slug, "duplicate slug -- the second capture overwrites the first")
        seen.add(slug)

    form = detect_form(fields)
    if form == "data":
        validate_data(rep, rows, fields)
    else:
        validate_param(rep, rows, fields)

    print(f"  [{form}] {len(rows)} rows")
    return rep


def main(argv):
    paths = []
    for a in argv:
        paths.extend(sorted(glob.glob(a)) or [a])
    if not paths:
        print(__doc__)
        return 2

    failed = 0
    for p in paths:
        if not os.path.exists(p):
            print(f"  ERR  {p}: no such file")
            failed += 1
            continue
        rep = validate(p)
        rep.dump()
        if rep.errors:
            failed += 1

    print()
    print(f"{len(paths)} file(s) checked, {failed} with errors")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
