"""Build a formatted REDCap data dictionary (.xlsx) from a JSON field spec.

Usage:
    python build_dd.py <spec.json> <output.xlsx>

Spec format (UTF-8 JSON):
{
  "form": "usmle_survey",           # default Form Name for all fields
  "sheet": "VN",                    # dictionary sheet name (EN / VN)
  "fields": [
    {"name": "a2_sex", "type": "radio", "label": "A2. Giới tính",
     "choices": [[1, "Nam"], [2, "Nữ"]],        # or a ready string "1, Nam | 2, Nữ"
     "section": "...", "note": "...", "val": "integer", "min": 1930, "max": 2006,
     "id": true, "branch": "[consent] = '1'", "req": true,
     "align": "RH", "qnum": "", "matrix": "grp", "rank": false, "annot": "@TODAY",
     "form": "other_form"},        # optional override
    ...
  ],
  "notes": [                        # optional -> "Review notes" sheet
    {"variable": "q16_support", "item": "Q16", "issue": "...",
     "decision": "...", "confirm": "Yes"}
  ]
}

Defaults: Required = y for every field except descriptive / calc (override with "req").
"""
import json
import sys

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill

COLUMNS = [
    "Variable / Field Name",
    "Form Name",
    "Section Header",
    "Field Type",
    "Field Label",
    "Choices, Calculations, OR Slider Labels",
    "Field Note",
    "Text Validation Type OR Show Slider Number",
    "Text Validation Min",
    "Text Validation Max",
    "Identifier?",
    "Branching Logic (Show field only if...)",
    "Required Field?",
    "Custom Alignment",
    "Question Number (surveys only)",
    "Matrix Group Name",
    "Matrix Ranking?",
    "Field Annotation",
]
WIDTHS = [22, 13, 22, 12, 52, 48, 26, 17, 15, 15, 12, 34, 12, 12, 12, 16, 12, 30]
NO_REQUIRED = {"descriptive", "calc"}


def fmt_choices(ch):
    if ch is None or isinstance(ch, str):
        return ch
    return " | ".join("%s, %s" % (c, l) for c, l in ch)


def yn(v):
    return "y" if v else None


def row_for(f, default_form):
    ftype = f["type"]
    req = f.get("req", ftype not in NO_REQUIRED)
    return [
        f["name"],
        f.get("form", default_form),
        f.get("section"),
        ftype,
        f.get("label"),
        fmt_choices(f.get("choices", f.get("calc"))),
        f.get("note"),
        f.get("val"),
        f.get("min"),
        f.get("max"),
        yn(f.get("id")),
        f.get("branch"),
        yn(req),
        f.get("align"),
        f.get("qnum"),
        f.get("matrix"),
        yn(f.get("rank")),
        f.get("annot"),
    ]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)

    wb = Workbook()
    ws = wb.active
    ws.title = spec.get("sheet", "EN")
    ws.append(COLUMNS)
    for f in spec["fields"]:
        ws.append(row_for(f, spec["form"]))

    wrap = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows():
        for c in row:
            c.alignment = wrap
    for c in ws[1]:
        c.font = Font(bold=True)
    for i, w in enumerate(WIDTHS):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    ws.freeze_panes = "B2"

    last = ws.max_row
    rng = "A2:R%d" % last
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=["NOT(ISBLANK($C2))"],
                         fill=PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")))
    ws.conditional_formatting.add(
        rng, FormulaRule(formula=['$D2="descriptive"'],
                         fill=PatternFill("solid", start_color="DDEBF7", end_color="DDEBF7")))

    notes = spec.get("notes")
    if notes:
        ns = wb.create_sheet("Review notes")
        hdr = ["Variable", "CRF item", "Issue", "Decision taken", "Needs confirmation?"]
        ns.append(hdr)
        for n in notes:
            ns.append([n.get("variable"), n.get("item"), n.get("issue"),
                       n.get("decision"), n.get("confirm")])
        for c in ns[1]:
            c.font = Font(bold=True)
        for row in ns.iter_rows():
            for c in row:
                c.alignment = wrap
        for col, w in zip("ABCDE", [22, 10, 60, 60, 14]):
            ns.column_dimensions[col].width = w
        ns.freeze_panes = "A2"

    wb.save(sys.argv[2])
    print("Wrote %d fields to %s" % (len(spec["fields"]), sys.argv[2]))


if __name__ == "__main__":
    main()
