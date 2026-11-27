"""Segmentation metrics: Dice, HD95 and volume error, with bootstrap confidence intervals."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import SimpleITK as sitk
from scipy import ndimage


def dice(pred: np.ndarray, ref: np.ndarray) -> float:
    p, r = pred > 0, ref > 0
    denom = p.sum() + r.sum()
    return 1.0 if denom == 0 else float(2.0 * np.logical_and(p, r).sum() / denom)


def _surface(mask: np.ndarray) -> np.ndarray:
    return np.logical_xor(mask, ndimage.binary_erosion(mask))


def hd95(pred: np.ndarray, ref: np.ndarray, spacing_zyx: tuple[float, float, float]) -> float:
    """95th-percentile symmetric surface distance in mm. NaN if exactly one mask is empty."""
    p, r = pred > 0, ref > 0
    if not p.any() and not r.any():
        return 0.0
    if not p.any() or not r.any():
        return float("nan")
    sp, sr = _surface(p), _surface(r)
    dist_to_r = ndimage.distance_transform_edt(~sr, sampling=spacing_zyx)
    dist_to_p = ndimage.distance_transform_edt(~sp, sampling=spacing_zyx)
    distances = np.concatenate([dist_to_r[sp], dist_to_p[sr]])
    return float(np.percentile(distances, 95))


def case_metrics(pred_img: sitk.Image, ref_img: sitk.Image) -> dict:
    pred = sitk.GetArrayFromImage(pred_img)
    ref = sitk.GetArrayFromImage(ref_img)
    if pred.shape != ref.shape:
        raise ValueError(f"shape mismatch {pred.shape} vs {ref.shape}")
    spacing_zyx = tuple(reversed(ref_img.GetSpacing()))
    voxel_ml = float(np.prod(ref_img.GetSpacing())) / 1000.0
    v_pred, v_ref = float((pred > 0).sum()) * voxel_ml, float((ref > 0).sum()) * voxel_ml
    return {
        "dice": dice(pred, ref),
        "hd95_mm": hd95(pred, ref, spacing_zyx),
        "volume_pred_ml": v_pred,
        "volume_ref_ml": v_ref,
        "volume_abs_err_ml": abs(v_pred - v_ref),
        "volume_rel_err": (v_pred - v_ref) / v_ref if v_ref else float("nan"),
    }


def bootstrap_ci(values: list[float], n_boot: int = 2000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    vals = np.asarray([v for v in values if not np.isnan(v)], dtype=float)
    if vals.size == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    means = rng.choice(vals, size=(n_boot, vals.size), replace=True).mean(axis=1)
    return (float(np.percentile(means, 100 * alpha / 2)), float(np.percentile(means, 100 * (1 - alpha / 2))))


def summarise(rows: list[dict]) -> dict:
    out = {"n_cases": len(rows)}
    for key in ("dice", "hd95_mm", "volume_abs_err_ml", "volume_rel_err"):
        vals = [r[key] for r in rows]
        clean = [v for v in vals if not np.isnan(v)]
        lo, hi = bootstrap_ci(vals)
        out[key] = {"mean": float(np.mean(clean)) if clean else float("nan"),
                    "median": float(np.median(clean)) if clean else float("nan"),
                    "ci95": [lo, hi], "n_nan": len(vals) - len(clean)}
    return out


def evaluate_folder(pred_dir: Path, ref_dir: Path) -> dict:
    pred_dir, ref_dir = Path(pred_dir), Path(ref_dir)
    rows, missing = [], []
    for ref_path in sorted(ref_dir.glob("*.nii.gz")):
        pred_path = pred_dir / ref_path.name
        if not pred_path.exists():
            missing.append(ref_path.name)
            continue
        row = case_metrics(sitk.ReadImage(str(pred_path)), sitk.ReadImage(str(ref_path)))
        rows.append({"case": ref_path.name[: -len(".nii.gz")], **row})
    return {"summary": summarise(rows), "missing_predictions": missing, "cases": rows}


def to_markdown(results: dict[str, dict]) -> str:
    """Compare several evaluated systems, e.g. {"nnU-Net fold 0": res, "ResUNet (published)": res}."""
    lines = ["| System | n | Dice mean (95% CI) | Dice median | HD95 mm median | Volume rel. error median |",
             "|---|---|---|---|---|---|"]
    for name, res in results.items():
        s = res["summary"]
        d = s["dice"]
        lines.append(
            f"| {name} | {s['n_cases']} | {d['mean']:.3f} ({d['ci95'][0]:.3f}–{d['ci95'][1]:.3f}) | "
            f"{d['median']:.3f} | {s['hd95_mm']['median']:.1f} | {s['volume_rel_err']['median']:+.1%} |"
        )
    return "\n".join(lines) + "\n"


def write_report(results: dict[str, dict], out_dir: Path) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "seg_eval.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (out_dir / "seg_eval.md").write_text(to_markdown(results), encoding="utf-8")
