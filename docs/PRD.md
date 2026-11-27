# OncoTwin — Product Requirements Document (PRD)

| | |
|---|---|
| **Product** | OncoTwin (working title) |
| **Version** | 0.1 (draft) |
| **Date** | 2026-11-27 |
| **Status** | Draft for clinical-advisor and stakeholder review |
| **Initial scope** | Breast cancer, MRI-centred |

> **Reading note.** Numeric targets in this document (accuracy, latency, timelines, adoption) are **proposed starting hypotheses**, not validated figures. They must be confirmed with clinical advisors and early data before being treated as commitments. Regulatory statements must be verified with qualified regulatory counsel.

---

## 1. Summary

OncoTwin is a clinical decision-support application that builds a **patient-specific digital twin of a breast cancer patient's disease** from MRI scans and clinical data. Physicians can view the tumour and surrounding anatomy in 3D, scrub backward through the real imaging history, and scrub forward through a **simulated, uncertainty-labelled projection** of how disease may respond to a chosen treatment path.

The first release focuses on one clinical decision: **assessing and anticipating response to neoadjuvant (pre-surgery) systemic therapy**, where serial MRI is already used and where earlier, more quantitative response information is valuable.

The product supports physicians. It does not make or replace clinical decisions.

## 2. Problem Statement

1. **Longitudinal imaging is hard to interpret.** Response assessment compares scans taken weeks apart, often by eye, across different sessions, sometimes across different scanners. Change is hard to quantify consistently.
2. **Information is fragmented.** Imaging, pathology, receptor status (ER/PR/HER2), genomics, labs and notes sit in separate systems. Tumour boards assemble them manually.
3. **Planning is largely static.** Surgeons and oncologists see snapshots, not a continuous picture of how disease has behaved and may behave under treatment.
4. **Response is learned late.** If a regimen is not working, clinicians may only be certain after several cycles. Earlier, quantified signals could support earlier adaptation.

## 3. Vision and Goals

**Vision:** every treating team can see a patient's disease as a continuous, quantified, 3D timeline, with transparent projections they can interrogate.

### 3.1 Product goals (v1)

| ID | Goal | Proposed success signal |
|---|---|---|
| G1 | Give clinicians an accurate, editable 3D view of tumour and relevant anatomy from breast MRI | Segmentation agreement with expert annotations meets pre-agreed thresholds on held-out multi-site data |
| G2 | Make change over time visible and measurable across all of a patient's scans | Consistent tumour volume/response metrics across timepoints; clinicians rate alignment as acceptable in the large majority of cases |
| G3 | Offer a clearly labelled, uncertainty-aware projection of response | Prediction discrimination (e.g. AUC for pathologic complete response) beats a clinical-features-only baseline on external validation |
| G4 | Consolidate imaging and clinical context in one view | Tumour-board prep time reduced in pilot sites (measured by time-and-motion study) |
| G5 | Establish a credible evidence and regulatory path | Retrospective validation complete; regulatory pathway documented before prospective study |

### 3.2 Non-goals (v1)

- Autonomous diagnosis or treatment selection.
- Population screening (e.g. mammography screening AI). That market is crowded and a different problem.
- Cancers other than breast. The architecture should allow extension, but no other cancer is in scope.
- Real-time monitoring from wearables or home devices.
- Patient-facing features (a patient view may be considered later).
- Drug discovery or trial simulation tooling (a possible later commercial track, see §14).
- Whole-body "digital twin of everything". v1 is an imaging-centred disease twin.

## 4. Users and Personas

