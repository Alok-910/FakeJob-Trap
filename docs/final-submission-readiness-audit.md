# FAKE JOB TRAP — CDS301 final-submission readiness audit

**Audit date:** 19 November 2026
**Submission deadline:** 20 November 2026
**Scope:** Evidence and gaps in the current workspace; no application, model, data, or deployment changes were made for this audit.

## Executive assessment

The project has a functioning local inference path: a saved PyTorch BiLSTM, FastAPI API, React/TypeScript interface, TXT/PDF upload, and automated tests. The supplied verified test record is 43 Python tests, 11 frontend tests, 7 Playwright browser tests, TypeScript check, and production build passing. A direct, read-only CPU inference check on the saved artifacts also succeeded during this audit.

The implementation is ahead of its submission documentation. The current workspace does not contain the mandatory 12–15-page report, 10–12-slide presentation, one-page Business Model Canvas, README, standalone architecture diagram, deployment guide, or working public deployment URL. There is also no sourced competitor/market analysis, quantified cost plan, or latency/reliability measurement. The deadline is one day away, so submission evidence and a reliable local demonstration should take priority over additional features or public hosting.

This audit does not assign predicted or earned marks. Final scoring belongs to the professor.

## Workspace evidence reviewed

- Planning and decisions: `docs/project-charter.md`, `docs/development-roadmap.md`, `docs/technical-decisions.md`.
- Data: `docs/dataset-card.md`, `docs/dataset-selection-report.md`, `docs/data-exploration.md`, `docs/preprocessing-and-splitting.md`, `docs/dataset-collection-plan.md`, and `data/processed/split_metadata.json`.
- Model: `src/fake_job_trap/model.py`, `training.py`, `inference.py`, `text_vectorizer.py`; `models/model_config.json`, `models/evaluation_metrics.json`, `models/training_history.json`, `models/bilstm_best.pt`, `models/vocabulary.json`; `docs/model-development.md`; `reports/model/` and `reports/figures/`.
- API and UI: `api/app/`, `frontend/src/`, `docs/backend-api.md`, and `docs/frontend.md`.
- Tests: `tests/test_*.py`, `frontend/src/App.test.tsx`, and `frontend/e2e/file-upload.spec.ts`.
- Environment and dependencies: `requirements.txt`, `requirements-gpu.txt`, `frontend/package.json`, `frontend/pnpm-lock.yaml`, `docs/local-gpu-environment.md`, and `docs/e2e-testing.md`.
- File inventory found no `README`, report document, slide deck, standalone architecture image/diagram file, Dockerfile, deployment manifest, or deployment URL. The technical-decision document has an inline text diagram, but that is not yet a submission-ready architecture artifact.

## Rubric audit

