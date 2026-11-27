# REDCap Data Dictionary Skill for Claude

A Claude skill for building [REDCap](https://projectredcap.org/) projects.

## What it does

Turns a case report form (CRF), questionnaire, or survey into a REDCap data dictionary.

- **Input:** a Word CRF (.docx, or .doc/.rtf/.odt), in English or Vietnamese.
- **Output:** a formatted Excel data dictionary (.xlsx) with a *Review notes* sheet listing every assumption that needs your confirmation, plus a UTF-8 CSV ready for REDCap import (Project Setup → Data Dictionary → Upload).
- **Also:** validates an existing data dictionary (.xlsx or .csv) before import, and exports an edited .xlsx to CSV.

What it handles: single and multiple answers (radio / checkbox), "Other, specify" fields, skip instructions as branching logic, matrix grids, `@NONEOFTHEABOVE` for "None / Don't know / Refused" options, required and identifier flags, and survey action tags for self-administered surveys.

### Example

[`skills/redcap-data-dictionary/examples/`](skills/redcap-data-dictionary/examples/) contains a full worked example:

| File | Step |
|---|---|
| `usmle_survey.docx` | Source CRF (a Vietnamese member survey) |
| `usmle_survey_spec.json` | Intermediate field spec (32 fields) |
| `usmle_survey_data_dictionary.csv` | Final REDCap data dictionary |

### Usage

After installing, ask Claude in plain language, for example:

> Convert `my_crf.docx` into a REDCap data dictionary.

> Validate `my_project_DataDictionary.csv` before I import it.

Claude asks a few structural questions first (label language, choice codes, instruments, data entry mode), then builds, validates, and reports what needs your review.

## Installation

### Claude Code (plugin marketplace)

```
/plugin marketplace add gothmania/redcap-data-dictionary
/plugin install redcap-data-dictionary@redcap-data-dictionary
```

### Skills CLI

```
npx skills add gothmania/redcap-data-dictionary
```

### Claude.ai or Claude Desktop

1. Download this repository (Code → Download ZIP) and extract it.
2. Zip the `skills/redcap-data-dictionary` folder on its own.
3. Upload that zip in **Settings → Capabilities → Skills**.

### Manual

Copy `skills/redcap-data-dictionary` into `~/.claude/skills/` (Windows: `%USERPROFILE%\.claude\skills\`).

## Requirements

- Python 3.9+
- [`openpyxl`](https://pypi.org/project/openpyxl/): `pip install openpyxl`
- For legacy .doc/.rtf/.odt files: [LibreOffice](https://www.libreoffice.org/) or Microsoft Word (Windows). Not needed for .docx.
- For PDF CRFs: a PDF skill for text extraction.

## Disclaimer

Always review the generated dictionary and its Review notes before using it in a live project, and test the import in a development REDCap project first. REDCap features vary by version and instance.

## License

[MIT](LICENSE)
