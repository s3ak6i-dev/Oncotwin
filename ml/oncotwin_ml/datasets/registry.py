"""Data provenance and licence registry.

OncoTwin is fully open: only openly licensed data may enter the pipeline. The registry
accepts a dataset only if its licence is on ``OPEN_LICENCES`` (CC BY, CC0, public domain).
Anything else (CC BY-NC, data-use agreements, "no licence stated") is rejected outright
with :class:`LicenceError`, both when a dataset is registered and when a run declares
its inputs. Every dataset carries attribution text that must ship with derived models.

Facts below were checked on TCIA collection pages / IDC index v25 on 2026-11-27
(see docs/data-and-training-plan.md). Case counts are approximate and are only used
for planning, never in code paths.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass, field

# SPDX identifiers of licences that allow use, modification and redistribution for any
# purpose (including commercial) with at most an attribution requirement.
OPEN_LICENCES: dict[str, str] = {
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "PDDL-1.0": "https://opendatacommons.org/licenses/pddl/1-0/",
    "public-domain": "https://creativecommons.org/publicdomain/mark/1.0/",
}

# Licences that only require attribution (all of OPEN_LICENCES except public domain).
ATTRIBUTION_LICENCES = {"CC-BY-3.0", "CC-BY-4.0"}

TCIA_ATTRIBUTION = (
    "Clark K, et al. The Cancer Imaging Archive (TCIA): maintaining and operating a public "
    "information repository. J Digit Imaging. 2013;26(6):1045-1057. doi:10.1007/s10278-013-9622-7"
)
IDC_ATTRIBUTION = (
    "Fedorov A, et al. National Cancer Institute Imaging Data Commons: toward transparency, "
    "reproducibility, and scalability in imaging artificial intelligence. RadioGraphics 2023;43(12). "
    "doi:10.1148/rg.230180"
)


class LicenceError(ValueError):
    """Raised when a dataset or run would bring non-open data into the pipeline."""


@dataclass(frozen=True)
class DatasetEntry:
    key: str
    name: str
    source_url: str
    doi: str
    licence: str  # SPDX identifier
    attribution: str
    idc_collection_id: str | None = None
    modality: str = "MR"
    roles: tuple[str, ...] = ()  # e.g. ("seg-train", "pcr-dev", "pcr-external")
    notes: str = ""
    extra_attributions: tuple[str, ...] = field(default=(TCIA_ATTRIBUTION,))

    @property
    def commercial_ok(self) -> bool:
        # Every licence we accept allows commercial use; kept explicit so manifests and
        # model cards can state it, and so the check survives any future allowlist change.
        return self.licence in OPEN_LICENCES

    @property
    def licence_url(self) -> str:
        return OPEN_LICENCES[self.licence]

    def to_dict(self) -> dict:
        d = asdict(self)
        d["commercial_ok"] = self.commercial_ok
        d["licence_url"] = self.licence_url
        return d


def validate_licence(entry: DatasetEntry) -> None:
    if entry.licence not in OPEN_LICENCES:
        raise LicenceError(
            f"Dataset {entry.key!r} has licence {entry.licence!r}, which is not an open licence. "
            f"OncoTwin accepts only: {', '.join(sorted(OPEN_LICENCES))}. "
            "Non-commercial (CC BY-NC), DUA-gated or unlicensed data must not be used."
        )
    if entry.licence in ATTRIBUTION_LICENCES and not entry.attribution.strip():
        raise LicenceError(f"Dataset {entry.key!r} is {entry.licence} but has no attribution text.")


class Registry:
    def __init__(self, entries: Iterable[DatasetEntry] = ()) -> None:
        self._entries: dict[str, DatasetEntry] = {}
        for e in entries:
            self.register(e)

    def register(self, entry: DatasetEntry) -> None:
        validate_licence(entry)
        if entry.key in self._entries:
            raise ValueError(f"Dataset {entry.key!r} is already registered")
        self._entries[entry.key] = entry

    def get(self, key: str) -> DatasetEntry:
        try:
            return self._entries[key]
        except KeyError:
            raise LicenceError(
                f"Dataset {key!r} is not in the open-data registry; unregistered data cannot be used."
            ) from None

    def __contains__(self, key: str) -> bool:
        return key in self._entries

    def __iter__(self):
        return iter(self._entries.values())

    def keys(self) -> list[str]:
        return list(self._entries)

    def resolve(self, keys: Iterable[str]) -> list[DatasetEntry]:
        """Look up and re-validate the datasets a run declares as inputs."""
        entries = [self.get(k) for k in keys]
        for e in entries:
            validate_licence(e)
        if not entries:
            raise ValueError("A run must declare at least one input dataset")
        return entries


def licence_summary(entries: Iterable[DatasetEntry]) -> dict:
    """Licence facts for a set of inputs, written into every run manifest / model card."""
    entries = list(entries)
    for e in entries:
        validate_licence(e)
    attributions: list[str] = []
    for e in entries:
        for a in (e.attribution, *e.extra_attributions):
            if a and a not in attributions:
                attributions.append(a)
    return {
        "licence_class": "open",
        "commercial_ok": all(e.commercial_ok for e in entries),
        "licences": sorted({e.licence for e in entries}),
        "datasets": [
            {"key": e.key, "name": e.name, "doi": e.doi, "licence": e.licence, "source_url": e.source_url}
            for e in entries
        ],
        "attributions": attributions,
        # Derived models inherit the strictest attribution duty of their inputs; we release
        # our own derived artefacts (weights, masks) under CC BY 4.0 with these attributions.
        "derived_artefact_licence": "CC-BY-4.0",
    }


DEFAULT_ENTRIES: tuple[DatasetEntry, ...] = (
    DatasetEntry(
        key="ispy1",
        name="I-SPY1 / ACRIN 6657 (TCIA ISPY1)",
        source_url="https://www.cancerimagingarchive.net/collection/ispy1/",
        doi="10.7937/K9/TCIA.2016.HdHpgJLK",
        licence="CC-BY-3.0",
        attribution=(
            "Newitt D, Hylton N, on behalf of the I-SPY 1 Network and ACRIN 6657 Trial Team. "
            "Multi-center breast DCE-MRI data and segmentations from patients in the I-SPY 1/ACRIN 6657 "
            "trials. The Cancer Imaging Archive. 2016. doi:10.7937/K9/TCIA.2016.HdHpgJLK"
        ),
        idc_collection_id="ispy1",
        roles=("seg-train", "pcr-external"),
        notes="4 timepoints, 1.5T sagittal FS 3D T1 DCE; FTV PE-threshold DICOM SEG (semi-automatic).",
    ),
    DatasetEntry(
        key="ispy1_tumor_seg_radiomics",
        name="ISPY1-Tumor-SEG-Radiomics (expert tumour masks for I-SPY1)",
        source_url="https://wiki.cancerimagingarchive.net/x/eocTBg",
        doi="10.7937/TCIA.XC7A-QT20",
        licence="CC-BY-3.0",
        attribution=(
            "Chitalia R, et al. Expert tumor annotations and radiomics for locally advanced breast cancer "
            "in DCE-MRI for ACRIN 6657/I-SPY1. Sci Data 2022;9:440. doi:10.1038/s41597-022-01555-4; "
            "dataset doi:10.7937/TCIA.XC7A-QT20"
        ),
        idc_collection_id=None,  # analysis result over ispy1; located via idc-index analysis_results
        roles=("seg-train",),
        notes="~163 patients with expert voxel-wise tumour masks at T1 (baseline). Licence per TCIA wiki; "
        "confirm the DOI page licence field before release.",
    ),
    DatasetEntry(
        key="ispy2",
        name="I-SPY2 (TCIA ISPY2)",
        source_url="https://www.cancerimagingarchive.net/collection/ispy2/",
        doi="10.7937/TCIA.D8Z0-9T85",
        licence="CC-BY-4.0",
        attribution=(
            "Li W, Newitt DC, et al. I-SPY 2 Breast Dynamic Contrast Enhanced MRI Trial (ISPY2). "
            "The Cancer Imaging Archive. 2022. doi:10.7937/TCIA.D8Z0-9T85"
        ),
        idc_collection_id="ispy2",
        roles=("pcr-dev", "seg-unlabelled"),
        notes="FTV 'VOLSER analysis mask' SEG only (semi-automatic). Use with ACRIN-6698 as Imaging Cohort 1.",
    ),
    DatasetEntry(
        key="acrin_6698",
        name="ACRIN-6698 / I-SPY2 Breast DWI",
        source_url="https://www.cancerimagingarchive.net/collection/acrin-6698/",
        doi="10.7937/tcia.kk02-6d95",
        licence="CC-BY-4.0",
        attribution=(
            "Partridge SC, et al. ACRIN 6698/I-SPY2 Breast DWI. The Cancer Imaging Archive. 2021. "
            "doi:10.7937/tcia.kk02-6d95"
        ),
        idc_collection_id="acrin_6698",
        roles=("pcr-dev", "seg-train-candidate"),
        notes="Manual whole-tumour SEG + FTV masks (count with manual masks unverified). Use the full "
        "collection, not the BMMR2 challenge subsets.",
    ),
    DatasetEntry(
        key="nact_pilot",
        name="Breast-MRI-NACT-Pilot (UCSF)",
        source_url="https://www.cancerimagingarchive.net/collection/breast-mri-nact-pilot/",
        doi="10.7937/K9/TCIA.2016.QHsyhJKy",
        licence="CC-BY-3.0",
        attribution=(
            "Newitt D, Hylton N. Single site breast DCE-MRI data and segmentations from patients undergoing "
            "neoadjuvant chemotherapy. The Cancer Imaging Archive. 2016. doi:10.7937/K9/TCIA.2016.QHsyhJKy"
        ),
        idc_collection_id="breast_mri_nact_pilot",
        roles=("seg-external",),
        notes="64 patients, PE-threshold SEG per study (semi-automatic). GE multi-phase DCE in one series.",
    ),
    DatasetEntry(
        key="advanced_mri_breast_lesions",
        name="Advanced-MRI-Breast-Lesions (Sheba)",
        source_url="https://www.cancerimagingarchive.net/collection/advanced-mri-breast-lesions/",
        doi="10.7937/C7X1-YN57",
        licence="CC-BY-4.0",
        attribution=(
            "Daniels A, et al. Advanced-MRI-Breast-Lesions. The Cancer Imaging Archive. 2024. "
            "doi:10.7937/C7X1-YN57"
        ),
        idc_collection_id="advanced_mri_breast_lesions",
        roles=("seg-external",),
        notes="Diagnostic (not NAC) cohort; radiologist ROI + threshold SEG for 99 patients.",
    ),
    DatasetEntry(
        key="qin_breast",
        name="QIN-Breast (Vanderbilt)",
        source_url="https://www.cancerimagingarchive.net/collection/qin-breast/",
        doi="10.7937/K9/TCIA.2016.21JUEBH0",
        licence="CC-BY-3.0",
        attribution=(
            "Li X, et al. QIN-Breast. The Cancer Imaging Archive. 2016. doi:10.7937/K9/TCIA.2016.21JUEBH0"
        ),
        idc_collection_id="qin_breast",
        roles=("pcr-ablation",),
        notes="No tumour masks in the collection; 3 timepoints with response sheet.",
    ),
    DatasetEntry(
        key="oncotwin_annotations",
        name="OncoTwin radiologist-corrected masks (our own, planned)",
        source_url="https://github.com/s3ak6i-dev/Oncotwin",
        doi="",
        licence="CC-BY-4.0",
        attribution="OncoTwin contributors. Radiologist-corrected breast tumour masks. Released under CC BY 4.0.",
        roles=("seg-train",),
        notes="Masks we create on the CC BY images above; released under CC BY 4.0 with source attributions.",
        extra_attributions=(),
    ),
)

REGISTRY = Registry(DEFAULT_ENTRIES)
