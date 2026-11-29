# FAKE JOB TRAP — Browser E2E testing

Playwright exercises the React UI in Chromium and uses the local Vite proxy to reach the local FastAPI service and saved BiLSTM checkpoint. E2E runs bind only to `127.0.0.1`; no cloud service or external inference API is used.

## Requirements and setup

Use the project `.venv-gpu` with its pinned backend dependencies, plus Node.js and pnpm as described in [frontend.md](frontend.md). Frontend dependencies include the pinned `@playwright/test` package in `package.json` and `pnpm-lock.yaml`.

From PowerShell:

```powershell
cd "<project-root>\frontend"
pnpm install
pnpm exec playwright install chromium
```

Playwright installs its managed Chromium browser locally. Tests run headlessly by default.

## Synthetic fixtures

`pnpm test:e2e` first runs `pnpm run e2e:fixtures`, which deterministically generates `e2e/fixtures/synthetic-job-description.txt` and a text-based PDF. Both say they are fictional test fixtures and have no ground-truth labels. They are not examples of actual job advertisements and must not be interpreted as label validation. Fixture generation requires only Node.js built-ins.

## Run the suite

From `frontend/`:

```powershell
pnpm test:e2e
```

The Playwright configuration starts the API with the project `.venv-gpu` Python executable and starts Vite on loopback. It waits for `/health` and the frontend URL before launching Chromium, then terminates the managed service processes when the run ends. Port 8000 and 5173 must be available. The local model checkpoint must exist and load. A failure to start the backend, for example because artifacts are missing or local security controls block a native module, fails the run; the test does not fall back to mocked inference or CPU-only inference.

The suite verifies actual TXT upload and text-based PDF extraction through the checkpoint, rendering the returned prediction and model ID without assuming the synthetic text belongs to either class. Additional browser cases cover removal/replacement, unsupported and oversized files, API-unavailable state, and prevention of duplicate submissions during a pending upload.

The suite does not assert model correctness using synthetic fixtures. It verifies the request-to-inference-to-render workflow and the API response contract. The displayed score remains an uncalibrated model score.

## Limitations

- Chromium is the configured browser; other browser engines are not covered.
- The integration suite requires the local checkpoint and compatible `.venv-gpu` environment and can take longer on first startup.
- The PDF fixture has embedded text. Scanned/image-only PDFs, OCR, DOCX, mobile-native file pickers, and every possible corrupted/encrypted document are outside this browser suite.
- The tests use local synthetic fixtures only. They contain no real personal information and are not labeled as fraud or legitimate ground truth.
- Playwright retains traces/screenshots only on failures under its default output directory. Do not add sensitive user documents to E2E tests.
