"""Generate train_colab.ipynb (keeps the notebook diff-able: edit this file, then re-run it).

    python ml/notebooks/make_colab_notebook.py
"""

import json
from pathlib import Path

REPO = "https://github.com/s3ak6i-dev/Oncotwin.git"
BRANCH = "feat/ml-pipeline"

cells: list[tuple[str, str]] = [
    ("markdown", """# OncoTwin — train the breast-tumour segmentation model on Google Colab

nnU-Net v2 · Dataset501 (I-SPY1 baseline DCE-MRI with **expert** tumour masks, CC BY 3.0) · **research use only**

**Before you start**
1. On your laptop: `oncotwin-ml pack ...` produced `Dataset501_ISPY1Expert.zip` (~2.2 GB). Upload it to Google Drive at `MyDrive/oncotwin/`.
2. *Runtime → Change runtime type → T4 GPU*, then *Runtime → Run all*.

**How sessions work.** Free Colab sessions end after at most ~12 h (sooner if idle). Everything that matters is saved to Drive, so just **re-run all cells** in a new session: finished steps are skipped and training resumes from the last checkpoint (`--c`). Checkpoints are written every 50 epochs, so a disconnect can lose up to 50 epochs of work.

**Reference to beat** (30 held-out test cases): published ResUNet masks, Dice 0.551 (95% CI 0.467–0.632)."""),
    ("code", f"""# ---- Settings ----
FOLD = 0                              # 0..4; train one fold per session
TRAINER = "nnUNetTrainer_250epochs"   # short schedule for the first baseline; "nnUNetTrainer" = 1000 epochs
CONFIG = "3d_fullres"
DATASET_ID = 501
DATASET = "Dataset501_ISPY1Expert"
DRIVE_DIR = "/content/drive/MyDrive/oncotwin"
REPO = "{REPO}"
BRANCH = "{BRANCH}"
"""),
    ("code", """# ---- 1. GPU check ----
import subprocess, torch
if not torch.cuda.is_available():
    raise SystemExit("No GPU. Runtime -> Change runtime type -> T4 GPU, then Runtime -> Run all.")
print(torch.cuda.get_device_name(0), "|", round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1), "GB")
print(subprocess.run(["df", "-h", "/content"], capture_output=True, text=True).stdout)"""),
    ("code", """# ---- 2. Google Drive ----
from google.colab import drive
drive.mount("/content/drive")
import os
os.makedirs(DRIVE_DIR, exist_ok=True)
zip_path = f"{DRIVE_DIR}/{DATASET}.zip"
assert os.path.exists(zip_path), f"Upload {DATASET}.zip to {DRIVE_DIR}/ first"
print("dataset zip:", round(os.path.getsize(zip_path) / 1e9, 2), "GB")"""),
    ("code", """# ---- 3. Install (nnU-Net + OncoTwin tools; torch is preinstalled on Colab) ----
!pip -q install "oncotwin-ml @ git+{REPO}@{BRANCH}#subdirectory=ml"
!pip show nnunetv2 | head -2"""),
    ("code", """# ---- 4. Paths: raw + preprocessed on fast local disk, results (checkpoints) on Drive ----
os.environ["nnUNet_raw"] = "/content/nnUNet_raw"
os.environ["nnUNet_preprocessed"] = "/content/nnUNet_preprocessed"
os.environ["nnUNet_results"] = f"{DRIVE_DIR}/nnUNet_results"
for k in ("nnUNet_raw", "nnUNet_preprocessed", "nnUNet_results"):
    os.makedirs(os.environ[k], exist_ok=True)

raw = f"/content/nnUNet_raw/{DATASET}"
if not os.path.exists(f"{raw}/dataset.json"):
    !unzip -q "{zip_path}" -d /content/nnUNet_raw
print(len(os.listdir(f"{raw}/imagesTr")) // 3, "training cases,", len(os.listdir(f"{raw}/imagesTs")) // 3, "test cases")"""),
    ("code", """# ---- 5. Plan + preprocess (cached on Drive after the first session) ----
pre = f"/content/nnUNet_preprocessed/{DATASET}"
cache = f"{DRIVE_DIR}/{DATASET}_preprocessed.zip"
if os.path.exists(f"{pre}/nnUNetPlans.json"):
    print("preprocessed data already present")
elif os.path.exists(cache):
    !unzip -q "{cache}" -d /content/nnUNet_preprocessed
    print("restored preprocessed data from Drive")
else:
    !nnUNetv2_plan_and_preprocess -d {DATASET_ID} -c {CONFIG} --verify_dataset_integrity -np 2
    !cd /content/nnUNet_preprocessed && zip -q -r -0 "{cache}" "{DATASET}"
    print("preprocessed and cached to Drive")"""),
    ("code", """# ---- 6. Train one fold (resumes automatically) ----
import glob
fold_dir = f"{os.environ['nnUNet_results']}/{DATASET}/{TRAINER}__nnUNetPlans__{CONFIG}/fold_{FOLD}"
done = os.path.exists(f"{fold_dir}/checkpoint_final.pth")
# nnU-Net's --c resumes from checkpoint_latest.pth, or checkpoint_best.pth if no "latest" exists yet
# (latest is only written every 50 epochs; best is updated whenever validation improves).
has_ckpt = any(os.path.exists(f"{fold_dir}/{c}") for c in ("checkpoint_latest.pth", "checkpoint_best.pth"))
resume = "--c" if has_ckpt and not done else ""
if done:
    print("fold", FOLD, "already finished")
else:
    print("starting" if not resume else "resuming", "fold", FOLD, "->", fold_dir)
    !nnUNetv2_train {DATASET_ID} {CONFIG} {FOLD} -tr {TRAINER} --npz {resume}"""),
    ("code", """# ---- 7. Training progress (epoch time tells you how many sessions you need) ----
logs = sorted(glob.glob(f"{fold_dir}/training_log_*.txt"))
if logs:
    lines = open(logs[-1]).read().splitlines()
    print("\\n".join([l for l in lines if "Epoch time" in l or "Pseudo dice" in l or l.startswith("Epoch ")][-9:]))
from IPython.display import Image, display
if os.path.exists(f"{fold_dir}/progress.png"):
    display(Image(f"{fold_dir}/progress.png"))"""),
    ("code", """# ---- 8. Predict the 30 held-out test cases and compare with the published ResUNet ----
assert os.path.exists(f"{fold_dir}/checkpoint_final.pth"), "Training not finished yet: re-run from the top in a new session."
pred = f"/content/pred_fold{FOLD}"
!nnUNetv2_predict -i "{raw}/imagesTs" -o "{pred}" -d {DATASET_ID} -c {CONFIG} -f {FOLD} -tr {TRAINER} -chk checkpoint_final.pth
report = f"{DRIVE_DIR}/reports/fold{FOLD}"
!oncotwin-ml evaluate --ref "{raw}/labelsTs" --pred "nnU-Net fold {FOLD}={pred}" --pred "ResUNet (published)={raw}/baselines/resunet" --out "{report}"
print("report saved to", report)"""),
    ("code", """# ---- 9. Export the model for the laptop (OpenVINO on the NPU/GPU happens there) ----
import shutil, json, datetime
model_root = f"{os.environ['nnUNet_results']}/{DATASET}/{TRAINER}__nnUNetPlans__{CONFIG}"
export = f"/content/export/oncotwin_seg_{DATASET}_fold{FOLD}"
os.makedirs(export, exist_ok=True)
for f in ("dataset.json", "plans.json", "dataset_fingerprint.json"):
    if os.path.exists(f"{model_root}/{f}"):
        shutil.copy(f"{model_root}/{f}", export)
os.makedirs(f"{export}/fold_{FOLD}", exist_ok=True)
shutil.copy(f"{fold_dir}/checkpoint_final.pth", f"{export}/fold_{FOLD}/")
for f in ("run_manifest.json", "conversion_report.json"):
    shutil.copy(f"{raw}/{f}", f"{export}/dataset_{f}")
json.dump({"trainer": TRAINER, "config": CONFIG, "fold": FOLD, "gpu": torch.cuda.get_device_name(0),
           "exported_utc": datetime.datetime.utcnow().isoformat(timespec="seconds"),
           "licence": "Model trained only on CC BY 3.0 data (I-SPY1, ISPY1-Tumor-SEG-Radiomics); see dataset_run_manifest.json",
           "stage": "research"}, open(f"{export}/model_card.json", "w"), indent=2)
out = shutil.make_archive(f"{DRIVE_DIR}/exports/{os.path.basename(export)}", "zip", export)
print("Download from Drive:", out)"""),
]


def main() -> None:
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                     "kernelspec": {"name": "python3", "display_name": "Python 3"},
                     "language_info": {"name": "python"}},
        "cells": [],
    }
    for i, (kind, src) in enumerate(cells):
        cell = {"cell_type": kind, "id": f"c{i:02d}", "metadata": {}, "source": src.splitlines(keepends=True)}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        nb["cells"].append(cell)
    out = Path(__file__).with_name("train_colab.ipynb")
    out.write_text(json.dumps(nb, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
