# FAKE JOB TRAP — Preprocessing and Duplicate-Aware Splitting

**Status:** Implemented and executed; preprocessing only, no model training
**Input:** data/raw/balanced.csv
**Run date:** 18 November 2026
**Seed:** 42

## 1. Input and model columns

The pipeline checks the actual CSV schema and requires the selected source columns:

- Text, concatenated in order: title, company_profile, description, requirements, benefits.
- Target: fraudulent.
- Target mapping: 0 = legitimate; 1 = fraudulent.
- Excluded from model input: job_id, location, department, salary_range, telecommuting, has_company_logo, has_questions, employment_type, required_experience, required_education, industry, function, and the target label itself.

The selected text fields are the job title, employer profile, main description, requirements, and benefits. The other fields are identifiers, structured metadata, or the target; they are not passed to the text model. The processed CSVs contain exactly text and label. Hash group IDs and duplicate counts are retained only in separate metadata/in-memory audit records, not as model features.

## 2. Normalization and missing values

Each selected field is processed independently, then non-empty fields are joined with the stable marker “ [FIELD] ” and a lowercase field name:

1. Apply Unicode NFKC normalization.
2. Decode HTML entities.
3. Replace the Unicode replacement character with whitespace.
4. Map URL-like values and EMSCAD URL placeholders to URL_TOKEN.
5. Remove Unicode control/format characters except tabs/newlines, which are handled as whitespace.
6. Apply Unicode casefolding and collapse repeated whitespace.
7. Preserve punctuation, numbers, currency, and meaningful words; no stop-word removal or stemming is performed.

Blank or null-like optional fields are omitted rather than converted into words such as “nan.” A row with no selected text is rejected. A missing or invalid label is rejected. No row is removed for suspicious vocabulary or suspected fraud language.

## 3. Duplicate and label-conflict handling

The duplicate key is the exact final normalized combined text. The pipeline groups by that text and its SHA-256 audit ID. If all rows in a group have the same label, it retains one text/label record and counts the removed repeats. If a group has different labels, processing stops with a ConflictingLabelsError that reports the number of groups and short group-ID prefixes; it does not choose or change a label.

Observed input and output:

| Measure | Result |
|---|---:|
| Input rows | 1,732 |
| Exact normalized-text groups repeated | 54 |
| Rows removed as repeats | 190 |
| Conflicting-label groups | 0 |
| Empty selected-text rows | 0 |
| Missing labels | 0 |
| Invalid labels | 0 |
| Deduplicated rows | 1,542 |
| Label 0 after deduplication | 829 |
| Label 1 after deduplication | 713 |

The raw file was only read; it was not edited. Deduplication is applied to the derived records before split assignment. URL values are canonicalized to one URL_TOKEN, so differences only in URL destinations do not distinguish otherwise identical normalized text. Near-duplicate paraphrases and template similarity have not been assessed.

## 4. Grouped stratified split

The pipeline uses a fixed seed of 42 and nominal ratios of 70% train, 15% validation, and 15% test. It first forms normalized-text groups, then shuffles group IDs reproducibly within each label and allocates integer counts per label using the largest-remainder method. A group is assigned as one unit; exact duplicate text cannot be divided between splits. In this dataset exact repeated text was collapsed to one record before splitting, and the group key is still carried through the splitter and leakage checks.

| Split | Rows | Legitimate (0) | Fraudulent (1) | Actual share |
|---|---:|---:|---:|---:|
| Train | 1,079 | 580 | 499 | 69.974% |
| Validation | 232 | 125 | 107 | 15.045% |
| Test | 231 | 124 | 107 | 14.981% |
| **Total** | **1,542** | **829** | **713** | **100%** |

The deduplicated corpus is not perfectly balanced (829 versus 713), so each split preserves that observed ratio rather than forcing a 50/50 distribution. Counts are stratified to within integer rounding. No rows were moved between labels or discarded to alter split balance.

## 5. Leakage and validation checks

The executed pipeline verified all split pairs:

| Check | Result |
|---|---:|
| Train–validation normalized-text overlap | 0 |
| Train–test normalized-text overlap | 0 |
| Validation–test normalized-text overlap | 0 |
| Group-ID overlap across any split pair | 0 |
| Missing/invalid labels | 0 |
| Empty combined text | 0 |
| Conflicting labels in exact-text groups | 0 |

The split CSVs expose only text and label. job_id, URLs as destinations, structured metadata, source annotations, and target-derived fields are not input features. Exact normalized-text overlap is prevented; near-duplicate templates, employer identity shortcuts, and historical source artifacts remain possible and are not claimed to be eliminated.

## 6. Artifacts and reproducibility

Generated outputs are saved under data/processed and ignored by Git:

- train.csv
- validation.csv
- test.csv
- preprocessing_config.json
- split_metadata.json

The configuration records selected fields, label map, text normalization, deduplication policy, ratios, seed, and model-input columns. Metadata records the raw-file SHA-256, source/processed counts, class distributions, duplicate checks, split counts, and zero-overlap results. Re-running with the same raw file and seed produces byte-identical split CSVs; the metadata timestamp naturally changes.

Run from the project root in PowerShell:

```powershell
$env:PYTHONPATH = 'src'
python -m fake_job_trap --seed 42
python -m unittest discover -s tests -v
```

The implementation uses Python's standard library only. No third-party packages are required.

## 7. Automated test results

The test suite was run with Python 3.12.10 on the actual selected raw CSV:

- **11 tests passed, 0 failed.**
- Coverage includes label mapping, missing/invalid labels, empty text, field combination/URL normalization, duplicate collapse, conflicting labels, whole-group assignment, split leakage, fixed-seed reproducibility, actual-file counts, and expected class counts for each split.
- The integration test reruns the actual pipeline into temporary directories and confirms the three split CSVs are byte-identical for seed 42.

At the time this preprocessing report was recorded, no BiLSTM model had yet been trained. Subsequent local GPU training and evaluation are documented in [model-development.md](model-development.md).

## 8. Limitations and data governance

- The input is a small balanced EMSCAD-derived sample; the original EMSCAD dataset-specific reuse rights remain unverified. Do not redistribute the raw source or processed derivatives or claim independent provenance.
- The balancing and deduplication change the observed class ratio; it does not represent real-world fraud prevalence.
- The source ads are historical. This split measures only within-dataset held-out performance if a future model is trained; it is not external or current-market validation.
- Exact-text deduplication does not remove near-duplicate postings or template-based leakage.
- URL destinations are replaced with URL_TOKEN and therefore unavailable to a model.
- The pipeline creates train/validation/test text data but does not tokenize, pad, train, or save model artifacts. Those remain later work.
