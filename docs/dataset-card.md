# FAKE JOB TRAP — Dataset Card: EMSCAD

**Status:** GPLSI balanced EMSCAD-derived CSV downloaded and inspected on 18 November 2026; original EMSCAD dataset-specific rights remain unverified
**Current decision:** **SELECTED FOR A LIMITED ACADEMIC PROTOTYPE WITH A RIGHTS CAVEAT**; not independent from EMSCAD and not cleared for raw-data or derived-artifact redistribution. See Section 16.
**Review date:** 18 November 2026

## 1. Dataset overview

The Employment Scam Aegean Dataset (EMSCAD) is a labelled collection of real-life job advertisements intended for research into online recruitment fraud. The original paper reports 17,880 ads published between 2012 and 2014, with a binary fraudulent/non-fraudulent class. It contains text/HTML fields and structured posting attributes. The dataset is relevant to a text-classification project, but its age, imbalance, missing values, duplicates, possible label errors, limited context, and unresolved license prevent unconditional adoption.

## 2. Original source and authors

The dataset is introduced in Sokratis Vidros, Constantinos Kolias, Georgios Kambourakis, and Leman Akoglu, “Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset,” *Future Internet*, 9(1), article 6 (2017). The paper identifies the Laboratory of Information and Communication Systems Security (LICS), University of the Aegean, as the dataset source. Workable is the job-ad platform from which the advertisements were posted and collaborated by allowing the authors to use public ads and by providing fraud-prevention expertise. The source paper does not imply that Workable authored the research or that it grants a current dataset reuse license.

## 3. Data collection and annotation

The paper describes real-life ads posted through Workable and published during 2012–2014. It credits the University of the Aegean LICS with releasing EMSCAD. It does not provide a detailed sampling frame or enough information to reconstruct every collection step from the available description.

Specialized Workable employees manually annotated entries using out-of-band quality assurance. The stated criteria included suspicious client activity, false contact or company information, candidate complaints, and periodic analysis of clientele. The paper acknowledges that some entries may have been misclassified despite this process.

## 4. Dataset statistics

| Statistic | Original paper figure |
|---|---:|
| Total advertisements | 17,880 |
| Legitimate | 17,014 |
| Fraudulent | 866 |
| Fraudulent share | 4.84% (calculated from the paper counts) |
| Publication period | 2012–2014 |
| Original paper schema | 16 described posting attributes plus one binary class field |

The original paper's counts are authoritative for this project unless primary-source evidence establishes a correction. Copies and mirrors describe their own exported columns inconsistently; their counts and schemas must not silently replace the original figures.

## 5. Feature descriptions

The original paper describes 16 posting attributes and a separate binary class field. Its field descriptions imply the following groups:

| Field | Type in original paper | Meaning |
|---|---|---|
| `title` | String | Job advertisement title. |
| `location` | String | Geographic location of the advertisement. |
| `department` | String | Internal company department, such as sales. |
| `salary_range` | String | Indicative salary range. |
| `company_profile` | HTML fragment | Brief company description. |
| `description` | HTML fragment | Details of the job advertisement. |
| `requirements` | HTML fragment | Listed requirements for the opening. |
| `benefits` | HTML fragment | Listed benefits offered by the employer. |
| `telecommuting` | Binary | Whether the position is telecommuting. |
| `has_company_logo` | Binary | Whether a company logo is present. |
| `has_questions` | Binary | Whether screening questions are present. |
| `employment_type` | Nominal | Employment type, such as full-time or part-time. |
| `required_experience` | Nominal | Required experience category. |
| `required_education` | Nominal | Required education category. |
| `industry` | Nominal | Industry category. |
| `function` | Nominal | Job function category. |
| `fraudulent` (class) | Binary class | Indicates whether the advertisement was labelled fraudulent. |

The original paper describes 16 fields plus a class. It does not list `job_id` among those 16. Third-party exports may add identifiers or other columns. The supplied GitHub reference mirror's README lists 18 columns and includes `in_balanced_dataset`, while spelling the target `fradulent`; this is a mirror-specific schema statement, not the original paper's schema. A separate later EMSCAD table describes a `job_id` field. The exact downloaded file schema therefore remains to be checked if adoption proceeds.

The four HTML/text attributes (`company_profile`, `description`, `requirements`, and `benefits`) provide meaningful text for a BiLSTM. Other attributes may support a separate structured-feature analysis, but identifiers and fields that encode sampling or label construction must be investigated for leakage before use.

## 6. Class distribution

Legitimate postings make up approximately 95.16% and fraudulent postings approximately 4.84% of the original reported collection. This is severe class imbalance. A model could achieve superficially high accuracy by predicting the majority class while missing many fraudulent cases. Evaluation must therefore report fraud-class precision, recall, F1 and a confusion matrix, with suitable threshold-independent metrics and a threshold selected without using the test set.

## 7. Licensing status

**Original dataset license: UNVERIFIED.** The original paper identifies a public dataset URL but does not state a separate dataset license or explicit dataset redistribution terms in its dataset description. The paper itself is published under a Creative Commons Attribution (CC BY) article license; that license applies to the article, and must not be treated as a license for the underlying job-ad dataset.

The Kaggle dataset page was consulted, but its license field could not be read or independently verified in this review. Any license selected by a Kaggle uploader would be that uploader's declaration for that Kaggle upload; it would not, by itself, establish that the uploader had authority to relicense original third-party advertisements or override the original creators' terms. We therefore record the Kaggle declaration as **UNVERIFIED**, not as CC0 or another license.

