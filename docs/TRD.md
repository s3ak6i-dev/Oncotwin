# OncoTwin — Technical Requirements Document (TRD)

| | |
|---|---|
| **Product** | OncoTwin (working title) |
| **Version** | 0.1 (draft) |
| **Date** | 2026-11-27 |
| **Companion** | [PRD.md](PRD.md) (requirement IDs FR-xxx, SR-x refer to it) |
| **Status** | Draft for architecture review |

> **Reading note.** Technology choices below are **starting recommendations** with alternatives, not final commitments. Performance numbers are proposed targets to be validated by benchmarks. Check licences of every dataset, library and pretrained model before use in a commercial product.

---

## 1. Purpose and Scope

This document defines how OncoTwin v1 is built: architecture, components, data models, interfaces, ML approach, infrastructure, security, quality and delivery. It translates the PRD into engineering requirements and records the main architectural decisions.

**In scope:** ingestion, segmentation, longitudinal alignment, patient timeline, projection, clinician UI, assistant, platform, security, MLOps, quality system hooks.
**Out of scope (v1):** other cancers, mammography screening AI, patient-facing app, wearables.

## 2. Architectural Principles

1. **Standards first.** DICOM/DICOMweb for images, FHIR for records. Avoid proprietary formats at the edges.
2. **Real and simulated data are different types** end to end (storage, API, UI), never merged silently (SR-1).
3. **Everything is versioned and reproducible.** Every output records input hashes, software version and model version (SR-8).
4. **Human in the loop.** Every automated result is reviewable and editable; edits are first-class data.
5. **Degrade gracefully.** If AI services fail, the viewer still shows images.
6. **Data stays close to the site.** Support deployment inside the hospital boundary; minimise data movement.
7. **Build for a quality system from day one** (traceability from requirement to test), so regulated release is not a rewrite.
8. **Modular models.** Segmentation, alignment and prediction are separate, independently versioned and testable services.

## 3. System Context

```mermaid
flowchart LR
  PACS[Hospital PACS / Modalities] -- DICOM / DICOMweb --> GW
  EHR[EHR / LIS / Pathology] -- FHIR / HL7 / files --> GW
  subgraph OncoTwin
    GW[Ingestion Gateway] --> DEID[De-identification]
    DEID --> STORE[(Image store + Metadata DB)]
    STORE --> ORCH[Workflow Orchestrator]
    ORCH --> SEG[Segmentation Service]
    ORCH --> REG[Registration Service]
    ORCH --> PRED[Projection Service]
    SEG --> TWIN[(Twin / Timeline Store)]
    REG --> TWIN
    PRED --> TWIN
    TWIN --> API[Application API]
    RAG[Retrieval + Assistant] --> API
    API --> UI[Web Client: 3D viewer + timeline]
  end
  IDP[Identity Provider / SSO] --> API
  UI --> CLIN((Clinician))
```

## 4. Logical Architecture

| Layer | Component | Responsibility | Satisfies |
|---|---|---|---|
| Edge | **Ingestion Gateway** | Receives DICOM (C-STORE / STOW-RS) and FHIR/HL7/file feeds; validates, queues | FR-101, FR-102 |
| Edge | **De-identification service** | Applies DICOM de-identification profile and pseudonymisation; key vault holds linkage | FR-103 |
| Data | **Image store** | DICOM objects and derived artefacts (masks, transforms, meshes) | FR-101 |
| Data | **Metadata DB (PostgreSQL)** | Patients (pseudonymous), studies, series, events, results, audit | FR-105, FR-301, FR-108 |
| Data | **Object storage (S3-compatible)** | Large binary artefacts, model weights, exports | FR-201, FR-203 |
| Compute | **Workflow orchestrator** | Runs pipelines as DAGs with retries, provenance | FR-104, FR-201–203 |
| Compute | **Study QC service** | Sequence/orientation/completeness checks | FR-104 |
| Compute | **Segmentation service** | Tumour, tissue, node segmentation; metrics | FR-201, FR-202, FR-205 |
| Compute | **Registration service** | Cross-timepoint alignment, interpolation fields | FR-203, FR-302 |
| Compute | **Feature service** | Radiomics and clinical feature assembly | FR-206 |
| Compute | **Projection service** | Response projection with uncertainty, OOD checks | FR-303, FR-304, FR-308 |
| App | **Application API** | AuthZ, twin queries, edit commands, exports | FR-4xx, FR-5xx |
| App | **Assistant service** | Retrieval-grounded Q&A with citations | FR-406, SR-6 |
| App | **Web client** | 3D viewer, timeline, compare, board mode | FR-401–407 |
| Platform | **IAM, audit, secrets, observability, model registry** | Cross-cutting | FR-501–505 |

