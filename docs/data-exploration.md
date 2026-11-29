# FAKE JOB TRAP — Initial Data Exploration

**Dataset:** GPLSI balanced English Fake Job Postings
**Inspection date:** 18 November 2026
**Status:** Initial read-only exploration; raw source file unchanged; no training or preprocessing transformation performed.

## 1. Source and acquisition

- **Published source:** [GPLSI Hugging Face dataset card](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en); file listing at [repository files](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/tree/main).
- **File:** data/raw/balanced.csv, 4,343,033 bytes, UTF-8 CSV.
- **Direct route used:** https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/resolve/main/balanced.csv?download=true.
- **Access date:** 18 November 2026; downloaded successfully without authentication.
- **Declared license:** GPLSI dataset card declares CC BY 4.0. The underlying EMSCAD dataset-specific rights remain unverified. The data is EMSCAD-derived and must not be described as independent.
- **SHA-256:** 0DF4B46D0C5D1AC8272AAA10E480141D8E02F57196AE57DB6041BACB074792C4.
- No package was installed. The inspection used PowerShell's built-in CSV reader. The downloaded file was not edited.

## 2. Actual file statistics

| Measure | Observed |
|---|---:|
| Rows | 1,732 |
| Columns | 18 |
| Legitimate label 0 | 866 |
| Fraudulent label 1 | 866 |
| Exact duplicate full rows (all columns) | 0 |
| Missing target labels | 0 |
| Records with all five selected text fields empty | 0 |
| Exact normalized combined-text duplicate groups | 54 |
| Records in those duplicate groups | 244 |
| Redundant repeated rows beyond one per text group | 190 |
| Conflicting labels within exact normalized-text duplicate groups | 0 |

The source card's narrative says 1,730 total (865 per class); its viewer shows 1,732 rows. The actual downloaded CSV has 1,732 rows and 866 examples of each label. This report uses the actual file for all EDA statistics. No rows or labels were altered to reconcile this discrepancy.

## 3. Columns and observed value types

The CSV stores fields as text cells; the following types are inferred from the observed values and documented meanings, not a declared schema.

| Column | Inferred type | Meaning / use |
|---|---|---|
| job_id | Integer identifier | Original posting identifier; exclude from model input. |
| title | Text | Posting title. |
| location | Categorical/string | Location string. |
| department | Categorical/string | Department. |
| salary_range | Categorical/string | Salary range text. |
| company_profile | Text | Company background/profile. |
| description | Text | Main job-ad description. |
| requirements | Text | Qualifications/requirements. |
| benefits | Text | Benefits/perks. |
| telecommuting | Binary integer | Telecommuting flag. |
| has_company_logo | Binary integer | Company-logo flag. |
| has_questions | Binary integer | Screening-question flag. |
| employment_type | Categorical/string | Employment category. |
| required_experience | Categorical/string | Experience category. |
| required_education | Categorical/string | Education category. |
| industry | Categorical/string | Industry. |
| function | Categorical/string | Job function. |
| fraudulent | Binary integer target | 0 = legitimate/real; 1 = fraudulent/fake. |

Observed non-text binary values were 0/1. job_id was unique for all 1,732 rows (range 4–17,879). Distinct nonblank categorical values observed: location 715, employment_type 5, required_experience 7, required_education 12, industry 92, and function 36. Blank is an additional missing value for each of those categorical columns where applicable.

## 4. Missing values

Blank fields were counted as missing; no literal null-like values were required to obtain the counts.

| Column | Missing rows | Share |
|---|---:|---:|
| job_id | 0 | 0.0% |
| title | 0 | 0.0% |
| location | 40 | 2.3% |
| department | 1,103 | 63.7% |
| salary_range | 1,382 | 79.8% |
| company_profile | 718 | 41.5% |
| description | 2 | 0.1% |
| requirements | 276 | 15.9% |
| benefits | 702 | 40.5% |
| telecommuting | 0 | 0.0% |
| has_company_logo | 0 | 0.0% |
| has_questions | 0 | 0.0% |
| employment_type | 401 | 23.1% |
| required_experience | 771 | 44.5% |
| required_education | 837 | 48.3% |
| industry | 507 | 29.3% |
| function | 651 | 37.6% |
| fraudulent | 0 | 0.0% |

