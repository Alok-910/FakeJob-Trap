# FAKE JOB TRAP — Development Roadmap

**Course:** CDS301
**Submission deadline:** 20 November 2026
**Status:** Proposed sequence; dates within phases should be scheduled by the project team.

## Assessment components

| ID | Professor's assessment component | Marks |
|---|---|---:|
| A1 | Problem Identification and Market Analysis | 5 |
| A2 | Deep Learning Model Development | 10 |
| A3 | Frontend Development | 7 |
| A4 | Backend Development and Model Integration | 8 |
| A5 | Deployment and Testing | 8 |
| A6 | Commercialization and Business Plan | 8 |
| A7 | Final Presentation and Live Demonstration | 4 |

## Prioritization

The deadline is close, so prioritize a complete, demonstrable path: verified data → trained and evaluated model → API → simple interface → end-to-end demonstration. Keep optional features such as accounts, history, advanced explainability, and integrations out of the critical path. Do not claim completion of a phase until its measurable criteria are evidenced.

## Ordered phases

| # | Phase and objective | Measurable completion criteria | Assessment mapping |
|---:|---|---|---|
| 1 | **Project foundation.** Establish scope, stakeholders, success criteria, architecture direction, ethical boundaries, and working plan. | Charter, technical decisions, and roadmap are reviewed; each decision is labeled confirmed, proposed, or pending; risks and assumptions are recorded. | A1 (5), A6 (8) |
| 2 | **Dataset verification and acquisition.** Establish whether EMSCAD can be responsibly and reproducibly used, then acquire it only after verification. | Source, provenance, access steps, terms/license status, schema, label meanings, and limitations are documented; dataset version and checksum recorded; local data is acquired only after verification. | A1 (5), A2 (10), A5 (8) |
| 3 | **Data exploration and preprocessing.** Understand data quality and create a consistent text pipeline. | Produce a data profile with record counts, missingness, duplicates, label distribution, and selected fields; document preprocessing; create stratified train/validation/test splits with leakage checks; fit learned preprocessing on training data only. | A2 (10) |
| 4 | **BiLSTM model development.** Implement and train the required sequence model. | Reproducible training configuration and run; validation monitoring and early stopping or another documented stopping rule; save a candidate model and matching tokenizer/configuration. | A2 (10) |
| 5 | **Model evaluation and saving.** Assess held-out performance and package the model for inference. | Report confusion matrix, fraud-class precision/recall/F1, ROC-AUC and PR-AUC where calculable, threshold, and limitations; select threshold using validation data; preserve test set for final evaluation; verify artifact reload. | A2 (10), A5 (8), A7 (4) |
| 6 | **FastAPI backend development.** Provide validated service endpoints around the saved model. | Health and prediction endpoints respond to valid requests; empty, malformed, oversized, unsupported, and missing-artifact cases return useful errors; preprocessing and prediction use the saved artifacts. | A4 (8), A5 (8) |
| 7 | **React frontend development.** Provide the primary input and result experience. | Responsive input page accepts manual text and one documented file format; loading, validation, service failure, and results states work; class, score meaning, indicators, and disclaimer are visible. | A3 (7), A4 (8) |
| 8 | **Model and API integration.** Connect the UI to real backend predictions. | A browser submission reaches the API and returns an inference from the saved model; response schema is handled; errors remain understandable; no mock prediction is used in the final demo. | A3 (7), A4 (8) |
| 9 | **End-to-end testing.** Verify behavior and document operational qualities. | Run a documented set of valid/invalid workflow checks; record observed latency on a stated environment, failures, and reliability constraints; document security and privacy checks and known limitations. | A4 (8), A5 (8), A7 (4) |
| 10 | **Deployment.** Publish the complete system if the selected host supports it. | Frontend and API are reachable at documented URLs; a live prediction is verified; deployment steps, resource constraints, costs, and recovery/redeploy procedure are documented. If a suitable public host is unavailable, provide a verified local demonstration and explain the constraint. | A5 (8), A7 (4), A6 (8) |
| 11 | **Commercialization and business plan.** Develop a grounded business case without unsupported market claims. | Identify candidate customer segments and value proposition; compare differentiation; define a proposed revenue approach; estimate development, hosting, and maintenance costs with assumptions and sources; outline customer acquisition and growth. Complete one-page Business Model Canvas. | A1 (5), A6 (8) |
| 12 | **Final report and presentation.** Prepare required submission materials and rehearse the demonstration. | Submit a 12–15-page report, 10–12-slide deck, architecture diagram, README, dependency file, source, checkpoint, evaluation outputs, and dataset references; rehearse a live prediction and ensure the demo path is available. | A1 (5), A2 (10), A3 (7), A4 (8), A5 (8), A6 (8), A7 (4) |

## Assessment coverage check

Every assessment component appears in multiple phases. The final report and presentation phase consolidates evidence, but it does not replace the implementation and evaluation work in earlier phases.

| Component | Covered in phases |
|---|---|
| A1 — Problem and market analysis (5) | 1, 2, 11, 12 |
| A2 — Deep learning model (10) | 2, 3, 4, 5, 12 |
| A3 — Frontend (7) | 7, 8, 12 |
| A4 — Backend and integration (8) | 6, 7, 8, 9, 12 |
| A5 — Deployment and testing (8) | 2, 5, 6, 9, 10, 12 |
| A6 — Commercialization and business plan (8) | 1, 10, 11, 12 |
| A7 — Presentation and live demo (4) | 5, 9, 10, 12 |

## Critical path and scope control

1. Resolve dataset provenance and use terms before relying on data.
2. Establish a valid split and reproducible preprocessing before model training.
3. Complete and evaluate a real model before presenting integrated prediction results.
4. Build the smallest UI and API that demonstrate a genuine end-to-end workflow.
5. Add only those optional features that do not put the working demo and mandatory submissions at risk.

If a blocker threatens the deadline, document it and preserve a working local demonstration path while pursuing deployment. Do not substitute fabricated evaluation results, a mock classifier, or an unverified dataset license for required evidence.
