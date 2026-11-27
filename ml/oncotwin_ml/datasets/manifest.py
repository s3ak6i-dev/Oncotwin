"""Run manifests (TRD SR-8 reproducibility, §8.5 MLOps).

Every training / evaluation / export run writes ``run_manifest.json`` next to its outputs:
input datasets with licences and attributions, a hash of the sorted case IDs, the code
git SHA (and whether the tree was dirty), parameters, seed and library versions.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

from ..paths import REPO_ROOT
from .registry import REGISTRY, Registry, licence_summary

MANIFEST_NAME = "run_manifest.json"
_TRACKED_PACKAGES = (
    "torch", "nnunetv2", "SimpleITK", "pydicom", "highdicom", "numpy", "scikit-learn",
    "lightgbm", "openvino", "onnx", "idc-index",
)


def case_ids_hash(case_ids: Iterable[str]) -> str:
    ids = sorted(set(case_ids))
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()


def git_info(repo: Path = REPO_ROOT) -> dict:
    def run(*args: str) -> str | None:
        try:
            out = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.TimeoutExpired):
            return None
        return out.stdout.strip() if out.returncode == 0 else None

    sha = run("rev-parse", "HEAD")
    status = run("status", "--porcelain")
    return {"sha": sha, "dirty": bool(status) if status is not None else None, "branch": run("branch", "--show-current")}


def package_versions() -> dict[str, str | None]:
    versions: dict[str, str | None] = {}
    for name in _TRACKED_PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


@dataclass
class RunManifest:
    kind: str  # "nnunet-train", "seg-eval", "pcr", "export", ...
    datasets: list[str]
    case_ids: list[str]
    params: dict = field(default_factory=dict)
    seed: int | None = None
    commercial_ok_requested: bool = False
    registry: Registry = field(default=REGISTRY, repr=False)

    def build(self) -> dict:
        entries = self.registry.resolve(self.datasets)  # raises LicenceError on non-open data
        lic = licence_summary(entries)
        if self.commercial_ok_requested and not lic["commercial_ok"]:
            # Unreachable while the registry only admits open licences, but kept as a hard stop.
            raise PermissionError("Refusing to tag the model commercial_ok: an input dataset is not commercial-OK.")
        return {
            "schema": "oncotwin.run_manifest/v1",
            "kind": self.kind,
            "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "code": git_info(),
            "inputs": {
                **lic,
                "n_cases": len(set(self.case_ids)),
                "case_ids_sha256": case_ids_hash(self.case_ids),
            },
            "model_tags": {"commercial_ok": lic["commercial_ok"], "licence_class": lic["licence_class"],
                           "stage": "research"},
            "params": self.params,
            "seed": self.seed,
            "environment": {
                "python": sys.version.split()[0],
                "platform": platform.platform(),
                "packages": package_versions(),
            },
        }

    def write(self, out_dir: Path) -> Path:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / MANIFEST_NAME
        path.write_text(json.dumps(self.build(), indent=2, default=str), encoding="utf-8")
        return path


def datasets_from_case_ids(case_ids: Iterable[str], prefix_map: dict[str, str] | None = None) -> list[str]:
    """Infer registry keys from case-ID prefixes (e.g. ``ISPY1_1072`` -> ``ispy1``)."""
    prefix_map = prefix_map or {"ISPY1": "ispy1", "ISPY2": "ispy2", "ACRIN": "acrin_6698",
                                "UCSF": "nact_pilot", "NACT": "nact_pilot", "AMBL": "advanced_mri_breast_lesions"}
    keys: list[str] = []
    for cid in case_ids:
        prefix = cid.split("_")[0].split("-")[0].upper()
        if prefix not in prefix_map:
            raise ValueError(f"Cannot infer dataset for case {cid!r}; pass datasets explicitly")
        if prefix_map[prefix] not in keys:
            keys.append(prefix_map[prefix])
    return keys
