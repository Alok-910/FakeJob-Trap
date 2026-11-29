# FAKE JOB TRAP — Faculty Dataset Permission Request

**Purpose:** Request faculty guidance before seeking or using EMSCAD
**Course:** CDS301
**Project:** FAKE JOB TRAP — Fake Job and Recruitment Scam Detection using BiLSTM
**Submission deadline:** 20 November 2026
**Status:** Draft for faculty review; not sent

## Request to faculty

Dear Faculty Member,

We are developing **FAKE JOB TRAP**, an academic prototype for detecting potentially fraudulent job advertisements using a Bidirectional Long Short-Term Memory (BiLSTM) text classifier. We are considering the Employment Scam Aegean Dataset (EMSCAD) because its documented subject matter, job-ad text, and binary fraud/legitimate labels are relevant to the project.

However, the original dataset's specific reuse terms remain **unverified**. The research paper's license applies to the paper and is not being treated as a license for the underlying advertisements. A platform or mirror license declaration has not been treated as proof that the uploader may license those advertisements.

Before taking any data-access step, could you please advise us on the appropriate university/faculty permission route and whether the proposed academic use below may be approved? We also request your guidance on whether written approval from the original dataset provider or another relevant rights holder is still required, and whether we should use an alternative dataset if permission cannot be obtained before the submission deadline.

## Requested permission-scope review

Please mark each proposed use as **Faculty approves**, **Provider/rightsholder approval required**, **Not approved**, or **Needs clarification**. Faculty approval would guide the project but would not replace permission from a rights holder where that is required.

| Proposed use | Faculty decision / notes |
|---|---|
| Downloading and storing EMSCAD solely for this academic project, in access-restricted project storage |  |
| Inspecting, cleaning, and preprocessing the dataset for the course project |  |
| Training and evaluating a BiLSTM model using the dataset |  |
| Retaining trained model weights/checkpoints and tokenizer/preprocessing artifacts for the project and assessment |  |
| Showing a small number of appropriately redacted job-ad examples in the report and presentation, only if permitted by applicable terms |  |
| Demonstrating predictions using the trained model in a course presentation/live demonstration |  |
| Sharing source code that references the dataset path/schema and loads the dataset locally, without bundling or publishing the dataset |  |
| Redistributing the raw dataset, a modified copy, or record-level data | **Prohibited unless separately and explicitly authorized by the applicable rights holder** |
| Redistributing derived artifacts (including model weights/checkpoints, tokenizer files, or other artifacts that may reproduce or expose data) | **Prohibited unless separately and explicitly authorized by the applicable rights holder** |

For any use marked as requiring provider/rightsholder approval, please advise whether we must obtain written confirmation before download, training, report examples, demonstration, or retention of artifacts. If possible, please identify the appropriate institutional process or category of rights holder to consult; no provider or faculty contact details are assumed in this draft.

## Current status

- No dataset has been downloaded or collected.
- No model has been trained.
- No permission has yet been obtained.
- No email or request has been sent.

## Decision log — evidence to reopen the acquisition gate

The dataset acquisition gate may be reconsidered only after the project file contains:

1. **Written rights-holder/provider terms or an applicable dataset-specific license** that identifies EMSCAD or the exact dataset version and the authority of the person/entity granting permission.
2. **Explicit scope** for academic download/storage, preprocessing, model training/evaluation, retention of checkpoints/tokenizer artifacts, limited redacted examples, and demonstration. Silence or general “research use” language must not be expanded into permissions it does not state.
3. **Separate, explicit treatment of redistribution** of raw data, modified data, model weights/checkpoints, tokenizer artifacts, and other derived artifacts. Unless expressly permitted, redistribution remains prohibited.
4. **Attribution and conditions** (including any access, security, retention, deletion, publication, or third-party/Workable restrictions) recorded with the permission.
5. **Faculty guidance/approval** and any required university ethics, data-management, or course approval documented separately. Faculty approval alone does not establish the provider's data rights.
6. **A documented source and acquisition procedure** that does not bypass authentication or access controls and allows the authorized copy/version to be identified and reproduced.

Until these items are established, EMSCAD remains a candidate only; the project must not describe it as licensed for academic use or proceed with acquisition/training on the assumption that permission exists.

## Questions awaiting faculty guidance

- What faculty or university process should govern a student request to use an externally sourced dataset whose dataset-specific license is unresolved?
- Is written permission from the original EMSCAD provider and/or another rights holder required for any of the uses in the checklist?
- If permission is not obtained by 20 November 2026, should the team switch to a dataset with verified rights, or present the dataset limitation and defer model training?
- Are there additional faculty, institutional ethics, privacy, or data-retention requirements for this project?

Thank you for your guidance.

Kind regards,
FAKE JOB TRAP project team
CDS301
