# OncoTwin: Open Data and Training Plan (R0)

| | |
|---|---|
| Status | Draft for review. Research findings, not legal advice. |
| Audience | Founding engineer, clinical advisor |
| Date | 2026-11-27 (rev. 2: open data only, Google Colab) |
| Relates to | PRD §3 (G1–G3), §10, §12; TRD §5, §8, §16 |

**Project rules (decided 2026-11-27):** OncoTwin is fully open source. We use only **openly licensed data (CC BY / CC0)** and OSI-licensed software. We use **no** non-commercial, DUA-bound or unlicensed data, and no model weights trained on such data. Training runs on **free Google Colab**. Inference runs locally on the Intel AI Boost NPU or the Arc GPU via OpenVINO.

**How facts were checked.**
- Counts, licences, sizes and clinical columns come from a direct query of the **NCI Imaging Data Commons (IDC) index v25** (`idc-index` 0.13.5) on 2026-11-27, including IDC's clinical tables.
- Facts not in IDC come from TCIA and Zenodo pages, cited in §10.
- **(unverified)** marks anything not confirmed from a primary source.

---

## 1. Summary

1. **Enough open data exists to build R0.** I-SPY1, I-SPY2, ACRIN-6698 and Breast-MRI-NACT-Pilot are all CC BY. Between them they have:
   - about **1,270 neoadjuvant-chemotherapy (NAC) patients** (I-SPY1 222 + I-SPY2 imaging cohort 985 + NACT-Pilot 64) with serial breast MRI, most with 3–4 visits;
   - tumour masks at most visits;
   - **pCR labels for about 1,200 patients**.

   Everything except one mask set (§5.1) downloads from IDC with no login.
2. **The bottleneck is expert masks, not images.** Most open tumour masks are **semi-automatic** (functional tumour volume, FTV: percent-enhancement threshold inside a manually placed box). There are two open sets of expert-quality masks:
   - **ISPY1-Tumor-SEG-Radiomics:** 163 patients, expert-reviewed, CC BY 3.0.
   - **ACRIN-6698 "Whole Tumor Manual" masks:** 374 patients, **171 of them at all 4 visits**, CC BY 4.0. These are drawn on DWI, not DCE.
3. **Recommended segmentation strategy:**
   - Pretrain on the many semi-automatic FTV masks (weak labels).
   - Fine-tune on the expert masks.
   - Grow the expert set by correcting model output in open annotation tools.
   - Release our corrected masks under **CC BY 4.0**.
4. **Recommended pCR data:**
   - **Develop on I-SPY2 imaging cohort 1:** 985 patients, pCR 317 yes / 668 no, with HR, HER2, MammaPrint and **treatment arm**.
   - **External test on I-SPY1:** 215 patients with pCR (58 / 157), plus **residual cancer burden (RCB) for 201**.
5. **Viewer demo case:** I-SPY1 `ISPY1_1072` (3 visits, tumour and breast-tissue SEG at each, 165 MB, CC BY 3.0).
6. **Colab reality:** I-SPY2 and ACRIN-6698 are hundreds of GB. Train in batches: download a batch of patients, convert it to compressed NIfTI, cache that on Google Drive, and delete the raw DICOM. Start with I-SPY1 + NACT-Pilot (about 96 GB raw, far less once converted).

---

## 2. Open breast MRI datasets (verified in IDC v25)

"Pts" = patients with MR. "≥2 / ≥3 visits" = patients with at least 2 or 3 MR studies.

