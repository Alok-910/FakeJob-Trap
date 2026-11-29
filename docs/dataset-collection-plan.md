# FAKE JOB TRAP — Dataset Collection Plan

**Status:** Research/planning only; no collection, scraping, downloading, contact, or annotation occurred.
**Prepared:** 18 November 2026
**Submission deadline:** 20 November 2026
**Decision:** Do not begin independent collection until source rights, permissions, and faculty ethics/data-handling requirements are approved.

## 1. Purpose

This plan proposes how to build an independently sourced corpus of actual job advertisements labelled legitimate or fraudulent. It prioritizes rights, reproducibility, defensible labels, privacy, and a clear distinction between confirmed fraud and allegations. It does not authorize scraping or copying. Public visibility, an unauthenticated endpoint, an official warning, or an academic purpose is not by itself permission to collect and reuse third-party ad text.

The target is job-ad text classification. Scam complaints, recruiter chats, consumer advice, and fraud statistics are different data types and must not be treated as advertisements.

## 2. Source-by-source permissions review

| Source | Owner and available data | Access/terms finding | Permission and attribution finding | Proposed use |
|---|---|---|---|---|
| **USAJOBS public Job APIs** | U.S. Office of Personnel Management (OPM); federal job announcements, historic announcements, announcement text, and reference data. | OPM requires API registration/key. Its Terms of Service expressly allow Public Data to be copied, stored, reformatted, adapted, analysed, published, redistributed, and used for lawful commercial or noncommercial purposes. It prohibits bypassing authentication/rate limits; separately restricted fields/content are excluded. | Academic/noncommercial analysis is within the stated permitted use, subject to the terms and item-level restrictions. OPM encourages source attribution, an official link, retrieval date, and a non-endorsement statement. No credentials were requested and no API calls were made. | Best verified source for **legitimate** examples. Federal-specific writing may create source/domain leakage and weak private-sector representativeness. |
| **Employer career sites / Greenhouse Job Board API** | Each employer controls or owns its ads; Greenhouse provides public GET endpoints for customer job boards. | Greenhouse documents unauthenticated GET access and an API designed to help customers build career pages. The reviewed API docs do not grant blanket third-party rights to collect, train on, cache, or redistribute employers' text. Each employer may have separate terms. | **Permission unresolved.** Public endpoint availability is not a general content license. Do not scrape, bulk-query, cache, or train on ads unless applicable terms clearly permit this project or the employer grants written permission. Attribution alone is insufficient. | Potential positive class only after item/source-specific reuse permission is documented. |
| **FTC public guidance, alerts, and enforcement releases** | FTC-authored government material; individual complaint content and third-party exhibits may have other owners. | FTC's website policy says most FTC-produced material is U.S. government work in the public domain and requests attribution where feasible. Its policy warns that third-party material may remain protected. Consumer Sentinel complaint-level records are restricted to law-enforcement members; public materials are advice, enforcement documents, or aggregate reports, not a released ad-text corpus. | FTC-authored guidance can be cited/reused under its policy. That does not grant rights to user-submitted complaint text or exhibits. A warning can corroborate a case, but is not itself proof that a specific ad is fraudulent. | Evidence/context; only use an exact ad if source, identity match, and rights for that excerpt are documented. |
| **FBI IC3 alerts / official notices** | FBI/IC3-authored advisories describe recruitment impersonation and fraud patterns. | The reviewed IC3 alert is public guidance and provides no systematic corpus/API of actual job ads. Federal authorship of an alert does not automatically cover quoted third-party text or exhibits. | Attribute agency-authored material; investigate third-party excerpts separately. No blanket training-data permission for submitted ads was found. | Corroborating evidence and case leads, not a bulk data source. |
| **BBB Scam Tracker / complaints** | BBB and its users; complaint narratives are user-submitted reports. | BBB Terms of Use prohibit using site material to compile data for substantially similar functionality and prohibit adapting/distributing material. FTC says Consumer Sentinel reports are law-enforcement-only; public visibility does not supersede BBB or submitter terms. | No academic exception or permission for this project was found. Complaints are allegations and may not reproduce the original ad. | Exclude unless BBB provides written permission and an approved data-sharing route. Do not scrape. |
| **Consented user submissions** | Submitter supplies an ad they received; copyright or other rights may still belong to employer, recruiter, platform, or another party. | No intake process exists. A submitter's possession or consent alone may not establish authority to license the underlying ad. | Would require informed, documented consent for research, model training, retention, quotation/publication, and withdrawal terms, plus rights review of the ad itself. No permission is currently in place. | Possible small supplement after approvals; not dependable for deadline-scale data. |

### Permission interpretation

- **USAJOBS is the clearest positive-class source:** OPM's own terms provide explicit downstream reuse rights for defined Public Data, but the API requires registration and each record's metadata must be checked for third-party restrictions. Use official endpoints, observe limits, preserve source URL/date, and avoid implying government endorsement.
- **Greenhouse is not cleared for this use:** its documentation establishes technical public GET access and a customer career-site purpose, not blanket third-party machine-learning reuse. The same rule applies to other employer sites and job boards: assess each source's terms and rights before collecting.
- **FTC/IC3 material is not the same as complaint data:** agency-authored educational material is generally reusable under its policies, but complaint-level data and third-party exhibits have distinct access and rights. FTC describes Sentinel reports as available to law-enforcement members and its published statistics as based on unverified reports.
- **BBB is a no-go under the terms reviewed:** do not compile or scrape its reports for this classifier without a written permission path.

