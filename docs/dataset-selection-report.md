# FAKE JOB TRAP — Dataset Selection Report

**Review/access date:** 18 November 2026
**Selected candidate:** GPLSI balanced English Fake Job Postings
**Decision:** Selected for the academic prototype with an explicit EMSCAD rights caveat; no claim of independent data or fully verified underlying rights.

## 1. Selection criteria and decision

Candidates were compared for public access, documented license, real job-related text, binary legitimate/fraud labels, data scale, provenance, and practical local use. A license tag is treated as evidence of the publisher's declaration, not automatically as proof that it clears every underlying third-party record.

**Select the GPLSI balanced English dataset** at Hugging Face. It is directly job-posting text, binary-labelled, small enough for local university experiments, and its dataset card declares CC BY 4.0. The public repository lists a 4.34 MB CSV and the raw download succeeded without an account or credentials. The downloaded file itself has 1,732 rows and 866 examples per class. This is a practical, limited prototype corpus rather than independent data: the GPLSI card explicitly identifies the Kaggle “Real or Fake? Fake Job Posting Prediction” dataset as its source, and EMSCAD rights remain unresolved.

The GPLSI CC BY 4.0 declaration is recorded as published by GPLSI for this balanced distribution. GPLSI's card also reports CC0 for the source Kaggle dataset, but that is a description of an uploader-declared source license and does not resolve the original EMSCAD rights issue documented in the project. Therefore:

- Use is confined to the course prototype on the basis of the GPLSI-published license declaration, while documenting that underlying EMSCAD rights are not independently cleared.
- Attribute GPLSI and cite the original EMSCAD paper and Kaggle source as stated in the dataset card.
- Do not redistribute raw data or derived artifacts, or claim commercial-use rights, without separate rights verification.
- Do not claim that this is independent from EMSCAD or current/representative of present-day recruitment scams.

## 2. Candidate comparison

| Candidate | Published access/license | Provenance and contents | Size/labels | Fit and decision |
|---|---|---|---|---|
| Kaggle Fake Job Posting Detection competition | Public competition data page; declares MIT. The page lists CSV files, but actual download/authentication requirements and exact file contents were not independently verified in this review. | Its feature names and binary target closely resemble EMSCAD; page does not establish original collector or lineage. Treat as likely EMSCAD-related, not as independent. | Page reports 17,599 postings and a fraudulent target; class counts were not verified. Text fields include title/profile/description/requirements/benefits. | Rejected: more volume, but provenance and rights in the underlying postings remain unclear; no verified downloaded artifact. |
| Hugging Face ScamShield scam-detection data | Public Hugging Face files; the page declares MIT. | Compiled by Rehan Raza for OSDHack 2026 and duplicated by another account. Combines EMSCAD job postings, UCI SMS Spam Collection messages, and about 255 Gemini-generated synthetic contrastive examples in training. Fields are text, label, and source. | Page reports 23,707 rows total and train/validation/test files; class distribution by job source is not reported on the card. Labels are 0 safe / 1 scam. | Rejected as primary: mixed SMS/job domains and synthetic training rows; underlying EMSCAD and SMS rights are not resolved by the compiler's MIT declaration. |
| GPLSI balanced English Fake Job Postings | Public Hugging Face repository; CC BY 4.0 declared on the GPLSI dataset card; 4.34 MB balanced.csv file. Direct unauthenticated download succeeded. | GPLSI UA card states it is balanced from the Kaggle Real or Fake? Fake Job Posting Prediction source and says text was otherwise preserved. That Kaggle dataset is EMSCAD-derived; this is not independent data. | Card says 1,730 rows, 865/865; viewer/file display says 1,732. Actual downloaded CSV: 1,732 rows, 866 legitimate and 866 fraudulent. 18 columns; job-ad fields and numeric binary target. | **Selected**: direct task fit, balanced actual class counts, local 4.34 MB file, public download and an explicit distribution-level license declaration. Caveat: underlying EMSCAD rights remain unverified; a small sample and repeated texts limit claims. |
| DIFrauD / Job Scams subset | Public Hugging Face repository; dataset card declares MIT and provides JSONL train/validation/test files. | Academic benchmark by Boumber, Qachfar and Verma; its Job Scams section explicitly identifies the 17,880-record EMSCAD as its basis. Text is cleaned and labels were corrected after an earlier inversion. | Job subset: 14,295 records, 599 deceptive and 13,696 non-deceptive; text/label fields. Repository total across seven domains is 95,854, not the job subset size. | Strong scale and prepared splits, but severe imbalance, direct EMSCAD derivation, and unresolved underlying rights. Not selected over GPLSI's balanced task-specific copy for the first small prototype. |