Educational analysis and redistribution are distinct questions. Permission to access or use data for a class project does not automatically establish permission to republish the raw advertisements, place them in a public repository, or redistribute derived records. Before acquisition, document applicable terms and seek clarification from the original provider/institution if necessary. This is a project governance note, not legal advice or a legal guarantee.

## 8. Availability

| Source | What could be verified without downloading | Status |
|---|---|---|
| Original university URL: `http://icsdweb.aegean.gr/emscad` | The address was requested; the research browser received an access error (403 after HTTPS handling). | Direct availability could not be confirmed. This tool-level result does not establish that the site is unavailable to all users. |
| Kaggle page: `https://www.kaggle.com/datasets/amruthjithrajvr/recruitment-scam` | The dataset page resolves, and its public activity view shows a Download control. The dataset page returned no readable file listing or license metadata in the research interface. | Page accessible; actual file listing, file format/name, license, and whether authentication/consent is needed to download were not verified. No download was attempted. |
| Reference mirror: `https://github.com/DATALEAD-AFRICA/Employment-Scam` | Public repository page lists `Employment Scam Aegean Dataset.zip` and a README with summary/schema. | A ZIP filename is visible in this mirror, but the archive contents/inner filename were not inspected or downloaded. This is a reference mirror only and was not cloned or used as an implementation source. |

**Download status:** No dataset file was downloaded. The original file format and canonical filename remain unverified. The mirror's visible ZIP filename must not be mistaken for confirmation of the original release format.

## 9. Limitations and ethical considerations

- **Class imbalance:** only 866 of 17,880 ads are labelled fraudulent. This makes accuracy misleading and can leave the model with few examples of scam language.
- **Duplicates:** the paper explicitly reports duplicates, including repeated ads posted in identical or different locations. Random splitting without duplicate-aware checks could place near-identical ads in train and test partitions and inflate apparent generalization.
- **Missing/blank values:** the paper explicitly reports blank fields. Missingness could itself become a shortcut signal, while imputation could distort meaning. Missingness handling must be documented and fitted without test leakage.
- **Possible annotation errors:** the authors acknowledge potential false labels. A BiLSTM may learn inconsistent signals and cannot correct label uncertainty automatically.
- **Historical data:** the ads date from 2012–2014. Scam tactics, recruiting platforms, language, and remote-work norms have changed; performance on current postings may be substantially different.
- **Geographic coverage:** the original paper describes ads published in English-speaking countries. It does not establish global or representative geographic coverage. Its examples/analysis highlight countries including the US, Australia, the UK, and Canada. Performance should not be generalized to other regions without evidence.
- **Language coverage:** this is not established as a multilingual dataset. The authors' own experiments filtered unexpected non-English text; this does not prove every raw record is English or support non-English inference.
- **Label semantics:** labels reflect Workable-side signals such as suspicious client activity and complaints, not necessarily a court finding or proof that the text itself is fraudulent. Some fraudulent postings may imitate legitimate ads, making text-only classification intrinsically limited.
- **Context gap:** the original authors state text and metadata are only a preliminary step and that a fuller solution would need user, organization, and network information. A BiLSTM reading only text cannot verify recruiter identity, company authenticity, or events outside the advertisement.
- **Privacy and redistribution:** advertisements may contain contact or company information. Minimize exposure, avoid publishing raw copies without verified permission, and do not retain user submissions in the eventual application by default.
- **Potential harms:** false negatives may reassure users about a scam; false positives may unfairly cast suspicion on a legitimate employer. Results must be advisory and include a disclaimer.

## 10. Historical EMSCAD suitability assessment (before alternative selection)

| Criterion | Assessment |
|---|---|
| Binary classification | Suitable: original paper defines a binary fraudulent/non-fraudulent class. |
| Text available for BiLSTM | Suitable in principle: four HTML-fragment fields contain company and job text. Their blanks, HTML markup, duplicates, and label-to-text mismatch require care. |
| Structured fields | Useful for exploratory analysis or later hybrid approaches; project scope is BiLSTM text classification. Do not assume all fields belong in model input or overlook leakage. |
| Project-scale size | Practical: 17,880 records is a manageable university-scale corpus, though the fraud minority is small for deep learning and may constrain reliable learning/evaluation. |
| Limitations | Manageable for a research prototype if explicitly documented, duplicate-aware evaluation is used, imbalance is addressed, and claims are restricted to this dataset/domain. Not sufficient alone to validate a current production detector. |
| Permission and access | Not yet cleared: original dataset license and current direct access are unverified; Kaggle's declared license/file metadata and download requirements were not verifiable in this review. |

### Historical recommendation: CONDITIONALLY ADOPT EMSCAD

This was the initial candidate assessment and is superseded by the later review and current dataset selection in Section 16.

EMSCAD is a relevant, appropriately sized candidate for the required binary BiLSTM coursework and provides textual fields plus a documented label. Adopt it only after all of these gates are met:

1. Confirm dataset-specific permission/terms for educational use and the planned handling of any raw data or derived artifacts. Do not infer dataset rights from the paper's CC BY article license or a mirror's uploader-declared license.
2. Obtain the file from a source whose provenance can be documented and record the version, exact filename, schema, and checksum after authorized acquisition.
3. Inspect the actual copy for label/column discrepancies, duplicate or near-duplicate postings, missingness, and any extra identifier or balancing columns before defining splits or model inputs.
4. Use a leakage-aware, duplicate-aware evaluation and communicate that the historical dataset does not establish present-day or worldwide performance.

