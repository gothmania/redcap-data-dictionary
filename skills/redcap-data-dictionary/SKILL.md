---
name: redcap-data-dictionary
description: Translate a case report form (CRF, usually a Word .docx or .doc in English or Vietnamese) into a REDCap data dictionary Excel file that can be reviewed, edited, and exported to CSV for import into REDCap to build data entry instruments. Use when the user wants to convert a CRF, questionnaire, or survey form into a REDCap data dictionary, build or check a REDCap instrument from a document, validate an existing REDCap data dictionary (xlsx/csv), or export one to CSV.
---

# CRF to REDCap Data Dictionary

Converts a CRF into a REDCap data dictionary (.xlsx), validates it, and exports CSV for
REDCap import (Project Setup → Data Dictionary → Upload).

Skill folder layout (`<skill>` = the folder containing this file):

| Path | Purpose |
|---|---|
| `references/crf_mapping_rules.md` | **Read first.** How CRF elements map to REDCap fields (EN + VN cue phrases, naming, types, codes, branching, matrix, output format, checks). |
| `references/redcap_reference.md` | REDCap data dictionary syntax: columns, field types, validation types, logic, calc functions, action tags, piping, embedding. |
| `examples/usmle_survey_spec.json` | Worked example: a Vietnamese member survey (.doc) converted to a spec (32 fields): multiple-choice questions with "Other, specify", chained skip instructions, `@NONEOFTHEABOVE`, open-ended questions, and Review notes. |
| `examples/usmle_survey.docx` | The source CRF for the worked example (Vietnamese member survey). |
| `examples/usmle_survey_data_dictionary.csv` | The final REDCap data dictionary CSV produced from the worked example. |
| `scripts/extract_docx.py` | Dump a Word CRF (paragraphs, tables, numbering, checkbox glyphs) to text. Reads .docx directly; converts .doc/.rtf/.odt to a temporary .docx first via LibreOffice or Microsoft Word (original untouched). No Python dependencies. |
| `scripts/build_dd.py` | Build the formatted .xlsx from a JSON spec (dictionary sheet + Review notes sheet). Needs `openpyxl`. |
| `scripts/validate_dd.py` | Check an .xlsx/.csv dictionary before import. Exit code 1 on errors. |
| `scripts/export_csv.py` | Export the dictionary sheet to UTF-8 CSV. |

## Workflow

1. **Extract the CRF.**
   `python <skill>/scripts/extract_docx.py "<crf.docx|crf.doc>" <scratch>/crf.txt` and read the output in full.
   Legacy .doc/.rtf/.odt files are converted automatically; if neither LibreOffice nor Word is available,
   ask the user to save the file as .docx. For PDF CRFs, use the pdf skill to extract text/tables instead. If the user provides a reference
   dictionary from their own projects, read it and follow its conventions where they differ from the defaults.

2. **Read** `references/crf_mapping_rules.md` (always) and `references/redcap_reference.md` (when unsure
   of syntax). Skim `examples/usmle_survey_spec.json` for the expected spec style.

3. **Ask before building** only about decisions that change the structure, offering the defaults:
   - Label language: keep the CRF's language (default) / translate / bilingual sheets.
   - Choice codes: as printed in the CRF (default) / a project convention (e.g. Yes=1, No=0, 97/98/99).
   - Instruments: one instrument with section headers (default) / one per CRF part.
   - Data entry mode: interviewer / staff entry (default) / self-administered survey (enables survey action tags).
   Smaller ambiguities (single vs multiple answer not stated, ranges, missing codes) are not questions:
   take the default from the rules and log them in Review notes.

4. **Write the JSON spec** (format documented in `scripts/build_dd.py`) to a scratch location.
   Go item by item through the CRF; do not drop or merge items. For each assumption, inferred code,
   or wording fix, add an entry to `notes` (English; `confirm: "Yes"` when the user must decide).
   For long CRFs, a small Python script that generates the spec (helpers for radio / checkbox /
   matrix rows) is less error-prone than hand-writing JSON.

5. **Build.**
   `python <skill>/scripts/build_dd.py <spec.json> "<Project> Data Dictionary <EN|VN> <YYMMDD>.xlsx"`
   (follow the user's file-naming convention if they have one).

6. **Validate.** `python <skill>/scripts/validate_dd.py "<output.xlsx>" <sheet>`. Fix every ERROR in the
   spec and rebuild; review each WARN. Then re-read the built sheet and check against the CRF:
   every item present, codes match the printed codes, skip instructions became branching logic,
   "Other, specify" fields exist, matrix groups are correct.

7. **Report** to the user: field count, structure, validation result, and the Review-notes items that
   need confirmation. Do not claim it imports into REDCap unless the user has imported it.

8. **CSV export** (when asked, or after the user has edited the xlsx):
   `python <skill>/scripts/validate_dd.py "<edited.xlsx>"` then
   `python <skill>/scripts/export_csv.py "<edited.xlsx>" "<name>.csv" [sheet]`.
   Exports only the dictionary sheet, UTF-8 (add `--bom` if the user will reopen the CSV in Excel).
   If the user exports from Excel themselves, tell them to use "CSV UTF-8" so accented text survives.

## Key rules (summary; details in the rules file)

- `record_id` first; then paper header fields, intro (descriptive), consent (radio); later fields branch on consent.
- Labels verbatim in the CRF's language, prefixed with the CRF question number; variable names always English snake_case, ≤ 26 chars.
- Codes exactly as printed; never renumber.
- Single answer → `radio`; "multiple answers" → `checkbox`; shared-scale grid → `radio` matrix group.
- Checkbox options "None", "Don't know / Not sure", "Refused / Prefer not to answer", "Not applicable" → all their codes in one `@NONEOFTHEABOVE='97,98,99'` tag.
- "Other, specify" → `<parent>_oth` text with branching (`[x] = 'code'` or `[x(code)] = '1'`), inheriting the parent's conditions.
- Skip instructions → branching on the skipped questions; children inherit parent conditions.
- Required = `y` on data fields; Identifier = `y` on direct identifiers.
- Survey-only action tags only for self-administered surveys.

## Pitfalls

- Checkbox fields in logic must be `[field(code)]`, never `[field]`.
- A Section Header inside a matrix group (after its first row) breaks the matrix; split the group instead.
- Matrix rows must share identical choices strings, including spacing and punctuation.
- Validation min/max may reference fields (`[age]`); check these references, because typos there are not obvious.
- REDCap features change between versions; if unsure whether a feature or action tag exists on the user's
  instance, say so and suggest checking the instance's Online Designer / Action Tags help.
