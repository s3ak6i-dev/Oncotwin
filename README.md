# OncoTwin

OncoTwin is a clinical decision-support application that builds a patient-specific **digital twin of breast cancer** from MRI and clinical data. Clinicians can view the tumour in 3D, scrub back through the real imaging history, and look ahead through an uncertainty-labelled projection of response to neoadjuvant therapy.

> **Status: R0 research prototype.** Public datasets only. Not for clinical use.

## Documents

| Document | What it covers |
|---|---|
| [docs/PRD.md](docs/PRD.md) | Product requirements: users, use cases, functional and safety requirements, release plan |
| [docs/TRD.md](docs/TRD.md) | Technical requirements: architecture, data model, ML approach, APIs, security |
| [docs/design-language.md](docs/design-language.md) | Design language: colour, type, layout, and the rules for showing real vs simulated data |

## Planned stack (R0)

- **Web:** React, TypeScript, Vite, Tailwind, Radix, Cornerstone3D, VTK.js
- **API:** Python, FastAPI
- **Imaging / ML:** MONAI, nnU-Net, SimpleITK
- **Data:** PostgreSQL, MinIO, Orthanc
- **Local runtime:** Docker Compose
