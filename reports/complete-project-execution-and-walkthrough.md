# FAKE JOB TRAP — Complete Project Execution and Technical Walkthrough

**Project:** Fake Job and Recruitment Scam Detection using BiLSTM
**Course:** Deep Learning (CDS301), Sai University
**Workspace reviewed:** `<project-root>`
**Review date:** 19 November 2026
**Execution scope:** Existing project only. No training, data changes, dependency installation, or application-code changes were performed.

## 1. What was inspected

The inspection covered the project source tree, configuration, current project report and presentation, dataset/model documentation, split metadata, saved model artifacts, API and frontend code, and Python/frontend/Playwright test suites. Important executable entry points and artifacts were checked directly rather than inferred from plans.

### 1.1 Project map

| Path | Purpose and important contents |
|---|---|
| `src/fake_job_trap/` | Core Python package. `preprocessing.py` reads the raw CSV, selects fields, normalizes text, deduplicates and builds grouped splits. `text_vectorizer.py` fits the vocabulary, tokenizes and pads/truncates. `model_data.py` supplies CSV records, PyTorch Dataset and batch collation. `model.py` defines the BiLSTM. `training.py` contains the CUDA-only training/evaluation procedure. `inference.py` reloads artifacts and predicts. `evaluation.py` calculates binary metrics. `__main__.py` delegates `python -m fake_job_trap` to the preprocessing CLI. |
| `api/app/` | FastAPI application. `main.py` defines `/health`, `/predict`, `/predict/file` and shared input processing. `schemas.py` defines request/response contracts. `config.py` holds local size limits and model path. `middleware.py` enforces request byte limits. `services/model_service.py` loads and reuses the model service. `services/document_extractor.py` validates and extracts TXT/PDF content in memory. |
| `frontend/` | React/TypeScript/Vite client. `src/main.tsx` mounts React; `src/App.tsx` renders form, health status and shared result card; `src/api.ts` performs health, JSON and multipart requests; `src/types.ts` mirrors API schemas; `src/styles.css` implements the responsive design. `vite.config.ts` binds to loopback and proxies `/api` to FastAPI. `package.json` and `pnpm-lock.yaml` pin Node dependencies. |
| `frontend/e2e/` | Playwright browser tests and local synthetic fixtures. `file-upload.spec.ts` tests uploads against live local services. `generate-fixtures.mjs` can regenerate the clearly synthetic TXT/PDF fixtures; this execution used the already-present fixtures directly. |
| `data/raw/` | `balanced.csv`, the selected GPLSI distribution. It is EMSCAD-derived; source rights are unresolved. |
| `data/processed/` | Existing fixed `train.csv`, `validation.csv`, `test.csv`, `preprocessing_config.json`, and `split_metadata.json`. These files were read, not changed. |
| `models/` | `bilstm_best.pt`, `vocabulary.json`, `model_config.json`, `label_mapping.json`, `training_history.json`, and `evaluation_metrics.json`. The checkpoint is reloadable with the matching vocabulary and configuration. |
| `tests/` | Python `unittest` suites: `test_preprocessing.py`, `test_bilstm.py`, and `test_api.py`. They cover preprocessing/splits, model/vectorizer, API validation and actual checkpoint integration. |
| `docs/` | Charter, decisions, roadmap, dataset records, preprocessing, GPU environment, model, backend/frontend, E2E and readiness documentation. Some documents are historical and not fully reconciled with the current implementation; details are in §9. |
| `reports/` | Current editable final report (`final-project-report.docx`), its PDF, 12-slide presentation, speaking script, model figures, and architecture figures. This execution added the two walkthrough documents only. |
| Root configuration | `.gitignore` excludes raw and processed data, model artifacts, Python environments, frontend dependencies/build outputs and E2E result directories. `requirements.txt` includes the GPU requirements file; `requirements-gpu.txt` pins PyTorch CUDA and required Python packages. There is no root `README.md`, Dockerfile, or compose file. |

The source-level entry points are:

