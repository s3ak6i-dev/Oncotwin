# OncoTwin ML

Open-data training pipeline for breast-MRI tumour segmentation (nnU-Net v2). **Research use only.**
See [docs/data-and-training-plan.md](../docs/data-and-training-plan.md) for the datasets, licences and plan.

Rules: only openly licensed data (CC BY / CC0; enforced by `oncotwin_ml/datasets/registry.py`), only OSI-licensed
dependencies, training on free Google Colab, inference on the laptop.

## Stage A: first model (I-SPY1 expert masks)

### 1. Laptop: build the dataset

```sh
cd ml
python -m venv .venv && .venv/Scripts/activate                       # Linux/macOS: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e ".[dev]" -c constraints-windows-sac.txt               # the -c pins are only for Windows Smart App Control

export ONCOTWIN_DATA=../data                                         # where data/raw lives
oncotwin-ml build-ispy1-expert --src $ONCOTWIN_DATA/raw/ispy1_tumor_seg_radiomics
oncotwin-ml pack --dataset-dir $ONCOTWIN_DATA/nnUNet_raw/Dataset501_ISPY1Expert --out $ONCOTWIN_DATA/colab
```

This gives `Dataset501_ISPY1Expert`: 163 cases × 3 DCE phases (pre, post-1, post-2; 1 mm, z-scored).
- 133 cases for training and 30 fixed held-out test cases (seed 42), listed in `conversion_report.json`.
- Two masks that were not on their image grid (ISPY1_1184, ISPY1_1237) are resampled; their volume is preserved within 1%.
- `run_manifest.json` records the datasets, licences, case-ID hash and code version.

The download of the expert masks themselves is described in `data/raw/ispy1_tumor_seg_radiomics/README.md`.

### 2. Colab: train

1. Upload `data/colab/Dataset501_ISPY1Expert.zip` (2.3 GB) to Google Drive at `MyDrive/oncotwin/`.
2. Open [`notebooks/train_colab.ipynb`](notebooks/train_colab.ipynb) in Colab
   (File → Open notebook → GitHub → this repo, branch `feat/ml-pipeline`).
3. Runtime → Change runtime type → **T4 GPU**, then Runtime → **Run all**.
4. If the session ends, re-run all cells. Finished steps are skipped and training resumes from the last checkpoint.
5. When fold 0 finishes, the notebook evaluates on the 30 test cases and saves `MyDrive/oncotwin/exports/*.zip`.

Edit the notebook through `notebooks/make_colab_notebook.py` and regenerate it; don't hand-edit the JSON.

### Reference to beat

On the 30 held-out test cases, the published automatic ResUNet masks (Chitalia et al. 2022) score:

| System | Dice mean (95% CI) | Dice median | HD95 median | Volume rel. error median |
|---|---|---|---|---|
| ResUNet (published) | 0.551 (0.467–0.632) | 0.593 | 32.1 mm | −2.5% |

## Commands

| Command | What it does |
|---|---|
| `oncotwin-ml build-ispy1-expert` | Build nnU-Net Dataset501 from ISPY1-Tumor-SEG-Radiomics |
| `oncotwin-ml evaluate --ref DIR --pred NAME=DIR ...` | Dice, HD95 and volume error with bootstrap 95% CIs → `seg_eval.json` / `.md` |
| `oncotwin-ml pack` | Zip a dataset folder for Google Drive |

## Laptop notes (Windows, Smart App Control on)

- Smart App Control blocks the PyTorch Intel-GPU (XPU) wheels, so train on Colab, not on the Arc GPU.
- Use the pins in `constraints-windows-sac.txt` (some newer native wheels are blocked).

## Not done yet

- OpenVINO export and NPU/GPU inference on the laptop
- pCR baseline (clinical-only vs imaging + clinical)
- Stage B/C data (I-SPY2 / ACRIN-6698 batches)
- Unit tests for DICOM conversion (`convert/dicom_volume.py` is not wired in yet)