| Collection | Licence | Pts | ≥2 / ≥3 visits | Tumour masks (type: patients) | Other masks | Clinical labels | Size | Role |
|---|---|---|---|---|---|---|---|---|
| **I-SPY1** (ACRIN 6657) | CC BY 3.0 | 222 | 221 / 216 | FTV threshold SEG: 207 pts (132 at all 4 visits) | Breast tissue SEG: 207 | **pCR** 58/157 (6 NA); **RCB class** 0/I/II/III = 56/18/86/41; ER, PgR, HER2, HR/HER2 category; **MRI longest diameter at all 4 visits** | 76.5 GB (MR 68.4) | Expert-mask training, pCR external test, demo |
| **ISPY1-Tumor-SEG-Radiomics** | CC BY 3.0 | 163 | (unverified) | **Expert tumour masks, reviewed by a fellowship-trained breast radiologist** | — | Radiomics spreadsheet | 6.1 GB, **NIfTI** | Gold-standard training labels |
| **I-SPY2** | CC BY 4.0 | 719 | 705 / 669 | FTV "VOLSER" SEG: 719 pts (595 at all 4 visits) | — | See the clinical row below | 1,705 GB | Weak-label pretraining, pCR development |
| **ACRIN-6698** (I-SPY2 DWI sub-study) | CC BY 4.0 | 385 | 258 / 252 | **Manual whole-tumour masks (on DWI): 374 pts (171 at all 4 visits)**; VOLSER FTV: 371 | — | pCR 84 / 177 (124 NA); HR/HER2 subtype; grade; baseline MRI LD; DWI QC flags; primary-analysis flag (242) | 822 GB | Longitudinal evaluation, expert-ish labels |
| I-SPY2 imaging cohort 1 clinical table (covers I-SPY2 + ACRIN-6698) | CC BY 4.0 | 985 | — | — | — | **pCR 317 / 668**, **treatment arm (13 arms)**, HR 537/448, HER2 244/741, MammaPrint, age, race, menopausal status | small | pCR labels |
| **Breast-MRI-NACT-Pilot** (UCSF) | CC BY 3.0 | 64 | 64 / 49 | FTV threshold SEG at every study: 64 pts | Breast tissue SEG: 64 | **No pCR column.** Clinical response, pathology size, lymph nodes, DFS time, longest diameter and SER volume at 4 visits, ER/PR/HER2 | 19.8 GB | External segmentation test (different vendor) |
| **Advanced-MRI-Breast-Lesions** (Sheba) | CC BY 4.0 | 632 | 0 | Radiologist ROI SEG: 99 pts | — | Receptors, Ki-67 (clinical table, 53 columns) | 630 GB | Extra single-visit masks; diagnostic, not NAC |
| QIN-Breast (Vanderbilt) | CC BY 3.0 / 4.0 | 41 | 38 / 27 | None on MR (BAMF masks are on PET) | — | Treatment response (unverified) | 11.2 GB | Low priority |
| TCGA-BRCA | CC BY 3.0 / 4.0 | 137 | 19 / 1 | None on MR (its masks are pathology) | — | Clinical + **genomics** (TCGA) | MR part small; collection 3 TB incl. pathology | Later: radiogenomics |
| BREAST-DIAGNOSIS | CC BY 3.0 | 84 | 24 / 4 | None | — | (unverified) | 59 GB | Low priority |
| ACRIN Contralateral Breast MR | CC BY 4.0 | 984 | 111 / 6 | None | — | Screening outcome | 195 GB | Not NAC; low priority |
| EA1141 (abbreviated MRI screening) | CC BY 4.0 | 500 | 448 / 8 | None | — | Screening | 2.75 TB | Not NAC; low priority |
| CMB-BRCA, QIN-Breast-02, QIN-Breast-DCE-MRI, RIDER-Breast-MRI | CC BY 3.0 / 4.0 | 19 / 13 / 10 / 5 | small | None | — | Varies | small | Test-retest and robustness checks only |

Notes:
- **I-SPY2 and ACRIN-6698 overlap.** 266 ACRIN-6698 patients link to I-SPY2 research IDs. Deduplicate on the I-SPY2 research ID before splitting, or patients will leak between train and test.
- **No site column in I-SPY2's clinical table.** A by-site split for I-SPY2 would need institution data from DICOM headers, which de-identification has probably removed (unverified). Use **cross-collection holdout** instead (§6).
- **The ACRIN-6698 manual masks are drawn on DWI.** To use them as DCE labels, resample them into the DCE frame of the same study. It's the same session and patient position, but different sequence and resolution, so every resampled mask needs a QC step.
- **I-SPY2 derived objects are partly non-standard DICOM.** Expect conversion work (noted on the TCIA page).