| Assessment component | Evidence actually available | Missing requirements | Status and mark risk |
|---|---|---|---|
| **1. Problem Identification and Market Analysis (5)** | `docs/project-charter.md` describes the problem, job seekers and academic stakeholders, intended use, limitations, and ethics. Dataset documentation discusses provenance and historical scope. | No sourced market analysis, competitor/alternative comparison, stakeholder validation, or evidence-based explanation in a final report of why deep learning is appropriate for this task. The charter explicitly says prevalence, impact, and market-size claims require research and citation. | **Partial.** Problem framing exists, but market analysis and competitor evidence are absent; these are direct rubric items. |
| **2. Deep Learning Model Development (10)** | Real PyTorch BiLSTM implementation in `src/fake_job_trap/model.py`; saved checkpoint and vocabulary/configuration in `models/`; reproducible training/evaluation code in `training.py`; artifacts, history, plots, and metric files present. `docs/model-development.md` documents the run. Train-only vocabulary fitting and duplicate-aware grouped splits are recorded; `data/processed/split_metadata.json` confirms zero text overlap. | Dataset rights remain unresolved. Evidence is for a small 1,732-row EMSCAD-lineage balanced derivative, reduced to 1,542 unique examples after removing 190 repeated rows. No external or current-market evaluation, independent-source validation, calibration, or comparative baseline exists. A single seed/split does not establish robust generalization. | **Strong implementation evidence; material validity caveat.** Do not present the reported test metrics as current-market or production performance. The unresolved source-data rights may affect artifact submission and provenance assessment. |
| **3. Frontend Design and Development (7)** | Responsive React/TypeScript UI in `frontend/src/App.tsx` and `styles.css`; manual fields, TXT/PDF upload, validation, loading/error states, model result and disclaimer. `frontend/src/App.test.tsx` covers UI behavior. `docs/frontend.md` includes local use and a prior two-viewport note. | No formal accessibility audit or broad browser/device matrix. No suspicious phrase highlighting or model-generated explanation; the interface correctly avoids pretending that the BiLSTM explains its decision. | **Implemented; some requested product features intentionally absent.** Core input/result flow has evidence; avoid claiming phrase-level explainability. |
| **4. Backend Development and Model Integration (8)** | `api/app/main.py` and service modules load artifacts once and expose `/health`, `/predict`, and `/predict/file`. Shared inference preprocessing and vocabulary are used. Input validation, size/type limits, safe errors, and no application persistence are documented. API tests include actual checkpoint integration. | No deployed/public API, authentication, rate limiting, or production hardening. File parsing may briefly spool multipart data to temporary storage as documented. No API versioning or operational monitoring. | **Implemented locally.** Integration evidence is strong for the academic prototype; no evidence supports a public service claim. |
| **5. Deployment and Testing (8)** | Local Windows `.venv-gpu`, CUDA verification, loopback API and Vite startup instructions, pinned Python/frontend dependencies, 43 Python / 11 frontend / 7 Playwright tests reported as passing, and a production frontend build. Playwright starts and cleans up local services. | No public deployment URL, deployment/recovery guide, end-to-end measured latency, sustained reliability/load test, or cross-platform installation verification. No Docker packaging. The local GPU is not a deployment artifact and other machines may lack CUDA. | **Partial.** Thorough local functional testing is evidenced, but deployment URL and latency/reliability portions are missing. With one day left, a rehearsed local demo is lower risk than a new host. |
| **6. Commercialization and Business Plan (8)** | Charter identifies job seekers as primary users and career services, universities, and employment platforms as possible future audiences, explicitly not confirmed customers. It notes privacy and false-positive/false-negative harms. | No Business Model Canvas, sourced customer/competitor research, value proposition/differentiation analysis, proposed pricing/revenue model, cost estimates with assumptions, acquisition/growth plan, or validation of willingness to pay. | **Mostly missing.** This category carries 8 marks; prepare a candid academic-prototype business case and clearly label assumptions instead of inventing market findings. |
| **7. Final Presentation and Live Demonstration (4)** | Local application path and test evidence can support a live demo; `docs/e2e-testing.md` documents browser-level verification. | No 10–12-slide presentation, timed demo script, screenshots/backup recording, or rehearsal record. No working public URL. | **Partial / not submission-ready.** Reserve time to create and rehearse the deck and demonstrate actual local inference. |

## Dataset, model, and evidence caveats

