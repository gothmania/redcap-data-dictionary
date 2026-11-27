"""Export the dictionary sheet of a REDCap data dictionary workbook to a UTF-8 CSV.

Usage:
    python export_csv.py <dictionary.xlsx> <output.csv> [sheet_name] [--bom]

Only the dictionary sheet is exported (default: first sheet). Empty rows are dropped.
--bom writes a UTF-8 byte-order mark (lets Excel display accents when reopening the CSV;
REDCap accepts both).
"""
import csv
import sys

from openpyxl import load_workbook


def main():
    args = [a for a in sys.argv[1:] if a != "--bom"]
    if len(args) < 2:
        sys.exit(__doc__)
    wb = load_workbook(args[0], data_only=True)
    ws = wb[args[2]] if len(args) > 2 else wb.worksheets[0]
    enc = "utf-8-sig" if "--bom" in sys.argv else "utf-8"
    n = 0
    with open(args[1], "w", encoding=enc, newline="") as f:
        w = csv.writer(f)
        for row in ws.iter_rows(values_only=True):
            vals = ["" if v is None else str(v) for v in row[:18]]
            if any(v.strip() for v in vals):
                w.writerow(vals + [""] * (18 - len(vals)))
                n += 1
    print("Wrote %d rows (incl. header) from sheet '%s' to %s" % (n, ws.title, args[1]))


if __name__ == "__main__":
    main()