| Persona | Role | What they need | How they use OncoTwin |
|---|---|---|---|
| **Radiologist (breast imaging)** | Reads MRI, reports response | Fast, trustworthy segmentation; consistent measurement across timepoints; ability to correct | Reviews and edits tumour masks, confirms alignment, signs off measurements |
| **Medical oncologist** | Chooses and adapts systemic therapy | Quantified response trend; early signal on whether a regimen is working | Views timeline, reviews projection and uncertainty, discusses at tumour board |
| **Breast surgeon** | Plans surgery after neoadjuvant therapy | Accurate 3D tumour extent and relation to nodes and structures | Inspects 3D model and residual disease estimate |
| **Tumour board coordinator** | Prepares multidisciplinary meetings | One consolidated view and exportable summary | Builds case view, exports summary |
| **Clinical researcher / trial team** (secondary) | Runs studies | Standardised imaging endpoints, cohort-level data | Uses de-identified exports and response metrics |
| **Hospital IT / security** (stakeholder) | Deploys and governs systems | Standards-based integration, auditability, security | Integrates with PACS/EHR, reviews controls |

## 5. Core Use Cases and User Stories

**UC1 — Build a patient's twin**
- As a radiologist, I want a patient's MRI studies ingested automatically so that I don't re-upload anything.
- As a radiologist, I want the tumour and key structures segmented automatically so that I can review rather than draw.
- As a radiologist, I want to correct a mask and have downstream measurements update so that results reflect my judgement.

**UC2 — Review history**
- As an oncologist, I want to slide through all prior scans aligned to one frame so that I can see how the tumour changed.
- As an oncologist, I want volume and response metrics plotted over time so that I can see trends rather than eyeball them.

**UC3 — Explore projection**
- As an oncologist, I want to see a projected response under the current regimen, clearly marked as simulated, with an uncertainty range, so that I can judge how much to rely on it.
- As an oncologist, I want to see which inputs drove the projection so that I can sanity-check it.

**UC4 — Plan surgery**
- As a surgeon, I want a 3D view of residual tumour with surrounding anatomy so that I can plan the approach.

**UC5 — Tumour board**
- As a coordinator, I want to assemble imaging, pathology and treatment history on one screen and export a summary so that the meeting starts with shared context.

**UC6 — Ask questions of the record**
- As a clinician, I want to ask plain-language questions about a patient's record and get answers that cite their source documents so that I can verify them.

## 6. Scope and Release Plan

| Release | Scope | Audience |
|---|---|---|
| **R0 — Research prototype** | Viewer, segmentation, scan alignment on public datasets; no patient data; no clinical use | Internal, clinical advisors |
| **R1 — Retrospective pilot** | Ingest real (de-identified) site data; edit tools; response metrics; baseline prediction; research use only | 1–2 partner hospitals |
| **R2 — Multimodal v1** | Add pathology, genomics, labs, notes; copilot; tumour board export; improved hybrid prediction | Partner hospitals, research use |
| **R3 — Prospective study** | Locked model versions, quality-system controls, prospective evaluation | Partner hospitals under ethics approval |
| **R4 — Regulated release** | Cleared/approved device in target markets | Commercial customers |

## 7. Functional Requirements

Priority: **P0** = required for the release stated; **P1** = important; **P2** = later.

### 7.1 Data ingestion and management

| ID | Requirement | Priority | Release |
|---|---|---|---|
| FR-101 | Receive imaging via DICOM / DICOMweb from PACS or manual import | P0 | R1 |
| FR-102 | Ingest clinical records via FHIR (and file import where FHIR is unavailable) | P0 | R2 |
| FR-103 | Automatically de-identify or pseudonymise data per configured policy before AI processing | P0 | R1 |
| FR-104 | Validate MRI studies (required sequences present, orientation, series completeness) and flag unusable studies | P0 | R1 |
| FR-105 | Link all data to a single patient timeline (scans, treatments, labs, pathology, notes) | P0 | R2 |
| FR-106 | Import pathology, receptor status (ER/PR/HER2), genomic summaries and lab results | P1 | R2 |
| FR-107 | Parse free-text reports into structured fields, with source links and clinician confirmation | P1 | R2 |
| FR-108 | Full audit log of data access and changes | P0 | R1 |

### 7.2 Imaging analysis

