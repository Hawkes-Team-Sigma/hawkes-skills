#!/usr/bin/env python3
"""Pre-flight validator for a Format B writer-input JSON.

Catches the failure modes that cost the most time:
  - array instead of single object (Format A confusion)
  - missing required top-level fields
  - non-UUID id-typed fields (-> 400 Bad Request)
  - wrong/absent _writerMode
  - non-empty iterations[] (Format B should ship empty)
  - tutor-header STANDARD violations (see check_tutor_standard) -> these are the
    rule that kept getting missed by hand; they are now hard ERRORS.
  - QB editor standards, 2026-07-31: a GEE Header that does not close with
    "<br />&nbsp;", and any fake list (&bull; / dashes / hand-numbered lines
    separated by <br />) where <ol><li> or <ul><li> belongs.

Exit code 0 = clean (warnings allowed), 1 = errors found.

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

# The Header/Content DIVIDER Hawkes renders: two <br> with a newline between
# them. The first one in a tutor field splits Header (above) from Body (below).
DIVIDER = re.compile(r"<br\s*/?>\s*\n\s*<br\s*/?>")
# A paragraph break with NO newline. Valid inside body content, but if it is the
# ONLY separator in a tutor field there is no divider and the Header goes blank.
PARA_NObr = re.compile(r"<br\s*/?>[^\S\n]*<br\s*/?>(?!\s*\n)")
# Visual markup: a graph (SVG), a data table, or an image.
VISUAL = re.compile(r"<svg\b|<table\b|<img\b", re.I)
# A centered data display that renders a table/data via an expression or variable ref
# (e.g. <div style="text-align:center">@Expression[39]</div>). Counts as a visual.
DATA_DIV = re.compile(r'<div[^>]*text-align:\s*center[^>]*>\s*@(?:Expression|Variable)', re.I)

ASKED = "You were asked to"
REDIRECT_TAIL = "try again."
# The EE closing redirect sits on its own line, preceded by the divider.
REDIRECT_OPEN = "You may want to"
REDIRECT_ON_OWN_LINE = re.compile(
    r"<br\s*/?>\s*\n\s*<br\s*/?>\s*\n?" + re.escape(REDIRECT_OPEN))

# --- QB editor standards, 2026-07-31 -------------------------------------
# A GEE Header must close with "<br />&nbsp;" so a blank line renders between
# the restated question and the sentence below the divider.
GEE_NBSP_TAIL = re.compile(r"<br\s*/?>\s*&nbsp;\s*$", re.I)
# Fake list markers. Real lists use <ol><li> / <ul><li>. Each pattern only
# matches a marker in LIST POSITION (start of the field, or right after a <br>
# / block tag) — a bullet char used as inline punctuation is allowed.
# An em-dash is set closed - no space or &nbsp; on either side. All three
# encodings the repo mixes are checked. A newline beside a dash is markup
# formatting (it follows a <br />), not a space, so it is not flagged.
EM_DASH = r"(?:&mdash;|&#8212;|&#x2014;|—)"
SPACED_EM_DASH = re.compile(r"(?:[ \t]|&nbsp;)" + EM_DASH
                            + r"|" + EM_DASH + r"(?:[ \t]|&nbsp;)")

_LIST_POS = r"(?:^|<br\s*/?>|<p\b[^>]*>|<div\b[^>]*>)\s*"
BULLET_CHAR = re.compile(_LIST_POS + r"(?:&bull;|&#8226;|&#x2022;|•)", re.I)
DASH_LIST = re.compile(_LIST_POS + r"[-–—]\s+\S", re.I)
NUM_LIST = re.compile(_LIST_POS + r"\d+[.)]\s+\S", re.I)


def check_uuid(errors, label, val):
    if not (isinstance(val, str) and UUID_RE.match(val)):
        errors.append(f"bad UUID: {label} = {val!r}")


def tutor_header(value):
    """Return the Header region (text before the first divider)."""
    return DIVIDER.split(value, maxsplit=1)[0]


def visual_ref_set(data):
    """Refs like @Variable.VAR[E] for any variable column holding a graph/table/img."""
    refs = set()
    for v in data.get("variables", []) or []:
        if not isinstance(v, dict):
            continue
        name = v.get("name")
        cols = set()
        for row in v.get("set") or []:
            if isinstance(row, list):
                for ci, cell in enumerate(row):
                    if isinstance(cell, str) and VISUAL.search(cell):
                        cols.add(ci)
        for ci in cols:
            refs.add(f"@Variable.{name}[{chr(ord('A') + ci)}]")
    return refs


def check_tutor_standard(data, errors, warnings):
    """Enforce the Hawkes tutor STANDARD:

    GEE / Hint / Solution / SBS header  ->  first paragraph (the Header) must
        start with "You were asked to ..." AND, if the question shows a graph
        or table, that graph/table must appear in the Header (not only the body).
    Per-distractor EE  ->  must NOT carry the "You were asked to" header, must
        NOT repeat the graph/table, and should close with "... try again."
    """
    vrefs = visual_ref_set(data)

    def has_visual(text):
        return bool(VISUAL.search(text)) or bool(DATA_DIV.search(text)) or any(r in text for r in vrefs)

    def check_header_field(label, value, stmt_has_visual, is_gee=False):
        if not (isinstance(value, str) and value.strip()):
            return
        if not DIVIDER.search(value):
            errors.append(f"{label}: no Header/Body divider "
                          f"('<br />\\n<br />\\n') — Header will be blank")
        head = tutor_header(value)
        if not head.lstrip().startswith(ASKED):
            errors.append(f"{label}: Header must start with '{ASKED} ...'")
        if stmt_has_visual and not has_visual(head):
            errors.append(f"{label}: the graph/table must be IN the Header "
                          f"(after '{ASKED} ...'), not only in the body")
        # QB editor standard 2026-07-31: GEE Header closes with <br />&nbsp;
        if is_gee and not GEE_NBSP_TAIL.search(head):
            errors.append(f"{label}: GEE Header must end with '<br />&nbsp;' "
                          f"before the divider (blank line before the body)")

    def check_ee_field(label, value):
        if not (isinstance(value, str) and value.strip()):
            return
        if value.lstrip().startswith(ASKED):
            errors.append(f"{label}: per-distractor EE must NOT use the "
                          f"'{ASKED}' header")
        if has_visual(value):
            errors.append(f"{label}: per-distractor EE must not repeat the "
                          f"graph/table")
        if not value.rstrip().endswith(REDIRECT_TAIL):
            warnings.append(f"{label}: EE should end with '... {REDIRECT_TAIL}'")
        # The closing redirect goes on its own line, after the divider - unless
        # the EE is nothing but the redirect, in which case there is no
        # preceding sentence to break from.
        i = value.find(REDIRECT_OPEN)
        if i > 0 and not REDIRECT_ON_OWN_LINE.search(value):
            errors.append(f"{label}: '{REDIRECT_OPEN} ...' must sit on its own "
                          f"line, preceded by '<br />\\n<br />\\n'")

    # In multiStepMixed the shared scenario/graph lives in questionHeader (shown
    # above every step's tutor panel), so a step's tutor header must still carry it.
    qh_visual = has_visual(data.get("questionHeader", "") or "")
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        stmt = step.get("questionStatement", "") or ""
        sv = has_visual(stmt) or qh_visual

        for f in ("hint", "solution", "explainError"):  # explainError = GEE
            check_header_field(f"steps[{si}].{f}", step.get(f), sv,
                               is_gee=(f == "explainError"))

        if step.get("stepByStepHeader"):
            # Shared SBS header: carries the scenario/graph above every sub-step.
            sbh = step["stepByStepHeader"]
            if sv and not has_visual(tutor_header(sbh)):
                errors.append(f"steps[{si}].stepByStepHeader: graph/table must "
                              f"appear in the SBS header")

        for ssi, ss in enumerate(step.get("stepByStep", []) or []):
            if not isinstance(ss, dict):
                continue
            for f in ("hint", "solution", "explainError"):
                check_header_field(f"steps[{si}].stepByStep[{ssi}].{f}",
                                   ss.get(f), sv, is_gee=(f == "explainError"))
            if ss.get("answerType") == "multipleChoice":
                for ai, a in enumerate(ss.get("answers", []) or []):
                    if isinstance(a, dict) and not a.get("isCorrect"):
                        check_ee_field(
                            f"steps[{si}].stepByStep[{ssi}].answers[{ai}].EE",
                            a.get("explainError", ""))

        if step.get("answerType") == "multipleChoice":
            for ai, a in enumerate(step.get("answers", []) or []):
                if isinstance(a, dict) and not a.get("isCorrect"):
                    check_ee_field(f"steps[{si}].answers[{ai}].EE",
                                   a.get("explainError", ""))


def _iter_text_fields(data):
    """Yield (label, text) for every authored HTML field, plus variable cells."""
    for k in ("questionStatement", "questionHeader"):
        if isinstance(data.get(k), str):
            yield k, data[k]
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        for k in ("questionStatement", "hint", "solution", "explainError"):
            if isinstance(step.get(k), str):
                yield f"steps[{si}].{k}", step[k]
        for ai, a in enumerate(step.get("answers", []) or []):
            if isinstance(a, dict) and isinstance(a.get("explainError"), str):
                yield f"steps[{si}].answers[{ai}].EE", a["explainError"]
    for vi, v in enumerate(data.get("variables", []) or []):
        for ri, row in enumerate((v or {}).get("set", []) or []):
            for ci, cell in enumerate(row or []):
                if isinstance(cell, str) and "<table" in cell:
                    yield f"variables[{vi}].set[{ri}][{chr(65+ci)}]", cell


def _iter_every_text(data):
    """Yield (label, text) for EVERY authored string, variable cells included.

    Broader than _iter_text_fields (which only surfaces table-bearing cells) —
    the list-markup rule has to see the variable channel, since a &bull; list
    baked into a column renders exactly like one typed in the field.
    """
    for k in ("questionStatement", "questionHeader"):
        if isinstance(data.get(k), str):
            yield k, data[k]
    for si, step in enumerate(data.get("steps", []) or []):
        if not isinstance(step, dict):
            continue
        for k in ("questionStatement", "questionTemplate", "hint", "solution",
                  "explainError", "stepByStepHeader"):
            if isinstance(step.get(k), str):
                yield f"steps[{si}].{k}", step[k]
        for ai, a in enumerate(step.get("answers", []) or []):
            if not isinstance(a, dict):
                continue
            for k in ("text", "explainError"):
                if isinstance(a.get(k), str):
                    yield f"steps[{si}].answers[{ai}].{k}", a[k]
        for ssi, ss in enumerate(step.get("stepByStep", []) or []):
            if not isinstance(ss, dict):
                continue
            for k in ("questionStatement", "hint", "solution", "explainError"):
                if isinstance(ss.get(k), str):
                    yield f"steps[{si}].stepByStep[{ssi}].{k}", ss[k]
    for vi, v in enumerate(data.get("variables", []) or []):
        for ri, row in enumerate((v or {}).get("set", []) or []):
            for ci, cell in enumerate(row or []):
                if isinstance(cell, str):
                    yield f"variables[{vi}].set[{ri}][{chr(65+ci)}]", cell


def check_list_markup(data, errors, warnings):
    """QB editor standard 2026-07-31: real lists only.

    <ol><li>...</li></ol> for numbered, <ul><li>...</li></ul> for bullets.
    A bullet character or a hand-numbered / dashed run of <br />-separated
    lines is not a list.
    """
    for label, text in _iter_every_text(data):
        if BULLET_CHAR.search(text):
            errors.append(f"{label}: bullet character used as a list marker — "
                          f"use <ul><li>...</li></ul>")
            continue
        # 2+ markers in list position = a pseudo-list, not prose.
        if len(NUM_LIST.findall(text)) >= 2:
            errors.append(f"{label}: hand-numbered lines separated by <br /> — "
                          f"use <ol><li>...</li></ol>")
        elif len(DASH_LIST.findall(text)) >= 2:
            errors.append(f"{label}: dash-prefixed lines separated by <br /> — "
                          f"use <ul><li>...</li></ul>")


MATH_BLOCK = re.compile(r"<math\b.*?</math>", re.S | re.I)
ANY_TAG = re.compile(r"<[^>]+>")
# Signs that belong in notation rather than typed into prose.
MATH_SIGN = re.compile(
    r"&(?:lt|gt|le|ge|ne|asymp|plusmn|times|divide|minus);"
    r"|[≤≥±×÷≠≈−]"
    r"|(?<![\w&#])=(?!=)")
# Content where an "=" is legitimately literal text: the 9-tool technology
# cards, spreadsheet formulas, R/Minitab/SPSS syntax the student types or reads.
TECH_CTX = re.compile(
    r"NORM\.|BINOM\.|=\s*[A-Z]{3,}\(|&lt;-|pnorm|dbinom|invNorm|normalcdf"
    r"|Rguroo|Minitab|SPSS|JMP|Desmos|TI-84|Excel|SUMPRODUCT|STDEV", re.I)


def check_math_notation(data, errors, warnings):
    """WARN on a mathematical sign typed as text instead of set as notation.

    A warning, not an error: technology-block content legitimately contains a
    literal '=' (a spreadsheet formula, an R assignment, a Minitab dialog
    label), and that is not always separable from prose by regex. The author
    judges each hit.
    """
    for label, text in _iter_every_text(data):
        visible = ANY_TAG.sub(" ", MATH_BLOCK.sub(" ", text))
        hits = 0
        for m in MATH_SIGN.finditer(visible):
            ctx = visible[max(0, m.start() - 70):m.start() + 40]
            if TECH_CTX.search(ctx):
                continue                       # tech card - literal by design
            hits += 1
        if hits:
            warnings.append(f"{label}: {hits} mathematical sign(s) typed as "
                            f"text - should be notation via the Expression "
                            f"Builder (ignore if this is tech-block content)")


def check_em_dash(data, errors, warnings):
    """QB editor standard: em-dash is set closed, no space either side."""
    for label, text in _iter_every_text(data):
        n = len(SPACED_EM_DASH.findall(text))
        if n:
            errors.append(f"{label}: {n} em-dash(es) with a space or &nbsp; "
                          f"beside them — set em-dashes closed (word&mdash;word)")


DT_BLOCK = re.compile(r'<table[^>]*class="[^"]*data-table[^"]*"[^>]*>.*?</table>',
                      re.S)
RAW_TD_NUM = re.compile(r'<td>\s*[\d][\d,\.]*\s*</td>')
BTN_BELOW_DIVIDER = re.compile(
    r'</table>\s*(?:<br\s*/?>\s*)+<button[^>]*data-clipboard-target')


def check_house_conventions(data, errors, warnings):
    """Hard-enforce the SME-locked conventions that kept getting missed:
    data-table format (width 500px, caption, Copy Data button directly after
    </table>), Expression-Builder MathML in numeric <td> cells, the
    'You may also use technology' wording, and no font-style:italic."""
    for label, text in _iter_text_fields(data):
        # -- data-table blocks --------------------------------------------
        for m in DT_BLOCK.finditer(text):
            tbl = m.group(0)
            tag = tbl[:tbl.index(">") + 1]
            if not re.search(r'width:\s*500px', tag):
                errors.append(f'{label}: data-table missing style="width: 500px;"')
            if "<caption>" not in tbl:
                errors.append(f"{label}: data-table missing <caption>")
            if "summary=" not in tag:
                warnings.append(f"{label}: data-table missing summary attribute")
            if RAW_TD_NUM.search(tbl):
                errors.append(f"{label}: raw number in a data-table <td> — wrap "
                              f"it in Expression Builder MathML "
                              f"(<td><math ...><mn>value</mn></math></td>)")
        # -- Copy Data button placement -----------------------------------
        if BTN_BELOW_DIVIDER.search(text):
            errors.append(f"{label}: Copy Data button fell BELOW the divider — "
                          f"it must sit directly after </table> "
                          f"(</table><button ...>Copy Data</button>&nbsp;)")
        if (label in ("questionStatement", "questionHeader")
                and DT_BLOCK.search(text) and "Copy Data" not in text):
            errors.append(f"{label}: data-table has no Copy Data button — the "
                          f"button is REQUIRED (after </table>, then &nbsp;)")
        # -- technology sentence wording ----------------------------------
        if "You can also use" in text:
            errors.append(f'{label}: use "You may also use technology…" — '
                          f'never "You can also use"')
        # -- no italic styling (widget markers etc.) ----------------------
        if "font-style:italic" in text:
            errors.append(f"{label}: font-style:italic is banned (widget "
                          f"markers and cards are upright)")
        # -- tech widget must ride with the technology link ---------------
        if ".mp-" in text and "technology-table.html" not in text:
            warnings.append(f"{label}: 9-tool widget present but no "
                            f"'You may also use technology' link sentence")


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

    # tutor-header standard (the rule that kept getting missed)
    check_tutor_standard(data, errors, warnings)

    # house conventions: table format, Copy Data placement, wording, no italics
    check_house_conventions(data, errors, warnings)

    # QB editor standard 2026-07-31: <ol>/<ul> lists, never &bull; or <br /> runs
    check_list_markup(data, errors, warnings)

    # QB editor standard: em-dash set closed, no space either side
    check_em_dash(data, errors, warnings)

    # QB editor standard: math signs set as notation, not typed as text (WARN)
    check_math_notation(data, errors, warnings)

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