## 3. Label quality and evidence rules

Use four states; do not force uncertainty into a binary label:

1. **Confirmed fraudulent:** the exact ad, or a demonstrably matching copy, is connected to strong case-specific evidence such as an enforcement/court outcome, explicit employer confirmation of impersonation, or an authorized platform finding. Record whether an outcome is final, an allegation, or a settlement without admission.
2. **Suspected fraudulent:** credible warning or report exists, but the exact ad is not conclusively verified. Keep it out of primary binary training and test sets.
3. **Verified legitimate:** captured from an authorized source and matched to the employer's official career page, requisition, and employer identity at capture time. This is a time-bounded verification, not a guarantee against later compromise.
4. **Unresolved/excluded:** conflicting or insufficient evidence, uncertain source, broken provenance, or unresolved rights. Do not map it to either class.

Suspicious words, high salary, remote work, poor grammar, missing logos, or requests for information are review indicators, not ground truth. Do not label fraud based solely on lexical cues.

### Annotation protocol

- Publish a label handbook and evidence rubric before annotation.
- Two annotators independently review each candidate, without model predictions or access to the other's initial label.
- Record per-class agreement, confusion counts, and Cohen's kappa (or suitable multi-class statistic); adjudicate disagreements with a third reviewer.
- Preserve evidence type/rationale and provenance: source owner, URL, retrieval date, ad/requisition identifier, capture method, evidence URL/type, annotators and adjudication.
- Only **confirmed fraudulent** and **verified legitimate** items enter the primary binary set. Keep suspected/unresolved counts documented but out of supervised splits.
- Retain a text hash/source identifier where permitted. Detect exact and near-duplicate reposts and templates; keep each duplicate cluster in one split.
- Exclude source IDs, URLs, labels, evidence text, collection flags, and platform-specific metadata from model inputs. Check for regulator-warning boilerplate or other label leakage.
- Prefer source-grouped and time-aware evaluation if the sample supports it; a random split can leak reposts and templates.

## 4. Ethical collection workflow

1. Get supervisor approval and determine whether university ethics review/data-management approval is required.
2. Create a source register containing owner, terms URL/version/access date, authorized access method, training/retention/publication rights, attribution, rate limits, expiration, and third-party-rights caveats. If unclear, stop; do not collect.
3. For legitimate posts, use USAJOBS only after API credentials and project use are approved under OPM's terms. Obtain explicit employer/source permission before using other job ads.
4. No open, reusable systematic source of actual fraudulent job ads was verified in this review. Include fraud examples only from a rights-cleared official publication/provider or a consented submission with evidence tied to that exact ad.
5. Do not collect resumes, applicant profiles/messages, victim identity, email/phone, bank/payment data, or unrelated personal information. Redact accidental PII and record the action.
6. Restrict access to project members, encrypt storage/backups where supported, set retention/deletion dates, keep raw source copy separate from redacted analysis data, and never commit raw ads to public Git or unapproved cloud storage.
7. Publish aggregate results/methods and only permitted artifacts. Do not publish raw ads, screenshots, examples, or weights if the source terms or consent do not permit it. Small datasets may also be memorized by model weights.
8. Version every authorized snapshot with version/date, sources, terms state, schema, label-guide version, change log, and checksum. Never silently overwrite source content or labels.

## 5. Inclusion and exclusion criteria

**Include only when all conditions hold:** it is an actual ad; exact text use for academic training/evaluation is permitted; original source, URL and retrieval date are recorded; label meets the evidence criteria; and no unresolved identity, rights, or sensitive-data issue remains.

**Exclude or quarantine:** material obtained by bypassing access controls or violating terms; complaints mistaken for ads; suspicious-only examples; synthetic/generated text; unresolved labels; duplicate copies across splits; ads with unclear reuse rights; and records containing unredacted sensitive personal data.

## 6. Feasibility and sample-size estimates

No reviewed source establishes a universal minimum sample size for a BiLSTM. The counts below are **planning assumptions**, not evidence-based guarantees, power calculations, or performance claims.

| Stage | Proposed usable count | Class target | Meaning |
|---|---:|---:|---|
| Pipeline pilot | 200–400 | 100–200 per class, only where evidence supports it | Tests the collection/annotation process; weak basis for generalization, with high BiLSTM overfit risk. |
| Minimum practical classroom prototype | About 1,000 | About 500 confirmed fraud + 500 verified legitimate | May support a small BiLSTM demonstration and qualified evaluation; still limited in source and tactic coverage. |
| Recommended initial research corpus | 2,000–4,000 | About 1,000–2,000 per class, plus a source/grouped holdout | More room for source diversity and held-out testing; evidence quality remains more important than count. |