---

## 3. Excluded or unclear (not open)

| Dataset | Why excluded |
|---|---|
| Duke-Breast-Cancer-MRI | Images are **CC BY-NC 4.0**. The BAMF AI masks on Duke are CC BY 4.0, but they're unusable without the NC images. |
| MAMA-MIA (incl. pretrained nnU-Net weights) | CC BY-NC 4.0 for the whole package |
| BreastDCEDL (main deposit) | CC BY-NC 4.0 (inherits Duke) |
| fastMRI Breast | Data-sharing agreement; no commercial use |
| ODELIA | CC BY-NC 4.0 + DUA |
| BreastDM | No licence stated, so all rights reserved |
| BAMF breast/FGT nnU-Net weights | Trained partly on Duke (NC) |
| **BreastDCEDL_ISPY2** (Zenodo 17578255, 982 pts, ~58 GB NIfTI + masks + pCR) | Record says **CC BY 4.0**, but **mask provenance is not stated**. 982 is close to MAMA-MIA's 980 I-SPY2 cases, so the masks may be MAMA-MIA's (NC). **Do not use until the author confirms the source.** If they are converted TCIA VOLSER masks, it's a convenient CC BY shortcut. |
| **BreastDCEDL_AMBL** (Zenodo 17235130, 88 pts) | Record says CC BY 4.0, but mask provenance isn't stated, and the record ships a SegFormer checkpoint, so the masks may be model output. Same rule. |

---

## 4. What labels we actually have

| Label | Open source | Quality | Visits |
|---|---|---|---|
| Tumour, expert | ISPY1-Tumor-SEG-Radiomics (163) | Expert-reviewed | Baseline (unverified whether later visits are included) |
| Tumour, manual on DWI | ACRIN-6698 (374) | Manual whole-tumour; needs resampling to DCE | **T0–T3 (171 complete)** |
| Tumour, semi-automatic FTV | I-SPY1 (207), I-SPY2 (719), ACRIN-6698 (371), NACT-Pilot (64) | Threshold-based; misses non-enhancing tumour | Mostly all 4 |
| Tumour, radiologist ROI | Advanced-MRI-Breast-Lesions (99) | Radiologist ROI + threshold | 1 |
| Breast tissue | I-SPY1, NACT-Pilot (automatic) | Automatic | All |
| FGT | **None open** | — | — |
| Axillary nodes | **None open** | — | — |
| pCR | I-SPY2 cohort 1 (985), I-SPY1 (215), ACRIN-6698 (261, overlaps I-SPY2) | Trial-grade pathology | — |
| RCB | I-SPY1 (201) | Trial-grade | — |
| Treatment arm | I-SPY2 (985, 13 arms) | Trial record | — |

**Gaps to fill ourselves:** FGT masks, axillary-node masks, and expert tumour masks on later visits. Every mask we create is released as CC BY 4.0, which adds to the open data commons.

---

## 5. Segmentation training plan

### 5.1 Data stages

| Stage | Data | Labels | Purpose |
|---|---|---|---|
| A. Bootstrap | I-SPY1 + ISPY1-Tumor-SEG-Radiomics (163) | Expert | First real baseline; small enough for Colab |
| B. Weak-label pretraining | I-SPY2 + ACRIN-6698 baseline visits, in batches | FTV VOLSER | Learn breast DCE appearance across many sites and vendors |
| C. Fine-tune | Stage A experts + ACRIN-6698 manual masks resampled to DCE (after QC) | Expert / manual | Correct the FTV bias |
| D. Grow the open set | Model predictions on I-SPY2 / NACT-Pilot, corrected by a radiologist | Corrected, then released CC BY 4.0 | More expert labels, including later visits |

