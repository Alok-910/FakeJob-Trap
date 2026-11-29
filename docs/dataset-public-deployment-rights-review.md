# Dataset Provenance and Public Deployment Rights Review

**Project:** FAKE JOB TRAP — Fake Job and Recruitment Scam Detection using BiLSTM
**Review date:** 27 November 2026
**Scope:** Rights evidence relevant to publicly hosting the current trained model or an inference service. This is a project evidence review, not legal advice. No data, model, or application files were changed.

## Recommendation

**Evidence is insufficient; do not publish the model yet.**

The GPLSI Hugging Face dataset page declares CC BY 4.0 for “this work,” but the card also says the postings came from a Kaggle dataset and does not establish that GPLSI or the Kaggle uploader had authority to license all underlying job-ad text. The EMSCAD paper documents collection and research use, but the paper's CC BY 4.0 notice applies to the article. No dataset-specific grant from the original provider, the job-ad authors, or Workable has been found in the project evidence. The reviewed licenses also do not specifically settle publication or public inference using a trained model derived from this material.

Do not make the checkpoint or inference service public until rights are confirmed by an authorized rights holder or the university's appropriate legal/research review process confirms a basis for the intended use.

## 1. Dataset identified in the project

The model was trained on processed splits derived from `data/raw/balanced.csv`. The project identifies that file as **BALANCED_FAKE_JOB_POSTINGS_EN (GPLSI UA)**, from the GPLSI Hugging Face dataset `gplsi/fake_job_postings_balanced_en`.

| Evidence item | Finding |
|---|---|
| Local raw file | `data/raw/balanced.csv` |
| Recorded download URL | `https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/resolve/main/balanced.csv?download=true` |
| Access date in project acquisition record | 18 November 2026 |
| Local file size | 4,343,033 bytes (approximately 4.34 MB) |
| Local SHA-256 | `0DF4B46D0C5D1AC8272AAA10E480141D8E02F57196AE57DB6041BACB074792C4` |
| Actual CSV | 1,732 rows, 18 columns; 866 legitimate and 866 fraudulent before deduplication |
| Processed unique records | 1,542 after duplicate-text handling; train 1,079, validation 232, test 231 |
| Model link | `docs/model-development.md` describes training from these processed splits; `data/processed/split_metadata.json` records the matching raw-file hash and split counts |

The local hash matches the value recorded in the project documentation and split metadata. It verifies the identity of the local bytes against those records; it does **not** prove who owned the contents or had authority to license them.

The project records a mutable Hugging Face `resolve/main` URL, not a commit-pinned source revision. No Hugging Face commit SHA, source ETag, signed release, or download script was found in the inspected project files. The local checksum is therefore useful for reproducibility of this copy, but it does not independently establish immutable upstream provenance or licensing.

## 2. Provenance and upstream lineage

The GPLSI dataset card describes the collection as a balanced English version of Kaggle's **“Real or Fake? Fake Job Posting Prediction”** dataset and says only balancing was performed. It names Kaggle as its source and describes the source data as CC0. The corresponding Kaggle page is attributed to Shivam Bansal: [Kaggle dataset page](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction).

The EMSCAD research paper identifies a related original source: the **Employment Scam Aegean Dataset (EMSCAD)**, consisting of real-life job advertisements posted through Workable. It reports 17,880 advertisements from 2012–2014, with 17,014 legitimate and 866 fraudulent entries, manually annotated by Workable specialists. The field schema and subject matter are consistent with the EMSCAD lineage described in the project's dataset documents. The GPLSI card itself points to Kaggle rather than directly documenting a chain of custody from the EMSCAD authors. Accordingly, the chain **GPLSI distribution → Kaggle source (as stated by GPLSI) → EMSCAD-related material** is the best-supported project account, but a complete rights-bearing chain of title has not been established.

The EMSCAD paper states that the University of the Aegean authors released the dataset for the research community and thanks Workable for allowing use of public ads in the research. Those are evidence of research context and permission for the paper's authors' described work; they are not, by themselves, a general dataset license or proof of permission to redistribute the records, train publicly released models, or operate a public inference service.