1. **Data preprocessing and splitting:** `python -m fake_job_trap.preprocessing` (or `python -m fake_job_trap`, which delegates to it), implemented by `src/fake_job_trap/preprocessing.py`.
2. **Model training:** `python -m fake_job_trap.training`, implemented in `src/fake_job_trap/training.py`. This was not run in this task; its `require_cuda_device()` explicitly refuses CPU training.
3. **Model inference:** `load_model_artifacts()` and `predict_texts()` in `src/fake_job_trap/inference.py`, called by `ModelPredictionService.predict_text()` in `api/app/services/model_service.py`.
4. **FastAPI backend:** `api.app.main:app`, started by Uvicorn.
5. **React frontend:** `frontend/src/main.tsx` mounts `App` from `frontend/src/App.tsx`; Vite serves it locally.
6. **File upload:** React `handleFileChange()`/`handleSubmit()` and `predictFile()` send a multipart file to `/predict/file`; `extract_job_text()` in `api/app/services/document_extractor.py` validates and reads it.
7. **Unit/integration tests:** Python modules under `tests/`; frontend component tests in `frontend/src/App.test.tsx`.
8. **Browser E2E:** `frontend/playwright.config.ts` starts loopback FastAPI and Vite servers, then Chromium runs `frontend/e2e/file-upload.spec.ts`.

## 2. Environment, artifacts and model verification

The existing `.venv-gpu` was used. No package was installed or upgraded.

| Check | Observed result |
|---|---|
| Python | 3.12.10, 64-bit; executable `.venv-gpu\Scripts\python.exe` |
| PyTorch | `2.7.0+cu128` |
| PyTorch CUDA runtime | `12.8` |
| NVIDIA driver | `591.66`; `nvidia-smi` reports CUDA compatibility 13.1 |
| GPU | NVIDIA GeForce RTX 4050 Laptop GPU |
| Memory at inspection | `nvidia-smi`: 6,141 MiB total, 651 MiB used, 5,270 MiB free. PyTorch reported 5,318,377,472 free of 6,438,780,928 bytes at its own check. These are point-in-time readings. |
| CUDA visibility | `torch.cuda.is_available()` returned `True`. |
| Artifact availability | Checkpoint, vocabulary, model configuration, label mapping, history and metrics were all present. The checkpoint was 5,159,302 bytes; vocabulary 495,067 bytes; model config 1,421 bytes. |

`models/model_config.json` records vocabulary size 19,738, sequence length 937, embedding width 64, hidden size 32 per direction, dropout 0.35, threshold 0.5, best epoch 7, and validation loss 0.2539300764. `models/evaluation_metrics.json` reports the held-out results reproduced in §7.

The saved model and vocabulary loaded successfully using `load_model_artifacts()`. I ran `predict_texts()` on a labelled synthetic test string and synchronized CUDA after the forward pass. The actual execution used `cuda` on the RTX 4050 and returned label 0 (`potentially legitimate`) with score `0.3285617`. This score is uncalibrated; the synthetic string has no ground-truth label, so this is a load/inference check, not correctness evidence.

I also explicitly loaded the same saved checkpoint on CPU and ran a separate synthetic prediction. CPU inference returned label 0 with score `0.2882164`. This establishes that the checkpoint/inference implementation can run on CPU; it does not establish CPU API deployment latency or performance. GPU training still requires CUDA.

## 3. Actual application execution

### 3.1 Commands used for browser execution

The Playwright configuration launched the following local services, waited for health and frontend readiness, and terminated them after the test run:

```powershell
# API process managed by Playwright from the project root
$env:PYTHONPATH = 'src'
.\.venv-gpu\Scripts\python.exe -m uvicorn api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log

# Vite process managed by Playwright from frontend/
pnpm dev -- --host 127.0.0.1 --port 5173 --strictPort
```

The browser opened `http://127.0.0.1:5173/`. FastAPI was available at `http://127.0.0.1:8000/`; Vite proxied browser requests from `/api/...` to the API. The test output showed Uvicorn ready, Vite ready, and the tests completed. A post-run listener check found no process listening on ports 8000 or 5173.

### 3.2 Workflow trace: manual text

