# FAKE JOB TRAP — Local Backend API

**Status:** Local FastAPI inference API implemented and exercised with the saved checkpoint
**Environment:** Windows 11, Python 3.12.10, `.venv-gpu`, PyTorch 2.7.0+cu128
**Exposure:** Loopback only (`127.0.0.1`); not a public deployment

## Architecture

```text
JSON request
  → Pydantic request validation and body/character limits
  → existing combine_text_fields() in preprocessing.py (manual or extracted file text)
  → model service loaded once during FastAPI startup
  → existing vocabulary, normalize_model_text(), and predict_texts()
  → saved BiLSTM checkpoint on CUDA when available
  → prediction label, uncalibrated score, advisory, disclaimer
```

The API combines `job_title`, `company_profile`, `job_description`, `requirements`, and `benefits` into the training-time fields `title`, `company_profile`, `description`, `requirements`, and `benefits`, in their existing order. It calls the original `combine_text_fields()` implementation rather than defining another cleaner. The existing inference module then uses the same `normalize_field()`-based normalization, saved vocabulary, padding/truncation configuration, and trained checkpoint. Inference uses `torch.inference_mode()`.

At startup, the API loads `models/model_config.json`, `models/vocabulary.json`, and `models/bilstm_best.pt` once. The current local service selects CUDA when available and reports the actual device in `/health`. If loading fails, the process remains available for health reporting with `model_loaded: false`; prediction requests receive HTTP 503. There is no database, prediction history, or file write for submitted text.

## Endpoints

### `GET /health`

Returns API availability and model status:

```json
{
  "api_status": "ok",
  "model_loaded": true,
  "model_name": "fake-job-trap-bilstm-pytorch-epoch-7",
  "device": "cuda:0 (NVIDIA GeForce RTX 4050 Laptop GPU)"
}
```

This response is from the live local server verification. If the model did not load, `api_status` remains `ok` to indicate the HTTP process is responding, while `model_loaded` is `false` and `device` is `unavailable`.

### `GET /ready`

Returns HTTP 200 with `status: "ready"`, `model_loaded: true`, model name, and device only after model artifacts load. Returns HTTP 503 with `status: "not_ready"` and `model_loaded: false` if startup could not load the model. Render uses this endpoint as its readiness check; `/health` remains an informational process-health endpoint.

### `POST /predict`

Accepts a JSON object. All fields are optional, but at least one must contain meaningful text. Unknown fields and non-string values are rejected.

```json
{
  "job_title": "Operations Assistant",
  "company_profile": "A locally operated distribution business.",
  "job_description": "Schedule deliveries, update inventory records, and respond to customer inquiries.",
  "requirements": "Clear written communication and spreadsheet experience.",
  "benefits": "Paid training and annual leave."
}
```

The sample above is synthetic demonstration text, not a real advertisement or known ground-truth example. It was sent to the running local API, and its **actual response** was:

```json
{
  "label": 1,
  "prediction": "potentially fraudulent",
  "score": 0.9713376760482788,
  "score_interpretation": "uncalibrated sigmoid score; not a calibrated probability",
  "advisory_message": "The model flagged language patterns associated with fraudulent postings. Verify the employer independently and do not pay recruitment fees.",
  "model_identifier": "fake-job-trap-bilstm-pytorch-epoch-7",
  "disclaimer": "This is an advisory screening result based on an uncalibrated model score. It cannot prove that an advertisement is fraudulent or legitimate. Verify the employer and posting independently."
}
```

`label` maps 0 to potentially legitimate and 1 to potentially fraudulent. The score is the model’s uncalibrated sigmoid output; it is not a calibrated probability or certainty. The advisory is determined by the predicted class and is not a neural explanation. No keyword indicators are implemented, and no rule overrides the BiLSTM.

Successful responses set `Cache-Control: no-store` and `Pragma: no-cache`.

### `POST /predict/file`

Accepts `multipart/form-data` with exactly one file field named `file`. Supported filename extensions are `.txt` and `.pdf` (case-insensitive); extension is checked against actual content, and browser MIME type is not trusted. PDF text extraction uses pinned `pypdf`; TXT decoding tries UTF-8 (including BOM), then Windows-1252.

| Constraint | Limit / behavior |
|---|---|
| Upload file bytes | 5 MiB maximum (`5,242,880` bytes), enforced by server-side middleware and checked again after reading. |
| Multipart body | 5 MiB plus 128 KiB for multipart framing. |
| Extracted text | 20,000 Unicode characters, matching the existing model-input limit. |
| Empty file or no extractable text | HTTP 422. |
| Unsupported extension or content mismatch | HTTP 415. |
| Oversized file or extracted text | HTTP 413. |
| Malformed/corrupted or encrypted/password-protected PDF | HTTP 422 with a generic validation message. |
| Scanned/image-only PDF | HTTP 422 when no embedded text can be extracted; OCR is not implemented. |