## 5. Technology Selection

| Concern | Recommended | Alternatives | Rationale |
|---|---|---|---|
| Image archive / DICOMweb | Orthanc or dcm4chee | Cloud DICOM stores | Open, standards-based, deployable on-prem |
| Metadata DB | PostgreSQL | — | Mature, JSONB for event payloads, strong auditing options |
| Object storage | S3-compatible (MinIO on-prem; cloud S3 equivalents) | — | Portable across deployments |
| Orchestration | Argo Workflows or Prefect (Kubernetes-native preferred) | Airflow, Temporal | DAG runs, retries, per-step provenance |
| Compute platform | Kubernetes with GPU node pools | Slurm for research cluster | Autoscaling, isolation |
| Segmentation | nnU-Net baseline within MONAI tooling | Foundation-model fine-tuning later | Strong, reproducible baseline |
| Registration | SimpleITK / ANTs (classical deformable) | Learned registration (e.g. VoxelMorph-style) after validation | Predictable and explainable first |
| Inference serving | MONAI Deploy or Triton Inference Server (batch-oriented) | TorchServe | GPU batching, versioned endpoints |
| Prediction | Gradient-boosted / regularised models on radiomics + clinical features; later hybrid mechanistic + ML | Deep multimodal models | Data-efficient with small cohorts |
| Uncertainty | Ensembles + conformal calibration | Bayesian approximations | Practical, auditable |
| Viewer | OHIF + Cornerstone3D (2D/MPR); VTK.js for 3D surfaces/volumes | 3D Slicer for internal research | Web-native, extensible, DICOM-aware |
| Frontend | TypeScript + React | — | Aligns with OHIF ecosystem |
| Backend API | Python (FastAPI) for ML-adjacent services; Go or Python for gateway | Node.js | Shared language with ML code |
| Messaging | NATS or RabbitMQ | Kafka | Simple job and event passing |
| Assistant | Retrieval-augmented generation over patient record; model via private endpoint | Self-hosted open model | Keeps PHI inside boundary (decision pending, see ADR-10) |
| Vector / search | PostgreSQL with pgvector or OpenSearch | Dedicated vector DB | Fewer moving parts |
| ML ops | MLflow (tracking, registry) + DVC or lakeFS (data versions) | Weights & Biases | Reproducibility, lineage |
| IaC / CI-CD | Terraform + GitHub Actions/GitLab CI + Helm | — | Reproducible environments |
| Observability | OpenTelemetry, Prometheus, Grafana, Loki | — | Standard stack |

## 6. Data Architecture

### 6.1 Core entities

```
Patient(pseudo_id, site_id, birth_year, sex, consent_status)
Study(study_uid, patient_id, modality, acquired_at, scanner_meta, qc_status)
Series(series_uid, study_uid, sequence_type, phase, voxel_spacing)
ClinicalEvent(id, patient_id, type, occurred_at, payload_json, source_ref)
   types: diagnosis, receptor_status, pathology, treatment_start, treatment_cycle,
          lab, surgery, note_reference
Segmentation(id, series_uid, structure, source: auto|edited, model_version,
             parent_id, author, created_at, artefact_uri, quality_score)
Transform(id, fixed_study, moving_study, method, version, artefact_uri, quality_metrics)
Measurement(id, segmentation_id, metric, value, unit, method_version)
Projection(id, patient_id, based_on_timepoint, regimen_ref, model_version,
           input_hash, horizon_days, curves_json, uncertainty_method, ood_flag)
AuditEvent(id, actor, action, entity, entity_id, at, details)
```

### 6.2 Rules

- **Real vs simulated**: `Projection` is a separate type from `Measurement`/`Segmentation`; no shared table or API shape. The UI cannot render one as the other (SR-1).
- **Immutability**: automated outputs are never overwritten. Edits create a new `Segmentation` with `parent_id`; measurements recompute from the approved version (FR-204).
- **Provenance**: every derived record stores input IDs/hashes, code version, model version and parameters (SR-8).
- **Pseudonymisation**: the identity linkage table sits in a separate store with stricter access; research/training environments see pseudonymous IDs only.
- **Retention**: per-site policies for retention and deletion, enforceable on derived data (FR-504).

