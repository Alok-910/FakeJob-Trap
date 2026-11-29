# FAKE JOB TRAP — Technical Decisions

**Status:** Proposed technical baseline; decisions marked pending are not final.
**Project:** Fake Job and Recruitment Scam Detection using BiLSTM

## 1. Decision status

| Topic | Status | Current position |
|---|---|---|
| Project objective | Confirmed | Build an end-to-end university demonstration for analysing job advertisement text. |
| Classifier architecture | Confirmed and implemented | A local PyTorch Bidirectional LSTM has been trained and evaluated; see docs/model-development.md. |
| Dataset | Selected for limited academic prototype; rights caveat | GPLSI balanced English Fake Job Postings, downloaded as data/raw/balanced.csv. The GPLSI card declares CC BY 4.0 and identifies a Kaggle source that is EMSCAD-related. Original EMSCAD dataset-specific rights remain unverified; no raw-data or derived-artifact redistribution or commercial-use claim. See docs/dataset-selection-report.md, docs/data-exploration.md, and docs/model-development.md. |
| Python, PyTorch CUDA, React + TypeScript, FastAPI | Partially confirmed | Python 3.12.10 and PyTorch 2.7.0+cu128 are used for local GPU model work. React and FastAPI remain proposed for later application phases. |
| Docker | Proposed | Use if it simplifies reproducible packaging and the target host supports it. |
| Database | Not planned for MVP | A stateless prediction flow appears sufficient; revisit only if retention or accounts become necessary. |
| Hosting provider | Pending | Select after checking current resource limits, cost, and availability. |
| Upload formats and limits | Pending | Choose a safe, feasible format and limit before implementing upload. |

## 2. Proposed technology stack

| Technology | Purpose | Justification and considerations |
|---|---|---|
| Python | Data preparation, model training, evaluation, and inference service | One language can cover the ML pipeline and backend inference, reducing handoff complexity. Pin versions in a dependency file after environment selection. |
| PyTorch | Define, train, save, and load the neural network | The local Windows TensorFlow runtime was blocked by Application Control. PyTorch 2.7.0+cu128 runs on the RTX 4050 and retains the required BiLSTM architecture. The isolated GPU environment and verified matrix computation are recorded in docs/local-gpu-environment.md. |
| BiLSTM | Classify token sequences in context from both directions | Matches the required architecture and supports contextual sequence learning. It is not assumed to outperform simpler baselines; evaluation must establish its usefulness. |
| React + TypeScript | User interface | React supports reusable form and result components; TypeScript can make the API contract clearer and reduce interface errors. |
| FastAPI | JSON API and model-serving boundary | Supports typed request/response validation and clear API documentation. Validate all input and keep model loading outside per-request execution. |
| Docker | Package backend and runtime where appropriate | Can make local and hosted environments more consistent. It is optional until the deployment platform and resource constraints are known. |
| Database | None in initial MVP | Predictions can be returned without storing input. Add persistent storage only with a defined user need, retention policy, and privacy justification. |

## 3. Proposed system architecture

```text
User
  │ job text or supported file
  ▼
React + TypeScript frontend
  │ validated JSON request (HTTPS when deployed)
  ▼
FastAPI backend
  ├─ validate request and enforce size/type limits
  ├─ extract supported text and normalize it
  ├─ apply the saved training-time tokenizer and padding configuration
  ▼
Trained BiLSTM
  │ class score
  ▼
FastAPI response
  │ prediction, score, indicator list, disclaimer text
  ▼
Results dashboard
```

No database is required in this flow. The initial design should not retain submitted text or prediction history by default.

## 4. Model input and output expectations

### Input

- A non-empty job advertisement represented as text.
- The backend may accept a documented set of text fields or one combined text string. Field selection and combination order are pending implementation decisions.
- For file uploads, the frontend or backend must extract text only from explicitly supported formats. Unsupported, empty, oversized, or unreadable files should produce a clear validation error.
- Preprocessing must be identical between training and inference: normalization, tokenization, out-of-vocabulary handling, sequence length, and padding/truncation direction must be recorded and packaged.

### Output

- A predicted class presented as “potentially fraudulent” or “potentially legitimate.”
- A model score with an explicit statement of whether it is an uncalibrated score or a calibrated probability. Calibration has not been performed yet.
- A configurable decision threshold selected using validation data, not the test set.
- A list of suspicious phrase matches or indicators with a short explanation and indicator source (for example, model-derived or rule-based).
- A non-determinative disclaimer.

An initial local PyTorch BiLSTM training and held-out evaluation have now been completed; actual results, artifacts, and limitations are recorded in docs/model-development.md. Sigmoid scores are uncalibrated, and the single held-out split is not external or current-market validation.

