# CRF to REDCap Data Dictionary: Mapping Rules

How to translate a Word case report form (CRF) into a REDCap data dictionary
(Excel, later exported to CSV for import). The rules are language-agnostic and
apply to CRFs written in English or Vietnamese; language-specific cues are listed
side by side.

Derived from a working REDCap data dictionary used in production
and verified against current REDCap documentation (Nov 2026).

---

## 0. Language handling

| Item | Rule |
|---|---|
| Field labels, choices, field notes, section headers | Keep the CRF's language, verbatim (do not translate unless asked). |
| Variable names, form name, matrix group names | Always English, lowercase snake_case, regardless of CRF language. |
| Excel sheet name | `EN` for an English CRF, `VN` for a Vietnamese CRF. |
| File name language tag | `EN` or `VN` (or `ENVN` if bilingual sheets are requested). |
| Review notes sheet | Always English. |

### Cue phrases (recognize in either language)

| Meaning | English cues | Vietnamese cues |
|---|---|---|
| Multiple answers allowed | "select all that apply", "tick all", "(multiple choice)", "check all" | "(nhiều lựa chọn)", "có thể chọn nhiều", "đánh dấu tất cả" |
| Single answer | "(select one)", "(one answer)", "(single choice)" | "(một lựa chọn)", "chỉ chọn một" |
| Other, specify | "Other (specify)", "Other: ____", "please specify" | "Khác", "ghi rõ", "Vui lòng ghi rõ", "cụ thể" |
| Skip instruction | "Skip to Q12", "Go to", "If yes, go to", "→ Q12" | "Chuyển câu A12", "Chuyển sang", "Bỏ qua câu" |
| Conditional question | "If no, ...", "If yes, ...", "If applicable" | "Nếu không ...", "Nếu có ...", "Nếu ..." |
| Years / duration | "___ years", "duration (months)" | "…… năm", "…… tháng" |
| Date | "__/__/____", "Date of ..." | "…/…/……", "Ngày ..." |
| Consent | "I agree / I do not agree", "Consent" | "Đồng ý / Không đồng ý" |
| Yes / No | "Yes", "No" | "Có", "Không" |
| None | "None", "None of the above", "No symptoms", "Not used" | "Không có", "Không dùng", "Không có triệu chứng" |
| Don't know / Not sure | "Don't know", "Not sure", "Don't remember", "Can't remember" | "Không biết", "Không chắc", "Không nhớ", "Không rõ" |
| Refused | "Refused", "Prefer not to answer", "Prefer not to say" | "Từ chối trả lời", "Không muốn trả lời" |
| Not applicable | "Not applicable", "N/A" | "Không áp dụng" |
| Thank-you / end | "Thank you" | "Xin chân thành cảm ơn" |

---

## 1. Reading the Word CRF

Extract, in document order:
- Paragraphs, including Word auto-numbering (numbered lists often carry choice codes, e.g. `1. Nam  2. Nữ`).
- Tables: typical columns are question number, question text, choice text, choice code.
  Rows with an empty question number continue the previous question's choices.
- Checkbox glyphs (☐, □, Wingdings symbols) as choice markers.
- Routing notes (skip instructions, conditional phrases) wherever they appear, including inside choice cells.
- Grid tables (Likert scales): column headers hold the scale labels and codes; each row is an item.
  A row spanning all columns with only text is a sub-heading inside the grid.

---

## 2. Instrument structure

1. **One instrument** by default (sections as section headers). Form name: snake_case from the CRF title, e.g. `usmle_survey`.
2. Field order at the top:
   1. `record_id` (first field, always).
   2. Paper header fields (form ID, interview date, site, interviewer).
   3. Intro / information text → `descriptive`.
   4. Consent → required `radio`.