If licensing or permitted access cannot be verified, do not use or redistribute the copy; select a dataset with clear terms instead. No file was acquired during this review.

## 11. Sources consulted

1. Vidros, S., Kolias, C., Kambourakis, G., & Akoglu, L. (2017). “Automatic Detection of Online Recruitment Frauds: Characteristics, Methods, and a Public Dataset.” *Future Internet*, 9(1), 6. [Journal article and full text](https://www.mdpi.com/1999-5903/9/1/6); [publisher-hosted PDF](https://www.icsd.aegean.gr/publication_files/290421648.pdf); DOI: [10.3390/fi9010006](https://doi.org/10.3390/fi9010006). Primary source for provenance, counts, dates, annotation, schema, duplicates, missing fields, label uncertainty, geographic/language framing, and paper license.
2. [Original dataset address cited by the paper](http://icsdweb.aegean.gr/emscad). Access check only; the page did not load in the research tool.
3. [Kaggle: Recruitment Scam](https://www.kaggle.com/datasets/amruthjithrajvr/recruitment-scam). Page/access check only; detailed license and files were not readable in the research interface.
4. [Kaggle activity page](https://www.kaggle.com/amruthjithrajvr/recruitment-scam/activity). Public page view showed a Download control; no download was performed.
5. [DATALEAD-AFRICA/Employment-Scam reference mirror](https://github.com/DATALEAD-AFRICA/Employment-Scam). Read-only page inspection of its README and visible ZIP filename; not cloned and no files opened.
6. Nanath, K. & Olney, L. (2023). “An Investigation of Crowdsourcing Methods in Online Recruitment Fraud Detection.” *International Journal of Information Management Data Insights*, 3, 100167. [Publisher repository PDF](https://repository.mdx.ac.uk/download/f5459d72c1febe277ea99fedfb372865ae0dfebe9e367e140be83a475e387024/2234122/1-s2.0-S2667096823000149-main.pdf). Secondary cross-check for a later schema table, including a `job_id` field; it does not replace the original paper's description.
7. [Kaggle Datasets documentation](https://www.kaggle.com/docs/datasets). Consulted for Kaggle's dataset page and licensing metadata context; it does not verify the EMSCAD upload's own license or rights.
8. [Kaggle license disclaimer](https://www.kaggle.com/page/license-disclaimer). Consulted as context that Kaggle license information is not a legal determination.

## 12. Phase 2.1 — rights verification and alternatives

### 12.1 EMSCAD permissions and provider contact

The original paper calls EMSCAD publicly available and a research testbed, and says the authors released the dataset. Its conclusion also says the dataset can be used as part of an automated anti-scam solution by applicant-tracking vendors to train classifiers. These statements indicate research and application intent, but the paper does **not** state a dataset-specific license or explicit terms for educational, academic, commercial, or redistribution use. Accordingly:

| Rights question | Finding |
|---|---|
| Educational/academic research use | **Not expressly licensed or confirmed.** The paper describes a public dataset/testbed for researchers, which is evidence of research intent, not a complete permission grant. Written confirmation is recommended before acquisition/use. |
| Commercial use | **UNVERIFIED.** No dataset-specific permission found. |
| Redistribution of raw ads or copies | **UNVERIFIED.** No dataset-specific permission found. Do not redistribute unless confirmed. |
| Attribution requirement | **No dataset license condition verified.** Cite the original paper and dataset source as scholarly attribution; this is good practice but not evidence of a formal dataset license obligation. |
| Kaggle license declaration | Kaggle's EMSCAD mirror declares **CC0: Public Domain** on its metadata page. This is the uploader/platform declaration for that mirror, not verified permission from the University of the Aegean or Workable to waive rights in the underlying advertisements. |
| Original source terms | **UNVERIFIED.** The original paper's CC BY 4.0 is explicitly an article license, not evidence that the dataset is CC BY 4.0. No separate dataset license was found on the cited research pages reviewed. |

The paper lists corresponding author Sokratis Vidros and the address `sokratis.vidros@aegean.gr`. The University of the Aegean Department of Information and Communication Systems Engineering publishes `dicsd@aegean.gr` as a departmental contact route. These are possible channels for a permission inquiry, not evidence of a dedicated dataset access-request process or current dataset permission. No communication was sent.

### 12.2 Candidate comparison

| Dataset | Original source | Records | Fraud labels | Text available | License | Independence from EMSCAD | Availability / approval | Suitability | Verification status |
|---|---|---:|---|---|---|---|---|---|---|
| Employment Scam Aegean Dataset (EMSCAD) | LICS, University of the Aegean; job ads posted through Workable; original paper by Vidros et al. | 17,880 | 866 fraudulent; 17,014 legitimate | Yes; title, profile, description, requirements, benefits and other attributes | Original dataset license **UNVERIFIED**; article CC BY 4.0 is separate | Original dataset | Original URL returned an access error in this review; no special-approval route verified | Strong task fit and practical size, but rights gate unresolved | **PARTIALLY VERIFIED** |
| Kaggle “Fake Job Posting Detection” competition | Kaggle competition page; underlying data contributor/provenance not identified in available page metadata | 17,599 postings stated on page; train/test counts and class counts not verified here | Target `fraudulent` documented for training data; per-class counts unavailable | Yes; title, company profile, description, requirements, benefits, plus metadata | Kaggle page declares MIT; underlying content rights not established | **UNVERIFIED**; schema resembles EMSCAD fields, but similarity alone does not prove or disprove lineage | Public competition page; download/login/competition acceptance requirement not fully tested | Potentially useful if provenance/rights/splits are verified; not cleared for use now | **PARTIALLY VERIFIED** |
| Kaggle “Recruitment Scam” | Kaggle upload by Amruthjithraj V.R.; description explicitly identifies EMSCAD and its University source | 17,880 | 866 fraudulent; 17,014 legitimate (as described on upload) | Yes, per original EMSCAD schema | Kaggle uploader declares CC0; original dataset rights remain unverified | **No**; it is an EMSCAD mirror | Kaggle page has a download interface; exact authentication/approval requirement not verified | Technically fits, but is not an independent alternative and its uploader tag does not resolve rights | **REJECTED** as an independent alternative |
| 2024 IEEE ORF composite dataset | Akram et al., IEEE Access paper; combines EMSCAD, US Job Postings, and Pakistan Job Postings | Source components described as about 17,880 + 30,000 + 7,000; final cleaned count not verified | Authors describe binary labels, but label assignment by source group raises validity concerns; counts not verified | Yes; component text fields concatenated to `Job_Content` | Article is under a Creative Commons license; exact dataset license and component rights not established | **No**; it includes EMSCAD | No official downloadable dataset or special-approval process verified | Not recommended without the actual release, component lineage, source-level label validation, and dataset-specific permission | **REJECTED** as a cleared replacement |
| IIIT Delhi/Precog proprietary recruitment-platform dataset (Goyal et al. thesis) | Researchers at IIIT Delhi, from an unnamed large recruitment platform | 140,000 sampled (70,000 fraudulent; 70,000 legitimate), per thesis | Binary fraudulent/legitimate labels annotated by domain experts | Job-posting text used; detailed public schema/file not verified | Described as proprietary; no public dataset license identified | Appears distinct from EMSCAD according to thesis description | Not publicly downloadable in reviewed source; would require platform/provider approval | Potentially good research data, but no public download or reuse permission verified | **REJECTED** for current project without a permission path |
| “Tech Job Scams & Predatory Recruitment Tactics” | Hugging Face uploader `sohaibdevv`; creator/source provenance not independently documented | 1,000 communication strings and job descriptions | Threat/scam types and risk levels; no legitimate class documented | Yes; text samples, descriptions, DMs/emails | Page metadata declares CC BY 4.0; underlying authorship/rights not independently verified | No EMSCAD lineage stated; independence not independently established | Public page and files interface; no gated access indicated, but download was not tested | Poor fit for binary job-ad classification: all samples are adversarial examples, small, and mix ads/messages | **REJECTED** for required binary task |
| BBB employment-scam complaint corpus described in IIIT Delhi thesis | Researchers collected public BBB Scam Tracker complaints | About 17,000 complaints, August 2015–April 2021 | Scam complaints only; no legitimate job-ad negatives | Yes, complaint descriptions | No dataset license or redistribution grant found; includes complaint/personal context | Distinct from EMSCAD as described | Thesis describes research collection, but no released corpus or access route was verified | Not suitable for the required binary job-ad classifier; different unit of analysis and single class | **REJECTED** for required task |

**Status meanings:** VERIFIED means the specific point in the row is supported by the cited source, not that all usage rights are established. PARTIALLY VERIFIED means material provenance, rights, schema, or access questions remain. UNVERIFIED means no reliable evidence located. REJECTED means the candidate fails the current project requirements or rights gate and should not be adopted on the evidence available.

### 12.3 Candidate notes and licensing evidence

**Kaggle competition set.** Kaggle's data page reports 17,599 postings, CSV files (`job_postings_train.csv`, `job_postings_test.csv`, and a sample submission), a `fraudulent` target, and MIT as the competition dataset license. Its text columns closely resemble EMSCAD's schema, while its identifiers/count/split differ. The page does not identify a primary source or explain whether records overlap EMSCAD. The MIT metadata is a platform/uploader declaration; underlying job-ad rights, provenance, permission to redistribute, and actual access requirements are unverified. The page is a competition listing and may require a Kaggle account/acceptance; unauthenticated downloadable-file access was not tested. This is not selected as an independent replacement.

**Kaggle Recruitment Scam CC0 mirror.** Its metadata card declares CC0, and the description identifies the data as EMSCAD with matching 17,880 / 17,014 / 866 figures. This verifies the declared Kaggle label and mirror identity, not the uploader's authority over underlying records. It is not independent of EMSCAD.

**2024 IEEE composite.** The paper describes a dataset assembled from EMSCAD plus US and Pakistan job-ad sources and reports binary target construction. It is therefore not independent of EMSCAD. The paper's own open-access license does not itself license the underlying component ads. The final count, direct data release, exact source licenses, and whether source-based labels correctly identify fraud are unresolved. Source-level labeling could mislabel legitimate US/Pakistan ads or discard EMSCAD's original labels; this needs inspection before use.

**IIIT Delhi proprietary data.** The thesis describes a balanced set sampled from one large Indian recruitment platform and domain-expert annotation. It explicitly calls the data proprietary and redacts details. It is an academically documented dataset, but not a public-use alternative on current evidence. Do not seek access without the platform's permission and applicable institutional process.

**Hugging Face tech-scam data.** Its card says 1,000 distinct text strings with scam types, risk levels, and red flags, and lists a CC BY 4.0 metadata tag. It does not document a legitimate class, so it cannot alone train the requested binary discriminator. The uploader's declared license and the creation rights for every included text remain unverified.

**BBB complaint corpus.** The IIIT Delhi thesis describes researchers collecting approximately 17,000 employment-scam complaints from BBB Scam Tracker. These are complaint narratives, not job postings, and no negative/legitimate class or dataset reuse license was found. They may be relevant to a separate scam-message task, not this MVP.

### 12.4 Final dataset decision

**Selected recommendation: 2. CONDITIONALLY ADOPT EMSCAD WHILE AWAITING WRITTEN CONFIRMATION.** EMSCAD remains the best verified task match among reviewed options, but the research has not established explicit dataset reuse rights. No alternative has both a verified independent provenance and confirmed rights for the underlying records. The MIT Kaggle competition data has unclear lineage; the Kaggle CC0 upload is EMSCAD; the IEEE composite contains EMSCAD; the IIIT Delhi dataset is proprietary; and the smaller Hugging Face collection lacks a legitimate class and has unresolved content rights.

Do not acquire or redistribute the raw data until dataset-specific permission/terms are confirmed. If confirmation is unavailable, pause acquisition and pursue a clearly licensed, rights-cleared dataset or an approved original collection plan.

### 12.5 Draft permission email (not sent)

**To:** Sokratis Vidros, corresponding author listed in the EMSCAD paper (`sokratis.vidros@aegean.gr`); alternatively the University of the Aegean Department of Information and Communication Systems Engineering (`dicsd@aegean.gr`).
**Subject:** Request for EMSCAD dataset reuse terms for university research project

Dear Dr. Vidros,

I am a university student preparing a CDS301 project on fake job and recruitment scam detection using a BiLSTM. I am considering the Employment Scam Aegean Dataset (EMSCAD) described in your 2017 paper.

Could you please confirm the current terms for obtaining and using the original dataset for non-commercial academic coursework and research? In particular, may we preprocess it and train/evaluate a model; may we publish model weights and evaluation outputs; may we include limited examples or derived statistics in a report/demo; and may we redistribute the raw dataset or a modified copy? Please also advise the required attribution/citation, any access request procedure, and whether Workable or another rights holder must separately approve these uses.

We will not redistribute the raw advertisements unless the applicable terms expressly permit it. Thank you for your guidance.

Kind regards,
[Student name]
[University / course]

### 12.6 Additional sources consulted for Phase 2.1

9. [Kaggle EMSCAD metadata card](https://www.kaggle.com/amruthjithrajvr/recruitment-scam/metadata). Primary platform evidence for uploader-declared CC0 and the page's EMSCAD source description.
10. [Kaggle Fake Job Posting Detection competition data page](https://www.kaggle.com/competitions/fake-job-posting/data). Primary platform evidence for the stated 17,599 records, CSV filenames, text/label fields, and MIT declaration.
11. Akram et al. (2024), “Online Recruitment Fraud (ORF) Detection Using Deep Learning Approaches,” *IEEE Access* 12, 109388–109408. [IEEE Xplore record](https://ieeexplore.ieee.org/document/10614582/). Describes the EMSCAD + US + Pakistan composite and its data preparation/labeling; does not provide independently verified component rights here.
12. Nidhi Goyal, IIIT Delhi, PhD thesis, Chapter 6.7. [Institution-hosted thesis PDF](https://cdn.iiit.ac.in/cdn/precog.iiit.ac.in/pubs/phd_Thesis_Nidhi.pdf). Documents the 70K/70K proprietary platform data and a separate BBB complaint collection; neither is a public, rights-cleared job-ad dataset in the reviewed material.
13. [Hugging Face dataset card: Tech Job Scams & Predatory Recruitment Tactics](https://huggingface.co/datasets/sohaibdevv/Tech-Job-Scams-and-Predatory-Recruitment). Primary platform evidence for 1,000 samples, fields, and CC BY 4.0 tag; not proof of underlying text rights.
14. [University of the Aegean Department of Information and Communication Systems Engineering](https://www.icsd.aegean.gr/tmima_en). Institutional site; official departmental contact route. The corresponding-author email is reproduced in the original paper.
15. [Kaggle license disclaimer](https://www.kaggle.com/page/license-disclaimer). States Kaggle license information is not a legal determination; used to distinguish platform metadata from rights confirmation.

## 13. Phase 3 acquisition gate check — 18 November 2026

No file was acquired because the rights condition for downloading was not met.

| Attempt | Exact source | Displayed access/license evidence | Outcome |
|---|---|---|---|
| Original University of the Aegean dataset page | `http://icsdweb.aegean.gr/emscad` | Page could not be opened by the available research interface (access error). No dataset terms, file listing, or filename could be verified from that source. | Stopped; no request bypassed and no file downloaded. |
| Kaggle EMSCAD listing | `https://www.kaggle.com/datasets/amruthjithrajvr/recruitment-scam/metadata` | Kaggle uploader metadata displays **CC0: Public Domain** and describes the upload as EMSCAD, citing the University source. The underlying dataset rights remain unverified; Kaggle's declaration alone does not establish the uploader's authority to license the ads. The file listing and actual downloadable filename/format were not available in the research interface. | Stopped before download because underlying dataset permissions and actual downloadable artifact could not be verified sufficiently for this acquisition step. |

**Access date:** 18 November 2026.
**Download filename and format:** Not applicable; no download occurred and the actual Kaggle file listing could not be verified.
**Authentication/access control:** No login or access control was bypassed. The Kaggle download path was not tested through an authenticated session.
**Resulting data state:** No `data/raw/`, `data/interim/`, or `data/processed/` folders were created. No original file was modified. No EDA, charts, or data-derived statistics were produced. The academic-prototype intent and paper's research framing do not remove the unresolved dataset-specific rights question for this acquisition gate.

## 14. Independent dataset alternative review — 18 November 2026

### 14.1 Review scope and decision rule

This review searched for candidate sources independently collected from EMSCAD that provide actual job-ad text, usable binary legitimate/fraudulent labels, identifiable provenance, adequate scale, and explicit rights or written academic-use permission. A marketplace tag or uploader license was not treated as proof of permission over underlying third-party advertisements. No data were downloaded. Candidate counts below are only those stated in the cited source; unknown counts are marked unverified.

### 14.2 Candidate comparison

| Candidate | Original source and provenance | Records / class distribution | Text and label structure | Rights / reproducible access | EMSCAD independence and assessment | Status |
|---|---|---|---|---|---|---|
| Kaggle “Fake Job Posting Detection” competition | Kaggle competition page is the accessible source. The page does not identify the original collector or explain record provenance. | Page states 17,599 total. Fraud/legitimate counts are not published in the readable summary reviewed. | Page documents title, company profile, description, requirements, benefits and metadata, with `fraudulent` target (0 real, 1 fake). CSV filenames are listed (`job_postings_train.csv`, `job_postings_test.csv`, sample submission); the page's displayed schema/column-count summaries are not fully consistent, so exact files/schema need verification. | Competition page declares MIT. This is the page/uploader declaration; no primary evidence establishes that it covers rights in the underlying posting text. Public page is visible; whether download requires account, competition acceptance, or other authenticated access was not tested. | **Independence UNVERIFIED.** Its field names and target closely track EMSCAD's schema. The 17,599 count differs from EMSCAD's 17,880 but does not establish independent collection. Not acceptable as an independent rights-cleared replacement on current evidence. | **REJECTED for selection; PARTIALLY VERIFIED as a listing** |
| IIIT Delhi thesis proprietary recruitment-platform dataset | Nidhi Goyal's IIIT-Delhi thesis describes data from an unnamed large Indian recruitment platform; domain experts annotated the legacy database. | 140,000 sampled records: 70,000 fraudulent and 70,000 legitimate, as reported by the thesis. It also reports average words per ad (70 fraudulent; 231 legitimate). | Real job postings, binary classes. Exact text-field schema, file format and downloadable artifact are not disclosed in the thesis material reviewed. | Explicitly described as proprietary; no open license, written academic-use grant, public file, or reproducible access procedure was found. Permission from the platform/data owner would be needed before treating it as usable. | It is a distinct platform dataset and therefore appears independent of EMSCAD, but source platform identity and lineage cannot be independently checked because details are redacted. Strong conceptual fit, but not presently available or rights-cleared. | **PARTIALLY VERIFIED; REJECTED for acquisition** |
| BBB employment-scam complaint corpus (IIIT-Delhi/IIIT-Hyderabad research) | Goyal et al. report collecting records from the BBB Scam Tracker. The research paper identifies the collection and authors, not an open data repository. | Around 17,000 complaints, USA and Canada, Aug 2015–Apr 2021. The reported collection consists of employment scam complaints; no legitimate-job class is reported. | Complaint descriptions plus reported date, loss value, ZIP code and imposter business name. These are victim narratives, not original job advertisement text; labels are scam complaints rather than paired legitimate/fraudulent postings. | The paper's classroom-use notice applies to the paper and third-party components, not automatically to the complaint dataset. No dataset license, public export, or reproducible acquisition procedure was verified. | Independent of EMSCAD as a complaint collection, but fails the required unit of analysis and binary classification setup. It may support a different scam-complaint research task, not this job-ad BiLSTM MVP. | **REJECTED** |
| 2024 ORF detection research corpus (Akram et al.) | IEEE Access paper describes a research corpus assembled from EMSCAD and additional US and Pakistan job-ad sources. | Paper describes source pools of approximately 17,880 EMSCAD, 30,000 US and 7,000 Pakistan ads; a balanced subset is described after annotation/resampling. Exact final unique-row count and original-class distribution are not a verified public release statistic. | Four EMSCAD text fields are combined into one text column. Labels are real job (0), identity theft (1), corporate identity theft (2), and multi-level marketing (3); a binary mapping is possible, but only after reviewing source-level label construction. | No independently hosted data artifact or license covering the component advertisements was verified. The research article's publication license does not license the underlying ads. Reproducible download route not established. | **Not independent:** EMSCAD is an explicit component. Source-specific class assignment and resampling may also induce label and sampling artifacts. Reject as a replacement dataset. | **REJECTED** |

### 14.3 Findings and remaining uncertainties

- **Kaggle MIT competition:** the page's schema/target and MIT declaration are verified as page-level statements, but source collection, exact downloadable artifact schema, class counts, EMSCAD lineage, account requirements, and underlying-content rights are not. The near-identical fields are a warning of possible EMSCAD reuse, not proof of it.
- **IIIT proprietary platform dataset:** the research source verifies balanced counts, text-based job postings, and expert annotation, and expressly calls the data proprietary. It does not provide access permission or a public file. The identity of the platform and the precise annotation protocol are not disclosed in the reviewed text.
- **BBB complaint corpus:** a separate primary research paper verifies collection period, approximate count, text descriptions and source platform. It is not a dataset of advertisements, lacks legitimate examples, and has no verified data license or public acquisition route.
- **2024 ORF corpus:** the paper documents use of EMSCAD along with two additional source pools, so it fails the independence criterion. Public component-level rights, exact deduplicated final rows, and label validity were not established.

### 14.4 Licensing evidence and distinction

The only explicit dataset-platform license found among these candidates is Kaggle's **MIT** declaration on the Fake Job Posting Detection competition page. It is a platform/uploader statement and does not demonstrate authority over the underlying job-ad text. It is not accepted as sufficient rights clearance. The IIIT thesis calls its platform dataset proprietary and supplies no dataset license. The BBB article's stated classroom-copy permission is expressly for the article and third-party components; it is not a data license. The IEEE article's own publication rights likewise do not transfer rights in the source advertisements. EMSCAD's status remains **UNVERIFIED**, as recorded above.

No educational-use permission, commercial-use permission, redistribution permission, attribution condition, or dataset-specific license has been confirmed for any independent alternative in this review. Educational research use and redistribution of raw advertisements or derived artifacts must be evaluated separately. This is a research documentation assessment, not a legal opinion.

### 14.5 Recommendation

**Recommendation: PAUSE DATASET ACQUISITION.** No candidate currently satisfies the combined requirements of independence from EMSCAD, actual job-ad text, binary legitimate/fraud labels, identifiable original provenance, adequate scale, explicit underlying-data rights, and a reproducible approved acquisition route. Do not substitute the Kaggle competition merely because its page declares MIT. The IIIT proprietary dataset is the most promising research lead for task fit but cannot be used without written permission and an approved access route. Do not use the BBB complaint collection as a substitute for job ads.

The project may proceed with non-data-dependent design work, but training and acquisition should remain gated. Reconsider a candidate only after its original data owner/source, license scope, permitted academic use, artifact access procedure, and record-level provenance are documented.

### 14.6 Sources consulted for this review

1. Kaggle, [Fake Job Posting Detection competition data page](https://www.kaggle.com/competitions/fake-job-posting/data). Primary page for its stated 17,599 postings, visible feature/target descriptions, CSV names, file summary and MIT declaration. Underlying source rights and lineage are not established by the page.
2. Nidhi Goyal, [PhD thesis, Chapter 6, IIIT-Delhi institutional PDF](https://cdn.iiit.ac.in/cdn/precog.iiit.ac.in/pubs/phd_Thesis_Nidhi.pdf), Section 6.7.1 and Table 6.2. Primary research source for 70K/70K proprietary Indian recruitment-platform postings, expert annotation, reported word averages, and the statement that the dataset is proprietary.
3. Nidhi Goyal, Radhika Mamidi, Niharika Sachdeva, and Ponnurangam Kumaraguru, [“Warning: It’s a scam!! Towards understanding the Employment Scams using Knowledge Graphs”](https://cdn.iiit.ac.in/cdn/precog.iiit.ac.in/pubs/Warning_It%27s_a_scam_CODS-COMAD_2023.pdf), CODS-COMAD 2023. Primary research source for approximately 17K BBB employment-scam complaint narratives, their collection period and fields, and the article's own classroom-copy notice.
4. Akram et al., [“Online Recruitment Fraud (ORF) Detection Using Deep Learning Approaches,” IEEE Access (2024)](https://ieeexplore.ieee.org/document/10614582/). Research source for the EMSCAD + US + Pakistan composite, text-field combination, class construction, balancing/resampling, and stated limitations. It is not a dataset-rights grant.
5. Vidros et al., [EMSCAD original research paper](https://www.mdpi.com/1999-5903/9/1/6). Primary source for EMSCAD identity and reported data, used to assess the candidate's independence and lineage.
6. [Kaggle license disclaimer](https://www.kaggle.com/page/license-disclaimer). Platform-level context; it is not evidence that an uploader owns third-party dataset rights.

## 15. Independent collection feasibility — 18 November 2026

The collection strategy is documented in docs/dataset-collection-plan.md. No data has been collected, downloaded, or generated.

### Source and permissions summary

- **Potential legitimate class:** OPM's USAJOBS Public Data is the only reviewed source with explicit official reuse permission located in this research round. The API requires credentials, and each record's metadata must be checked for separately restricted content. OPM encourages source attribution, official links, retrieval dates, and a clear non-endorsement statement. Federal-only postings can create domain leakage and do not represent the whole recruitment market.
- **Employer career sites/Greenhouse:** documented public GET endpoints establish technical access for career-page integration; the reviewed terms do not grant blanket third-party ML training or redistribution rights. Obtain source-specific permission or do not collect.
- **FTC and FBI/IC3:** agency-authored public advice/alerts can be cited as context, subject to their policies. They are not a reusable actual-ad corpus. Complaint content and third-party exhibits do not automatically inherit agency-authored content rights. FTC Consumer Sentinel complaint-level data is law-enforcement restricted.
- **BBB Scam Tracker:** BBB terms restrict compiling or adapting site content for substantially similar services. It is excluded absent written permission and an approved route; user complaint narratives are allegations and are not the underlying advertisements.
- **Fraud class:** no rights-cleared, systematic source of actual fraudulent job ads was verified. Case-specific official evidence is useful for labels only when the exact ad is matched and its text may lawfully be used.

### Label and collection policy

Use the labels confirmed fraudulent, suspected fraudulent, verified legitimate, and unresolved/excluded during curation. Only confirmed fraud and verified legitimate examples may enter a binary training/evaluation set. Suspicious wording alone is not proof. Use two independent annotators, record agreement and adjudication, preserve evidence provenance, cluster duplicates before splitting, exclude source/evidence metadata from model features, redact PII, and version every authorized dataset snapshot. The full procedure, inclusion rules, ethics, privacy, release checklist, and uncertainties appear in the collection plan.

### Feasibility

The planning-only estimate is 200–400 examples for a pipeline pilot, around 1,000 (roughly 500 per class) as a minimum practical but weak classroom prototype, and 2,000–4,000 (roughly 1,000–2,000 per class) as a stronger initial research target. These are assumptions rather than published minimums or performance guarantees. The estimated dual-review burden is approximately 167–333 annotator-hours for 1,000 records, excluding permissions and adjudication. Given the 20 November 2026 deadline, a responsibly verified independent dataset is not feasible to curate in time.

### Current decision

**Dataset acquisition remains PAUSED.** The fastest potential route is written EMSCAD dataset-specific permission, but the grant and response timing are unknown. Independent collection is a longer-term option: USAJOBS can support a rights-cleared legitimate class, while fraud-class rights and exact-ad evidence remain unresolved. No scraping, downloads, contact, synthetic-example generation, or model training occurred in this review.

### Sources consulted

1. [OPM USAJOBS API Terms of Service](https://developer.usajobs.gov/guides/terms-of-service) and [Job APIs](https://developer.usajobs.gov/api-reference/job-apis).
2. Greenhouse [Job Board API documentation](https://docs.greenhouse.io/job-board.html) and [API overview](https://support.greenhouse.io/hc/en-us/articles/10568627186203-Greenhouse-API-overview).
3. FTC [Website Policy](https://www.ftc.gov/policy-notices/website-policy), [Consumer Sentinel Network](https://www.ftc.gov/enforcement/consumer-sentinel-network), and [2024 Data Book](https://www.ftc.gov/reports/consumer-sentinel-network-data-book-2024).
4. FBI IC3 [recruitment-site impersonation PSA](https://www.ic3.gov/PSA/2022/PSA220201).
5. BBB [Terms of Use](https://www.bbb.org/terms-of-use).
6. Goyal et al. [BBB employment-scam complaint study](https://cdn.iiit.ac.in/cdn/precog.iiit.ac.in/pubs/Warning_It%27s_a_scam_CODS-COMAD_2023.pdf).

## 16. Dataset selection and actual-file inspection — 18 November 2026

This is the latest project status and supersedes earlier statements in Sections 13–15 that no download had occurred and acquisition remained paused; those statements record the earlier review checkpoints.

### Current selection

**Selected:** GPLSI balanced English Fake Job Postings for the limited academic prototype. This is a practical task-specific distribution with actual job-ad text and binary labels. It is **not independent of EMSCAD**: the GPLSI card traces it to the Kaggle Fake Job Posting dataset, whose schema and data lineage are EMSCAD-related. The selection is based on public access, the GPLSI-published CC BY 4.0 declaration, and suitability for a small demonstration, not on a claim that the original EMSCAD rights issue has been resolved.

The GPLSI card states 1,730 rows and 865 per class, while its viewer lists 1,732 rows. The actual downloaded CSV contains **1,732 rows**, **866 legitimate (0)** and **866 fraudulent (1)**. The file-level measurements, missingness, duplicates, text lengths, and preprocessing plan are in [docs/data-exploration.md](data-exploration.md). Candidate evidence and alternatives are in [docs/dataset-selection-report.md](dataset-selection-report.md).

### Acquisition record

| Item | Recorded value |
|---|---|
| Source | [GPLSI Hugging Face dataset](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en) |
| Public file listing | [Repository files](https://huggingface.co/datasets/gplsi/fake_job_postings_balanced_en/tree/main) |
| File | data/raw/balanced.csv |
| Format / size | UTF-8 CSV / 4,343,033 bytes |
| Access date | 18 November 2026 |
| Authentication | Download succeeded without authentication; no access controls bypassed |
| Provider-declared license | CC BY 4.0, as stated on GPLSI's card |
| SHA-256 | 0DF4B46D0C5D1AC8272AAA10E480141D8E02F57196AE57DB6041BACB074792C4 |
| Original file modified? | No |
| Model trained? | No |

### Rights caveat

The GPLSI card declares CC BY 4.0 for its balanced distribution and cites the Kaggle “Real or Fake? Fake Job Posting Prediction” dataset, which it describes as CC0. These are published downstream/source-platform declarations; they do not independently establish that the uploader/publisher had authority over all underlying advertisement text. The original EMSCAD dataset-specific license remains **UNVERIFIED**. The academic prototype will attribute GPLSI and the cited source, will not redistribute the raw dataset or derived artifacts, and will not claim commercial rights unless separately verified. The paper's CC BY 4.0 article license is not being applied to the dataset.

### Current EDA status

The local CSV was inspected read-only. It has 18 columns, 1,732 rows, no missing labels or titles, and 54 exact normalized combined-text duplicate groups (244 rows; 190 repeats beyond one per group); those duplicate groups have no label conflicts. All details and the provider-versus-file count discrepancy are recorded in docs/data-exploration.md. The source is historical and balanced by selection; this file cannot establish real-world prevalence or current performance. No model, preprocessing output, or charts were created.

The raw dataset and future generated artifacts are excluded from version control by the project .gitignore. No dependencies were installed.
