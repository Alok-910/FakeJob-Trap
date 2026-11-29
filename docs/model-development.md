# FAKE JOB TRAP — BiLSTM Model Development

**Status:** Initial PyTorch BiLSTM trained locally and evaluated on the held-out test split
**Run date:** 19 November 2026
**Device:** NVIDIA GeForce RTX 4050 Laptop GPU (`cuda:0`)
**Data rights:** The selected file is EMSCAD-derived and original dataset-specific rights remain unresolved. Do not redistribute raw or processed data or claim commercial rights.

## 1. Model objective and architecture

The classifier predicts one of two dataset labels from the processed job-ad text:

- `0`: legitimate
- `1`: fraudulent

The model is a trainable Bidirectional LSTM (BiLSTM), not a traditional ML classifier or pre-trained model. It uses an embedding layer to map token IDs to vectors, one LSTM that reads the sequence in both directions, dropout, and one linear output logit. `BCEWithLogitsLoss` combines the binary-cross-entropy loss with a numerically stable sigmoid operation during training. Inference applies sigmoid to the output logit and a fixed 0.5 threshold.

```text
Normalized job text
  → train-fitted token vocabulary
  → integer IDs, post-truncation and post-padding
  → Embedding (64 dimensions)
  → Bidirectional LSTM (32 hidden units per direction)
  → Dropout (0.35)
  → Linear layer (one logit)
  → sigmoid score and fixed 0.5 binary threshold
```

The BiLSTM reads token context in both directions. Its output is the concatenation of the final forward and backward hidden states. Packed sequences use each item's true length so post-padding is not treated as job-ad content.

## 2. Input preparation and leakage controls

The three saved CSV splits were used as-is. Their row counts and binary labels are unchanged:

| Split | Records | Legitimate (0) | Fraudulent (1) |
|---|---:|---:|---:|
| Train | 1,079 | 580 | 499 |
| Validation | 232 | 125 | 107 |
| Test | 231 | 124 | 107 |

The vocabulary was fitted only on `train.csv`; it contains 19,738 entries including `<PAD>` and `<UNK>`. A word/token absent from training maps to `<UNK>`. Tokenization uses the Unicode pattern `\w+|[^\w\s]`, retaining meaningful punctuation as separate tokens.

Training and inference both call `normalize_field` from `preprocessing.py`. This retains the existing NFKC normalization, HTML entity decoding, URL replacement, casefolding, whitespace cleanup, and punctuation/number preservation. Therefore inference does not invent a separate text-cleaning path.

The maximum length of 937 tokens was derived from the 95th percentile of **training-only** token lengths, capped at 1,024. Sequences are truncated at the end when over length. Batches are dynamically post-padded to the longest sequence in that batch using pad ID 0. A train-only length check showed that a 512-token cap would truncate 384/1,079 training examples, so the larger cap was selected before training. The chosen 937-token length leaves the longest roughly 5% of examples subject to truncation. The 19,738-token vocabulary and sequence length are saved with the model.

The saved split metadata records seed 42 and zero normalized-text overlap. The training workflow checked train/validation overlap before fitting; after selecting the best checkpoint by validation loss, it checked both train/test and validation/test overlap before the single final test pass. Both were zero. The held-out test split was not used for vocabulary construction, early stopping, model selection, or threshold tuning.

## 3. Training configuration

| Setting | Value |
|---|---|
| Framework / build | PyTorch 2.7.0+cu128 |
| CUDA runtime | 12.8 |
| Python | 3.12.10, 64-bit |
| Device | NVIDIA GeForce RTX 4050 Laptop GPU |
| Seed | 42 for Python, NumPy, PyTorch, CUDA and DataLoader shuffling |
| Vocabulary maximum | 20,000 including special tokens; actual 19,738 |
| Sequence width | 937 tokens, training 95th percentile, capped at 1,024 |
| Embedding dimension | 64 |
| LSTM hidden size | 32 per direction; one bidirectional layer |
| Dropout | 0.35 |
| Batch size | 32 |
| Maximum epochs | 30 |
| Optimizer / learning rate | Adam / 0.001 |
| Loss | `BCEWithLogitsLoss` |
| Gradient clipping | Global norm 1.0 |
| Early stopping | Validation loss; patience 5; best checkpoint retained |
| Decision threshold | 0.5, fixed before test evaluation |
| Class weighting | Not used |

The deduplicated training set has 580 legitimate and 499 fraudulent records, a majority/minority ratio of 1.162. This is a modest difference, so the run used the unweighted loss rather than amplifying one class. The code's weighting rule only applies when the training majority/minority ratio is at least 1.5; the test set is not involved in that decision.

The run uses a CUDA device explicitly and raises an error if CUDA is unavailable; it does not fall back to CPU. `DataLoader` uses zero worker processes for straightforward local Windows behavior and pinned batches for GPU transfer. The observed epoch times were about 6.1–6.8 seconds on this machine.

## 4. Training and validation history

Loss is binary cross-entropy. Accuracy is computed at logit threshold 0 (equivalent to sigmoid score 0.5). Values below are from the actual run. The selected checkpoint is the epoch with the lowest validation loss, epoch 7.