1. The user fills the Job description (and may provide the other four fields) in `App.tsx`.
2. `handleSubmit()` requires meaningful text and enforces the combined 20,000-character limit; a ref prevents duplicate submission while the first request is pending.
3. `predict()` in `frontend/src/api.ts` sends JSON fields `job_title`, `company_profile`, `job_description`, `requirements`, and `benefits` to `/api/predict` with a 15-second request timeout.
4. Vite's local proxy removes `/api` and forwards to FastAPI `/predict` on loopback.
5. `PredictionRequest` validates strict optional strings. The body middleware limits bytes. `_predict_fields()` enforces the 20,000-character limit, maps the API field names to the five training fields, and calls the existing `combine_text_fields()`; it does not duplicate the training-time text combiner.
6. FastAPI loaded the service at startup. `ModelPredictionService.predict_text()` calls `predict_texts()` from the core package. That code reuses `normalize_field()`, the saved vocabulary, sequence length, post-truncation/padding settings, and threshold in `model_config.json`.
7. The embedding and BiLSTM compute one logit. Inference applies sigmoid, then the fixed 0.5 threshold maps it to label 0 or 1. The returned score is not calibrated.
8. FastAPI validates the response schema and returns the prediction, score interpretation, advisory, model identifier and disclaimer with no-store headers.
9. `App.tsx` renders the returned values in `ResultCard`. It does not hardcode the prediction, invent suspicious phrases, or claim the model explains its internal decision.

### 3.3 Workflow trace: TXT/PDF upload

`App.tsx` exposes `#job-file` and validates extension, nonzero size, and 5 MiB maximum in the browser. The browser sends the selected file as multipart field `file` using `predictFile()`. The backend repeats size enforcement, checks extension against content where practical, and calls `extract_job_text()` in memory. TXT decoding supports UTF-8/BOM and Windows-1252 fallback. PDF parsing uses `pypdf`; encrypted, malformed, empty, and textless documents are rejected. Extracted text is limited to 20,000 characters and is fed as `job_description` through the same `_predict_fields()` helper and model service as manual text. Uploaded files are not permanently written by the application; multipart handling may briefly spool to temporary system storage, which is closed after parsing. No external service is called.

Supported documents are `.txt` and text-based `.pdf`. Scanned or image-only PDFs have no embedded text and are not supported. OCR, DOCX and images are out of scope.

## 4. Dataset and preprocessing, in plain language

### 4.1 Dataset facts

The project selected GPLSI's balanced English Fake Job Postings distribution from Hugging Face. The local CSV is `data/raw/balanced.csv`, with 1,732 rows and 18 columns: `job_id`, `title`, `location`, `department`, `salary_range`, `company_profile`, `description`, `requirements`, `benefits`, `telecommuting`, `has_company_logo`, `has_questions`, `employment_type`, `required_experience`, `required_education`, `industry`, `function`, and `fraudulent`.

Each row represents one job-posting record. `fraudulent` is the target: 0 is legitimate and 1 is fraudulent. The selected model inputs are the five actual text fields `title`, `company_profile`, `description`, `requirements`, and `benefits`. The identifier, target and other structured metadata are not fed into this first text-only model. Omitting metadata avoids job-ID identity shortcuts and keeps the model objective focused on text.

The acquired file contains 866 records per label. GPLSI's dataset card narrative says 1,730 records, while its viewer and the downloaded CSV show 1,732; the project documents this discrepancy and uses the observed file values. The source has EMSCAD lineage. GPLSI declares CC BY 4.0 for its distribution, but the original advertisements' dataset-specific rights have not been independently resolved. Do not treat that declaration as proof of all upstream rights, or redistribute data/checkpoints without appropriate permission.

### 4.2 Why preprocessing is needed

Raw CSV cells include missing text and multiple information fields. The pipeline converts absent/null-like optional text to empty, decodes HTML entities, applies Unicode NFKC normalization and casefolding, replaces URLs and EMSCAD URL placeholders with `URL_TOKEN`, removes selected control/format characters, and collapses whitespace. It preserves punctuation and numbers because they may provide context. The five fields are labelled and separated with ` [FIELD] `, e.g., `title: ... [FIELD] company_profile: ...`. Label normalization maps documented zero/one and text forms into 0/1; missing or unexpected targets cause an error.

**Preprocessing** means making the original text consistent and combining job-related fields. **Tokenization** is the later step that cuts normalized text into tokens. `text_vectorizer.py` uses the Unicode pattern `\w+|[^\w\s]`, so words/numbers and punctuation marks become sequence items. The vocabulary assigns integer IDs to tokens and includes `<PAD>` (ID 0) and `<UNK>` (ID 1) for padding and unseen words. It was fitted on `train.csv` only, with no validation/test text used to create it. Sequences longer than 937 tokens are truncated at the end; shorter sequences are padded at the end. Batch collation pads only to the longest sequence in that batch.

### 4.3 Duplicates and splits