## 3. License statements: what they say and what they establish

### GPLSI dataset-card declaration

The Hugging Face repository metadata displays `cc-by-4.0`. Its card states:

> “This work is licensed under a Creative Commons Attribution 4.0 International (CC BY 4.0) licence.”

The same card's source section states:

> “License: CC0: Public Domain (as per original Kaggle dataset)”

These are **confirmed statements published on the GPLSI dataset card**. They establish what GPLSI declares for its hosted distribution and what GPLSI reports about the Kaggle source. They do not independently establish that GPLSI or the Kaggle uploader owns, controls, or was authorized to license every job advertisement, company description, name, or other third-party content in the corpus. The Kaggle dataset page could not be independently read through the research interface for a current source-side license record; the CC0 statement is therefore treated as GPLSI's report of Kaggle's declaration, not as independently verified permission from the original data owners.

### EMSCAD paper license

The original article's footer says:

> “This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license.”

The article is the licensed work. This notice does **not** automatically license the underlying EMSCAD dataset or the advertisements reproduced or described by it. The paper does not supply a separate dataset-specific license in the inspected text. The original dataset-specific reuse terms therefore remain **UNVERIFIED**.

### What CC BY 4.0 would mean if validly applied to the relevant material

The [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode) grants permissions only for rights the licensor has authority to license. Subject to its terms, it permits sharing licensed material and adapted material, including commercially; it has no noncommercial restriction and no share-alike condition. Attribution is required when sharing licensed material. The license requires retaining appropriate creator/attribution, copyright and license notices, disclaimers and a link/URI where supplied and reasonable, and indicating modifications.

That general license scope cannot answer whether GPLSI had authority over the underlying ads or whether model weights or a public inference service exercise rights in the licensed or third-party material. CC BY's existence is not a warranty of title or a legal determination that every record is cleared.

## 4. Rights assessment for model hosting

| Question | Confirmed evidence | Status for this project |
|---|---|---|
| Is the hosted GPLSI distribution marked CC BY 4.0? | Yes; GPLSI repository metadata and dataset card display/state CC BY 4.0. | **Confirmed as publisher declaration**; scope over underlying ads is uncertain. |
| Does EMSCAD have a dataset-specific license verified here? | The paper calls the dataset publicly available/released for research and records Workable's role in allowing the authors to use public ads. No dataset-specific license grant was found in the paper or project evidence. | **Unverified.** |
| Is the article's CC BY license a dataset license? | The article's own footer identifies the article as the CC BY work. | **No basis to treat it as one.** |
| Is academic model training expressly permitted by an authoritative rights grant? | Project selection relied on GPLSI's page-level CC BY declaration for an academic prototype; no grant from original ad rights holders or EMSCAD provider was found. | **Not independently confirmed.** |
| May the model checkpoint be publicly redistributed? | No source-specific permission addressing this trained checkpoint or derived model was found. | **Unresolved; do not redistribute.** |
| May a public service expose inference without distributing the checkpoint? | Public inference is different from distributing the raw corpus or weights, but no reviewed source specifically grants or rules on model training, model outputs, memorization, or public inference for this corpus. | **Unresolved; do not treat as cleared.** |
| Is commercial use allowed? | CC BY 4.0 itself has no noncommercial restriction, if validly applied by an authorized licensor. Upstream authority is not established. | **Not confirmed for this dataset or derived model.** |
| Is redistribution of raw/processed data or derived artifacts allowed? | GPLSI declares CC BY for its distribution, but rights in underlying content remain uncertain; project policy already avoids redistribution. | **Do not redistribute absent further authorization.** |
| Is attribution required? | Yes, for material actually covered by GPLSI's declared CC BY 4.0 license. The exact reach of that license is uncertain. | **Provide attribution as a precaution; it does not cure missing authority.** |

### Attribution to use if the relevant use is later cleared

At minimum, preserve the source and license information and describe project changes. A cautious notice could read:

> Dataset source: GPLSI UA, “BALANCED_FAKE_JOB_POSTINGS_EN,” [Hugging Face dataset page](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en), stated by that page to be licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dataset card identifies Kaggle's “Real or Fake? Fake Job Posting Prediction” as its source. Project processing included text normalization, duplicate handling, and train/validation/test splitting. Related source context: Vidros et al., “Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset” (2017), [DOI](https://doi.org/10.3390/fi9010006). No endorsement is implied.

This attribution is not a representation that all underlying job advertisements are covered by CC BY or CC0.

## 5. Confirmed facts and unresolved questions

### Confirmed from project files and authoritative pages

- The current model's raw-data lineage is the local GPLSI balanced CSV, as recorded by the dataset-selection, exploration, preprocessing, split, and model documentation.
- The raw file's current SHA-256 matches the hash in project metadata and documentation.
- GPLSI's Hugging Face page declares CC BY 4.0 for “this work,” and says the Kaggle source is CC0 “as per original Kaggle dataset.”
- GPLSI's page says its data is a balanced version of the Kaggle Fake Job Posting dataset.
- The EMSCAD paper describes the Workable-sourced 2012–2014 ads and the annotation process, and applies CC BY to the paper article.
- CC BY 4.0 requires attribution for covered material and grants only rights the licensor has authority to grant.

### Unresolved

- Whether GPLSI has the authority to license all copyrights, database rights, or other relevant rights in the original ads.
- Whether the Kaggle uploader's CC0 declaration was authorized by the relevant rights holders and applies to every included ad and associated information.
- Whether the original EMSCAD provider, Workable, employers, or individual ad authors issued dataset-specific permissions covering this downstream copy and its uses.
- Whether the applicable jurisdiction or any exception permits the project's training and intended public service; this review does not assess that legal question.
- Whether trained weights constitute or contain protected/adapted material, or whether outputs could reproduce source material, and whether public model hosting/inference is covered by the stated licenses.
- Whether public commercial use, checkpoint redistribution, or derived-artifact redistribution is permitted.
- An immutable source revision corresponding to the downloaded CSV; the recorded `main` URL is mutable.

## 6. Primary references

1. GPLSI UA, [BALANCED_FAKE_JOB_POSTINGS_EN dataset card and files](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en) — primary evidence for GPLSI's published CC BY 4.0 declaration, stated Kaggle lineage, and its reported source CC0 claim.
2. GPLSI UA, [repository file listing](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/tree/main) — hosted file listing. The project records its download from [`balanced.csv` via `resolve/main`](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/resolve/main/balanced.csv?download=true); no immutable revision is recorded locally.
3. Shivam Bansal, [Kaggle “Real or Fake? Fake Job Posting Prediction”](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction) — upstream page identified by GPLSI. Its current source-side license/authority was not independently verified in this review.
4. S. Vidros, C. Kolias, G. Kambourakis, and L. Akoglu, [“Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset,” *Future Internet* 9(1), 6 (2017)](https://www.mdpi.com/1999-5903/9/1/6), [DOI: 10.3390/fi9010006](https://doi.org/10.3390/fi9010006) — primary EMSCAD provenance and article-license source.
5. Creative Commons, [Attribution 4.0 International Legal Code](https://creativecommons.org/licenses/by/4.0/legalcode) — license scope, attribution conditions, and limitation to rights the licensor can grant.
6. Original EMSCAD address cited by the paper: [University of the Aegean EMSCAD page](http://icsdweb.aegean.gr/emscad). Current dataset-specific terms or permissions were not established from the project evidence reviewed.

## Final decision

**Evidence is insufficient; do not publish the model yet.** The available evidence proves that a downstream dataset publisher declares CC BY 4.0 and that the model was trained from that distribution. It does not establish an authorized rights chain for the underlying advertisements or answer whether public checkpoint hosting or inference is permitted. Obtain written clarification from an authorized provider/rightsholder or a documented university review before any public release. Until then, keep the model and inference service private and do not redistribute the dataset or model artifacts.
