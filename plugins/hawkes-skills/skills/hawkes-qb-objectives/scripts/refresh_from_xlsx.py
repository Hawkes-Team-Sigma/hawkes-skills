#!/usr/bin/env python3
"""Rebuild the bundled objective snapshot from the source workbook.

Run this whenever Master_Objective / FrmWork Table / FrameWork change, so the
bank the matcher uses stays current.

    python refresh_from_xlsx.py "/path/to/BEG4CQL.xlsx"

Writes:  ../data/objectives_bank.json   (Master_Objective + FrmWork Table, merged & de-duplicated)
         ../data/framework.json         (FrameWork subtopic taxonomy + id scheme)

Requires: openpyxl  (pip install openpyxl)
"""
import openpyxl, json, re, sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def norm(s):
    s = re.sub(r"[^a-z0-9 ]", " ", str(s or "").lower())
    return " ".join(s.split())

def main():
    if len(sys.argv) != 2:
        sys.exit("usage: refresh_from_xlsx.py /path/to/BEG4CQL.xlsx")
    wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)

    def rows(sheet):
        ws = wb[sheet]; hdr = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if any(c not in (None, "") for c in r):
                yield dict(zip(hdr, r))

    bank = {}
    for r in rows("FrmWork Table"):
        o = r.get("ObjectiveName")
        if not o: continue
        bank[norm(o)] = {
            "objective": str(o).strip(), "objectiveId": r.get("ObjectiveID"),
            "unit": (str(r.get("ObjectiveID") or "").split("-")[0] or None),
            "topicId": r.get("TopicID"), "topic": r.get("TopicName"),
            "subtopicId": r.get("SubtopicID"), "subtopic": r.get("SubtopicName"),
            "cognitiveType": r.get("CognitiveType"), "gaise": r.get("GAISE"), "source": "framework"}
    for r in rows("Master_Objective"):
        o = r.get("objective")
        if not o: continue
        k = norm(o)
        if k in bank:
            bank[k].setdefault("questionType", r.get("Question Type")); continue
        bank[k] = {
            "objective": str(o).strip(),
            "objectiveId": (r.get("ObjectiveID") if r.get("ObjectiveID") != "NEW" else None),
            "newObjectiveId": r.get("NewObjectiveID"), "topic": r.get("MainObjective"),
            "subtopic": r.get("SubObjective"), "questionType": r.get("Question Type"),
            "unit": (str(r.get("NewObjectiveID") or "").split("-")[0] or None), "source": "master"}
    banklist = sorted(bank.values(), key=lambda e: (e.get("topic") or "", e["objective"]))
    (DATA / "objectives_bank.json").write_text(
        json.dumps({"count": len(banklist), "objectives": banklist}, ensure_ascii=False, indent=1),
        encoding="utf-8")

    fw = []
    for r in rows("FrameWork"):
        if not r.get("UnitCode"): continue
        fw.append({"chapter": r.get("ChNum"), "chapterName": r.get("Chapter"), "unit": r.get("UnitCode"),
                   "topic": r.get("Topic"), "subNum": r.get("SUb"), "subtopic": r.get("Sub-Topic"),
                   "textbookObjective": r.get("Textbook objectives"), "gaise": r.get("GAISE"),
                   "recommendedVerb": r.get("Recommended Verb") or r.get("Verb"),
                   "questionType": r.get("Question Type"), "bloom": r.get("Bloom's Level")})
    (DATA / "framework.json").write_text(
        json.dumps({"count": len(fw),
                    "cognitiveTypeCodes": {"R": "Reasoning", "U": "Understanding", "A": "Application"},
                    "objectiveIdScheme": "{UnitCode}-{SubNum}-{CognitiveType}-{seq2}  e.g. DS-10-R-04",
                    "subtopics": fw}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"refreshed: {len(banklist)} objectives, {len(fw)} framework subtopics")

if __name__ == "__main__":
    main()