1. **Rights:** `docs/dataset-card.md`, `docs/dataset-selection-report.md`, and the model documentation state that the data is a GPLSI balanced distribution with EMSCAD lineage. GPLSI declares CC BY 4.0 for its distribution, but the original EMSCAD dataset-specific rights and the authority to license all underlying job-ad text are not conclusively established. Do not claim independent provenance, commercial permission, or permission to redistribute raw data or derived artifacts. The presence of local data and checkpoint files is not proof of redistribution permission.
2. **Dataset composition:** the raw distribution has 1,732 rows and 866 examples in each class. Duplicate-aware preprocessing retains 1,542 unique records: 829 legitimate and 713 fraudulent. Splits are 1,079 / 232 / 231 with zero normalized-text overlap, according to saved metadata. This is small, balanced, same-source evidence, not a representative estimate of real-world fraud prevalence.
3. **Evaluation:** saved test results report accuracy 93.51%, fraud precision 95.10%, fraud recall 90.65%, fraud F1 92.82%, ROC-AUC 0.9610, and confusion matrix `[[119, 5], [10, 97]]`. Explain that false negatives (10) may leave a fraudulent posting unflagged; false positives (5) may cast unwarranted suspicion on a legitimate posting. Scores are uncalibrated. The held-out split shares dataset lineage with training and does not validate contemporary, geographic, or platform transfer.
4. **Artifacts and sharing:** `.gitignore` excludes raw/processed data and model weights/configuration artifacts. This is appropriate for avoiding accidental public redistribution, but it means a source-only checkout cannot run inference until a permitted artifact handoff is arranged. Ask faculty what private submission method is acceptable; do not upload artifacts to a public repository or hosting platform while rights remain unresolved.
5. **Historical documentation drift:** some planning documents still describe implemented technologies, upload formats, model training, or APIs as “proposed” or “pending.” In particular, `docs/project-charter.md`, `docs/development-roadmap.md`, and several rows/sections of `docs/technical-decisions.md` predate completion. `docs/dataset-card.md` also retains an earlier “PAUSE DATASET ACQUISITION” decision in its historical alternatives section and later records the GPLSI derivative as selected; the active decision needs to be made unmistakable. `docs/data-exploration.md` includes an earlier pre-training status/recommendation that says no model has been trained. These records should be reconciled or clearly labeled historical before submission. This audit records the inconsistencies; it does not rewrite those files.

## Local deployment feasibility and CPU inference

The app is currently configured for local loopback demonstration, not public deployment. The GPU is used for training. The inference service in `api/app/services/model_service.py` selects CUDA when `torch.cuda.is_available()` is true and CPU otherwise. `src/fake_job_trap/inference.py` loads the same checkpoint with `map_location=device` and uses the existing vocabulary, normalization, sequence length, and threshold. During this audit, the saved checkpoint loaded onto CPU and completed an actual synthetic-text inference using the saved vocabulary and existing inference function. This confirms that the model architecture and inference path do not intrinsically require the RTX 4050.

There is no explicit “force CPU” setting in the API. On a machine with no visible CUDA device, its current automatic selection should choose CPU; `CUDA_VISIBLE_DEVICES` can also hide GPUs from PyTorch for a local test without changing weights or preprocessing. A full browser/API CPU-mode run and latency measurement have not been performed. The current pinned GPU environment may carry CUDA runtime packages, so a separately documented CPU installation command/environment would improve portability but must not change the model or prediction logic.

**Recommendation:** keep the assessed demonstration local on the verified Windows laptop and rehearse it. Prepare a CPU fallback on the same laptop (or another available CPU-capable machine) only after checking inference startup and response time. Do not attempt a last-minute public/cloud deployment: model/data rights, the GPU-oriented dependency environment, and the one-day deadline create avoidable delivery and privacy risk. If the rubric strictly requires a public URL, report the gap transparently and ask faculty whether a loopback live demo is acceptable; this audit does not assume an exception.

## Documentation and required-submission check

