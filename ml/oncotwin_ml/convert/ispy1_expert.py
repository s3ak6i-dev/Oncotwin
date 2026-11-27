"""Build nnU-Net v2 dataset 501 from ISPY1-Tumor-SEG-Radiomics (expert tumour masks).

Source layout (TCIA package, CC BY 3.0, baseline visit only):
    <src>/masks_stv_manual/ISPY1_<id>.nii.gz                       expert STV mask
    <src>/masks_stv_resunet/ISPY1_<id>.nii.gz                      automatic ResUNet mask (reference baseline)
    <src>/images_bias-corrected_resampled_zscored_nifti/ISPY1_<id>/ISPY1_<id>_DCE_000{0,1,2}_N3_zscored.nii.gz
        0000 = pre-contrast, 0001 = 1st post-contrast, 0002 = 2nd post-contrast (1 mm isotropic, z-scored)

Output (nnU-Net raw format):
    <out>/Dataset501_ISPY1Expert/imagesTr/ISPY1_<id>_000{0,1,2}.nii.gz
    <out>/Dataset501_ISPY1Expert/labelsTr/ISPY1_<id>.nii.gz
    <out>/Dataset501_ISPY1Expert/imagesTs, labelsTs          fixed held-out test cases (never trained on)
    <out>/Dataset501_ISPY1Expert/baselines/resunet/          ResUNet masks for the test cases
    <out>/Dataset501_ISPY1Expert/dataset.json, conversion_report.json, run_manifest.json
"""

from __future__ import annotations

import json
import random
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import SimpleITK as sitk

from oncotwin_ml.datasets.manifest import RunManifest

DATASET_ID = 501
DATASET_NAME = f"Dataset{DATASET_ID}_ISPY1Expert"
CHANNELS = {"0": "DCE_pre", "1": "DCE_post1", "2": "DCE_post2"}
IMAGES_DIR = "images_bias-corrected_resampled_zscored_nifti"
MASKS_DIR = "masks_stv_manual"
RESUNET_DIR = "masks_stv_resunet"
SOURCE_DATASETS = ["ispy1", "ispy1_tumor_seg_radiomics"]
# A resampled mask is accepted only if its tumour volume stays within this ratio of the original.
VOLUME_RATIO_LIMITS = (0.8, 1.25)


@dataclass
class ConversionReport:
    included: list[str] = field(default_factory=list)
    test: list[str] = field(default_factory=list)
    resampled: dict[str, str] = field(default_factory=dict)
    excluded: dict[str, str] = field(default_factory=dict)


def image_paths(src: Path, case: str) -> list[Path]:
    return [src / IMAGES_DIR / case / f"{case}_DCE_000{k}_N3_zscored.nii.gz" for k in range(3)]


def find_cases(src: Path) -> list[str]:
    return sorted(p.name[: -len(".nii.gz")] for p in (src / MASKS_DIR).glob("*.nii.gz"))


def same_grid(a: sitk.Image, b: sitk.Image, tol: float = 1e-3) -> bool:
    return (
        a.GetSize() == b.GetSize()
        and np.allclose(a.GetSpacing(), b.GetSpacing(), atol=tol)
        and np.allclose(a.GetOrigin(), b.GetOrigin(), atol=1e-2)
        and np.allclose(a.GetDirection(), b.GetDirection(), atol=tol)
    )


def tumour_ml(mask: sitk.Image) -> float:
    voxels = float((sitk.GetArrayViewFromImage(mask) > 0).sum())
    return voxels * float(np.prod(mask.GetSpacing())) / 1000.0


def align_mask(mask: sitk.Image, ref: sitk.Image) -> tuple[sitk.Image | None, str]:
    """Return a binary uint8 mask on ``ref``'s exact grid, or (None, reason) if that is not safe."""
    binary = sitk.Cast(mask > 0, sitk.sitkUInt8)
    if same_grid(binary, ref):
        binary.CopyInformation(ref)  # make headers bit-identical, as nnU-Net requires
        return binary, "same grid"
    resampled = sitk.Resample(binary, ref, sitk.Transform(), sitk.sitkNearestNeighbor, 0, sitk.sitkUInt8)
    before, after = tumour_ml(binary), tumour_ml(resampled)
    if after == 0:
        return None, "mask empty after resampling to image grid (no overlap)"
    ratio = after / before if before else 0.0
    lo, hi = VOLUME_RATIO_LIMITS
    if not lo <= ratio <= hi:
        return None, f"volume changed {before:.2f} -> {after:.2f} mL after resampling (ratio {ratio:.2f})"
    return resampled, f"resampled {mask.GetSize()} -> {ref.GetSize()}, volume {before:.2f} -> {after:.2f} mL"