There were 54 groups of repeated normalized combined text, containing 244 original rows; the pipeline removed 190 redundant repeats. No group had conflicting labels. It retains one record per exact normalized text and aborts if the same text has inconsistent labels. It does not remove an example merely because it contains a suspicious phrase. The raw CSV was preserved.

The remaining 1,542 unique texts were assigned as whole groups using stratified grouped allocation with seed 42. Thus exact matching normalized text cannot land on both sides of a split. The saved metadata reports zero normalized-text overlap and zero group overlap:

| Split | Rows | Legitimate (0) | Fraudulent (1) |
|---|---:|---:|---:|
| Train | 1,079 | 580 | 499 |
| Validation | 232 | 125 | 107 |
| Test | 231 | 124 | 107 |

**Data leakage** occurs when information that should be unseen during evaluation influences training or appears in both training and evaluation. Duplicate ads across splits could make the model appear better by letting it see essentially the same example twice. The group-aware split prevents exact normalized-text overlap. Vocabulary fitting uses training only, validation chooses the checkpoint, and the test set is held until after that selection.

## 5. BiLSTM explained for a viva

### 5.1 Layers

The implemented architecture is:

```text
Normalized text
  → training-fitted vocabulary: token IDs, fixed length 937
  → Embedding: 19,738 vocabulary entries mapped to 64-number vectors
  → one Bidirectional LSTM: 32 hidden units in each direction
  → concatenate final forward/backward states (64 values)
  → Dropout(0.35)
  → Linear dense layer: one logit
  → sigmoid score + fixed 0.5 threshold → label 0 or 1
```

The **embedding** is a learned lookup table: instead of treating word ID 314 as a meaningful numeric quantity, it maps that ID to a vector of 64 learned values. An **LSTM** is a recurrent neural network unit that carries a memory state as it reads a token sequence; gates learn what information to keep or forget. This lets the model represent relationships across words in a posting rather than relying on one keyword alone.

The **forward** LSTM reads from the start toward the end. The **backward** LSTM reads from the end toward the start. Concatenating their final states gives a representation informed by both sequence directions. In this implementation, 32 hidden units in each direction create a combined 64-value representation. It is a small architecture chosen to keep this modest university dataset and local GPU manageable; 32 is the implemented hyperparameter, not a universal optimum.

**Dropout 0.35** randomly zeros 35% of the representation's features during training, a regularization measure intended to reduce reliance on any one feature. It is disabled at evaluation/inference. The final linear layer produces a **logit**, an unbounded real number. Sigmoid converts it to a number between 0 and 1. The project has not calibrated that score, so it is not a calibrated fraud probability.

### 5.2 Training configuration and process

| Setting | Actual saved/configured value |
|---|---|
| Environment | Python 3.12.10; PyTorch 2.7.0+cu128; CUDA 12.8; RTX 4050 Laptop GPU |
| Vocabulary | Maximum 20,000; actual 19,738; fitted on training text only |
| Sequence length | 937; 95th percentile of training token lengths, capped at 1,024 |
| Embedding / hidden units | 64 / 32 per direction, one BiLSTM layer |
| Dropout | 0.35 |
| Output/loss | One logit; `BCEWithLogitsLoss` |
| Optimizer | Adam, learning rate 0.001 |
| Batch / maximum epochs | 32 / 30 |
| Seed | 42 |
| Early stopping | Validation loss, patience 5; best checkpoint saved |
| Class weighting | None; training majority/minority ratio 1.162, below implemented 1.5 trigger |
| Gradient clipping | Norm 1.0 |
| Threshold | Fixed 0.5 |

One **epoch** is one pass through the training set. A **batch** is a smaller group processed together; gradients from its loss update model parameters through backpropagation and the Adam optimizer. **Loss** measures the difference between model outputs and labels. Training loss normally falls as the model learns; validation loss measures performance on held-aside examples and helps detect **overfitting**—memorizing training examples while performance on unseen examples stalls or worsens.

Training used only the train split to update parameters. Validation selected the best checkpoint by the lowest validation loss. The run stopped after epoch 12 because loss had not improved for five epochs; epoch 7 remained best with validation loss 0.253930 and accuracy 90.52%. The train loss at epoch 7 was 0.1026 and train accuracy 96.94%; the difference from validation performance is a reason to discuss possible overfitting. The test set was not used to choose the epoch or threshold. **No training was run in this walkthrough task.**

