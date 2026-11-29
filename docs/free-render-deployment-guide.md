# FAKE JOB TRAP — Zero-Cost Render Deployment Plan

**Status (27 November 2026):** configuration uses Render's Free web-service plan. Optional checksum-verified private Hugging Face artifact loading is implemented and tested with mocked downloads. No GitHub push, Hugging Face upload, Render service, or public deployment has been made. Public deployment remains blocked pending dataset/model rights review and a real private artifact source.

## 1. Decision summary

The React/Vite frontend can be hosted as a free Render Static Site. The FastAPI backend is configured as a Render Free web service (`0.1 CPU`, `512 MB RAM`). A local CPU-only run peaked at approximately **219.1 MiB Windows process working set** through TXT and PDF inference, and the checkpoint loaded and predicted on CPU. This makes the service **plausible for a small academic demonstration**, but it does not prove the Linux Render container will stay within its memory limit or deliver acceptable latency on 0.1 CPU. The only definitive compatibility check is a permitted deployment followed by measurement on Render.

Render Free services are for hobby/testing use, not production. Free web services spin down after 15 minutes without traffic, take about a minute to start again, and lose local filesystem changes on spin-down/restart/redeploy. Free static sites are also available. [Render Free service limits](https://render.com/docs/free)

Zero cost is conditional on staying within Render's included usage and Hugging Face's current free private-storage allowance. Recheck both providers' limits before publishing. No plan is guaranteed permanently free.

## 2. Current Render configuration

The root `render.yaml` now sets:

| Service | Configuration | Cost plan |
|---|---|---|
| `fake-job-trap-api` | Python 3.12.10, root directory, `requirements-render.txt`, Uvicorn bound to `0.0.0.0:$PORT`, readiness check `/ready` | `free` — 0.1 CPU / 512 MB RAM |
| `fake-job-trap-frontend` | React/Vite static site, `frontend` root, pnpm build, `dist` publish directory | Static site, no compute plan |

The API start command, `PYTHONPATH=src`, `APP_ENV=production`, and exact `CORS_ORIGINS=https://fake-job-trap-frontend.onrender.com` are present. The static build sets `VITE_API_BASE_URL=https://fake-job-trap-api.onrender.com`; this is public, non-secret configuration compiled into the JS bundle. If Render assigns different service subdomains, change the API base URL and CORS origin to match the actual origins, then rebuild the static site. Render Blueprints define static sites with `type: web` and `runtime: static`, and accept `plan: free` for web services. [Blueprint YAML reference](https://render.com/docs/blueprint-spec)

### Validation performed

- Reviewed the YAML fields against Render's current Blueprint specification; the backend `free` plan and static-site field arrangement are supported.
- Confirmed the web start command is configured for `0.0.0.0` and `$PORT`, and its health check is `/ready`.
- Ran `pnpm run build` with `VITE_API_BASE_URL=https://fake-job-trap-api.onrender.com`; TypeScript and Vite production build passed, and the API URL appeared in the generated JavaScript.
- **Render-native Blueprint/schema validation was not run.** There is no Render CLI or YAML parser installed in this workspace, and no Render account/service was used. Before creating services, validate `render.yaml` in Render's Blueprint flow or with the Render CLI/API as described by [Render Blueprint validation docs](https://render.com/docs/blueprint-spec).

## 3. CPU model fit and memory evidence

The isolated `.venv-render-cpu` uses Python 3.12.10 and `torch==2.7.0+cpu`; `torch.cuda.is_available()` was `False` and `torch.version.cuda` was `None`. No GPU was used. The verified checkpoint loaded through the existing `FAKE_JOB_TRAP_MODELS_DIR` path and returned model identifier `fake-job-trap-bilstm-pytorch-epoch-7`.

Memory was sampled in a fresh CPU Python process using the Windows `GetProcessMemoryInfo` API. Values are process working-set (RSS-like) readings, not Render container/cgroup measurements:

| Stage | Working set (MiB) | Process peak (MiB) |
|---|---:|---:|
| Fresh Python process before imports | 15.2 | 15.2 |
| After importing PyTorch | 178.9 | 178.9 |
| After FastAPI/backend imports | 200.5 | 200.5 |
| After vocabulary load | 205.0 | 205.0 |
| After checkpoint deserialization | 210.6 | 210.6 |
| Model/config fully loaded | 216.8 | 216.8 |
| First inference | 218.8 | 218.8 |
| TXT upload extraction + inference | 218.9 | 218.9 |
| PDF upload extraction + inference | 219.1 | 219.1 |

The measured local process peak is less than half the nominal 512 MB limit. Windows and Render Linux builds can have different native-library and allocator footprints, and this standalone process reading does not measure the complete Render container/cgroup. The 0.1 CPU allocation may also make cold-start artifact download and inference slow. Therefore the assessment is **plausible, not verified for Render Free**. Do not advertise the free service as reliable until a rights-cleared deployment is measured on its actual plan. `pip check` passed in `.venv-render-cpu`.

CPU API smoke tests used the real local checkpoint: `/health` reported `model_loaded: true` and `device: cpu`; `/ready` returned ready; manual JSON prediction, synthetic TXT upload and synthetic text-based PDF upload each returned HTTP 200 and the actual model identifier/disclaimer. The configured frontend origin passed CORS preflight; an unrelated origin received HTTP 400 and no `Access-Control-Allow-Origin`. The temporary loopback API was stopped after these checks. These are local Windows results, not Render deployment results.

## 4. Artifacts and private Hugging Face option

The inference loader needs these local files in the configured model directory:

| File | Current size | Local SHA-256 |
|---|---:|---|
| `bilstm_best.pt` | 5,159,302 bytes | `CAA6B72CD57994F922754CECAF47C364D7CED37B4DE25A134C60079D93B8A5E2` |
| `vocabulary.json` | 495,067 bytes | `DBE98AF63BF1463C9CF516D670AE027844143A9311098E6A20B91AD84B6ABE04` |
| `model_config.json` | 1,421 bytes | `054B4A599CF889957C37905B1F344FC6B1AB7B3FC648104C1FEF13F8442D7B95` |

`bilstm_best.pt`, `vocabulary.json`, and `model_config.json` are the only files the API fetches. Training history, evaluation metrics, and `label_mapping.json` are not needed at prediction startup. Model artifacts remain ignored by Git. Render's secret-file combined limit is 1 MiB, so the checkpoint cannot be delivered as a Render secret file. [Render environment variables and secret files](https://render.com/docs/configure-environment-variables)

A private Hugging Face Hub repository is technically suitable as an artifact source. Hub file downloads accept a private-repository token and a specific revision. The Hub's current storage documentation lists 100 GB private storage for free user/organization accounts; verify current account and storage conditions when setting it up. [Hub download/authentication guide](https://huggingface.co/docs/huggingface_hub/en/quick-start), [file download API](https://huggingface.co/docs/huggingface_hub/package_reference/file_download), [Hub storage limits](https://huggingface.co/docs/hub/main/en/storage-limits)

### Implemented downloader behavior

`api/app/services/artifact_downloader.py` fetches only the three exact filenames through `hf_hub_download`, using a full 40-hex commit hash and `HF_TOKEN`. The checkpoint and JSON files are copied into a temporary directory only after expected-size and SHA-256 checks pass. `ModelPredictionService` loads them into memory inside that temporary-directory context; its cache and downloaded files are removed when loading exits. The pinned dependency is `huggingface_hub==1.33.0` in `requirements-render.txt`.

With no HF variables configured, the service continues to load the existing local `models/` directory (or `FAKE_JOB_TRAP_MODELS_DIR`) unchanged. If any private-artifact setting is supplied, all settings are required; a missing setting, invalid checksum or non-commit revision causes startup to stay unready. `/health` reports `model_loaded: false`, `/ready` returns 503, and API logs contain only the exception type, not the token or exception text. The downloader failure tests use local mocked files; no HF package request or token was used. A real private repository download, service startup timing, and post-download model load are not yet verified.

Local verification for this change: the seven mocked downloader tests pass; `huggingface_hub==1.33.0` imports in `.venv-render-cpu`; `pip check` passes; and the existing checkpoint still loads and predicts on CPU with all HF variables unset. The pinned Hub package was installed only into `.venv-render-cpu`; `.venv-gpu` and `requirements-gpu.txt` were not changed. No real token or private repository was available or used.

After the rights gate closes, create a **private** repository with only the three authorized files at its root. This task did not create a repository or upload/publish files. Keep the token out of `render.yaml`, source, logs, frontend variables, and error messages; enter it only in the backend service's secret environment setting. Private storage does not grant rights to the source advertisements, derivative weights, or public inference. Do not enable public predictions until the rights holder/provider gives appropriate written authorization or a rights-cleared replacement dataset is used.

### Exact backend environment variables for the downloader

Set these in the **API service only** after permission and artifact hosting are approved:

| Variable | Required value |
|---|---|
| `HF_TOKEN` | Read-only token authorized to read the private artifact repository. Secret; never put in YAML, Git, frontend, or logs. |
| `HF_MODEL_REPO` | Private repository identifier, for example `owner/repository` (example only). |
| `HF_MODEL_REVISION` | Full 40-character hexadecimal commit hash. Branches and tags are rejected. |
| `HF_MODEL_SHA256_CHECKPOINT` | `CAA6B72CD57994F922754CECAF47C364D7CED37B4DE25A134C60079D93B8A5E2` for the current local checkpoint. |
| `HF_MODEL_SHA256_VOCABULARY` | `DBE98AF63BF1463C9CF516D670AE027844143A9311098E6A20B91AD84B6ABE04` for the current local vocabulary. |
| `HF_MODEL_SHA256_CONFIG` | `054B4A599CF889957C37905B1F344FC6B1AB7B3FC648104C1FEF13F8442D7B95` for the current local model config. |

If any one is set, all six must be set and valid. For local development, leave all six unset. Changing artifact contents requires an authorized new immutable revision and matching verified checksums; do not weaken or skip checksum verification.

## 5. Repository hygiene and rights gate

`.gitignore` contains exclusions for `.venv/`, `.venv-gpu/`, `.venv-render-cpu/`, raw/interim/processed data, model checkpoints and JSON artifacts, dotenv/secret files, logs, Python caches, `frontend/node_modules/`, and `frontend/dist/`. Text review confirmed these patterns. This project directory is an existing Git repository. Review the current branch, remotes, tracked files, and each proposed file before staging. Do not run `git init`, use `git add -A`, or include datasets, model artifacts, tokens, or personal information.

Dataset lineage remains GPLSI data derived from EMSCAD; underlying rights for the original advertisements remain unresolved. A private HF repository and public endpoint do not resolve this. Public deployment is blocked until the project obtains suitable written permission for the planned use, or replaces the dataset/model with rights-cleared materials and updates its evidence.

## 6. Exact manual publishing sequence (only after the rights and downloader gates)

1. Resolve in writing whether dataset use, training and public inference are authorized; record the permission and scope. Do not infer permission from the research paper license or a platform label.
2. Create the private artifact repository only when authorized. Upload the three approved files, record the full commit hash, and confirm the files' SHA-256 values match the approved local hashes. Do not use a public model repository.
3. Choose repository visibility deliberately and confirm repository access before publishing. This project is already initialized; after the rights gate closes, from PowerShell in the project directory, inspect the explicit allowlist before any push:

   ```powershell
   git status --short --branch
   git ls-files
   git check-ignore -v data/raw/balanced.csv data/processed/train.csv models/bilstm_best.pt models/vocabulary.json .venv-render-cpu/Scripts/python.exe frontend/node_modules/.bin/vite
   # Stage only the reviewed, explicit project allowlist after approval.
   ```

   Review every staged file (`git status --short`) and remove anything that is not approved; the ignore check should identify the sensitive paths as ignored. Then connect the approved repository and publish only after that review:

   ```powershell
   git remote set-url origin https://github.com/<your-account>/<your-approved-repository>.git
   git push -u origin main
   ```

   Do not run these commands until authorization is documented. No repository has been created or pushed by this task.
4. In Render, choose **New → Blueprint**, connect the approved GitHub repository and branch, and select root `render.yaml`. Validate the Blueprint. Before applying, verify the planned backend says `free`; static site should show no compute plan. Do not choose an upgrade or paid add-on.
5. Add the six backend-only Hugging Face variables from the table above in the API service Environment dashboard. Use a read-only token and private repo ID/full commit revision. Never add `HF_TOKEN` to the static site or any client-visible Vite variable.
6. Confirm backend environment values: `PYTHON_VERSION=3.12.10`, `PYTHONPATH=src`, `APP_ENV=production`, exact `CORS_ORIGINS` equal to the deployed frontend origin, and `FAKE_JOB_TRAP_MODELS_DIR` set by the downloader. Confirm start command listens on `0.0.0.0:$PORT`.
7. Deploy the API and wait for `/ready` to return 200 with `model_loaded: true`, model identifier, and `device: cpu`. Also check `/health`. If readiness fails, do not expose the frontend as a working predictor; inspect logs for safe exception type only and repair the artifact/startup problem.
8. Set the frontend build variable `VITE_API_BASE_URL` to the exact HTTPS API origin and deploy the Static Site. If the Render-assigned frontend subdomain differs, update API `CORS_ORIGINS` to that exact origin and rebuild. Static frontend environment values are public in the built bundle; never place credentials there.
9. Run synthetic checks: exact-origin CORS preflight and denied unrelated origin; health/ready; manual prediction; TXT and text-based PDF upload; empty/oversized/unsupported uploads; browser-to-API integration; cold start; memory/latency; and no content persistence/logging. Confirm actual status/headers and use only synthetic test text. Do not claim public quality from these smoke tests.
10. Watch Render usage/quotas and do not upgrade if the requirement is zero cost. Free web service spins down after 15 idle minutes, takes about one minute to wake, and its filesystem is ephemeral. The first visitor may see a wait; after sleep the model artifacts must be downloaded and reloaded. [Render Free limits](https://render.com/docs/free)

### Rollback

If a new deployment breaks, use the Render service's Deploys page to roll back to a previously working deploy (Render documents rollbacks to the two most recent previous deploys for Free services). If the Blueprint change itself is faulty, revert the corresponding source commit and redeploy from the known-good revision. Recheck `/ready`, `/health`, CORS, frontend build/API URL, resource plan, and free-tier usage after rollback. A rollback cannot restore lost ephemeral files, so the startup downloader must be able to fetch and verify artifacts each time.

## 7. Current blockers and publication checklist

- **Rights:** unresolved dataset/original-ad content and derivative-model permissions; public use blocked.
- **Artifact delivery:** downloader is implemented, but no authorized HF repository, token, or immutable revision exists; real remote download remains untested.
- **Render-native Blueprint validation:** not run because Render CLI/account is not configured; perform in the dashboard before creating services.
- **Linux free-tier memory and latency:** not measured; Windows evidence suggests feasibility, not proof.
- **GitHub source:** no Git repository exists locally; private repo creation and careful review remain manual.
- **Public deployment:** not performed; there are no live URLs.

The present evidence supports a **zero-cost prototype attempt** only after these gates close. It does not support claiming that the complete public service is already deployable or reliable on the free tier.