| ID | Requirement | Priority | Release |
|---|---|---|---|
| FR-201 | Automatically segment tumour, fibroglandular tissue and axillary nodes on breast MRI | P0 | R1 |
| FR-202 | Compute tumour volume and standard response metrics (e.g. functional tumour volume, longest diameter) | P0 | R1 |
| FR-203 | Register all of a patient's scans into a common reference frame | P0 | R1 |
| FR-204 | Clinician can review, edit and approve segmentations; edits are versioned and attributed | P0 | R1 |
| FR-205 | Show quality / confidence indicators for each automated result | P0 | R1 |
| FR-206 | Extract radiomic features for use by prediction models | P1 | R1 |
| FR-207 | Support additional sequences (diffusion) as inputs | P1 | R2 |
| FR-208 | Lesion detection assistance on new studies | P2 | R4+ |

### 7.3 Digital twin timeline and projection

| ID | Requirement | Priority | Release |
|---|---|---|---|
| FR-301 | Maintain a versioned patient-timeline model including imaging and clinical events | P0 | R1 |
| FR-302 | Interpolated view between real scans, visibly distinguished from acquired data | P0 | R1 |
| FR-303 | Projection of response under the current regimen with calibrated uncertainty | P0 | R1 (baseline) |
| FR-304 | Every projection is labelled "simulated", shows the model version, the inputs used and the uncertainty band | P0 | R1 |
| FR-305 | Compare projected vs. observed response as new scans arrive; surface divergence | P1 | R2 |
| FR-306 | "What-if" scenarios across candidate regimens | P1 | R2 |
| FR-307 | Hybrid mechanistic + ML projection | P1 | R2 |
| FR-308 | Projection withheld or flagged when inputs are out of the model's validated range | P0 | R1 |

### 7.4 Clinician interface

| ID | Requirement | Priority | Release |
|---|---|---|---|
| FR-401 | Interactive 3D view of tumour and anatomy with standard slice views | P0 | R0 |
| FR-402 | Timeline slider across past (real), present, and future (simulated) with clear visual distinction | P0 | R0 |
| FR-403 | Side-by-side comparison of any two timepoints | P0 | R1 |
| FR-404 | Measurement tools and metric charts over time | P0 | R1 |
| FR-405 | Clinical context panel (pathology, receptors, treatments, labs) | P1 | R2 |
| FR-406 | Plain-language assistant that answers questions with citations to source records | P1 | R2 |
| FR-407 | Tumour board mode and exportable case summary (PDF) | P1 | R2 |
| FR-408 | Role-based views (radiology, oncology, surgery) | P2 | R3 |

### 7.5 Platform, security and administration

| ID | Requirement | Priority | Release |
|---|---|---|---|
| FR-501 | Single sign-on and role-based access control | P0 | R1 |
| FR-502 | Per-site tenancy and data isolation | P0 | R1 |
| FR-503 | Encryption in transit and at rest | P0 | R1 |
| FR-504 | Configurable data retention and deletion | P0 | R1 |
| FR-505 | Model and software version recorded on every output | P0 | R1 |
| FR-506 | Administrator console for users, sites and data policies | P1 | R2 |
| FR-507 | Consent status tracked per patient where required | P1 | R2 |

## 8. Safety and Trust Requirements

These are product requirements, not optional polish.

| ID | Requirement |
|---|---|
| SR-1 | Predicted data is never presented in the same visual style as acquired data. Simulated content carries a persistent label. |
| SR-2 | Every projection shows uncertainty; a point estimate alone is never displayed. |
| SR-3 | The product does not recommend a specific treatment; it shows projected outcomes under options chosen by the clinician. |
| SR-4 | Out-of-distribution inputs (unusual scanner, sequence, anatomy) trigger a visible warning or suppress the projection. |
| SR-5 | Clinician can always inspect and override automated segmentation and alignment. |
| SR-6 | The assistant must cite sources for factual claims about the patient and must say when information is not found; it must not give unsupported clinical advice. |
| SR-7 | Known limitations and validated populations are visible in the product ("intended use" screen). |
| SR-8 | All clinically relevant outputs are reproducible from stored inputs and recorded software/model versions. |

