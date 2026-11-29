# FAKE JOB TRAP

**Fake Job and Recruitment Scam Detection using BiLSTM** is an academic prototype that examines job-advertisement text and returns an advisory legitimate/fraudulent assessment. It includes a PyTorch BiLSTM, FastAPI inference API, React + TypeScript interface, TXT/text-PDF upload, tests, and a separate static project-information demo.

## Important status and data notice

- The live prediction workflow is intended for local use and requires model artifacts that are deliberately excluded from Git. A public static information site does not provide prediction.
- The model was trained on an EMSCAD-derived dataset. Dataset provenance and underlying advertisement reuse rights remain unresolved. Dataset files and trained artifacts must not be redistributed or published until authorized rights are established.
- Evaluation is on a small, balanced, same-source held-out split. It does not establish current-market performance or external generalization. The sigmoid output is uncalibrated; a prediction is not proof of fraud or legitimacy.

## Project layout

- `src/fake_job_trap/` — preprocessing, vocabulary/vectorization, BiLSTM, training, inference, and evaluation.
- `api/` — FastAPI application, validation, model service, PDF/TXT extraction, and optional private-artifact downloader.
- `frontend/` — local React application and isolated static public-demo entry point.
- `tests/` — preprocessing, model, downloader, and API tests.
- `docs/` — project, dataset, model, API, UI, deployment, and rights documentation.
- `reports/` — academic report, presentation, walkthrough, figures, and evaluation summaries.
- `data/` and `models/` — local-only inputs and model artifacts; excluded from version control.

## Local development

The recorded GPU setup is Windows x64, Python 3.12.10, PyTorch 2.7.0+cu128 and CUDA 12.8. For a fresh compatible Windows machine with Python 3.12 and an NVIDIA driver, create an isolated environment and install the pinned GPU requirements:

In PowerShell from the project root:

```powershell
py -3.12 -m venv .venv-gpu
.\.venv-gpu\Scripts\Activate.ps1
python -m pip install -r requirements-gpu.txt
$env:PYTHONPATH = 'src'
```

Start the API in one terminal (model artifacts must be available locally):

```powershell
python -m uvicorn api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Start the local React application in a second terminal:

```powershell
Set-Location frontend
pnpm install --frozen-lockfile
pnpm run dev -- --host 127.0.0.1
```

Open the local URL printed by Vite. API health and interactive API documentation are at `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/docs`. Keep services bound to loopback for local use; this is not a public deployment guide.

## Data preparation and training

These commands describe the implementation; they require authorized source data in the expected local location and the verified CUDA environment. They do not download data. Do not commit raw or processed records.

```powershell
$env:PYTHONPATH = 'src'
python -m fake_job_trap --seed 42
python -m fake_job_trap.training
```

The training implementation requires CUDA and writes generated data/model outputs locally. Do not rerun training when only demonstrating the existing saved model. See `docs/preprocessing-and-splitting.md` and `docs/model-development.md` for the actual pipeline, configuration, and evidence.

## Tests and frontend checks

Python tests (from the root, with the project environment active): `pytest` is not currently included in the supplied requirements files and is absent from the checked local environments, so this command needs an approved test-only dependency setup before it can run:

```powershell
$env:PYTHONPATH = 'src'
python -m pytest
```

Frontend unit tests and production build (from `frontend/`):

```powershell
pnpm test
pnpm run build
pnpm run build:public
```

Browser E2E tests use locally generated synthetic fixtures and a locally running API/model:

```powershell
pnpm exec playwright install chromium
pnpm run test:e2e
```

The synthetic fixtures are demonstration inputs, not ground-truth evaluation examples. Test totals recorded in project documents refer to their documented run and environment; rerun commands to verify current state.

## Public information demo

`render-public-demo.yaml` configures a separate static information site. It does not include the model, dataset, local prediction form, or API connection. Follow `docs/public-demo-deployment-guide.md` only after reviewing repository visibility, contents, and dataset/model rights disclosures. A static site is not the same as a public prediction service.

## Responsible use

Treat model output as an uncalibrated research signal for human review. Do not use it as the sole basis for employment, financial, or personal-safety decisions. Avoid submitting sensitive personal information. The project does not establish fairness across locations, languages, employers, or current scam patterns.
