#!/usr/bin/env python3
"""
build_outputs.py - Turn an evaluation pass into BOTH deliverables.

Reads the evaluations JSON (written by the agent, see reference/output_schema.md)
and produces:
  1. A styled Excel scorecard (.xlsx), one row per question, 13 columns.
  2. An interactive HTML evaluation report (assets/report_template.html + data).

It also re-derives the LOD Base Score from each question's lod_breakdown and warns
if the implied Base LOD disagrees with the agent's lod_agent value - a cheap math check.

Usage:
  python3 build_outputs.py --questions outputs/questions.json \
      --evaluations outputs/evaluations.json \
      --xlsx outputs/question_evaluation.xlsx \
      --html outputs/question_evaluation_report.html
"""
import argparse, json, os, sys, datetime, html as _html

GAISE = {"Analyze", "Collect", "Formulate", "Interpret"}
COG = {"understanding", "application", "reasoning"}
QTYPE = {"procedural", "conceptual", "mixed"}

COLUMNS = [
    ("question_id", "Question ID"),
    ("quality_score", "Quality Score"),
    ("quality_rationale", "Quality Rationale"),
    ("udl_score", "UDL Score"),
    ("udl_rationale", "UDL Rationale"),
    ("gaise", "GAISE Component"),
    ("gaise_rationale", "GAISE Rationale"),
    ("skill_objective", "Skill / Objective"),
    ("bloom", "Bloom Level (1-6)"),
    ("cognitive_type", "Cognitive Type"),
    ("question_type", "Question Type"),
    ("lod_agent", "LOD (based on agent)"),
    ("lod_instructional", "LOD (based on tags and data)"),
]


def warn(msg):
    print(f"  [warn] {msg}", file=sys.stderr)


def map_base_lod(base):
    if base <= 0.65:
        return 0
    if base <= 1.35:
        return 1
    return 2


def validate(evals):
    qs = evals.get("questions")
    if not isinstance(qs, list) or not qs:
        sys.exit("ERROR: evaluations JSON needs a non-empty 'questions' array.")
    for i, q in enumerate(qs):
        qid = q.get("question_id", f"#{i}")
        if q.get("skipped"):
            continue
        # value-domain checks
        if q.get("gaise") not in GAISE:
            warn(f"{qid}: gaise {q.get('gaise')!r} not in {sorted(GAISE)}.")
        if q.get("cognitive_type") not in COG:
            warn(f"{qid}: cognitive_type {q.get('cognitive_type')!r} invalid.")
        if q.get("question_type") not in QTYPE:
            warn(f"{qid}: question_type {q.get('question_type')!r} invalid.")
        b = q.get("bloom")
        if not (isinstance(b, int) and 1 <= b <= 6):
            warn(f"{qid}: bloom {b!r} must be int 1-6.")
        for f in ("quality_score", "udl_score"):
            v = q.get(f)
            if not (isinstance(v, int) and 0 <= v <= 10):
                warn(f"{qid}: {f} {v!r} must be int 0-10.")
        for f in ("lod_agent", "lod_instructional"):
            if q.get(f) not in (0, 1, 2):
                warn(f"{qid}: {f} {q.get(f)!r} must be 0/1/2.")
        # LOD math recheck
        bd = q.get("lod_breakdown")
        if isinstance(bd, dict):
            try:
                base = (0.20*bd["C"] + 0.20*bd["S"] + 0.20*bd["M"] + 0.20*bd["D"]
                        + 0.10*bd["R"] + 0.10*bd["Q"] + (0.30 if bd.get("K") else 0))
                implied = map_base_lod(base)
                if abs(base - bd.get("base_score", base)) > 0.011:
                    warn(f"{qid}: base_score {bd.get('base_score')} != recomputed {base:.2f}.")
                if implied != q.get("lod_agent"):
                    warn(f"{qid}: lod_agent {q.get('lod_agent')} but Base Score "
                         f"{base:.2f} maps to {implied}.")
            except (KeyError, TypeError):
                warn(f"{qid}: lod_breakdown missing C/S/M/D/R/Q/K - cannot verify LOD.")
        else:
            warn(f"{qid}: no lod_breakdown - LOD math not verified.")
    return qs


# ---------------------------------------------------------------- Excel
def build_xlsx(qs, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Evaluation"

    header_fill = PatternFill("solid", fgColor="1F4E79")
    alt_fill = PatternFill("solid", fgColor="DCE6F1")
    skip_fill = PatternFill("solid", fgColor="F2DCDB")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hfont = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    dfont = Font(name="Arial", size=10)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left = Alignment(horizontal="left", vertical="center", wrap_text=True)

    centered_keys = {"question_id", "quality_score", "udl_score", "bloom",
                     "cognitive_type", "question_type", "lod_agent", "lod_instructional"}
    widths = {"question_id": 22, "quality_score": 13, "quality_rationale": 55,
              "udl_score": 13, "udl_rationale": 55, "gaise": 16, "gaise_rationale": 55,
              "skill_objective": 50, "bloom": 14, "cognitive_type": 16,
              "question_type": 15, "lod_agent": 22, "lod_instructional": 22}

    # header
    for c, (key, label) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=c, value=label)
        cell.fill = header_fill
        cell.font = hfont
        cell.alignment = center
        cell.border = border
        ws.column_dimensions[get_column_letter(c)].width = widths[key]
    ws.row_dimensions[1].height = 36

    # data
    for r, q in enumerate(qs, start=2):
        skipped = bool(q.get("skipped"))
        for c, (key, _label) in enumerate(COLUMNS, start=1):
            val = q.get(key)
            if skipped and key not in ("question_id",):
                if key in ("quality_score", "udl_score"):
                    val = 0
                elif key in ("lod_agent", "lod_instructional"):
                    val = "N/A"
                elif key in ("gaise", "cognitive_type", "question_type"):
                    val = "N/A"
                elif key == "bloom":
                    val = "N/A"
                elif key.endswith("rationale") or key == "skill_objective":
                    val = q.get(key) or "Record skipped - preview_disabled."
            if val is None:
                val = ""
            cell = ws.cell(row=r, column=c, value=val)
            cell.font = dfont
            cell.alignment = center if key in centered_keys else left
            cell.border = border
            if skipped:
                cell.fill = skip_fill
            elif r % 2 == 0:
                cell.fill = alt_fill

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COLUMNS))}{len(qs)+1}"
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    wb.save(path)
    print(f"  [ok] Excel -> {path} ({len(qs)} rows)")


# ---------------------------------------------------------------- HTML
def build_html(evals, qs, template_path, out_path):
    with open(template_path, encoding="utf-8") as f:
        tpl = f.read()
    payload = {
        "meta": evals.get("meta", {}),
        "generated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "columns": [label for _k, label in COLUMNS],
        "keys": [k for k, _l in COLUMNS],
        "questions": qs,
    }
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out = tpl.replace("/*__DATA__*/null", data)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"  [ok] HTML  -> {out_path}")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_tpl = os.path.normpath(os.path.join(here, "..", "assets", "report_template.html"))
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", help="Scraped question JSON (optional, for context).")
    ap.add_argument("--evaluations", required=True)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--template", default=default_tpl)
    args = ap.parse_args()

    with open(args.evaluations, encoding="utf-8") as f:
        evals = json.load(f)
    qs = validate(evals)
    build_xlsx(qs, args.xlsx)
    build_html(evals, qs, args.template, args.html)
    print("Done.")


if __name__ == "__main__":
    main()