3. All later fields carry the consent condition in branching logic (e.g. `[consent] = '1'`), so the form ends if consent is refused.
4. Each CRF part / section heading → **Section Header** on the first field of that part.
5. Instruction paragraphs within a section → `descriptive` field.
6. Closing text ("Thank you") → `descriptive` field at the end.
7. Signature lines are omitted by default. If requested: `file` field with validation `signature`.
8. If the paper form ID is the study ID, use it as `record_id` (label = the CRF's label, entered manually). Otherwise keep `record_id` auto-numbered and add a separate `form_id` text field.

---

## 3. Variable naming

- Lowercase letters, digits, underscore; must start with a letter; unique across the project.
- Keep to 26 characters or fewer (checkbox exports append `___<code>`).
- Pattern: `<question number>_<english keyword>`, e.g. `a2_sex`, `q4_reason`, `q8_small_group`.
- "Other, specify" text field: parent name + `_oth`, e.g. `q4_reason_oth`.
- Descriptive fields: `text_<topic>` or `<section>_intro`.
- Calculated fields: `<topic>_score`, `<topic>_total`.
- Matrix group names: snake_case English, e.g. `att_scale`, `phq9`.

---

## 4. Field type decision

| CRF pattern | Field Type | Validation |
|---|---|---|
| Short free answer (`……`, `____`) | `text` | — |
| Long free answer (several lines, "comments", "describe") | `notes` | — |
| Full name, ID, phone, email | `text` | `phone` / `email` where applicable |
| Year (e.g. year of birth) | `text` | `integer`, plausible min/max |
| Count | `text` | `integer`, min 0 |
| Duration / amount that may be fractional | `text` | `number`, min/max |
| Date | `text` | `date_dmy` (default for VN/EU CRFs; `date_mdy` / `date_ymd` only if asked) |
| Time | `text` | `time` |
| Single answer, or number of answers not stated | `radio` | — |
| Single answer with a long list (> ~10 options, e.g. provinces) | `dropdown` | — |
| Multiple answers allowed | `checkbox` | — |
| Grid of items sharing one scale | `radio` in a **matrix group** | — |
| Grid of items, multiple answers per row | `checkbox` in a matrix group | — |
| Instruction, sub-heading, image, alert | `descriptive` | — |
| Score / derived value (only when the rule is given) | `calc` | — |
| Consent / signature | `radio` / `file` + `signature` | — |

---

## 5. Choice codes

- Format: `code, label | code, label`, e.g. `1, Có | 2, Không` or `1, Yes | 2, No`.
- **Copy codes exactly as printed in the CRF.** Do not renumber, do not convert Yes/No to 1/0.
- If the CRF prints no codes, number options 1..n in printed order and log it in Review notes.
- "Other" keeps its printed code (e.g. `4, Khác` or `7, Other`).
- Grid scales take their codes from the column headers (e.g. `0, Strongly disagree | ... | 4, Strongly agree`).
- Strip trailing instructions from choice labels (e.g. "→ skip to A12" is routing, not label text).

---

## 6. "Other, specify"

- Add a `text` field immediately after the parent: `<parent>_oth`, label e.g. "Other, please specify" / "Khác, vui lòng ghi rõ".
- Branching:
  - Parent `radio`/`dropdown`: `[parent] = '<other code>'`
  - Parent `checkbox`: `[parent(<other code>)] = '1'`
- Required = `y`.

---

## 7. Skip instructions and conditional questions → branching logic

- "If <answer X>, skip to Q*n*" on Q*k*: every question between Q*k* and Q*n* gets
  `[qk] <> 'X'` (or, if the alternative is a single code, `[qk] = '<other code>'`, which is clearer).
  Always use the explicit form if the parent is required, so that a blank parent also hides the children.
- "If no / If yes ..." in a question text → branching on the referenced parent, e.g. `[q12_leader] = '2'`.
  Remove the conditional phrase from the label only if it becomes redundant; otherwise keep it.
- Children always inherit their parent's conditions (combine with `AND`), so a field never appears out of context.
- Syntax: field names in `[ ]`, values in single quotes, operators `=`, `<>`, `>`, `>=`, `<`, `<=`, `AND`, `OR`, parentheses for grouping.

---

## 8. Labels and notes

- Field Label = CRF question text, prefixed with the CRF question number: `A1. Họ và tên`, `Q3. Age`.
- Move answer-mode instructions ("(select one)", "(nhiều lựa chọn)") from the label to the **Field Note**.
- Units go to the Field Note when the CRF shows them next to the blank (e.g. "năm", "years", "kg").
- Keep the CRF wording; fix only obvious typos, and log every fix in Review notes.

---

## 9. Field attributes

| Column | Rule |
|---|---|
| Required Field? | `y` on all data-entry fields; blank on `descriptive` and `calc`. |
| Identifier? | `y` on direct identifiers: name, phone, email, address, national ID, exact date of birth, staff ID. |
| Text Validation Min/Max | Set for every `integer`/`number`/date field where a plausible range exists. May reference another field, e.g. `[age]`. |
| Custom Alignment | Leave blank (default). `RH` (right horizontal) only for short dropdowns/scales if asked. |
| Question Number | Leave blank (surveys only; the number is already in the label). |
| Field Annotation | Action tags only when they serve a clear purpose: `@NONEOFTHEABOVE` on checkbox fields with exclusive options (see below), `@TODAY`/`@NOW` on interview date if desired. Survey-only tags (`@HIDDEN-SURVEY`) only for self-administered surveys. |

### Exclusive options on checkbox fields (`@NONEOFTHEABOVE`)

- On a `checkbox` field, every option that cannot logically be combined with the other answers gets
  its code in `@NONEOFTHEABOVE`. These are: **None**, **Don't know / Not sure / Don't remember**,
  **Refused / Prefer not to answer**, and **Not applicable** (cues in the table at the top).
- Several exclusive options on one field → **one** tag listing all codes: `@NONEOFTHEABOVE='97,98,99'`.
  Never write the tag twice on the same field.
- Checkbox matrix groups: put the tag on every row field of the group.
- If the wording suggests the option may be combined with real answers (e.g. "Don't know the exact
  name"), still tag it, and add a Review note so the user can confirm.
- "All of the above" has no matching action tag: keep it as a normal option and add a Review note.
- `radio` / `dropdown` fields need no tag (only one answer is possible anyway).

---

## 10. Grids (matrix groups)

- All fields in a matrix group share the same Field Type and identical Choices.
- Section Header may appear only on the **first** field of a matrix group.
- An instruction sentence above the grid → `descriptive` field before the group (or Section Header of the first field).
- A full-width text row inside the grid splits it into two matrix groups; that text becomes the Section Header (or a `descriptive` field) for the second group.
- Each grid row → one field; label = item number + statement.

---

## 11. Excel output format

- File name: `<Project> Data Dictionary <EN|VN> <YYMMDD>.xlsx`, e.g. `USMLE Survey Data Dictionary VN 261127.xlsx`.
- Sheet `EN` or `VN`: the 18 REDCap columns, in this exact order and spelling:
  1. Variable / Field Name
  2. Form Name
  3. Section Header
  4. Field Type
  5. Field Label
  6. Choices, Calculations, OR Slider Labels
  7. Field Note
  8. Text Validation Type OR Show Slider Number
  9. Text Validation Min
  10. Text Validation Max
  11. Identifier?
  12. Branching Logic (Show field only if...)
  13. Required Field?
  14. Custom Alignment
  15. Question Number (surveys only)
  16. Matrix Group Name
  17. Matrix Ranking?
  18. Field Annotation
- Formatting (as in the reference file): bold header row, frozen header, wrapped text, column widths sized for reading;
  conditional formatting highlights rows with a Section Header and rows of type `descriptive`.
- Sheet `Review notes` (English): one row per assumption, ambiguity, inferred code, or typo fix
  (columns: Variable, CRF item, Issue, Decision taken, Needs confirmation?).

---

## 12. Checks before export

- Variable names: valid characters, start with a letter, unique, ≤ 26 characters (warn) / ≤ 100 (error).
- `record_id` is the first row.
- Field Type in the allowed set: `text`, `notes`, `dropdown`, `radio`, `checkbox`, `yesno`, `truefalse`, `calc`, `file`, `descriptive`, `slider`, `sql`.
- Choices present for `dropdown`/`radio`/`checkbox`; format `code, label` separated by `|`; codes unique within a field.
- Every `[field]` referenced in branching logic, calculations, validation min/max, and piping exists.
- Checkbox fields referenced as `[field(code)]`, and the code exists.
- Validation type only on `text` fields; min ≤ max when both are constants.
- Matrix groups: contiguous rows, same type, identical choices, Section Header only on the first row.
- Required/Identifier columns contain only `y` or blank.

---

## 13. CSV export

- Export only the dictionary sheet (`EN`/`VN`); never the Review notes sheet.
- Encoding UTF-8 (required for Vietnamese and other non-ASCII text), comma-delimited, header row exactly as in section 11.
- Upload via REDCap: Project Setup → Data Dictionary → Upload; review the change preview before committing.