### 6.3 Interoperability mapping

| Direction | Standard | Notes |
|---|---|---|
| Images in | DICOM C-STORE, STOW-RS | Support QIDO-RS/WADO-RS for retrieval |
| Images out | DICOMweb; derived segmentations as DICOM SEG, results as DICOM SR or secondary-capture where useful | Enables viewing in the site's PACS |
| Records in | FHIR R4: Patient, Condition, Observation, DiagnosticReport, ImagingStudy, MedicationAdministration, Procedure | Fall back to CSV/PDF import |
| Terminologies | SNOMED CT, LOINC, ICD-10 | Map site-local codes |
| Genomics | Summary-level (variants, panel results) via structured import | Raw sequence data out of scope for v1 |

## 7. Processing Pipelines

### 7.1 New-study pipeline

```mermaid
flowchart TD
  A[Study received] --> B[De-identify]
  B --> C[QC: sequences, orientation, completeness]
  C -- fail --> X[Flag + notify, stop]
  C -- pass --> D[Preprocess: resample, bias correction, normalise]
  D --> E[Segmentation: tumour, tissue, nodes]
  E --> F[Quality scoring + OOD check]
  F --> G[Register to patient reference frame]
  G --> H[Compute measurements]
  H --> I[Update twin timeline]
  I --> J{Projection eligible?}
  J -- yes --> K[Build features, run projection ensemble, calibrate]
  J -- no --> L[Record reason]
  K --> M[Publish to clinician worklist]
  L --> M
```

Each step is an idempotent, retryable task with logged inputs/outputs. Failures surface in an operations dashboard and as a visible status in the UI.

### 7.2 Clinician edit loop

Edit in viewer → API stores new `Segmentation` version → measurements and registration-dependent metrics recompute → projection flagged stale and re-run on request → audit event written.

## 8. ML Specifications

### 8.1 Segmentation (FR-201, FR-202, FR-205)

- **Inputs:** DCE-MRI phases (pre-contrast and early post-contrast at minimum); optional diffusion in later releases.
- **Targets:** tumour, fibroglandular tissue, axillary nodes (nodes may follow in R2 depending on annotations available).
- **Model:** nnU-Net 3D full-resolution baseline; ensemble of folds.
- **Training data:** public collections first; site data via local fine-tuning or federated approach later.
- **Outputs:** label maps, per-structure volumes, per-case quality score (ensemble disagreement and image-quality indicators).
- **Evaluation:** overlap (Dice), surface distance, volume agreement; reported per site, scanner, field strength and tumour size band. Thresholds set with radiologists before R1.

### 8.2 Longitudinal registration (FR-203, FR-302)

- Rigid + deformable registration to a patient reference (typically baseline); breast tissue deforms with position and compression, so deformable methods are required.
- Quality metrics: overlap of stable structures, landmark error where available, Jacobian determinant checks for implausible folding.
- Interpolated intermediate states produced from the deformation field; stored as a distinct, labelled artefact type.
- Learned registration is a later optimisation, adopted only if it matches or beats classical methods in validation.

### 8.3 Projection (FR-303–308)

- **Stage 1 (R1):** supervised model predicting a defined endpoint (e.g. pathologic complete response) and early tumour-volume trajectory from baseline and early-treatment features (radiomics, volume change, receptor status, regimen class).
- **Stage 2 (R2):** hybrid approach: a mechanistic growth/response model (e.g. reaction-diffusion or simple growth-with-treatment-effect) with parameters estimated per patient from serial scans, combined with ML priors.
- **Uncertainty:** ensemble spread plus conformal calibration; report calibration curves in validation.
- **OOD detection:** flag inputs outside the training distribution (scanner, protocol, feature ranges); suppress or warn per SR-4.
- **Baselines required:** every model must be compared against a clinical-features-only baseline and reported with confidence intervals.
- **Explainability:** show top contributing inputs and trajectory components; avoid presenting explanations as causal claims.

### 8.4 Assistant (FR-406, SR-6)