The extracted string is passed as `job_description` to the same `_predict_fields()` helper used by JSON input. It calls the original `combine_text_fields()` function and existing model service; preprocessing, vocabulary, threshold, model weights, label mapping, and prediction semantics are unchanged. The filename is used only to check its suffix and is never used as a filesystem path.

An actual local checkpoint run used the same synthetic posting text in a TXT file and generated text-based PDF. Both returned HTTP 200, label `1` (`potentially fraudulent`), uncalibrated score `0.6927642822265625`, and model identifier `fake-job-trap-bilstm-pytorch-epoch-7`. Matching outputs confirm both formats passed equivalent text into inference. This is a pipeline demonstration, not ground-truth evidence; the score is not calibrated and does not prove fraud.

Uploaded bytes are read only for the request. Starlette's multipart `UploadFile` may spool larger parts to temporary system storage; the form is explicitly closed after reading. PDF parsing uses an in-memory byte stream. The application does not write uploads or extracted text into the project, retain them, log their contents, or send them to an external service.

## Validation and errors

| Condition | HTTP status | Behavior |
|---|---:|---|
| Valid request and loaded model | 200 | Returns the prediction schema above. |
| Missing body, malformed JSON, wrong field type, or extra field | 422 | Returns a short generic validation message; does not echo submitted content. |
| All fields empty/whitespace/null-like | 422 | Requests at least one meaningful text field. |
| Combined text fields exceed 20,000 characters | 413 | Rejects the request before inference. |
| `/predict` request body exceeds 128 KiB | 413 | ASGI body limiter rejects oversized bytes, including bodies without a trustworthy declared length. |
| `/predict/file` multipart body exceeds 5 MiB plus framing | 413 | ASGI body limiter rejects the request during parsing. |
| `/predict/file` file exceeds 5 MiB | 413 | Rejects after bounded upload read. |
| `/predict/file` extracted text exceeds 20,000 characters | 413 | Rejects before shared field combination and inference. |
| `/predict/file` unsupported extension or mismatched content | 415 | Only TXT and PDF content are accepted. |
| `/predict/file` empty, unreadable, encrypted, or textless document | 422 | Returns a safe validation message without document content. |
| Model did not load at startup | 503 | Health reports `model_loaded: false`; no prediction is attempted. |
| Unexpected inference error | 500 | Returns a safe generic message; logs only the exception class, not job-ad text. |

The application does not log submitted fields or extracted document text, persist predictions, or return model paths and stack traces. It accepts JSON and the local TXT/PDF upload endpoint above. Accounts, rate limiting, and public access are not implemented.

## Local startup and verification

Open PowerShell in the project root and run:

```powershell
.\.venv-gpu\Scripts\Activate.ps1
$env:PYTHONPATH = 'src'
python -m uvicorn api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

The host is deliberately `127.0.0.1`, and access logging is disabled. Check health and submit a JSON request using `Invoke-RestMethod`, or open the local interactive schema at `http://127.0.0.1:8000/docs`. Stop the server with `Ctrl+C`.

Install the pinned environment (the existing `.venv-gpu` was used for this implementation):

```powershell
python -m pip install -r requirements-gpu.txt
```

Run the test suite from the project root:

```powershell
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
```

The API tests cover health and readiness, exact-origin CORS behavior, manual predictions, response schema and label mapping, file format/content validation (including mismatched MIME), size limits including streamed bodies without `Content-Length`, empty and textless documents, malformed input, model startup failure, and actual-checkpoint inference for TXT and PDF uploads. The current Python suite (API, model, and preprocessing) reports **45 tests passed, 0 failed** after the Render readiness and CORS configuration changes.

## Privacy, limitations, and use

- Submitted text is held only while the request is handled; the code does not persist it. Multipart parsing may briefly spool uploads to temporary system storage, which is closed at request completion. Avoid including unnecessary personal information.
- Keep this service bound to loopback. It has no authentication, throttling, TLS termination, or public-service hardening.
- Outputs are advisory screening signals, not proof of fraud or legitimacy. Users should verify employers via independently located official channels.
- The model was trained on a small balanced EMSCAD-derived sample. Original dataset-specific rights remain unresolved; the API does not redistribute dataset files, but the checkpoint and vocabulary are derived artifacts and remain excluded from Git.
- Held-out metrics are not external or current-market validation. The model score has not been calibrated.
- PDF support extracts embedded text only; scanned/image-only pages, OCR, DOCX, image uploads, and other file formats are unsupported.
- The API currently omits phrase highlighting and heuristic indicators; it does not claim to explain the BiLSTM's internal decision.