def pick_test(cases: list[str], n_test: int, seed: int) -> list[str]:
    rng = random.Random(seed)
    shuffled = sorted(cases)
    rng.shuffle(shuffled)
    return sorted(shuffled[:n_test])


def dataset_json(n_train: int) -> dict:
    return {
        "channel_names": CHANNELS,  # non-"CT" names => nnU-Net z-score normalisation per channel
        "labels": {"background": 0, "tumour": 1},
        "numTraining": n_train,
        "file_ending": ".nii.gz",
        "name": DATASET_NAME,
        "description": "I-SPY1 baseline DCE-MRI (pre, post1, post2) with expert STV tumour masks.",
        "licence": "CC BY 3.0 (ISPY1, ISPY1-Tumor-SEG-Radiomics). See run_manifest.json for attribution.",
        "reference": "doi:10.7937/TCIA.XC7A-QT20; doi:10.7937/K9/TCIA.2016.HdHpgJLK",
    }


def build(src: Path, out_root: Path, n_test: int = 30, seed: int = 42, overwrite: bool = False) -> Path:
    src, out_root = Path(src), Path(out_root)
    out = out_root / DATASET_NAME
    if out.exists():
        if not overwrite:
            raise FileExistsError(f"{out} exists; pass overwrite=True to rebuild")
        shutil.rmtree(out)
    for sub in ("imagesTr", "labelsTr", "imagesTs", "labelsTs", "baselines/resunet"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    report = ConversionReport()
    usable: dict[str, sitk.Image] = {}
    for case in find_cases(src):
        imgs = image_paths(src, case)
        missing = [p.name for p in imgs if not p.exists()]
        if missing:
            report.excluded[case] = f"missing images: {missing}"
            continue
        ref = sitk.ReadImage(str(imgs[0]))
        if not all(same_grid(ref, sitk.ReadImage(str(p))) for p in imgs[1:]):
            report.excluded[case] = "DCE phases are not on one grid"
            continue
        mask, note = align_mask(sitk.ReadImage(str(src / MASKS_DIR / f"{case}.nii.gz")), ref)
        if mask is None:
            report.excluded[case] = note
            continue
        if note != "same grid":
            report.resampled[case] = note
        usable[case] = mask

    report.test = pick_test(list(usable), n_test, seed)
    test = set(report.test)
    for case, mask in usable.items():
        img_dir, lbl_dir = ("imagesTs", "labelsTs") if case in test else ("imagesTr", "labelsTr")
        for k, p in enumerate(image_paths(src, case)):
            shutil.copyfile(p, out / img_dir / f"{case}_{k:04d}.nii.gz")
        sitk.WriteImage(mask, str(out / lbl_dir / f"{case}.nii.gz"), useCompression=True)
        if case in test:
            resunet = src / RESUNET_DIR / f"{case}.nii.gz"
            if resunet.exists():
                ref = sitk.ReadImage(str(image_paths(src, case)[0]))
                aligned, _ = align_mask(sitk.ReadImage(str(resunet)), ref)
                if aligned is not None:
                    sitk.WriteImage(aligned, str(out / "baselines/resunet" / f"{case}.nii.gz"), useCompression=True)
        else:
            report.included.append(case)

    (out / "dataset.json").write_text(json.dumps(dataset_json(len(report.included)), indent=2), encoding="utf-8")
    (out / "conversion_report.json").write_text(
        json.dumps({"n_train": len(report.included), "n_test": len(report.test), "seed": seed,
                    "test_cases": report.test, "resampled": report.resampled, "excluded": report.excluded},
                   indent=2),
        encoding="utf-8",
    )
    RunManifest(
        kind="dataset-build",
        datasets=SOURCE_DATASETS,
        case_ids=report.included + report.test,
        params={"dataset": DATASET_NAME, "n_test": n_test, "seed": seed, "channels": CHANNELS},
        seed=seed,
    ).write(out)
    return out