Missingness differs by target for some text fields: company_profile is blank in 131 label-0 and 587 label-1 rows; requirements in 122 label-0 and 154 label-1 rows; benefits in 338 label-0 and 364 label-1 rows; description is blank in 0 label-0 and 2 label-1 rows. Missingness may become a shortcut feature and should be measured rather than silently encoded as text such as “nan.”

## 5. Class distribution

| Raw label | Meaning | Rows | Share |
|---:|---|---:|---:|
| 0 | Legitimate/real | 866 | 50.0% |
| 1 | Fraudulent/fake | 866 | 50.0% |

This is an intentionally balanced sample, not a natural prevalence estimate. It must not be presented as the real-world fraction of fraudulent postings. After collapsing exact normalized duplicates on the selected text fields for a modeling view, 829 unique label-0 text groups and 713 unique label-1 text groups remain (1,542 groups total); the class ratio changes because duplicate text is more frequent in the fraud-labelled rows.

## 6. Duplicate analysis

No complete row was an exact duplicate because each job_id is distinct. To detect repeated ads, a normalized key was formed for inspection only from title, company_profile, description, requirements, and benefits: trim edges, lowercase, collapse whitespace, and join the fields consistently. This found 54 repeated-text groups containing 244 rows, i.e. 190 repeated instances beyond one per group. All duplicate groups had a single consistent target label; there were no label-conflicting groups.

This check is exact after that normalization; it does not measure near-duplicates, paraphrases, or cross-source copies. Keep duplicate groups together in any split, and create a deduplicated derived modeling view without changing data/raw/balanced.csv.

## 7. Text lengths

Length statistics use raw field values including blank cells. Word counts use whitespace-separated tokens. Combined text joins nonblank values from title, company_profile, description, requirements, and benefits; it does not include metadata.

| Text field | Missing | Characters: min / median / mean / max | Words: median / mean |
|---|---:|---|---|
| title | 0 | 3 / 26 / 29.43 / 142 | 3 / 3.89 |
| company_profile | 718 | 0 / 293 / 445.75 / 4,007 | 39 / 65.49 |
| description | 2 | 0 / 926 / 1,181.67 / 8,578 | 126 / 164.57 |
| requirements | 276 | 0 / 362.5 / 521.44 / 4,275 | 46 / 68.69 |
| benefits | 702 | 0 / 41 / 205.51 / 2,500 | 5 / 28.93 |
| Combined five text fields | 0 | 14 / 2,114.5 / 2,386.82 / 10,345 | 289 / 331.57 |

Text lengths are substantial for a small corpus. A future tokenizer sequence cap should be selected from the training partition's token-length distribution only, rather than using the full dataset or assuming a fixed cap now.

## 8. Data quality, privacy, and leakage risks

- **HTML:** no HTML tags matched in the five selected text columns in this file.
- **URLs:** 542 records contain URLs or EMSCAD-style URL placeholder markers. These may be useful investigative context but can leak source/label identity; normalize or remove consistently and exclude any private/unsafe URL from the live UI.
- **Potential PII:** no email-like address pattern was detected. A broad phone-like-number pattern matched 20 records; this is not confirmation that those values are phone numbers. Review/redact before any publication or example display.
- **Encoding:** UTF-8 decoding succeeded. One record contains the Unicode replacement character; zero control-character-containing records were detected. Inspect and document the one affected record during preprocessing without changing the raw file.
- **Duplicates:** exact repeated ad text can leak across random splits and inflate evaluation if not grouped.
- **ID leakage:** job_id is unique and reflects source-record identity/order, not ad language; do not use it as a model feature.
- **Target leakage:** fraudulent is the target, never an input. Exclude all labels, sampling flags (if any are added later), evidence notes, and post-hoc metadata from text input.
- **Entity shortcuts:** company names/profile style, URL placeholders, formatting, and missingness may correlate with labels in this historical source. A text model can learn dataset artifacts rather than general fraud cues.
- **Selection bias:** class balancing/downsampling removes natural prevalence and may preserve source-specific patterns. Dataset counts do not imply current scam rates.
- **Historical and provenance limitation:** GPLSI identifies the source as Kaggle fake-job postings, which are EMSCAD-related. The postings are historical, from the EMSCAD 2012–2014 period. The original EMSCAD data rights remain unverified despite the GPLSI distribution's CC BY 4.0 declaration.

