"""DICOM DCE series -> per-phase 3D volumes (SimpleITK images).

Breast DCE series come in two shapes in the open collections:

* one series per phase (e.g. Siemens ``FL3D_T1_SAG`` in some I-SPY1 sites), and
* all phases in one series (e.g. I-SPY1 ``Dynamic-3dfgre``, GE NACT-Pilot: 3 phases x N slices).

:func:`split_phases` handles both: it groups instances by an explicit temporal tag when
present (TemporalPositionIdentifier, TriggerTime, AcquisitionNumber, AcquisitionTime)
and otherwise by repeated slice positions in InstanceNumber order. Geometry is built
from ImagePositionPatient / ImageOrientationPatient / PixelSpacing, not from file order.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pydicom
import SimpleITK as sitk

_TEMPORAL_TAGS = ("TemporalPositionIdentifier", "TriggerTime", "AcquisitionNumber", "AcquisitionTime")


class ConversionError(RuntimeError):
    pass


@dataclass
class Phase:
    index: int
    datasets: list[pydicom.Dataset]
    temporal_key: object = None


def read_series(paths: Iterable[Path], stop_before_pixels: bool = False) -> list[pydicom.Dataset]:
    out = []
    for p in paths:
        try:
            ds = pydicom.dcmread(str(p), stop_before_pixels=stop_before_pixels)
        except pydicom.errors.InvalidDicomError:
            continue
        if "PixelData" in ds or stop_before_pixels:
            out.append(ds)
    if not out:
        raise ConversionError("No readable DICOM image instances")
    return out


def _normal(ds: pydicom.Dataset) -> np.ndarray:
    iop = np.asarray(ds.ImageOrientationPatient, dtype=float)
    return np.cross(iop[:3], iop[3:])


def _slice_pos(ds: pydicom.Dataset, normal: np.ndarray) -> float:
    return float(np.dot(np.asarray(ds.ImagePositionPatient, dtype=float), normal))


def split_phases(datasets: Sequence[pydicom.Dataset]) -> list[Phase]:
    """Group the instances of one or more series into contrast phases, in temporal order."""
    if not datasets:
        raise ConversionError("Empty series")
    normal = _normal(datasets[0])
    positions = {round(_slice_pos(d, normal), 3) for d in datasets}
    n_pos = len(positions)
    if len(datasets) % n_pos != 0:
        raise ConversionError(f"{len(datasets)} instances do not divide into {n_pos} slice positions")
    n_phases = len(datasets) // n_pos
    if n_phases == 1:
        return [Phase(0, list(datasets))]

    for tag in _TEMPORAL_TAGS:
        values = [getattr(d, tag, None) for d in datasets]
        if any(v is None or v == "" for v in values):
            continue
        groups: dict[object, list] = defaultdict(list)
        for d, v in zip(datasets, values, strict=True):
            groups[_sortable(v)].append(d)
        if len(groups) == n_phases and all(len(g) == n_pos for g in groups.values()):
            return [Phase(i, groups[k], k) for i, k in enumerate(sorted(groups))]

    # Fallback: within each slice position, the k-th instance (by InstanceNumber) is phase k.
    by_pos: dict[float, list] = defaultdict(list)
    for d in sorted(datasets, key=lambda d: int(getattr(d, "InstanceNumber", 0) or 0)):
        by_pos[round(_slice_pos(d, normal), 3)].append(d)
    phases = [Phase(i, []) for i in range(n_phases)]
    for pos_list in by_pos.values():
        if len(pos_list) != n_phases:
            raise ConversionError("Inconsistent number of instances per slice position")
        for i, d in enumerate(pos_list):
            phases[i].datasets.append(d)
    return phases


def _sortable(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return str(v)


def phase_to_image(datasets: Sequence[pydicom.Dataset]) -> sitk.Image:
    """Stack the instances of one phase into a float32 SimpleITK image with correct geometry."""
    normal = _normal(datasets[0])
    ordered = sorted(datasets, key=lambda d: _slice_pos(d, normal))
    pos = [_slice_pos(d, normal) for d in ordered]
    if len(ordered) > 1:
        gaps = np.diff(pos)
        if np.any(gaps <= 1e-4):
            raise ConversionError("Duplicate slice positions within one phase")
        spacing_z = float(np.median(gaps))
        if np.max(np.abs(gaps - spacing_z)) > 0.05 * spacing_z + 1e-3:
            raise ConversionError("Irregular slice spacing within one phase")
    else:
        spacing_z = float(getattr(ordered[0], "SpacingBetweenSlices", getattr(ordered[0], "SliceThickness", 1.0)))

    arr = np.stack([_rescaled(d) for d in ordered]).astype(np.float32)  # (z, rows, cols)
    img = sitk.GetImageFromArray(arr)
    iop = np.asarray(ordered[0].ImageOrientationPatient, dtype=float)
    row_dir, col_dir = iop[:3], iop[3:]
    # SimpleITK direction columns: x axis = along a row (column index), y = down columns, z = normal.
    direction = np.stack([row_dir, col_dir, normal], axis=1)
    img.SetDirection(direction.flatten().tolist())
    ps = [float(x) for x in ordered[0].PixelSpacing]  # [row spacing, column spacing]
    img.SetSpacing((ps[1], ps[0], spacing_z))
    img.SetOrigin(tuple(float(x) for x in ordered[0].ImagePositionPatient))
    return img


def _rescaled(ds: pydicom.Dataset) -> np.ndarray:
    a = ds.pixel_array.astype(np.float32)
    slope = float(getattr(ds, "RescaleSlope", 1.0) or 1.0)
    intercept = float(getattr(ds, "RescaleIntercept", 0.0) or 0.0)
    return a * slope + intercept


def load_dce_phases(series_dirs: Sequence[Path]) -> list[sitk.Image]:
    """Load DCE phases from one multi-phase series dir, or several single-phase series dirs.

    Several dirs are treated as phases in the order given (caller sorts them by acquisition
    time / series number).
    """
    images: list[sitk.Image] = []
    for d in series_dirs:
        dss = read_series(sorted(Path(d).glob("*.dcm")) or sorted(p for p in Path(d).iterdir() if p.is_file()))
        images.extend(phase_to_image(p.datasets) for p in split_phases(dss))
    return images


def resample_to(image: sitk.Image, reference: sitk.Image, is_label: bool = False) -> sitk.Image:
    interp = sitk.sitkNearestNeighbor if is_label else sitk.sitkLinear
    pixel = sitk.sitkUInt8 if is_label else sitk.sitkFloat32
    return sitk.Resample(image, reference, sitk.Transform(), interp, 0.0, pixel)


def build_channels(phases: Sequence[sitk.Image], post_index: int = 1, subtraction: bool = False) -> list[sitk.Image]:
    """Return nnU-Net channels on the pre-contrast grid: [pre, post_k] (+ post_k - pre)."""
    if len(phases) <= post_index:
        raise ConversionError(f"Need at least {post_index + 1} DCE phases, got {len(phases)}")
    pre = sitk.Cast(phases[0], sitk.sitkFloat32)
    post = resample_to(phases[post_index], pre)
    chans = [pre, post]
    if subtraction:
        chans.append(sitk.Subtract(post, pre))
    return chans