## 6. Model evaluation: what the saved numbers mean

The saved test metrics are from 231 held-out examples, with threshold 0.5:

| Metric | Saved result | Plain-language meaning |
|---|---:|---|
| Accuracy | 93.51% | Fraction of all test examples assigned the correct dataset label. |
| Fraud precision | 95.10% | Of examples predicted fraudulent, the fraction labelled fraudulent in this test split. |
| Fraud recall | 90.65% | Of fraudulent-labelled test examples, the fraction the model flagged. |
| Fraud F1 | 92.82% | Harmonic mean of fraud precision and recall, combining both. |
| ROC-AUC | 0.9610 | Ranking discrimination over thresholds on this test sample; not calibration and not a real-world performance guarantee. |

| Actual \\ Predicted | Legitimate (0) | Fraudulent (1) |
|---|---:|---:|
| Legitimate (0) | 119 true negatives | 5 false positives |
| Fraudulent (1) | 10 false negatives | 97 true positives |

**True negative (TN):** legitimate label and legitimate prediction. **False positive (FP):** a legitimate-labelled ad was flagged, potentially causing needless concern or deterring an application. **False negative (FN):** a fraudulent-labelled ad was not flagged, potentially giving false reassurance. **True positive (TP):** a fraudulent-labelled ad was flagged. Here fraud recall is 97/(97+10), approximately 90.65%; ten positive-labelled items were missed.

The test is small, balanced and from the same EMSCAD-lineage source as training. The source is historical; the result does not establish current-market, geographic, platform, or independent-source generalization. No independent external validation or score calibration has been conducted. A predicted class is an advisory screening output, not evidence or proof about an employer or posting.

## 7. Backend, frontend and safeguards

**FastAPI** serves Python functions as HTTP endpoints. An **endpoint** is a route clients can call with a defined request/response contract:

- `GET /health` returns API status, whether artifacts loaded, model name and selected device.
- `POST /predict` accepts the five optional string fields; at least one meaningful field is required.
- `POST /predict/file` accepts exactly one multipart `file`; only TXT/PDF are supported.

Pydantic schemas reject wrong types and extra fields. Manual body size is limited to 128 KiB; file bytes to 5 MiB plus multipart framing; combined or extracted text to 20,000 characters. Empty text returns a validation error, oversized content 413, unsupported file types/content 415, malformed document 422, and unavailable model 503. Unexpected errors return safe generic messages; the API does not log ad text. Response content uses no-store caching headers.

The model checkpoint, vocabulary and configuration load once at application startup, not for each request. Startup failure leaves health reporting active with `model_loaded: false`, and predictions return 503. No database is necessary for the current prototype: it stores no user input, upload, or prediction history. The privacy promise applies to application persistence; multipart libraries may briefly spool data in temporary system storage during request processing.

**React** uses components and state to render the form and update results without a full-page reload. **TypeScript** checks request/response shapes at build time. **Vite** serves the development frontend and provides the local `/api` proxy. `App.tsx` manages manual/file modes, validation, loading, error, result and health states. `api.ts` performs fetches and handles timeouts/HTTP errors. The same `ResultCard` renders manual and uploaded predictions. The interface retains text on backend failure and blocks duplicate submissions while an inference is pending. Browser CSS has existing responsive layouts; this task's E2E run was headless Chromium and does not constitute a broad browser/device accessibility audit.

The application does **not** highlight suspicious phrases or explain individual BiLSTM decisions. The advisory message is generated from the predicted class, not an explanation. It must not be described as explainability.

## 8. Test execution and actual results

The project had frontend dependencies and Chromium already available. No installation was attempted.

| Suite/check | Command | Actual result |
|---|---|---|
| Python backend, model, preprocessing | `$env:PYTHONPATH='src'; .\.venv-gpu\Scripts\python.exe -m unittest discover -s tests -v` | **43 passed, 0 failed**, 5.990 seconds. Includes real checkpoint manual prediction and TXT/PDF integration, CUDA forward pass, split reproducibility/leakage, API validation and upload failures. |
| React/Vitest | From `frontend`: `pnpm test` | **11 passed**, one test file, 8.74 seconds. |
| TypeScript + production bundle | From `frontend`: `pnpm build` | `tsc -b` passed; Vite production build passed, 18 modules transformed. |
| Existing browser E2E | `pnpm exec playwright test` | **7 existing Playwright tests passed** in headless Chromium, with managed API/Vite servers on `127.0.0.1`. |
| One-time live manual form smoke test | Ran alongside E2E and then removed its temporary test file | **Passed**: two synthetic manual text submissions reached `/predict`, returned HTTP 200, rendered label/model/disclaimer from the actual epoch-7 checkpoint. Both returned label 1 in this run; neither example has a ground-truth label. This temporary check is not part of the retained suite. |

