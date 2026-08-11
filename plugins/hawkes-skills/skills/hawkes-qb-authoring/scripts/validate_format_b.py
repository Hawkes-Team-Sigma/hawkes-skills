#!/usr/bin/env python3
"""Pre-flight validator for a Format B writer-input JSON.

Catches the failure modes that cost the most time:
  - array instead of single object (Format A confusion)
  - missing required top-level fields
  - non-UUID id-typed fields (-> 400 Bad Request)
  - wrong/absent _writerMode
  - non-empty iterations[] (Format B should ship empty)
  - hint/solution/GEE bodies using <br /><br /> without the \\n separator
    (-> blank Header in the saved question, a silent failure)

Exit code 0 = clean (warnings allowed), 1 = errors found.

THIS IS THE STRUCTURAL PRE-FLIGHT ONLY -- it checks the shape QB rejects on save.
It does NOT check the house conventions (tutor headers, data tables, expression
spacing, <var>/<em>, \\eqalign, TextBoxSize, DecimalAccuracy, accessibility).
Those live in the full validator and it is the one to run before delivery:

    hawkes-beg-authoring-rules/scripts/validate_format_b.py

Run both. This one first (a 400 on save wastes the round trip), then that one.
Deliberately not merged: this file has to stay dependency-free and fast enough to
run on every write, and duplicating 900 lines of conventions here would guarantee
the two copies drift.

Usage:
    python validate_format_b.py question.json
"""
import json
import re
import sys

UUID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I
)
REQUIRED = [
    "questionId", "name", "folder", "difficulty", "scenario", "answerType",
    "questionStatement", "_writerMode", "variables", "iterations",
    "expressions", "visuals", "steps",
]
# After JSON parsing the GOOD separator is <br /> + real newline + <br />.
# The BAD separator is two <br /> tags adjacent with no newline between them
# (only spaces/tabs). [^\S\n] = whitespace that is NOT a newline.
BAD_SEP = re.compile(r"<br\s*/?>[^\S\n]*<br\s*/?>")


def check_uuid(errors, label, val):
    if not (isinstance(val, str) and UUID_RE.match(val)):
        errors.append(f"bad UUID: {label} = {val!r}")


def walk_for_separators(node, path, warnings):
    """Flag bodies that look like tutor prose using the wrong separator."""
    if isinstance(node, dict):
        for k, v in node.items():
            lk = k.lower()
            if isinstance(v, str) and lk in (
                "hint", "solution", "gee", "generalexplainerror",
                "explainerror", "hinthtml", "solutionhtml",
            ):
                if BAD_SEP.search(v):
                    warnings.append(
                        f"{path}.{k}: <br /> tags adjacent with no newline. "
                        f"If this was meant as the Header/Body DIVIDER the "
                        f"Header will render blank -- it needs a real newline "
                        f"between the two tags. If it is an ordinary paragraph "
                        f"break between non-div lines it is correct as-is "
                        f"(SEP_PARA). Note two <br /> is NOT correct around a "
                        f"<div>: that is <br />&nbsp; in front, one <br /> "
                        f"behind (beg-authoring-rules SKILL.md 5b).")
            walk_for_separators(v, f"{path}.{k}", warnings)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            walk_for_separators(item, f"{path}[{i}]", warnings)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: validate_format_b.py question.json")
    with open(sys.argv[1]) as f:
        data = json.load(f)

    errors, warnings = [], []

    if isinstance(data, list):
        sys.exit("FAIL: top level is an array. Format B is a single object "
                 "{...}. (This looks like Format A — scraped output.)")

    for field in REQUIRED:
        if field not in data:
            errors.append(f"missing required field: {field}")

    if data.get("_writerMode") != "nativeSynthesis":
        errors.append(
            f'_writerMode should be "nativeSynthesis", got '
            f'{data.get("_writerMode")!r}')

    if data.get("iterations"):
        warnings.append("iterations[] is non-empty; Format B usually ships "
                        "empty (writer populates iterations).")

    check_uuid(errors, "questionId", data.get("questionId"))
    for i, v in enumerate(data.get("variables", []) or []):
        if isinstance(v, dict):
            check_uuid(errors, f"variables[{i}].id", v.get("id"))
    for i, vis in enumerate(data.get("visuals", []) or []):
        if isinstance(vis, dict):
            check_uuid(errors, f"visuals[{i}].graphId", vis.get("graphId"))
    for i, e in enumerate(data.get("expressions", []) or []):
        if isinstance(e, dict):
            check_uuid(errors, f"expressions[{i}].id", e.get("id"))

    walk_for_separators(data, "root", warnings)

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    if errors:
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s) — NOT ready to save.")
        sys.exit(1)
    print(f"\nOK — 0 errors, {len(warnings)} warning(s). Ready to load.")


if __name__ == "__main__":
    main()