Two example records were inspected locally, one per label. Their text and job_id are withheld because underlying source rights remain unresolved and text may contain personal or identifying details; the table records only redacted structure and text size.

| Redacted example | Label | Nonblank text fields | Combined characters / words |
|---|---:|---|---:|
| Example A (identifier/text withheld) | 0 | title, company_profile, description | 1,095 / 130 |
| Example B (identifier/text withheld) | 1 | title, company_profile, description, requirements | 2,460 / 332 |

No raw example was copied into documentation.

## 9. Comparison with published source figures

The GPLSI card narrative reports 1,730 rows, 865 fraudulent, 865 legitimate, and 18 columns. Its viewer summary reports 1,732 rows. The downloaded file confirms 1,732 × 18 with 866 label-1 and 866 label-0 rows. The provider page itself therefore has a 2-row / one-per-class discrepancy in its narrative versus the file/viewer. This project uses the acquired file's observed values and preserves the discrepancy in the selection report.

The original EMSCAD research paper reports 17,880 total records, 17,014 legitimate and 866 fraudulent. The selected distribution is a balanced derivative rather than the full dataset: it has 866 examples per class and 1,732 rows total, with all source-related rights caveats retained. No claim is made that these counts constitute a new collection or independent validation set.

## 10. Proposed preprocessing and evaluation plan (not implemented)

1. **Text fields:** consistently combine title, company_profile, description, requirements, and benefits, in that order with clear separators. Exclude job_id, location, salary_range, flags, categories, and fraudulent from the text sequence for the first text-only BiLSTM.
2. **Missing text:** convert blank cells to empty strings; do not stringify missing values as “nan.” Do not discard a posting solely because one optional field is blank. Title is present in all records; two descriptions are blank.
3. **Duplicates:** preserve the raw CSV. On a derived working copy, normalize the combined text for duplicate detection, collapse exact duplicate text, and quarantine any duplicate-text group with conflicting labels. Here no conflicting exact duplicate labels were observed. Consider a separate near-duplicate audit.
4. **Splits:** split duplicate groups, not rows, using a reproducible stratified group split. Proposed starting proportions are 70% train, 15% validation, 15% test; keep the held-out test partition untouched until final evaluation. With only 1,542 exact unique text groups, report split counts and uncertainty.
5. **Tokenizer/padding:** fit tokenizer/vocabulary on training text only; map out-of-vocabulary tokens consistently; derive a maximum sequence length from the training token-length percentile; pad/truncate by one recorded policy. Save vocabulary and preprocessing config together with weights later.
6. **Class imbalance:** the raw file is balanced; the deduplicated text groups are 829 legitimate and 713 fraudulent. Do not balance before splitting. Inspect training counts and use class weights only if justified; do not alter validation/test prevalence to make metrics look better.
7. **Evaluation:** report confusion matrix and fraud-class precision, recall, and F1; include macro-F1 and precision-recall AUC where implemented. Select any decision threshold using validation data only. Accuracy is secondary. No model has been trained and no metric is available.

## 11. Status

Initial EDA is complete for the downloaded CSV. The original file remains unchanged in data/raw. No preprocessing output, charts, model code, trained weights, or model performance results were created. The chosen dataset remains a practical academic-prototype selection with unresolved underlying EMSCAD rights; it must not be redistributed or described as independent.