| Epoch | Train loss | Train accuracy | Validation loss | Validation accuracy |
|---:|---:|---:|---:|---:|
| 1 | 0.6846 | 0.5644 | 0.6727 | 0.6250 |
| 2 | 0.6608 | 0.6460 | 0.6448 | 0.7112 |
| 3 | 0.5642 | 0.7646 | 0.5234 | 0.7371 |
| 4 | 0.3838 | 0.8415 | 0.4548 | 0.7888 |
| 5 | 0.2501 | 0.9147 | 0.3821 | 0.8491 |
| 6 | 0.1713 | 0.9481 | 0.3202 | 0.8750 |
| **7 (selected)** | **0.1026** | **0.9694** | **0.2539** | **0.9052** |
| 8 | 0.0630 | 0.9852 | 0.2646 | 0.9009 |
| 9 | 0.0342 | 0.9944 | 0.2680 | 0.9009 |
| 10 | 0.0224 | 0.9963 | 0.2665 | 0.9181 |
| 11 | 0.0174 | 0.9981 | 0.3695 | 0.8966 |
| 12 | 0.0136 | 0.9972 | 0.3378 | 0.9009 |

Training stopped after epoch 12 because validation loss had not improved for five epochs. Epoch 10 had a higher validation accuracy (0.9181) than epoch 7, but its validation loss was higher (0.2665 versus 0.2539). The checkpoint selection rule was minimum validation loss and was not changed after inspecting test results.

![Training and validation loss](../reports/figures/bilstm_loss.png)

![Training and validation accuracy](../reports/figures/bilstm_accuracy.png)

## 5. Final held-out test results

After selecting epoch 7, the workflow loaded that checkpoint, opened `test.csv`, checked for overlap, and made one pass through its 231 records. The threshold remained 0.5. No test result was used to alter the architecture, training, or threshold.

| Metric | Test result |
|---|---:|
| Accuracy | 0.9351 (93.51%) |
| Precision, fraudulent class | 0.9510 (95.10%) |
| Recall, fraudulent class | 0.9065 (90.65%) |
| F1, fraudulent class | 0.9282 (92.82%) |
| ROC-AUC | 0.9610 |

The confusion matrix uses actual classes as rows and predicted classes as columns:

| Actual \ Predicted | Legitimate (0) | Fraudulent (1) |
|---|---:|---:|
| Legitimate (0) | 119 | 5 |
| Fraudulent (1) | 10 | 97 |

![Held-out test confusion matrix](../reports/figures/bilstm_confusion_matrix.png)

The five false positives are legitimate ads the model flagged as potentially fraudulent; this can create unnecessary concern or discourage an application. The ten false negatives are fraudulent ads predicted as potentially legitimate; a user could consequently place too much trust in a risky posting. Neither outcome is proof about an employer or advertisement.

The displayed sigmoid outputs are **uncalibrated model scores**, not validated fraud probabilities. ROC-AUC was computable because both labels occur in the held-out split. The classification threshold was fixed at 0.5 and not optimized against test data.

## 6. Artifacts and reproducibility

The run produced:

- `models/bilstm_best.pt` — best validation-loss checkpoint (state dictionary and run metadata).
- `models/vocabulary.json` — train-fitted token-to-ID mapping and special tokens.
- `models/model_config.json` — architecture, tokenizer, sequence and training configuration.
- `models/label_mapping.json` — label names.
- `models/training_history.json` — loss, accuracy and timing per epoch.
- `models/evaluation_metrics.json` — single held-out test evaluation and selected validation result.
- `reports/model/confusion_matrix.csv` and `reports/model/` history/metric copies.
- `reports/figures/bilstm_loss.png`, `bilstm_accuracy.png`, and `bilstm_confusion_matrix.png`.

Model artifacts and detailed machine-readable metrics are excluded from Git by `.gitignore`. Because the EMSCAD-derived data's original reuse rights remain unresolved, do not publish the data or model-derived artifacts without separate rights review.

Activate and rerun from PowerShell at the project root:

```powershell
.\.venv-gpu\Scripts\Activate.ps1
$env:PYTHONPATH = 'src'
python -m unittest discover -s tests -v
python -m fake_job_trap.training
```

The final command retrains with the fixed configuration and evaluates the held-out test split once after validation-based checkpoint selection. For a saved prediction without retraining, load `models/bilstm_best.pt`, `models/vocabulary.json`, and `models/model_config.json` together through `fake_job_trap.inference.load_model_artifacts`.

## 7. Tests and implementation checks

The full suite ran with `.venv-gpu` after implementation: **20 tests passed, 0 failed** (the 11 existing preprocessing tests plus 9 BiLSTM tests). Coverage includes train-only vocabulary fitting, unknown tokens, post-padding/truncation, shared normalization, vocabulary persistence, dataset/DataLoader shapes, CPU and CUDA forward passes, checkpoint loading, binary prediction mapping, uncalibrated score bounds, ROC-AUC and confusion-matrix calculations, and the existing dataset/split integration checks.

After training, the actual saved checkpoint and vocabulary were loaded on `cuda:0` and used for a separate synthetic example prediction. This was an artifact reload smoke check, not another test-split evaluation.

## 8. Limitations and ethical use

- The model was trained and tested on a small, balanced, EMSCAD-derived subset. Its test metrics do not estimate real-world performance or prevalence.
- EMSCAD lineage and the underlying dataset-specific reuse rights remain unresolved. Raw and processed data were not included in the model artifacts; do not redistribute data or derived model files absent authorization.
- The source postings are historical, and held-out examples are from the same source distribution. Current recruitment scams, other languages, countries, platforms, and employer types require external validation.
- Exact normalized duplicates were grouped before splitting, but near-duplicate templates, source artifacts, and other shortcuts may remain.
- Training accuracy substantially exceeded validation accuracy after epoch 7, and validation loss rose while training loss continued to fall. Early stopping reduced further fitting, but overfitting remains a concern.
- The score has not been calibrated. No calibration, external validation, confidence guarantee, or explanation of the neural model's decision is provided.
- Predictions are advisory screening signals only. Users should verify a position through the employer's official careers site and should not treat this classifier as proof of fraud or legitimacy.