Balancing is a training design choice, not real-world prevalence. A balanced corpus does not support calibrated real-world risk probabilities without prevalence and calibration evidence. Do not weaken labels to force a class ratio.

**Effort estimate (assumption):** 5–10 minutes per item for one person's provenance, evidence, and label review; two independent reviews mean about 10–20 annotator-minutes per item before adjudication. That is approximately 167–333 annotator-hours for 1,000 items and 333–667 hours for 2,000, excluding source permission, duplicate work, redaction, and adjudication. API retrieval can reduce copying effort but not rights review or evidence adjudication. These are rough planning estimates, not measured rates.

With the 20 November 2026 deadline, a responsibly permissioned and double-annotated 1,000–4,000 item dataset is not feasible. Even a 200–400 item pilot needs rights review, a valid fraud source, annotation and split checks. A small model that runs on fewer examples can only be presented as a pipeline demonstration, not a dependable detector or generalization result.

## 7. Strategy comparison and deadline recommendation

| Strategy | Current position | Effort / deadline fit |
|---|---|---|
| A. Written IIIT-Delhi permission | Thesis documents 70K/70K proprietary postings and expert annotation, but no public license/access route; platform identity and terms remain undisclosed. | Potentially useful longer-term, but approval/access timing unknown; not dependable by deadline. |
| B. EMSCAD dataset-specific permission | Best-known task fit, but original rights remain unresolved. Written terms must separately cover academic acquisition, model training, artifacts, quotations and redistribution. | **Most practical immediate rights-resolution path** if the provider responds quickly; response is not assured. Do not acquire before written confirmation. No contact is made by this plan. |
| C. Independently collect | USAJOBS positive class has explicit terms, but no equivalent rights-cleared source of actual fraudulent postings was found. Manual evidence and dual annotation create substantial effort. | Not feasible as a sound training corpus by deadline. A longer-term approved project only. |
| D. Find a different licensed dataset | Previous review found no candidate with verified independence, ad text, binary labels, underlying rights and reproducible access. | Continue only if primary source and scope of license are directly verified; no current pick. |

**Recommendation:** prioritize Path B as the fastest possible rights-resolution route, through a faculty-authorized process. If written permission is not obtained by the deadline, do not train or claim validation on EMSCAD or an unverified alternative. Present the rights limitation and, if course expectations permit, demonstrate only non-data-dependent architecture/UI workflow without fabricated or synthetic predictions. Keep independent collection as a post-deadline research option; fraud-class permission and provenance are its critical blocker.

## 8. Dataset card/release checklist

Before acquisition, document source owner, terms/license and version, allowed purposes, exact retrieval steps/date, version/checksum, schema and class definitions, sampling frame, per-source and per-class counts, language/date/geography, missingness/duplicates, evidence/annotation handbook, inter-annotator agreement, adjudications, exclusions, privacy redaction, access controls, retention, permitted release artifacts, known bias, and changes across versions. Do not publish raw data absent explicit rights.

## 9. Sources consulted

1. OPM, [USAJOBS API Terms of Service](https://developer.usajobs.gov/guides/terms-of-service) — Public Data scope, reuse rights, constraints and attribution recommendation.
2. OPM, [USAJOBS Job APIs](https://developer.usajobs.gov/api-reference/job-apis) — endpoints, API key requirement and pagination.
3. Greenhouse, [Job Board API documentation](https://docs.greenhouse.io/job-board.html) and [API overview](https://support.greenhouse.io/hc/en-us/articles/10568627186203-Greenhouse-API-overview) — public GET access and stated customer career-site purpose; no blanket third-party ML reuse grant found.
4. FTC, [Website Policy](https://www.ftc.gov/policy-notices/website-policy) — federal-authored material and third-party content distinction.
5. FTC, [Consumer Sentinel Network](https://www.ftc.gov/enforcement/consumer-sentinel-network) and [2024 Data Book](https://www.ftc.gov/reports/consumer-sentinel-network-data-book-2024) — complaint-level access restrictions and nature of published statistics.
6. FBI IC3, [recruitment-site impersonation PSA](https://www.ic3.gov/PSA/2022/PSA220201) — public official scam guidance; not a data release.
7. BBB, [Terms of Use](https://www.bbb.org/terms-of-use) — restrictions on compiling/adapting BBB site material.
8. Goyal et al., [BBB employment-scam complaint study](https://cdn.iiit.ac.in/cdn/precog.iiit.ac.in/pubs/Warning_It%27s_a_scam_CODS-COMAD_2023.pdf) — distinguishes complaint narratives from advertisements.
9. Vidros et al., [EMSCAD original research paper](https://www.mdpi.com/1999-5903/9/1/6) — existing dataset context; underlying dataset rights remain unresolved.

## 10. Current gate

No source is approved for collecting a complete binary job-ad corpus. USAJOBS is a verified potential legitimate class source under OPM's terms after API registration, subject to item-level restrictions. The actual fraudulent-ad class and its reuse rights remain unresolved. No API calls, scraping, downloads, contact, synthetic examples, or model training occurred. Dataset acquisition and model training remain paused.
