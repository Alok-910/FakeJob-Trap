# FAKE JOB TRAP — Project Charter

**Project title:** Fake Job and Recruitment Scam Detection using BiLSTM
**Course:** CDS301
**Document status:** Phase 1 planning baseline
**Submission deadline:** 20 November 2026

## 1. Introduction

FAKE JOB TRAP is a proposed university project to build an end-to-end application that analyses job advertisement text and estimates whether an advertisement may be fraudulent. The planned classifier is a Bidirectional Long Short-Term Memory (BiLSTM) neural network. The application is intended as an educational demonstrator and an initial warning aid, not as an authority on whether an employer or vacancy is genuine.

## 2. Problem statement

Fraudulent recruitment advertisements and offers can mislead job seekers into sharing personal information, paying purported application or equipment fees, or engaging with impersonators. A job seeker may have difficulty distinguishing suspicious language and recruitment details from legitimate variation in how employers advertise roles. FAKE JOB TRAP will investigate whether a text classifier trained on a suitable labelled dataset can provide a useful preliminary signal and make selected warning indicators understandable to users.

This charter does not assert a prevalence rate, financial impact, or market size. Such claims require authoritative sources and will be researched and cited in the project report.

## 3. Project objectives

- Identify the problem, stakeholders, existing approaches, and project limitations.
- Verify a suitable public dataset and its provenance and licensing before adopting it.
- Develop and evaluate a BiLSTM text classifier using a documented, reproducible process.
- Build a usable interface and API that use the same preprocessing rules as model training.
- Display a prediction score and understandable risk indicators without presenting them as proof.
- Demonstrate the complete user-input-to-prediction workflow and document deployment, security, limitations, and business assumptions.

## 4. Target users and stakeholders

- **Primary users:** job seekers who want an additional screening signal for a job advertisement.
- **Academic stakeholders:** CDS301 instructor and assessors evaluating research, model development, implementation, deployment, and business planning.
- **Project team:** responsible for data governance, implementation, evaluation, documentation, and demonstration.
- **Potential future stakeholders:** career services, universities, and employment platforms. These are possible audiences for analysis, not confirmed customers or partners.

## 5. Proposed application functionality

The planned application will allow a user to:

1. Enter a job description manually.
2. Upload a supported job-description file, subject to a documented format and size limit.
3. Analyse the advertisement text.
4. View the BiLSTM prediction as potentially fraudulent or potentially legitimate.
5. View a model risk score, with its meaning and limitations explained.
6. See suspicious phrases or indicators and a plain-language explanation of why they were flagged.
7. Read a disclaimer and practical reminder to independently verify the employer and offer.

Supported upload formats, limits, score calibration, and phrase-highlighting behavior remain to be decided and validated during implementation.

## 6. MVP scope

The first working version is expected to include:

- A responsive page for manual text entry and at least one explicitly supported job-description file format.
- Input validation and useful error messages.
- A FastAPI prediction endpoint integrated with a trained BiLSTM and its matching preprocessing artifacts.
- A result view showing the predicted class, model score, and understandable suspicious indicators.
- A disclaimer that distinguishes a model estimate from verified fraud determination.
- Documented evaluation on a held-out test set and a demonstrable deployed or locally running end-to-end workflow.

The exact supported file format, deployment host, and final model threshold are pending decisions. MVP completion depends on a trained model with documented evaluation; a mock prediction alone does not satisfy the intended application objective.

## 7. Excluded from the MVP

- User accounts, saved analysis history, or a persistent database unless a specific requirement emerges.
- Automated web crawling, job-board integrations, browser extensions, or real-time monitoring.
- Identity verification, employer authentication, legal determinations, or fraud reporting to third parties.
- Claims that a score establishes that a job or company is fraudulent.
- Multilingual analysis, image/PDF OCR, or unsupported document formats.
- Payment processing, paid services, or commercial customer commitments.
- Production-grade scale guarantees or continuous model retraining.

## 8. Expected outcomes

- A source-controlled project with documented dependencies and reproducible instructions.
- A documented dataset choice, preprocessing pipeline, trained BiLSTM artifacts, and evaluation results, provided dataset verification and training are completed.
- A frontend, backend, and integrated prediction workflow.
- A deployment URL if the selected platform can support the project within available constraints.
- The required project report, architecture diagram, one-page Business Model Canvas, presentation, and live demonstration.
- A candid account of model limitations, privacy choices, operating costs, and future improvements.

These are planned deliverables, not claims that any implementation or result already exists.

## 9. Limitations and ethical considerations

- A public dataset may be old, geographically narrow, imbalanced, or unrepresentative of current scams. Its provenance, labels, permitted use, and availability must be verified.
- Classification errors can cause harm: false negatives may reassure users about a scam, while false positives may unfairly cast suspicion on a legitimate posting.
- The score is a model output, not a verified probability of fraud unless calibration is specifically evaluated.
- Language patterns can vary across regions, industries, and writing styles. Performance may be uneven across groups or job categories.
- Phrase indicators should be described as signals or rules, not causal explanations of the BiLSTM unless a validated explanation method supports that claim.
- The system should minimize collection and retention of user text. The MVP should avoid storing submissions by default and communicate any processing clearly.
- The interface must encourage independent verification and must not make legal or definitive fraud claims.

## 10. Success criteria

The project will be considered successful when all of the following are evidenced:

- **Data governance:** the selected dataset and its licensing, provenance, availability, and limitations are documented before use.
- **Model:** training and evaluation are reproducible; a held-out test set is used; metrics include fraud-class precision, recall, and F1, plus confusion matrix and suitable threshold-independent metrics.
- **Integration:** the same saved preprocessing/tokenizer configuration is used during training and inference, and an API request produces a model-backed result.
- **User workflow:** manual input and the selected file format reach the prediction service; invalid input produces a clear error; the result displays score, class, indicators, and disclaimer.
- **Demonstration:** the application completes a live prediction workflow in the demonstration environment.
- **Submission:** the required report, source code, README and dependency file, model checkpoint, evaluation outputs and dataset references, architecture diagram, Business Model Canvas, presentation, and deployment URL (if deployment is achievable) are prepared.
- **Honest reporting:** no unverified performance, licensing, market, or deployment claim is presented as established fact.
