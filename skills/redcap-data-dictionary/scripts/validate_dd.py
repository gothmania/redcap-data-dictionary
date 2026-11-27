"""Validate a REDCap data dictionary (.xlsx or .csv) before import.

Usage:
    python validate_dd.py <dictionary.xlsx|.csv> [sheet_name]

Without sheet_name, the first sheet is used. Prints ERROR / WARN lines;
exit code 1 if any ERROR is found.
"""
import csv
import re
import sys

COLUMNS = [
    "Variable / Field Name", "Form Name", "Section Header", "Field Type", "Field Label",
    "Choices, Calculations, OR Slider Labels", "Field Note",
    "Text Validation Type OR Show Slider Number", "Text Validation Min", "Text Validation Max",
    "Identifier?", "Branching Logic (Show field only if...)", "Required Field?",
    "Custom Alignment", "Question Number (surveys only)", "Matrix Group Name",
    "Matrix Ranking?", "Field Annotation",
]
TYPES = {"text", "notes", "dropdown", "radio", "checkbox", "yesno", "truefalse",
         "calc", "file", "descriptive", "slider", "sql"}
CHOICE_TYPES = {"dropdown", "radio", "checkbox"}
ALIGN = {"", "LV", "LH", "RV", "RH"}
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
# [field], [field(code)], [event][field] -> capture the field part; ignore smart variables
REF_RE = re.compile(r"\[([a-z][a-z0-9_]*)(?:\(([^)]*)\))?(?::[a-z\-]+)?\]")
PIPE_RE = re.compile(r"\{([a-z][a-z0-9_]*)(?::[a-z\-]+)?\}")
# @NONEOFTHEABOVE='1,2' / "1,2" / 1 -> group 2 (quoted) or 3 (unquoted)
NOTA_RE = re.compile(r"@NONEOFTHEABOVE\s*=\s*(?:(['\"])(.*?)\1|([^\s'\"]+))", re.I)
# Checkbox option labels that should clear the other options (English and Vietnamese)
EXCLUSIVE_RE = re.compile(
    r"^\W*(none\b|no symptoms?\b|not used\b|"
    r"(do not|don't|dont|can't|cannot) (know|remember|recall)\b|not sure\b|unsure\b|unknown\b|"
    r"refused?\b|prefer not\b|not applicable\b|n/?a\b|"
    r"không (có|dùng|biết|chắc|nhớ|rõ|muốn trả lời|áp dụng)\b|từ chối\b)",
    re.I)
SMART = {"record-name", "event-name", "user-name", "survey-date-completed", "first-event-name",
         "previous-event-name", "next-event-name", "arm-number", "instance", "current-instance"}


def load(path, sheet):
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    else:
        from openpyxl import load_workbook
        wb = load_workbook(path, data_only=True)
        ws = wb[sheet] if sheet else wb.worksheets[0]
        rows = [["" if v is None else str(v) for v in r] for r in ws.iter_rows(values_only=True)]
    rows = [r + [""] * (18 - len(r)) for r in rows if any(str(c).strip() for c in r)]
    return rows[0], [dict(zip(COLUMNS, [c.strip() if isinstance(c, str) else c for c in r[:18]]))
                     for r in rows[1:]]


def parse_choices(s):
    out = []
    for part in s.split("|"):
        if "," not in part:
            return None
        code, label = part.split(",", 1)
        out.append((code.strip(), label.strip()))
    return out


