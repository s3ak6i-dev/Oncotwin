"""Filesystem layout shared by every command.

Everything heavy lives under ``<repo>/data`` (gitignored). The nnU-Net folders can be
moved elsewhere (for example a Google Drive mount on Colab) with ``ONCOTWIN_DATA``
or the standard ``nnUNet_raw`` / ``nnUNet_preprocessed`` / ``nnUNet_results`` variables.
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ML_ROOT = REPO_ROOT / "ml"
CONFIG_DIR = ML_ROOT / "configs"


def data_root() -> Path:
    return Path(os.environ.get("ONCOTWIN_DATA", REPO_ROOT / "data")).resolve()


def dicom_root() -> Path:
    return data_root() / "dicom"


def nnunet_dirs() -> dict[str, Path]:
    root = data_root()
    return {
        "nnUNet_raw": Path(os.environ.get("nnUNet_raw", root / "nnUNet_raw")),
        "nnUNet_preprocessed": Path(os.environ.get("nnUNet_preprocessed", root / "nnUNet_preprocessed")),
        "nnUNet_results": Path(os.environ.get("nnUNet_results", root / "nnUNet_results")),
    }


def export_nnunet_env() -> dict[str, Path]:
    """Set the nnU-Net environment variables (must happen before importing nnunetv2)."""
    dirs = nnunet_dirs()
    for key, path in dirs.items():
        path.mkdir(parents=True, exist_ok=True)
        os.environ[key] = str(path)
    return dirs