## 3. Selected dataset, source and access record

- **Dataset name:** BALANCED_FAKE_JOB_POSTINGS_EN (GPLSI UA).
- **Original file:** balanced.csv; retained unchanged at data/raw/balanced.csv.
- **File format/size:** UTF-8 CSV, 4,343,033 bytes.
- **Source page:** [GPLSI Hugging Face dataset card](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en).
- **File listing:** [Repository file listing](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/tree/main), including balanced.csv (about 4.34 MB).
- **Acquisition route:** direct public file endpoint: https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/resolve/main/balanced.csv?download=true.
- **Access date:** 18 November 2026. Download succeeded without authentication; no access controls were bypassed.
- **Provider-declared license:** CC BY 4.0 on the GPLSI dataset card. Attribution is required under that declared license. See [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Provenance:** GPLSI card identifies the source as Kaggle's “Real or Fake? Fake Job Posting Prediction”; prior EMSCAD research established that source as EMSCAD-related. It is a balanced derived distribution, not a new independent collection.
- **Integrity:** SHA-256 of the acquired file: 0DF4B46D0C5D1AC8272AAA10E480141D8E02F57196AE57DB6041BACB074792C4.
- **No training:** no model was trained and no model metrics are available.

## 4. Rights and remaining uncertainty

The public GPLSI page provides a direct download and declares CC BY 4.0 for this distribution. It also describes the source Kaggle dataset as CC0. Neither statement supplies written confirmation from the original EMSCAD provider or establishes that all rights in the advertisements were held by the intervening uploader/publisher. The original EMSCAD dataset-specific rights remain **UNVERIFIED**. The project is proceeding with this as a carefully attributed academic prototype in line with the current project instruction, while avoiding raw-data/derived-artifact redistribution and commercial claims.

The license does not guarantee that every underlying record is free of third-party rights, personal information, or annotation error. The data is historically based on EMSCAD-era postings (2012–2014); the selected balanced subset changes the natural class prevalence and is not evidence of current-market performance.

## 5. Reproducibility and local suitability

The direct source URL, access date, provider license declaration, file size, and checksum are recorded above. The dataset requires no credentials for the public download route used. Its 4.34 MB size is practical for local processing. Initial inspection used PowerShell's built-in CSV import; no dependency was installed. The raw file is excluded from version control by the project .gitignore.

Actual file-level structure, missingness, duplicate analysis, text lengths, label counts, data-quality findings, and proposed BiLSTM preprocessing are in [data-exploration.md](data-exploration.md). Those measured figures supersede the provider card where they disagree.

## 6. Sources

1. GPLSI UA, [dataset card](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en) and [public file listing](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/tree/main): published source, declared CC BY 4.0, schema, reported balance/count, and EMSCAD/Kaggle source statement.
2. Vidros et al. (2017), [EMSCAD original research paper](https://www.mdpi.com/1999-5903/9/1/6): original dataset provenance and baseline counts; its article license is not treated as a dataset license.
3. Kaggle, [Fake Job Posting Detection competition](https://www.kaggle.com/competitions/fake-job-posting/data): page-level fields/count/license declaration; underlying provenance and content rights not established here.
4. Hugging Face, [ScamShield scam-detection dataset](https://huggingface.co/datasets/Him1304/scamshield-scam-detection-data): page-level MIT declaration, mixed source composition and synthetic training examples.
5. Boumber, Qachfar and Verma, [DIFrauD Hugging Face dataset card](https://huggingface.co/datasets/difraud/difraud): repository-level MIT declaration, dataset scope, job-scam counts, cleanup and EMSCAD provenance.
6. [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode): license text linked by the provider-declared license.