The full Playwright invocation ran **8 cases** in total: seven existing file-upload/browser tests plus the temporary manual smoke test. Existing cases verified TXT upload, text-based PDF upload, file removal/replacement, unsupported extension rejection, >5 MiB rejection, backend-unavailable status, and preventing duplicate requests while loading. The two real upload predictions were:

| Synthetic fixture | Returned label | Uncalibrated score | Model identifier |
|---|---|---:|---|
| `synthetic-job-description.txt` | potentially legitimate | 0.4107454 | `fake-job-trap-bilstm-pytorch-epoch-7` |
| `synthetic-job-description.pdf` | potentially legitimate | 0.3573062 | `fake-job-trap-bilstm-pytorch-epoch-7` |

The one-time manual workflow included a fictional inventory-assistant scenario (returned potentially fraudulent, score 0.6568737) and a fictional remote-role scenario with an upfront-fee/bank-detail request (returned potentially fraudulent, score 0.8863640). These are observations from actual inference, **not** proof either output is correct. Synthetic examples are not part of evaluation and have no known target labels.

The first Python test attempt stalled in the restricted sandbox while Windows asyncio attempted a local socket pair for FastAPI `TestClient`. A timed stack trace confirmed the stall was in Windows Proactor socket creation, before the integration test started. The same unmodified test suite passed when permitted local loopback/socket execution. This required no Windows security-policy changes. No public service was started. After Playwright exited, no listener remained on ports 8000 or 5173.

## 9. Assignment-readiness audit

This classification separates implementation evidence from submission or external dependencies. It does not assign marks.

| Professor component | Current evidence | Status | Remaining gap / risk |
|---|---|---|---|
| 1. Problem Identification and Market Analysis (5) | Project charter, 14-page report's problem/market chapter and traceable references. Report uses qualitative opportunity and does not claim TAM/SAM/SOM. | **Implemented, evidence present; market validation partial.** | No target-user interviews, adoption evidence, or quantified market estimate. This is transparently disclosed rather than fabricated. |
| 2. Deep Learning Model Development (10) | Actual PyTorch BiLSTM source, training history, saved checkpoint/vocabulary/config, split metadata, metrics and figures; this run reloaded checkpoint on CUDA and CPU. | **Completed and verified as a technical prototype.** | EMSCAD-lineage rights unresolved; small balanced same-source test, no external validation/calibration. Do not redistribute data or derived artifacts without permission. |
| 3. Frontend Design and Development (7) | Responsive React/TypeScript UI, manual and file modes, status, result/disclaimer; 11 frontend tests, build and 7 browser tests passed. | **Core flow completed and verified.** | No phrase highlighting or model explanations; no broad accessibility/browser matrix. Avoid claiming them. |
| 4. Backend Development and Model Integration (8) | FastAPI `/health`, `/predict`, `/predict/file`; saved checkpoint integration verified by Python and browser tests. Validation, safe errors, local processing and input limits documented. | **Completed locally and verified.** | No authentication, monitoring, rate limiting or production hardening; keep loopback-only. |
| 5. Deployment and Testing (8) | 43 Python tests, 11 frontend tests, seven existing Playwright E2E tests; TypeScript and Vite production build pass. Browser tests started/stopped local services. | **Testing completed locally; deployment partial.** | No public deployment URL, sustained/load/reliability or latency benchmark, Docker packaging, or fresh-machine install verification. Do not say deployed publicly. |
| 6. Commercialization and Business Plan (8) | Final report has user/value hypotheses, possible revenue models, pilot plan and expressly labelled pricing/cost assumptions. | **Partially completed.** | One-page Business Model Canvas was not found. No verified willingness-to-pay or competitor market validation. Cost scenarios are assumptions, not actual expenditure or quotations. |
| 7. Final Presentation and Live Demonstration (4) | 12-slide PPTX, speaking script, actual live manual/TXT/PDF inference test and startup instructions. | **Presentation material completed; demo-ready locally.** | Professor-facing live demonstration remains a future event. No public URL. Rehearse service startup on the target laptop. |