- Retrieval over the patient's own record (reports, notes, structured events) with passage-level citations.
- Responses must include source links; if no support is found, say so.
- No treatment recommendations; scope-limited prompts and output filters; logged prompts/responses for audit.
- Model hosting inside the data boundary; no PHI sent to third-party endpoints without a signed agreement and explicit site approval.

### 8.5 MLOps

| Need | Approach |
|---|---|
| Dataset versioning | DVC or lakeFS with immutable snapshots; dataset cards |
| Experiment tracking | MLflow; fixed seeds; recorded environments |
| Model registry | Stages: research → validated → locked (clinical use); promotion requires sign-off |
| Validation | Automated evaluation suite on held-out and external sets; report per subgroup |
| Monitoring | Input drift, output distribution, segmentation QC pass rates, clinician edit rate |
| Change control | Locked models in clinical use; any retrain follows documented change protocol |

## 9. API Design

REST + JSON for app-facing APIs; DICOMweb for images; internal service calls via gRPC or HTTP with schema contracts (OpenAPI/Protobuf). All endpoints require authenticated, authorised calls.

| Endpoint | Purpose |
|---|---|
| `GET /patients/{id}/timeline` | Events and imaging timepoints |
| `GET /patients/{id}/studies` | Study list with QC and processing status |
| `GET /studies/{uid}/segmentations` | Versions of segmentations |
| `POST /segmentations/{id}/edits` | Submit an edited mask (creates new version) |
| `POST /segmentations/{id}/approve` | Clinician approval |
| `GET /patients/{id}/measurements?metric=` | Time series of metrics |
| `GET /patients/{id}/transforms` | Registration artefacts and quality |
| `GET /patients/{id}/projections` | Projections with model version, inputs, uncertainty, OOD flag |
| `POST /patients/{id}/projections` | Request projection for a chosen regimen scenario |
| `POST /assistant/query` | Grounded Q&A; returns answer + citations |
| `GET /audit` | Audit queries (admin only) |
| `POST /exports/case-summary` | Tumour board PDF |

Projection response shape (illustrative):

```json
{
  "id": "prj_123",
  "kind": "simulated",
  "model_version": "proj-1.2.0",
  "based_on": ["study_uid_a", "study_uid_b"],
  "regimen": "scenario_ref",
  "horizon_days": 84,
  "curves": { "tumour_volume_ml": { "median": [], "lower": [], "upper": [] } },
  "endpoint": { "name": "pCR", "probability": 0.0, "interval": [0.0, 0.0] },
  "ood_flag": false,
  "limitations": ["validated on ..."]
}
```

The `kind: "simulated"` field is mandatory and is checked by the client before rendering.

## 10. Frontend Requirements

- **Viewer:** OHIF extension for slice viewing; VTK.js for 3D surface and volume rendering of masks and meshes.
- **Meshes:** generate surface meshes from masks server-side (marching cubes + smoothing) and stream as compressed formats; levels of detail for large volumes.
- **Timeline control:** discrete real timepoints, continuous interpolation segment, and a visually distinct simulated segment (hatched/outlined style plus text label, not colour alone). Keyboard accessible.
- **Edit tools:** brush/erase/threshold/smart-edit on 2D slices; 3D preview; undo/redo; changes saved as versioned edits.
- **Performance targets (proposed):** first interactive view of a case ≤ 5 s on a standard clinical workstation over hospital LAN; smooth slider scrubbing across ≥ 10 timepoints via prefetch and caching.
- **State handling:** server is the source of truth; local state limited to view settings.
- **Browser support:** current Chrome, Edge, Firefox; WebGL2 required.

## 11. Infrastructure and Deployment

| Aspect | Requirement |
|---|---|
| **Topologies** | (A) Private cloud/VPC in the site's region; (B) on-premise cluster at the hospital; (C) hybrid with on-prem ingestion/de-identification and cloud compute on de-identified data |
| **Packaging** | Containers; Helm charts; air-gapped install option |
| **Environments** | dev, staging (synthetic and public data only), validation, production per site |
| **Compute** | GPU nodes for training/inference; CPU pool for QC/registration; autoscaling by queue depth |
| **Storage** | Tiered; estimate on the order of hundreds of MB to a few GB per breast MRI study including derived artefacts (to be measured) |
| **Backup/DR** | Encrypted backups; tested restore; documented RPO/RTO per site |
| **Data residency** | Region pinning per site; no cross-border transfer without legal basis |