## 9. Non-Functional Requirements (proposed)

| Area | Requirement |
|---|---|
| **Performance** | Automated segmentation + alignment for a new study completes in ≤ 15 minutes (proposed); viewer interactions render at interactive frame rates on standard clinical workstations |
| **Availability** | ≥ 99.5% for clinical hours in pilot; graceful degradation to plain image viewing if AI services are down |
| **Accuracy** | Targets set with clinical advisors before R1; reported with confidence intervals per site and per scanner |
| **Security** | Role-based access, encryption, audit logging, vulnerability management, penetration testing before pilots |
| **Privacy** | Data minimisation; de-identification by default; compliance with applicable laws (see §12) |
| **Interoperability** | DICOM/DICOMweb and HL7 FHIR as primary interfaces |
| **Scalability** | Support at least several hundred patients per site in pilots, scaling horizontally via job queue |
| **Maintainability** | Versioned models and software; reproducible builds; documented release process |
| **Accessibility** | Keyboard-operable controls, readable contrast, colour choices that do not depend on colour alone to separate real from simulated data |

## 10. Data Requirements

| Need | Source | Notes |
|---|---|---|
| Algorithm development | Public breast MRI collections (e.g. Duke-Breast-Cancer-MRI and I-SPY via The Cancer Imaging Archive) | Check each dataset's licence and terms before use |
| Local validation | Partner hospital retrospective data | Requires ethics approval and data-sharing agreement |
| Outcomes | Pathologic response, residual cancer burden, recurrence where available | Quality and completeness vary by site |
| Annotation | Expert radiologist segmentations and corrections | Budget clinician time explicitly |

Principles: de-identify at the earliest point; keep raw data inside the site's boundary where possible; record data provenance; evaluate across scanners, field strengths and populations.

## 11. Success Metrics

| Category | Metric (proposed) |
|---|---|
| Segmentation quality | Overlap with expert annotation (Dice), volume agreement, per-site breakdown |
| Alignment quality | Landmark/overlap error across timepoints; clinician acceptability rating |
| Prediction quality | Discrimination and calibration for the chosen endpoint vs. clinical baseline; external validation |
| Usability | Time to review a case; edits per case; System Usability Scale score |
| Clinical utility | Proportion of cases where clinicians report the view changed or confirmed a decision (pilot survey) |
| Adoption | Active clinicians per site, cases per week, repeat usage |
| Safety | Count and severity of reported issues; rate of suppressed/flagged projections |

## 12. Regulatory, Legal and Ethical Considerations

*(Starting points only. Confirm with counsel and regulators.)*

- **Medical device classification.** Software used to inform clinical management is likely to be regulated as software as a medical device in many jurisdictions. Expect the pathway to depend on intended use and claims.
  - **India:** Medical Devices Rules, 2017 (CDSCO).
  - **US:** FDA premarket pathway for clinical decision-support / image-analysis software.
  - **EU:** CE marking under the Medical Device Regulation.
- **Quality and lifecycle standards** commonly applied: ISO 13485, IEC 62304, ISO 14971, IEC 62366-1.
- **Privacy:** India's Digital Personal Data Protection Act 2023; HIPAA (US) and GDPR (EU) where applicable. Health-data national initiatives may influence integration choices.
- **Ethics:** institutional review board / ethics committee approval for any study using patient data; informed consent or approved waiver; data-sharing agreements.
- **Intended use statement:** decision *support* for qualified clinicians, not autonomous decision-making. Claims must stay within validated evidence.
- **AI governance:** document training data, known limits, bias analysis across subgroups, and change-control for model updates.

