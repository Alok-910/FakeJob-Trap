# FAKE JOB TRAP - Presentation Speaking Script

**Target delivery time:** approximately 6 minutes at a measured pace. Allow a short pause on the results and demonstration slides.

## Slide 1 - Title

Good morning. FAKE JOB TRAP is our CDS301 project on fake job and recruitment scam detection. We built a local academic prototype that analyses job-ad text with a Bidirectional LSTM, or BiLSTM. I will cover the problem, data, model, measured results, and application. Its output is advisory; it cannot prove whether a posting is fraudulent or legitimate.

## Slide 2 - The Problem

Recruitment scams can impersonate employers, request fees, or collect sensitive information. Applicants may not be able to verify the recruiter or vacancy right away. The Federal Trade Commission reported U.S. job-scam and fake-agency losses rising from 90 million dollars in 2020 to 501 million in 2024. These are reported losses, not total prevalence or a market estimate. A quick text review may prompt someone to verify before paying or sharing data.

## Slide 3 - Proposed Solution

FAKE JOB TRAP adds a text-screening step. Users can paste job details or upload a TXT or text-based PDF. Both routes use the same preprocessing and saved model, returning a label, uncalibrated score, and reminder to verify the employer. The model does not verify identities, prove fraud, or explain individual phrases. First, we prepared the data to reduce leakage between evaluation splits.

## Slide 4 - Dataset and Preprocessing

The GPLSI balanced file contains 1,732 records: 866 per class. It has EMSCAD lineage, not independent provenance. Deduplication found 54 repeated-text groups with 244 rows; 190 repeated rows were collapsed, leaving 1,542 unique records. We split whole duplicate groups with seed 42: 1,079 training, 232 validation, and 231 test records, with zero normalized-text overlap. The GPLSI card says 1,730 while the acquired CSV has 1,732. Original advertisement rights remain unresolved.

## Slide 5 - Why BiLSTM?

We chose a BiLSTM because a job advertisement is a word sequence, and context can affect meaning. It reads the sequence in both directions and combines that context for binary classification. It fits the assignment and is compact enough to run locally. We did not train a simpler baseline, so we cannot claim BiLSTM is superior.

## Slide 6 - BiLSTM Architecture

The pipeline normalizes and tokenizes text, then maps token IDs through a vocabulary fitted on training text only. The embedding dimension is 64. One bidirectional LSTM layer has 32 hidden units per direction. Dropout is 0.35, and a linear layer produces one logit. Training uses binary cross-entropy with logits; inference applies sigmoid and a fixed 0.5 threshold. The score is uncalibrated.

## Slide 7 - Training Process

Training used the local RTX 4050, Python 3.12.10, PyTorch 2.7.0+cu128, and CUDA 12.8. The training split learned parameters; validation loss selected the checkpoint and controlled early stopping. The best checkpoint was epoch 7, with validation loss 0.2539 and accuracy 90.52 percent. Test data was held out until selection. The plots show training continuing to improve after validation loss stopped, a sign of overfitting risk.

## Slide 8 - Model Evaluation

On the 231-record held-out test set, accuracy was 93.51 percent; fraud precision, recall, and F1 were 95.10, 90.65, and 92.82 percent. ROC-AUC was 0.9610. The matrix shows 119 legitimate and 97 fraud-labelled examples correctly classified, five false alarms, and ten missed fraud labels. A false negative can create false reassurance; a false positive can deter a legitimate application. This small, balanced, same-source test does not establish current-market performance. Scores are uncalibrated.

## Slide 9 - System Architecture

React and TypeScript render the form and result; Vite proxies requests to FastAPI on loopback. The backend validates input, extracts TXT or text-based PDF files, and calls the shared preprocessing and inference path. It loads the saved vocabulary and checkpoint once, then returns the result. There is no prediction database or external inference service, and both services bind to 127.0.0.1.

## Slide 10 - Live Application Demonstration

This is a real local Chromium capture using the project’s synthetic TXT fixture, FastAPI, and saved checkpoint. The actual result was “potentially legitimate,” score 0.4107, model ID fake-job-trap-bilstm-pytorch-epoch-7. The fixture has no ground-truth label; this demonstrates workflow only. Users can also enter text manually or upload text-based PDFs. Scanned PDFs are unsupported.

## Slide 11 - Commercialization and Future Work

Potential users include job seekers, university career services, and recruitment platforms, but none have been validated as customers. A free awareness tool, campus service, or platform license are business hypotheses, not an established product or pricing plan. Before commercialization, the project needs rights-cleared independent data, external and temporal evaluation, and evidence users understand the advisory limits. Calibration and multilingual support remain research goals.

## Slide 12 - Conclusion

FAKE JOB TRAP demonstrates a local BiLSTM, API, and browser interface with TXT and text-based PDF upload. The recorded checks include 43 Python tests, 11 frontend tests, 7 browser tests, and successful TypeScript and production builds. Results are limited to a small, balanced, same-source test. Rights remain unresolved, external validation is absent, and no public URL exists. Use the result only as an advisory and verify employers independently. Thank you. I welcome your questions.