| Required evidence | Current status |
|---|---|
| Complete README with setup, architecture, usage, testing, limitations | **Missing.** Existing component guides are split across `docs/`; no root README was found. |
| Dependency/environment instructions | **Partial.** `requirements.txt`, `requirements-gpu.txt`, frontend `package.json`/lockfile, and setup docs exist. CPU environment setup is not a dedicated path; verify from a clean environment before claiming portability. |
| System architecture diagram | **Partial.** There is an inline architecture text diagram in `docs/technical-decisions.md`, but no standalone, submission-ready diagram artifact was found. |
| API documentation | **Present.** `docs/backend-api.md` documents schemas, routes, validation, privacy, and local startup. |
| Dataset card and source references | **Present with rights caveat.** `docs/dataset-card.md` and related records describe source lineage, counts, limitations, and unresolved rights. |
| Model evaluation report | **Present as component documentation/artifacts.** `docs/model-development.md`, JSON/CSV metrics/history, and figures exist; move the key results into the final report and preserve the caveats. |
| Privacy and limitations | **Present across API, frontend, dataset, and model docs.** Reconcile these into the final report. |
| Reproducibility instructions | **Partial/present.** Training, backend, frontend, and E2E commands are described; a single clean-start README is missing, and artifact transfer/licensing limits affect reproduction by assessors. |
| Source-code structure | **Present in the workspace.** Modular `src/fake_job_trap`, `api/app`, `frontend/src`, and `tests` directories exist. No high-level repository guide was found. |
| Demonstration steps | **Partial.** Local startup instructions and E2E test instructions exist, but there is no concise, rehearsed assessor demo script or contingency plan. |
| 12–15-page final report | **Missing.** No report file was found. |
| One-page Business Model Canvas | **Missing.** No Canvas file was found. |
| 10–12-slide presentation | **Missing.** No slide deck was found. |
| Working deployment URL | **Missing.** Only local loopback URLs are documented; no public deployment is evidenced. |

## Priority completion plan (deadline: 20 November 2026)

1. **Submission package first:** create the 12–15-page report from verified evidence, citing sources and clearly separating measured results from assumptions. Include the rights limitation, same-source evaluation limits, confusion-matrix harms, architecture, security/privacy, and deployment constraint. Do not state commercial rights or market facts without sources.
2. **Create the architecture diagram and one-page Business Model Canvas:** derive the diagram from the implemented request flow, and make the Canvas explicitly provisional. Add sourced competitor/alternative evidence and cost estimates with transparent assumptions; if research cannot be verified by the deadline, disclose that gap rather than inventing figures.
3. **Prepare the presentation and demo:** produce 10–12 slides, keep the headline model metrics qualified, prepare a concise live walkthrough, and rehearse loopback startup plus an actual manual/TXT or PDF prediction. Keep a local backup plan if the model or browser startup fails.
4. **Add a root README and reconcile documentation status:** provide clean setup commands and a file map, then correct the stale “proposed/pending” statements across the charter, roadmap, and technical decisions in a separately reviewed documentation task. State exact Python/Node requirements and the local checkpoint/artifact prerequisites.
5. **Close operational evidence where time allows:** record a measured local response latency with device and measurement method; verify service cleanup/restart; perform a CPU-mode API/browser smoke test if time permits. State clearly that no public URL exists unless one is genuinely deployed, rights-cleared, tested, and faculty-approved.

## Risks and limitations to state during assessment

- Original dataset-specific reuse and redistribution rights remain unresolved; a provider card's license declaration does not conclusively settle underlying EMSCAD rights.
- The project has no external/current-market validation and uses a small, balanced, same-source historical derivative.
- The uncalibrated sigmoid score is not a probability or certainty; a prediction cannot establish fraud or legitimacy.
- False negatives and false positives can both harm job seekers, employers, and recruiters.
- The BiLSTM currently provides a class-level advisory only; it does not highlight phrases or explain its internal decision.
- A local Windows/CUDA environment has been verified. CPU inference is technically supported and a direct CPU inference succeeded in this audit, but a full CPU deployment/browser run and latency measurement remain unverified.
- There is no public deployment, production security review, load/scalability testing, account system, monitoring, or operational support plan.
- Do not put raw/processed data or restricted model artifacts into a public source repository, report appendix, or public host without written rights clearance.

## Audit conclusion

FAKE JOB TRAP has a substantial working technical prototype and strong local test evidence. It is **not yet a complete final submission package**: the report, presentation, Business Model Canvas, root README, standalone architecture diagram, business/market evidence, measured operational results, and deployment URL are missing. Prioritize these assessed deliverables and a rehearsed local demonstration before optional features. Treat dataset rights as an explicit unresolved limitation and obtain faculty guidance on artifact handoff and whether a local demonstration is acceptable in place of a public URL.