**ISPY1-Tumor-SEG-Radiomics download:** TCIA distributes it as NIfTI (6.1 GB) through **IBM Aspera Connect**, a proprietary client. That's fine for a one-off download; the data itself stays CC BY 3.0. Check whether an HTTP or NBIA route exists (unverified).

### 5.2 Splits (no patient leakage)

- **Training and cross-validation:** I-SPY1 (Stage A); I-SPY2 + ACRIN-6698, deduplicated by research ID (Stages B–C).
- **External test, untouched until the end:**
  - **Breast-MRI-NACT-Pilot:** UCSF, GE, older protocol.
  - **Advanced-MRI-Breast-Lesions** ROI subset: Israel, diagnostic.
- **Longitudinal check:** the 171 ACRIN-6698 patients with manual masks at all 4 visits. Report volume agreement per visit.

### 5.3 Metrics

- Dice, HD95, and absolute and relative volume error.
- Lesion detection rate.
- Each reported per collection, vendor, field strength and tumour-size band, with bootstrap 95% CIs.
- Thresholds are agreed with the clinical advisor before R1.

**How much expert data is enough?** There's no hard rule. For reference, nnU-Net reached a cross-validation Dice of 0.76 on MAMA-MIA's 1,506 expert cases (which we don't use). Our expert set starts at 163 plus 374 manual DWI masks. Expect a lower baseline at first, and measure it rather than guess. This is judgement, not a verified figure.

---

## 6. pCR / response prediction plan

- **Development:** I-SPY2 cohort 1 (985 pts; pCR 32%).
  - Imaging inputs from T0 and T1 (early treatment).
  - Clinical inputs: HR, HER2, MammaPrint, age, and **treatment arm grouped into regimen classes**.
- **External test:** I-SPY1 (215 pts; pCR 27%). It's an older era with a different chemotherapy backbone (AC → taxane), so it's a real distribution shift.
- **Secondary endpoint:** RCB class on I-SPY1 (201).
- **Baseline to beat:** a clinical-only model (logistic regression or gradient boosting on HR, HER2, MammaPrint, age, arm). Subtype alone is a strong pCR predictor, so this baseline is not weak.
- **Imaging features:**
  - Tumour volume and FTV at T0/T1 and their % change.
  - SER and PE kinetics.
  - A small IBSI-compliant radiomics panel (pyradiomics, BSD).
  - The **I-SPY1 MRI longest diameter at 4 visits** is available directly for quick baselines.
- **Uncertainty:** an ensemble plus split conformal prediction, stratified by HR/HER2 subtype.
- **Metrics:** AUC with CI, Brier score, calibration slope and intercept, decision curve, and conformal coverage, all per subtype.
- **Published reference points:** ACRIN-6698 primary analysis AUC 0.782; BMMR2 challenge top entries AUC 0.80–0.84. These used different cohorts and setups and aren't directly comparable.
- **Compute:** CPU on the laptop is enough.

---

## 7. Compute: Google Colab

**Colab free-tier facts.** Google doesn't publish most of these, so treat them as approximate:
- **Session length:** up to 12 h, possibly shorter; idle sessions disconnect.
- **GPU:** usually a T4 (16 GB), but no GPU is guaranteed.
- **VM disk:** limited and not published. Buying more Drive storage doesn't increase it.
- **Google Drive:** 15 GB free.

**Workflow:**
1. **Download in batches** with `idc-index` inside Colab. IDC data sits in public AWS/GCS buckets with no login.
   - Download only the series needed: baseline pre-contrast + first post-contrast + SEG.
   - Per-patient MR is about **266 MB** (I-SPY1, NACT-Pilot) or about **2.4 GB** (I-SPY2, ACRIN-6698). Batch I-SPY2 at about 30–50 patients per session.
2. **Convert** each batch to compressed NIfTI, run nnU-Net preprocessing, and **cache the result on Drive**. Then delete the raw DICOM.
3. **Train one fold per session** and resume with `nnUNetv2_train ... --c`. Use a short schedule first (`nnUNetTrainer_250epochs`).
4. **Export** to ONNX, convert to OpenVINO IR on the laptop, and run inference on the **NPU** (or the Arc GPU if the NPU can't run 3D convolutions; to be tested).

**Storage plan:** free Drive (15 GB) is enough for Stage A (I-SPY1, converted) plus checkpoints. Stages B–C will probably need a larger Drive plan or a disk-light approach that re-downloads batches each session (estimate).

**Fallback:** the laptop's Arc 130V via PyTorch XPU. It's slower, but has no session limits.

---

## 8. Data governance

- All sources are already de-identified by TCIA (DICOM PS3.15 profile, shifted dates). **Never attempt re-identification** (TCIA policy).
- **Attribution:** cite every collection's DOI, plus TCIA (Clark et al. 2013) and IDC (Fedorov et al.).
- **Provenance:** keep one dataset card per source with DOI, licence, IDC version (v25), download date, series UIDs and checksums.
- **Training runs:** each records its manifest hash. The licence registry **rejects any source not marked open**.
- **Models from public data are research-stage only.** Clinical use needs partner-site data with ethics approval (PRD §12).

---

## 9. Open questions

1. BreastDCEDL_ISPY2 / AMBL: ask the author (Naomi Fridman) where the masks came from. If they're converted TCIA masks, the I-SPY2 deposit (~58 GB, NIfTI, with pCR) could save weeks of conversion work.
2. Does ISPY1-Tumor-SEG-Radiomics cover later visits or only baseline? Is there a non-Aspera download route?
3. How good are the ACRIN-6698 DWI manual masks once resampled to DCE? Run a pilot QC on 20 patients.
4. Who annotates FGT and axillary nodes, and with which open tool (3D Slicer, MONAI Label)?
5. Can I-SPY2 site be recovered at all? It matters for honest generalisation testing.
6. What are the real Colab VM disk and session limits on this account? Measure them in the first notebook run.

---

## 10. Sources

- NCI Imaging Data Commons, index v25 (queried 2026-11-27 with `idc-index` 0.13.5, including clinical tables): https://portal.imaging.datacommons.cancer.gov/ · https://github.com/ImagingDataCommons/idc-index
- I-SPY1: https://www.cancerimagingarchive.net/collection/ispy1/ (DOI 10.7937/K9/TCIA.2016.HdHpgJLK)
- ISPY1-Tumor-SEG-Radiomics: https://www.cancerimagingarchive.net/analysis-result/ispy1-tumor-seg-radiomics/ · https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=101942541 · Chitalia et al., Sci Data 2022, https://www.nature.com/articles/s41597-022-01555-4
- I-SPY2: https://www.cancerimagingarchive.net/collection/ispy2/ (DOI 10.7937/TCIA.D8Z0-9T85)
- ACRIN-6698: https://www.cancerimagingarchive.net/collection/acrin-6698/ (DOI 10.7937/tcia.kk02-6d95)
- Breast-MRI-NACT-Pilot: https://www.cancerimagingarchive.net/collection/breast-mri-nact-pilot/
- Advanced-MRI-Breast-Lesions: https://www.cancerimagingarchive.net/collection/advanced-mri-breast-lesions/
- TCIA data usage policy: https://www.cancerimagingarchive.net/data-usage-policies-and-restrictions/
- BMMR2 results: Li W et al., Radiol Imaging Cancer 2024, https://www.pubmed.gov/38180338/
- BreastDCEDL: https://zenodo.org/records/17578255 (I-SPY2) · https://zenodo.org/records/17235130 (AMBL) · https://zenodo.org/records/17580237 (main, CC BY-NC) · https://github.com/naomifridman/BreastDCEDL
- MAMA-MIA (excluded, CC BY-NC): https://www.nature.com/articles/s41597-025-04707-4
- BAMF breast/FGT weights (excluded, trained on Duke): https://zenodo.org/records/11998679
- Colab limits: https://research.google.com/colaboratory/faq.html