def check_none_of_above(n, t, parsed, annot, E, Wn):
    """Check @NONEOFTHEABOVE against checkbox options that should be exclusive."""
    tags = NOTA_RE.findall(annot)
    if tags and t != "checkbox":
        Wn(n, "@NONEOFTHEABOVE is only meaningful on checkbox fields")
    if len(tags) > 1:
        E(n, "@NONEOFTHEABOVE appears more than once; list all codes in one tag, e.g. '97,98,99'")
    if t != "checkbox" or not parsed:
        return
    tagged = {c.strip() for tag in tags for c in (tag[1] or tag[2]).split(",") if c.strip()}
    codes = {c for c, _ in parsed}
    for c in sorted(tagged - codes):
        E(n, "@NONEOFTHEABOVE code '%s' not in choices" % c)
    for c, label in parsed:
        if c not in tagged and EXCLUSIVE_RE.match(label.replace("’", "'")):
            Wn(n, "option %s ('%s') looks exclusive; add its code to @NONEOFTHEABOVE" % (c, label))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.stdout.reconfigure(encoding="utf-8")
    header, fields = load(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    errors, warns = [], []
    E = lambda n, m: errors.append("ERROR %s: %s" % (n, m))
    Wn = lambda n, m: warns.append("WARN  %s: %s" % (n, m))

    if [h.strip() for h in header[:18]] != COLUMNS:
        E("header", "column names/order differ from the 18 REDCap columns")

    names, choices_of, type_of = [], {}, {}
    for f in fields:
        n = f["Variable / Field Name"]
        names.append(n)
        type_of[n] = f["Field Type"]
        if f["Field Type"] in CHOICE_TYPES:
            choices_of[n] = parse_choices(f["Choices, Calculations, OR Slider Labels"] or "") or []
    known = set(names)

    if not fields:
        E("file", "no fields found")
    elif fields[0]["Field Type"] != "text":
        E(names[0], "first field (record ID) must be a text field")
    elif names[0] != "record_id":
        Wn(names[0], "first field is the record ID; 'record_id' is the conventional name")
    seen = set()
    for n in names:
        if n in seen:
            E(n, "duplicate variable name")
        seen.add(n)

    prev_matrix, matrix_sig, closed = None, {}, set()
    for i, f in enumerate(fields):
        n, t = f["Variable / Field Name"], f["Field Type"]
        if not NAME_RE.match(n or ""):
            E(n or "row %d" % (i + 2), "invalid variable name (lowercase, start with letter, a-z0-9_)")
        if len(n) > 100:
            E(n, "name longer than 100 characters")
        elif len(n) > 26:
            Wn(n, "name longer than 26 characters (%d)" % len(n))
        if not NAME_RE.match(f["Form Name"] or ""):
            E(n, "invalid or empty form name")
        if t not in TYPES:
            E(n, "unknown field type '%s'" % t)
        ch = f["Choices, Calculations, OR Slider Labels"]
        if t in CHOICE_TYPES:
            parsed = parse_choices(ch or "")
            if not parsed:
                E(n, "missing or malformed choices (expected 'code, label | code, label')")
            else:
                codes = [c for c, _ in parsed]
                if len(set(codes)) != len(codes):
                    E(n, "duplicate choice codes")
                for c in codes:
                    if not re.match(r"^[A-Za-z0-9_.\-]+$", c):
                        E(n, "invalid choice code '%s'" % c)
        check_none_of_above(n, t, parsed if t in CHOICE_TYPES else None,
                            f["Field Annotation"] or "", E, Wn)
        if t == "calc" and not ch:
            E(n, "calc field without calculation")
        if f["Text Validation Type OR Show Slider Number"] and t not in ("text", "slider", "file"):
            E(n, "validation type set on a non-text field")
        if t == "file" and f["Text Validation Type OR Show Slider Number"] not in ("", "signature"):
            E(n, "file fields accept only 'signature' validation")
        for col in ("Identifier?", "Required Field?", "Matrix Ranking?"):
            if f[col] not in ("", "y"):
                E(n, "'%s' must be 'y' or blank" % col)
        if f["Custom Alignment"] not in ALIGN:
            E(n, "custom alignment must be LV, LH, RV or RH")
        mn, mx = f["Text Validation Min"], f["Text Validation Max"]
        try:
            if mn and mx and float(mn) > float(mx):
                E(n, "validation min > max")
        except ValueError:
            pass

        # references in logic, calcs, min/max, labels, notes, annotations
        for col in ("Branching Logic (Show field only if...)", "Choices, Calculations, OR Slider Labels",
                    "Text Validation Min", "Text Validation Max", "Field Label", "Field Note",
                    "Field Annotation", "Section Header"):
            text = f[col] or ""
            if col == "Choices, Calculations, OR Slider Labels" and t != "calc":
                continue
            for ref, code in REF_RE.findall(text):
                if ref in SMART:
                    continue
                if ref not in known:
                    E(n, "%s references unknown field [%s]" % (col.split(" (")[0], ref))
                elif code:
                    if type_of[ref] != "checkbox":
                        E(n, "[%s(%s)] used but %s is not a checkbox" % (ref, code, ref))
                    elif code not in [c for c, _ in choices_of.get(ref, [])]:
                        E(n, "[%s(%s)]: code %s not in choices" % (ref, code, code))
                elif type_of[ref] == "checkbox" and col.startswith("Branching"):
                    E(n, "checkbox [%s] must be referenced as [%s(code)]" % (ref, ref))
            for ref in PIPE_RE.findall(text):
                if ref not in known and ref not in SMART:
                    E(n, "%s pipes unknown field {%s}" % (col.split(" (")[0], ref))

        # matrix groups
        m = f["Matrix Group Name"]
        if m:
            if m in closed:
                E(n, "matrix group '%s' is not contiguous" % m)
            sig = (t, ch)
            if m not in matrix_sig:
                matrix_sig[m] = sig
            else:
                if matrix_sig[m] != sig:
                    E(n, "matrix group '%s': type/choices differ from first field" % m)
                if f["Section Header"]:
                    E(n, "section header inside matrix group '%s' (only first field allowed)" % m)
            if t not in ("radio", "checkbox"):
                E(n, "matrix fields must be radio or checkbox")
        if prev_matrix and prev_matrix != m:
            closed.add(prev_matrix)
        prev_matrix = m

    for line in errors + warns:
        print(line)
    print("\n%d fields, %d errors, %d warnings" % (len(fields), len(errors), len(warns)))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