### Required submission inventory

| Deliverable | Current finding |
|---|---|
| 12–15-page final report | Present: DOCX and PDF. PDF metadata reports 14 A4 pages. |
| Complete source code | Present in `src/`, `api/`, `frontend/`, `tests/`; trained artifacts/data are Git-ignored. |
| README | **Missing at project root** (`README.md` not found). Setup is split between component docs. |
| Dependency files | Present: `requirements.txt`, `requirements-gpu.txt`, `frontend/package.json`, `frontend/pnpm-lock.yaml`. |
| Trained checkpoint/evaluation outputs | Present locally under `models/` and `reports/model/`, but excluded from Git. Rights-aware transfer path remains unresolved. |
| Dataset references | Present in dataset documentation and report; source lineage/license limitations are disclosed. |
| Working deployment URL | **Not established.** Only loopback local execution is verified. |
| System architecture diagram | Present at `reports/figures/system-architecture.png`, plus architecture in report. |
| One-page Business Model Canvas | **Not found.** |
| 10–12-slide presentation | Present: `reports/FAKE_JOB_TRAP_Final_Presentation.pptx` (12 slides). |
| Live demonstration | Local browser/API workflow executed successfully here; the assessed live demonstration still needs to be performed in person. |

### Documentation drift

The previous `docs/final-submission-readiness-audit.md` is stale relative to the current workspace: it says the final report, presentation, and standalone architecture diagram are missing, but all three now exist. Some older project documents also retain planning-era wording such as technologies or model development being proposed/pending. `docs/data-exploration.md` has historical sections written before preprocessing/training. Treat the newer report and actual code/artifacts as the current state, and label historical statements as historical before final submission. These source documents were not edited during this walkthrough.

## 10. Known limitations and unresolved issues

1. Original dataset-specific rights for underlying EMSCAD-derived advertisements remain unresolved. Do not claim unrestricted commercial or redistribution permission. Raw/processed data and derived checkpoint/vocabulary are excluded from Git.
2. Only 1,542 unique examples remain; the balanced same-source split is not representative of natural fraud prevalence. No independent or modern external test was performed.
3. Ten fraud-labelled examples were false negatives and five legitimate-labelled examples were false positives in the held-out test set. User decisions must not rely solely on the prediction.
4. Sigmoid score is uncalibrated. Prediction is not proof of either fraud or legitimacy.
5. Model has no phrase-level explanation or highlighted red flags. It classifies the combined text and returns a class-conditioned advisory.
6. TXT/text-based PDF only; image-only/scanned PDFs, OCR, DOCX and images are unsupported.
7. Local Windows execution was verified, not public/cloud deployment. There is no deployment URL, operational monitoring, authentication, throttling, public security review, or latency/load benchmark.
8. CPU checkpoint inference was directly verified. Full CPU-mode FastAPI/browser execution and CPU latency were not verified in this run.
9. A root README and one-page Business Model Canvas remain missing.
10. This review did not change model weights, training history, metrics, data, preprocessing, split files, app code, or existing submission deliverables. The temporary manual browser test was removed after it passed.

## 11. Exact commands to repeat local use

Open two PowerShell terminals at the project root. Keep both hosts on loopback.

**Terminal 1 — backend:**

```powershell
cd "<project-root>"
.\.venv-gpu\Scripts\Activate.ps1
$env:PYTHONPATH = 'src'
python -m uvicorn api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Check `http://127.0.0.1:8000/health`. Expected on the verified machine: `model_loaded: true` and device `cuda:0 (NVIDIA GeForce RTX 4050 Laptop GPU)`. To stop the API, press `Ctrl+C` in this terminal.

**Terminal 2 — frontend:**

```powershell
cd "<project-root>\frontend"
pnpm dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open `http://127.0.0.1:5173/`, paste a synthetic description or upload an existing synthetic TXT/PDF fixture. Stop Vite with `Ctrl+C`.

**Repeat tests without reinstalling or regenerating fixtures:**

```powershell
# project root
$env:PYTHONPATH = 'src'
.\.venv-gpu\Scripts\python.exe -m unittest discover -s tests -v

# frontend directory
pnpm test
pnpm build
pnpm exec playwright test
```