## 13. Risks and Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Prediction not accurate enough to change decisions | Core value proposition fails | Stage the product: deliver value from segmentation, alignment and metrics first; treat prediction as a validated add-on; honest benchmarks vs. baseline |
| Models fail on a new hospital's scanners | Poor accuracy, loss of trust | Multi-site validation; harmonisation; drift monitoring; OOD flags |
| Clinicians over-trust simulated output | Patient harm | Safety requirements SR-1 to SR-4; training; visible uncertainty |
| Data access delays | Schedule slips | Start with public data; secure a clinical partner and agreements in the first weeks |
| Regulatory burden underestimated | Cost and delay | Engage a regulatory specialist early; build to quality-system standards from the start |
| Privacy or security incident | Legal and reputational harm | De-identification by default, audit logging, security reviews, least-privilege access |
| Annotation cost | Budget overrun | Active learning, edit-in-the-loop tooling, prioritise high-value cases |
| Competition from large vendors | Market pressure | Narrow wedge (neoadjuvant response); partner or integrate rather than replace PACS |
| LLM copilot produces unsupported statements | Safety and trust | Retrieval-grounded answers with citations; refusal when evidence is missing; scope limits |

## 14. Business Considerations (brief)

- **Likely first revenue:** research and pharma-trial imaging services (response measurement, stratification), then hospital subscriptions or per-case licences.
- **Go-to-market:** begin with academic cancer centres as design partners; generate publications and validation evidence.
- **Pricing:** to be determined; expect lower price points in India and higher in the US/EU/Gulf.
- **Partnership route:** integrate with, license to, or be acquired by large imaging vendors.

## 15. Assumptions and Dependencies

**Assumptions**
- A clinical partner (breast radiologist or oncologist) is available as an advisor from the start.
- Enough retrospective longitudinal MRI with outcomes can be obtained from at least one site for R1.
- Public datasets are sufficient for R0 and early model development.

**Dependencies**
- Ethics approval and data-sharing agreements.
- GPU compute for training and inference.
- Hospital IT cooperation for PACS/EHR integration.

## 16. Indicative Timeline (to be re-planned with real team size)

| Phase | Indicative window | Outcome |
|---|---|---|
| Foundations | Weeks 0–6 | Clinical partner, ethics path, one target decision defined |
| R0 prototype | Months 2–4 | 3D viewer, segmentation, alignment on public data |
| R1 pilot | Months 4–8 | Response metrics and baseline prediction on partner data |
| R2 multimodal | Months 8–12 | Pathology/genomics/notes, copilot, retrospective validation |
| R3 prospective | Year 2 | Prospective study, regulatory filing |

## 17. Open Questions

1. Which single clinical decision and endpoint do we target first (e.g. pathologic complete response after neoadjuvant therapy)?
2. Which partner site(s), and what data and annotation capacity do they offer?
3. What accuracy and calibration thresholds will clinicians require before the projection is useful?
4. Which regulatory market comes first (India, US, EU), and what claims fit that market?
5. Is the first commercial customer a hospital or a pharma/trial sponsor?
6. What is the deployment preference: on-premise, private cloud or hosted?
7. Should a patient-facing view be in scope for any release?

## 18. Glossary

| Term | Meaning |
|---|---|
| **Digital twin** | A patient-specific computational model, updated with that patient's data, used to visualise and simulate disease |
| **DCE-MRI** | Dynamic contrast-enhanced MRI, a standard breast MRI technique |
| **Neoadjuvant therapy** | Treatment given before surgery to shrink tumours |
| **pCR** | Pathologic complete response: no invasive cancer found at surgery |
| **RCB** | Residual cancer burden: a measure of remaining disease after neoadjuvant therapy |
| **FTV** | Functional tumour volume: an MRI-derived measure of enhancing tumour volume |
| **Segmentation** | Outlining structures (e.g. tumour) in an image |
| **Registration** | Aligning images from different times into a common frame |
| **DICOM / DICOMweb** | Standards for medical images and web access to them |
| **FHIR** | Standard for exchanging health records |
| **SaMD** | Software as a medical device |