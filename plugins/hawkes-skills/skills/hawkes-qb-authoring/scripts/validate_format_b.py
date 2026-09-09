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
  - a step (or SBS sub-step) with no answers, no correct answer, or no correct
    answer at 100 credit (-> the server rejects, or scores the step wrong)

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


def is_fr(step):
    return str(step.get("answerType", "") or "").lower() in (
        "freeresponse", "fr")


def is_correct(ans, fr):
    """Mirror the writer exactly. The two paths differ, and it matters.

    MC  (writer: `!!qa.isCorrect`)      -> absent isCorrect means INCORRECT.
    FR  (writer: `qa.isCorrect !== false`) -> absent isCorrect means CORRECT;
        only an explicit false makes an FR answer wrong.

    75 SBS sub-steps in the live BEG4 library rely on the FR behaviour, so a
    validator that demanded an explicit isCorrect on FR would be wrong, not
    strict.
    """
    if fr:
        return ans.get("isCorrect") is not False
    return bool(ans.get("isCorrect"))


def effective_credit(ans, fr):
    """Credit the writer will send: explicit `credit`, else derived."""
    if ans.get("credit") is not None:
        try:
            return float(ans["credit"])
        except (TypeError, ValueError):
            return None
    if fr:
        return 0.0 if ans.get("isCorrect") is False else 100.0
    return 100.0 if ans.get("isCorrect") else 0.0


def check_answers(errors, warnings, label, step):
    """Every step needs answers, a correct one, and a correct one worth 100.

    Server rule (Hawkes bulk-upload reference 3.1.1/3.1.2): at least one answer,
    and at least one correct answer at CreditPercentage 100. Format B has no
    ShowAsCorrectAnswer -- the writer derives it, along with Correct and
    CreditPercentage, from `isCorrect` + `credit`. So those two are what we can
    check here.
    """
    answers = step.get("answers")
    if not isinstance(answers, list) or not answers:
        errors.append(f"{label}: no answers.")
        return

    fr = is_fr(step)
    answers = [a for a in answers if isinstance(a, dict)]
    correct = [a for a in answers if is_correct(a, fr)]

    if not correct:
        errors.append(
            f"{label}: no correct answer. "
            + ("Every FR answer is explicitly isCorrect: false."
               if fr else
               "No MC answer has isCorrect: true -- note MC needs it set "
               "explicitly, unlike FR."))
        return

    if not any(effective_credit(a, fr) == 100.0 for a in correct):
        errors.append(
            f"{label}: {len(correct)} correct answer(s) but none at 100 credit. "
            f"At least one must be worth 100.")

    if not fr and len(correct) > 1:
        warnings.append(
            f"{label}: {len(correct)} correct MC answers -- v2.11.41+ saves "
            f"this as Mode='Checkbox' (select all that apply). Fine if the "
            f"question is select-all; check it isn't a stray isCorrect flag.")


def check_all_steps(errors, warnings, data):
    steps = data.get("steps")
    if not isinstance(steps, list) or not steps:
        errors.append("steps[] is missing or empty.")
        return
    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            errors.append(f"steps[{i}] is not an object.")
            continue
        check_answers(errors, warnings, f"steps[{i}]", step)
        for j, sbs in enumerate(step.get("stepByStep") or []):
            if isinstance(sbs, dict):
                check_answers(
                    errors, warnings, f"steps[{i}].stepByStep[{j}]", sbs)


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

    # CORRECTED 2026-09-09. This was `!= "nativeSynthesis"`, which reported an
    # ERROR on every multi-step question in the bank -- 127 files whose mode is
    # documented as valid in FORMAT_B_SCHEMA and accepted by the house-rules
    # validator. A gate that fails correct files is a gate people learn to
    # ignore, which is how the real findings in the same run got skipped.
    if data.get("_writerMode") not in ("nativeSynthesis", "multiStepMixed"):
        errors.append(
            f'_writerMode should be "nativeSynthesis" or "multiStepMixed", got '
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

    check_all_steps(errors, warnings, data)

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