## 12. Security and Privacy Requirements

| ID | Requirement |
|---|---|
| SEC-1 | Authentication via OIDC/SAML SSO; MFA where the identity provider supports it |
| SEC-2 | Role-based access control with least privilege; separate roles for clinician, admin, researcher, support |
| SEC-3 | TLS 1.2+ in transit; encryption at rest with managed keys (KMS/HSM); key rotation |
| SEC-4 | De-identification following DICOM PS3.15 confidentiality profiles, including burned-in annotation checks, with site-specific configuration |
| SEC-5 | Identity-linkage store isolated from analytics and training environments |
| SEC-6 | Immutable audit log of access, edits, exports, assistant queries |
| SEC-7 | Secrets in a vault; no secrets in code or images |
| SEC-8 | Dependency and container scanning in CI; SBOM generated per release |
| SEC-9 | Penetration test and threat model before pilot with real data; repeat annually and on major change |
| SEC-10 | Network segmentation; services reachable only through the gateway; egress restricted by default |
| SEC-11 | Incident response and breach notification procedure aligned with applicable law |
| SEC-12 | LLM safeguards: prompt-injection defences for retrieved text, output filtering, no tool access to write clinical data |

## 13. Quality, Testing and Validation

| Level | Practice |
|---|---|
| Unit/integration | Automated tests for services, API contracts and data-model invariants (e.g. simulated data cannot be rendered as acquired) |
| Pipeline | End-to-end runs on a fixed synthetic/public regression set; compare outputs to stored baselines |
| ML | Held-out and external validation; subgroup analysis; calibration; robustness tests (noise, motion, protocol shifts) |
| UI | Component tests; visual tests of real-vs-simulated labelling; usability tests with clinicians |
| Performance | Load tests on ingestion and inference queue; viewer benchmarks on reference hardware |
| Security | SAST/DAST, dependency scanning, periodic penetration tests |
| Clinical | Retrospective study → reader study → prospective evaluation (see PRD §6) |
| Traceability | Requirement → design → test → release record; maintained from the start for regulatory readiness |

**Regulatory engineering hooks (to be refined with a regulatory specialist):** software lifecycle per IEC 62304; risk management per ISO 14971 with a hazard log (including over-trust of simulated output, segmentation error, data mix-up); usability engineering per IEC 62366-1; quality management per ISO 13485; cybersecurity documentation and SBOM.

## 14. Observability and Operations

- **Metrics:** queue depth, pipeline latency per step, failure rates, GPU utilisation, segmentation QC pass rate, clinician edit rate, projection suppression rate.
- **Logs/traces:** structured logs with correlation IDs; no PHI in logs.
- **Alerts:** failed ingestions, stalled workflows, drift thresholds, security events.
- **Runbooks:** reprocess a study, roll back a model version, revoke access, restore from backup.
- **Support model:** tiered support; defined response targets for pilot sites.

## 15. Non-Functional Targets (proposed)

| Attribute | Target |
|---|---|
| Study processing (ingest → measurements) | ≤ 15 min typical, ≤ 30 min p95 on one GPU |
| Projection generation | ≤ 2 min after features are available |
| API latency | p95 ≤ 500 ms for metadata endpoints |
| Availability | ≥ 99.5% during clinical hours (pilot) |
| Data durability | Replicated storage; no single-copy clinical artefacts |
| Reproducibility | Same inputs + versions produce identical outputs (bitwise where feasible, otherwise within documented tolerance) |
| Scalability | Horizontal scale of workers; support ≥ 20 concurrent studies per site in queue |

## 16. Architecture Decision Records (summary)