## 5. API responsibilities and communication

The frontend will send a request to the API and render the structured response. The backend will validate input, extract/normalize supported text, load the model and its artifacts once at startup, run inference, and return a versioned response shape. The backend should not expose filesystem paths or internal stack traces to end users.

Proposed API surface (not implemented):

- `GET /health` — report service availability without disclosing secrets.
- `POST /predict` — accept job text (and, if selected, a documented upload route), validate it, and return prediction data.

The final request and response schemas, CORS policy, authentication need, rate limits, and maximum input size remain pending. For a public demo, restrict accepted origins and add basic abuse controls appropriate to the hosting environment.

## 6. Model and tokenizer artifacts

The release must pair the trained model with the exact inference preprocessing configuration. Required artifacts are expected to include:

- Model weights or a serializable model checkpoint.
- Tokenizer vocabulary and configuration.
- Text field combination, normalization, sequence length, padding/truncation, and label mapping configuration.
- Model version, training-data reference, training configuration, and evaluation summary.

Artifacts must be loaded and versioned together. An API should fail clearly at startup if required artifacts are missing or incompatible. Do not commit raw data or large model files without first deciding repository storage and access strategy.

## 7. Data privacy and security approach

- Process only text necessary for prediction; avoid storing submissions by default.
- Do not collect names, contact details, or other personal information beyond what users include in the pasted/uploaded advertisement.
- Tell users what is processed and whether anything is retained. The MVP should not claim zero retention until verified in code and hosting configuration.
- Set upload size and content-type limits; reject unsupported formats and malformed content.
- Use HTTPS for deployed traffic and keep secrets in environment configuration, not source files.
- Avoid logging full job-description text. Log operational errors and aggregate metrics only where feasible.
- Define retention and access controls before adding accounts, feedback storage, or a database.

## 8. Error handling

Return clear user-facing errors for empty input, invalid request shape, unsupported file type, oversized content, unreadable file, unavailable model artifacts, and temporary service failure. Keep detailed diagnostic information in controlled server logs, but do not return stack traces, secrets, or local paths. The frontend should preserve user input where safe and explain how to correct recoverable errors.

## 9. Explainability strategy

The result view should distinguish the BiLSTM prediction from separate indicators. The first version may use transparent, documented rules for phrase flags (for example, language suggesting an upfront fee) and show why each rule matched. These rules are warning indicators, not proof that the posting is fraudulent. If token attribution is later added, document the method and validate its behavior; do not imply rule matches are explanations of the neural model.

## 10. Dataset decision and verification gate

**Current decision: SELECT GPLSI BALANCED ENGLISH FAKE JOB POSTINGS FOR A LIMITED ACADEMIC PROTOTYPE, WITH AN EXPLICIT EMSCAD RIGHTS CAVEAT.** The GPLSI public dataset card declares CC BY 4.0 and the direct 4.34 MB CSV was downloaded and inspected. Its card traces the balanced records to a Kaggle fake-job dataset whose schema/source is EMSCAD-related. The GPLSI declaration is not treated as proof that original EMSCAD rights have been cleared. The original EMSCAD article's CC BY license applies to the paper, not automatically to its data.

The actual local CSV has 1,732 rows and 18 columns, with 866 target-0 legitimate and 866 target-1 fraudulent records. This differs from the GPLSI card narrative of 1,730/865+865. File-level findings and the checksum are in docs/data-exploration.md and docs/dataset-selection-report.md. The balanced sample is small and historical; it does not represent real-world prevalence or establish current scam-detection performance.

For the course prototype, attribute GPLSI and the original dataset source as documented. Do not redistribute the raw data or derived artifacts and do not claim commercial-use rights unless those rights are separately verified. The initial PyTorch BiLSTM training and evaluation are complete; see docs/model-development.md. Text preparation combines title, company_profile, description, requirements, and benefits; excludes job_id, metadata, and target from model input; collapses exact normalized duplicates before grouped stratified splitting; and fits the vocabulary on training text only. The selected raw file remains unchanged under data/raw and is excluded from Git by .gitignore.

## 11. Open technical decisions

- Confirmed dataset-specific permission and permitted handling/redistribution.
- Exact acquired copy, file format/name, schema, and mirror lineage.
- Input fields and file format(s), upload limits, and safe text extraction approach.
- Tokenizer settings, sequence length, model dimensions, imbalance handling, and threshold selection.
- Evaluation protocol and chosen primary metric, with special attention to fraud-class recall and false positives.
- Whether a baseline classifier will be included for comparison.
- Hosting provider, resource/cost limits, model artifact storage, and deployment topology.
- Final API schema, CORS origins, rate limits, and any authentication requirement.
- Whether Docker is compatible with the selected host and course demonstration environment.