Playwright starts its own backend/frontend and closes them when complete. The checked-in synthetic fixtures must already be present. Avoid running `pnpm test:e2e` if the goal is to preserve their current files unchanged: that script regenerates the fixtures before running the same browser suite. Never run the training command during the viva walkthrough.

## 12. Demonstration plan (5–7 minutes)

1. **0:00–0:40 — Problem and caution.** Introduce recruitment-scam screening as a prompt to verify, not a fraud verdict. State EMSCAD lineage and unresolved underlying data rights.
2. **0:40–1:25 — Data.** Show 1,732 raw balanced rows, 54 repeated-text groups, 190 repeats removed, 1,542 unique records and 70/15/15 duplicate-aware splits. Explain why exact normalized text cannot cross splits.
3. **1:25–2:15 — Model.** Show `reports/figures/bilstm-architecture.png`: vocabulary IDs become embeddings; forward/backward LSTM states combine; dropout and a one-logit output produce an advisory label. Mention train-only vocabulary, early stopping and epoch-7 checkpoint.
4. **2:15–3:05 — Results.** Report test metrics with the small balanced same-source caveat. Explain TN=119, FP=5, FN=10, TP=97. Emphasize false negatives matter because a risky item may not be flagged; a flag is not proof.
5. **3:05–5:40 — Live app.** Show health/device indicator, enter a short clearly synthetic posting, submit once, point out the label, uncalibrated score, model identifier and disclaimer. Then upload TXT and text-based PDF if time allows. Do not claim synthetic output is correct.
6. **5:40–6:20 — Architecture/limits.** Trace React → local FastAPI → shared preprocessing/tokenizer → saved PyTorch BiLSTM → result card. Mention no public URL, no database, temporary upload handling, and no OCR.
7. **6:20–6:40 — Close.** Reiterate academic prototype limits, unresolved rights and that independent verification is essential. Invite questions.

The above is a rehearsal plan, not a claim that the professor-facing demonstration has already occurred.

### Synthetic text for a manual demonstration

Use this fictional, unlabelled text (do not present it as a real posting):

> SYNTHETIC DEMONSTRATION ONLY — Fictional neighborhood retailer seeks an inventory assistant. Duties include updating stock records, scheduling deliveries, and responding to customer questions. Spreadsheet skills are helpful. Paid training and annual leave are offered. Applicants apply through the employer's fictional careers page.

The sample has no ground-truth status. A model output is only a demonstration of the workflow, not validation that this example is legitimate or fraudulent.

### If the GPU or backend fails

- If the API reports model unavailable, first check that the checkpoint, vocabulary and config exist under `models/`, `PYTHONPATH` is `src`, the `.venv-gpu` is active, and port 8000 is free. Do not open the host beyond `127.0.0.1` or change Windows security settings.
- If CUDA cannot be used, the inference code supports CPU loading; an explicit CPU checkpoint prediction was verified in this task. The configured API automatically chooses CPU when CUDA is unavailable. A full CPU API/browser run and latency have not been measured, so use this as a technical fallback only if startup succeeds on the day.
- If live service startup is not possible, explain the source-code flow and show the saved report figures and test evidence. Do not replay or describe a stored prediction as a current live prediction. Clearly label any screenshot or fixture as synthetic/demo evidence.
- Never retrain as a last-minute recovery step; the training entry point requires CUDA and is not needed for inference.

## 13. Evidence inspected

Primary local evidence: `src/fake_job_trap/{preprocessing.py,text_vectorizer.py,model_data.py,model.py,training.py,inference.py,evaluation.py}`, `api/app/{main.py,schemas.py,config.py,middleware.py,services/model_service.py,services/document_extractor.py}`, `frontend/src/{App.tsx,api.ts,types.ts,App.test.tsx}`, `frontend/e2e/file-upload.spec.ts`, `frontend/playwright.config.ts`, `tests/{test_preprocessing.py,test_bilstm.py,test_api.py}`, processed metadata, all six model artifacts, `.gitignore`, dependency manifests, `docs/` references, final report DOCX/PDF, presentation and speaking script, and architecture/model figures.

Current saved evaluation evidence is `models/evaluation_metrics.json`; current training history is `models/training_history.json`. The tests and direct inference described above were executed on 19 November 2026. No model training, dataset acquisition, installation, external-service call, or public deployment occurred in this task.