| ADR | Decision | Status | Revisit when |
|---|---|---|---|
| ADR-01 | Deploy in private cloud / on-prem with hybrid option; no public-cloud-only design | Proposed | Partner site data rules known |
| ADR-02 | DICOMweb + FHIR as integration standards; OMOP later for research | Proposed | Research data warehouse needed |
| ADR-03 | nnU-Net baseline for segmentation | Proposed | Foundation models show validated gain on breast MRI |
| ADR-04 | Classical deformable registration first | Proposed | Learned methods match accuracy and pass QC |
| ADR-05 | ML baseline projection first, hybrid mechanistic later | Proposed | Enough serial data per patient to fit mechanistic parameters |
| ADR-06 | Ensembles + conformal calibration for uncertainty | Proposed | Calibration insufficient on external data |
| ADR-07 | OHIF/Cornerstone3D + VTK.js viewer | Proposed | 3D performance needs exceed WebGL capabilities |
| ADR-08 | PostgreSQL event timeline + object store for imaging artefacts | Proposed | Query patterns outgrow relational model |
| ADR-09 | Kubernetes job queue with autoscaled GPU workers | Proposed | Site cannot run Kubernetes (fallback: simpler scheduler) |
| ADR-10 | Assistant uses retrieval-grounded model on a private endpoint | Open | Legal review and site approval of hosting options |
| ADR-11 | Central training on de-identified data; federated learning later | Proposed | Multi-site data cannot be pooled |
| ADR-12 | Quality-system-ready process (62304/14971/13485) from the start | Proposed | Regulatory strategy finalised |

## 17. Repository and Team Structure (suggested)

```
oncotwin/
  platform/        # gateway, deid, orchestration, IAM integration, IaC
  imaging/         # preprocessing, segmentation, registration libraries
  twin/            # timeline model, projection service, feature service
  assistant/       # retrieval, prompts, evaluation
  api/             # application API, contracts (OpenAPI)
  web/             # OHIF extensions, 3D viewer, timeline, edit tools
  ml/              # training pipelines, experiments, evaluation suites
  qa/              # test data, regression suites, traceability
  docs/            # architecture, ADRs, runbooks, regulatory docs
```

**Minimum team for R0–R1:** ML/imaging engineer, backend/platform engineer, frontend/3D engineer, clinical advisor (breast radiology or oncology), part-time regulatory/quality and data-governance support.

## 18. Delivery Plan (technical milestones)

| Milestone | Deliverable | Exit criteria |
|---|---|---|
| M1 (≈ month 2) | Dev environment, DICOM ingest, public-data pipeline | Public breast MRI loads and processes end to end |
| M2 (≈ month 3–4) | Viewer with timeline and 3D masks; segmentation baseline; alignment | Demo to clinical advisors; first metrics on public data |
| M3 (≈ month 6–8) | Site ingestion, de-identification, edit tools, response metrics, baseline projection | Retrospective run on partner data; security review passed |
| M4 (≈ month 9–12) | FHIR/pathology/genomics import, assistant, board export, hybrid projection prototype | Retrospective validation report |
| M5 (year 2) | Locked models, quality-system documentation, prospective study support | Ethics approval; regulatory submission plan |

Timelines are indicative and depend on team size and data access.

## 19. Technical Risks

| Risk | Mitigation |
|---|---|
| Domain shift between scanners/sites | Per-site validation, harmonisation, OOD gating, local fine-tuning |
| Registration failure on large deformation | Quality metrics with automatic fallback to "not aligned" state; clinician override |
| Small longitudinal cohorts limit prediction | Simple baselines, strong regularisation, external validation, honest reporting |
| 3D rendering performance on weak workstations | Server-side meshing, LODs, progressive loading, fallback to 2D |
| Annotation bottleneck | Active learning, edit-in-the-loop capture, prioritised sampling |
| Vendor lock-in or licence conflicts | Prefer open standards/licences; maintain a third-party licence register |
| LLM safety/hallucination | Retrieval-only answers with citations, refusals, evaluation set, audit logging |

## 20. Open Technical Questions

1. Which endpoint and clinical features are reliably available at partner sites (and in what formats)?
2. Which MRI protocols and scanner vendors must be supported at launch?
3. Can partner sites run Kubernetes, or is a simpler deployment needed?
4. What are partner constraints on cloud use and on external LLM endpoints?
5. How are DICOM SEG/SR results expected to appear in the site's PACS?
6. What annotation budget is available, and which radiologists will review?
7. Which licence terms apply to selected datasets and pretrained weights for commercial use?

## 21. Traceability to PRD (summary)

| PRD area | TRD sections |
|---|---|
| Ingestion (FR-1xx) | §4, §6, §7.1, §12 |
| Imaging analysis (FR-2xx) | §7, §8.1, §8.2 |
| Timeline and projection (FR-3xx) | §6.2, §8.3, §9 |
| Clinician interface (FR-4xx) | §9, §10 |
| Platform and security (FR-5xx) | §11, §12, §14 |
| Safety (SR-1…8) | §2, §6.2, §8.3, §8.4, §9, §10 |