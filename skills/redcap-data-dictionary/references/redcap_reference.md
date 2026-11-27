# REDCap Data Dictionary Reference

Syntax reference for building REDCap data dictionaries. REDCap has no single official manual;
this is compiled from a working reference dictionary and institutional REDCap guides (checked Nov 2026).
Features vary by REDCap version and by what the local administrator has enabled, so the instance's
Online Designer help (Action Tags, Smart Variables, special functions) has the final word.

## 1. Columns (exact header text, in this order)

| # | Header | Content |
|---|---|---|
| A | Variable / Field Name | lowercase a-z, 0-9, `_`; starts with a letter; unique. First row = record ID field. |
| B | Form Name | Instrument name, snake_case. Consecutive rows with the same name form one instrument. |
| C | Section Header | Text (HTML allowed) shown above the field as a section break. |
| D | Field Type | See section 2. |
| E | Field Label | Question text (HTML allowed; piping `[field]` allowed). |
| F | Choices, Calculations, OR Slider Labels | Choices `code, label \| code, label`; calc equation; or slider labels `left \| middle \| right`. |
| G | Field Note | Small text under the input. |
| H | Text Validation Type OR Show Slider Number | Validation (text fields), `signature` (file fields), or `number` (slider shows its value). |
| I | Text Validation Min | Constant, `today`/`now`, or a field `[field]`. |
| J | Text Validation Max | Same as min. |
| K | Identifier? | `y` or blank. Marks PHI/identifiers for de-identified exports. |
| L | Branching Logic (Show field only if...) | Logic expression (section 4). |
| M | Required Field? | `y` or blank. |
| N | Custom Alignment | `RV`, `RH`, `LV`, `LH` or blank (default RV: right, vertical choices). |
| O | Question Number (surveys only) | Custom question number shown in surveys. |
| P | Matrix Group Name | Same name on consecutive rows = one matrix. |
| Q | Matrix Ranking? | `y` = each column can be chosen only once within the matrix. |
| R | Field Annotation | Action tags and free notes. |

## 2. Field types

| Type | Use | Notes |
|---|---|---|
| `text` | Short text, numbers, dates | Combine with validation (section 3). |
| `notes` | Long free text | Multi-line box. |
| `dropdown` | Single choice, long list | Needs choices. |
| `radio` | Single choice | Needs choices. |
| `checkbox` | Multiple choice | Needs choices. Exported as `field___code` (0/1) columns. |
| `yesno` | Yes/No | Fixed codes 1 = Yes, 0 = No; no choices column. |
| `truefalse` | True/False | Fixed codes 1 = True, 0 = False. |
| `calc` | Calculated number | Equation in column F; read-only. |
| `file` | Upload / signature | Validation `signature` makes it a signature pad. |
| `descriptive` | Text, images, instructions | No data stored. |
| `slider` | Visual analog scale 0–100 | Labels in column F; `number` in column H shows the value. |
| `sql` | Dynamic query dropdown | Admin only. |

Calculated text (`@CALCTEXT`) and date calculations (`@CALCDATE`) are action tags on `text` fields, not field types.

## 3. Text validation types (common)

`date_dmy`, `date_mdy`, `date_ymd`, `datetime_dmy`, `datetime_mdy`, `datetime_ymd`,
`datetime_seconds_dmy|mdy|ymd`, `time`, `time_mm_ss`, `integer`, `number`, `number_1dp`, `number_2dp`
(and comma-decimal variants such as `number_comma_decimal`), `email`, `phone`, `zipcode`, `alpha_only`,
`mrn_10d`, `postalcode_*`, `vmrn`, `ssn`.

- Dates in the dictionary (min/max) are written `YYYY-MM-DD` whatever the display format.
- Min/max accept `today`, `now`, or a field reference like `[age]`.
- The administrator can disable types; disabled types still import from a dictionary.

## 4. Logic syntax (branching logic, calculations, @IF, report filters)

- Field: `[field]`. Checkbox option: `[field(code)] = '1'` (checked) / `'0'` (unchecked).
- Values in single quotes: `[sex] = '1'`. Numbers may be unquoted for comparisons: `[age] >= 18`.
- Operators: `=`, `<>` (or `!=`), `>`, `>=`, `<`, `<=`, `AND`, `OR`, parentheses.
- Blank test: `[field] = ''`, `[field] <> ''`.
- Longitudinal: `[event_name][field]`. Repeating: `[field][instance]`.
- Smart variables: `[record-name]`, `[event-name]`, `[user-name]`, `[current-instance]`, etc.

## 5. Calculations (calc fields, column F)

- Arithmetic: `+ - * / ^`, parentheses. Blank fields make the result blank unless `sum()` is used.
- `sum(...)`, `mean(...)`, `min(...)`, `max(...)`, `round(x, n)`, `roundup`, `rounddown`, `abs`, `sqrt`.
- `if(condition, true_value, false_value)`.
- `datediff([d1], [d2] or 'today', 'y'|'M'|'d'|'h'|'m'|'s')`; `year([date])`, `month()`, `day()`.
- `isblankormissingcode([x])`, `isnumber([x])`.
- Score example: `[q1] + [q2] + [q3]`; with blanks allowed: `sum([q1],[q2],[q3])`.

## 6. Action tags (column R; several allowed, space-separated)

| Tag | Effect |
|---|---|
| `@HIDDEN`, `@HIDDEN-SURVEY`, `@HIDDEN-FORM` | Hide everywhere / survey only / form only. |
| `@READONLY`, `@READONLY-SURVEY` | Visible, not editable. |
| `@TODAY`, `@NOW` | Set current date / datetime when blank. |
| `@DEFAULT='value'` | Initial value. |
| `@SETVALUE='value'` | Value set on every load. |
| `@NONEOFTHEABOVE='code'` | Checkbox option that clears the others. |
| `@HIDECHOICE='1,3'` | Hide listed codes (keeps existing data). |
| `@SHOWCHOICE='1,2'` | Show only listed codes. |
| `@MAXCHECKED=n`, `@MAXCHOICE` | Limit checked options / choice usage. |
| `@IF(cond, tags_if_true, tags_if_false)` | Conditional action tags, e.g. `@IF([sex] = '1', @HIDECHOICE='2', @HIDECHOICE='')`. |
| `@CALCTEXT(...)`, `@CALCDATE([d], n, 'd')` | Calculated text / date on text fields. |
| `@CHARLIMIT=n`, `@WORDLIMIT=n` | Length limits. |
| `@PLACEHOLDER='text'` | Placeholder in empty inputs. |
| `@RANDOMORDER` | Shuffle choices. |
| `@LANGUAGE-*` | Multi-language management (MLM) controls. |

## 7. Piping and field embedding

- **Piping**: `[field]` inside a label, note, or section header shows that field's value
  (`[field:label]` for the choice label).
- **Field embedding**: `{field}` inside the label of another field (often a descriptive field with an
  HTML table) renders that field's input in place, e.g. amount and unit side by side.
  Embedded fields must be on the same instrument; `{field:icons}` keeps the history/comment icons.

## 8. Matrix groups

- Consecutive rows with the same Matrix Group Name, all `radio` or all `checkbox`, with identical choices.
- Only the first row of the group may carry a Section Header (used as the matrix header).
- Field labels become row labels; choices become column headers.

## 9. Import notes

- Upload: Project Setup → Data Dictionary → Upload; REDCap shows errors/warnings and a change preview before committing.
- CSV must be UTF-8 for non-ASCII text (Excel: "CSV UTF-8").
- In production status, dictionary changes go through draft mode and may need admin approval;
  deleting fields or changing choice codes with data shows critical warnings.
