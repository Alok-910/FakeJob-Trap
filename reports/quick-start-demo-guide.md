# FAKE JOB TRAP — Quick Start and Demo Guide

**Local-only demonstration.** Keep both services bound to `127.0.0.1`. Do not use `0.0.0.0` or expose the API publicly. The synthetic inputs below are fictional and have no ground-truth labels.

## 1. Start the backend

Open PowerShell in the project root:

```powershell
cd "<project-root>"
.\.venv-gpu\Scripts\Activate.ps1
$env:PYTHONPATH = 'src'
python -m uvicorn api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Check `http://127.0.0.1:8000/health`. Continue when `model_loaded` is `true`. On this verified laptop the expected device is `cuda:0 (NVIDIA GeForce RTX 4050 Laptop GPU)`. Keep this terminal open.

## 2. Start the frontend

Open a second PowerShell window:

```powershell
cd "<project-root>\frontend"
pnpm dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open `http://127.0.0.1:5173/` in the browser. The header should report **Model ready · local API**.

## 3. Live demonstration sequence (5–7 minutes)

1. Introduce the project as an academic advisory text-screening prototype; it cannot prove fraud or legitimacy.
2. Explain the source data caveat: 1,732 raw rows, 866 per label, EMSCAD lineage, rights unresolved. After removing 190 repeated rows from 54 repeated-text groups, 1,542 unique texts remain.
3. Point to the saved split results: 1,079 train, 232 validation, 231 test. Explain that identical normalized text was assigned as a whole to one split to prevent exact-text leakage.
4. Describe the BiLSTM simply: token IDs → 64-dimensional embeddings → forward/backward LSTM with 32 units each → dropout 0.35 → one logit and fixed threshold.
5. Report held-out metrics with the caveat that the set is small, balanced, same-source and not external validation: accuracy 93.51%, fraud precision 95.10%, recall 90.65%, F1 92.82%, ROC-AUC 0.9610. Confusion matrix: TN 119, FP 5, FN 10, TP 97.
6. Paste the synthetic text below and press **Analyse posting**. Point out the label, uncalibrated score, model ID and disclaimer. Treat the outcome only as a live workflow demonstration.
7. If time allows, demonstrate TXT and text-based PDF upload. Explain that scanned/image-only PDFs and OCR are unsupported.
8. Close with limitations: underlying dataset rights unresolved, no independent external validation, no public URL, and all model outputs require independent employer verification.

### Synthetic manual input

```text
SYNTHETIC DEMONSTRATION ONLY — Fictional neighborhood retailer seeks an inventory assistant. Duties include updating stock records, scheduling deliveries, and responding to customer questions. Spreadsheet skills are helpful. Paid training and annual leave are offered. Applicants apply through the employer's fictional careers page.
```

This input is fictional and unlabeled. Do not state that a prediction is correct.

### TXT/PDF fixtures

In the frontend, select **Upload a file**. Existing synthetic fixtures are:

- `frontend/e2e/fixtures/synthetic-job-description.txt`
- `frontend/e2e/fixtures/synthetic-job-description.pdf`

The PDF has embedded text, not a scanned image. Both formats use the same saved model and result interface as manual text.

## 4. Stop both services

Press `Ctrl+C` in the frontend terminal, then in the backend terminal. Both should be stopped; they are not persistent background services.

## 5. Run checks again (no package installation)

Python tests, from the project root:

```powershell
$env:PYTHONPATH = 'src'
.\.venv-gpu\Scripts\python.exe -m unittest discover -s tests -v
```

Frontend tests and production build, from `frontend/`:

```powershell
pnpm test
pnpm build
```

Playwright E2E tests, from `frontend/`:

```powershell
pnpm exec playwright test
```

Playwright starts and stops the loopback API and Vite services. This command uses existing fixture files without regenerating them. `pnpm test:e2e` also runs a fixture generator first, so use the command above when preserving the current fixture files is important.

## 6. Common problems

| Symptom | Check |
|---|---|
| Model unavailable | Activate `.venv-gpu`, set `PYTHONPATH='src'`, check the six required artifacts in `models/`, then restart Uvicorn. |
| Port already in use | Stop the old local process or select another port only if you also update Vite proxy/config consistently. For a viva, the verified defaults are 8000 and 5173. |
| Frontend says backend unavailable | Confirm API `/health` first and verify the Vite process is running on 127.0.0.1:5173. |
| CUDA unavailable | The inference implementation can load the checkpoint on CPU; direct CPU checkpoint inference passed. The training script requires CUDA. CPU API/browser latency has not been verified. |
| PDF rejected | Use a valid text-based PDF under 5 MiB with no more than 20,000 extractable characters. Scanned/image-only PDFs are unsupported. |

Never retrain during the demonstration. Do not change model files, data or Windows security policy to resolve a live issue. If the service cannot be made available, explain the verified architecture and test evidence and label any static material as such; do not claim a live inference occurred.
