import json

import numpy as np
import SimpleITK as sitk

from oncotwin_ml.convert import ispy1_expert as conv
from oncotwin_ml.evaluate.seg_metrics import bootstrap_ci, case_metrics, dice, evaluate_folder, hd95


def _img(shape_zyx, spacing=(1.0, 1.0, 1.0), fill=None):
    arr = np.zeros(shape_zyx, dtype=np.float32) if fill is None else fill
    im = sitk.GetImageFromArray(arr)
    im.SetSpacing(spacing)
    return im


def _cube_mask(shape_zyx, lo, hi, spacing=(1.0, 1.0, 1.0)):
    arr = np.zeros(shape_zyx, dtype=np.uint8)
    arr[lo:hi, lo:hi, lo:hi] = 1
    return _img(shape_zyx, spacing, arr)


def _fake_source(root, cases, mismatched=()):
    for c in cases:
        d = root / conv.IMAGES_DIR / c
        d.mkdir(parents=True)
        for k in range(3):
            sitk.WriteImage(_img((20, 20, 20), fill=np.random.rand(20, 20, 20).astype(np.float32)),
                            str(d / f"{c}_DCE_000{k}_N3_zscored.nii.gz"))
        for sub in (conv.MASKS_DIR, conv.RESUNET_DIR):
            (root / sub).mkdir(exist_ok=True)
            if c in mismatched:  # same physical cube on a coarser 2 mm grid
                m = _cube_mask((10, 10, 10), 3, 7, spacing=(2.0, 2.0, 2.0))
            else:
                m = _cube_mask((20, 20, 20), 6, 14)
            sitk.WriteImage(m, str(root / sub / f"{c}.nii.gz"))


def test_build_splits_and_aligns(tmp_path):
    cases = [f"ISPY1_{1000 + i}" for i in range(10)]
    _fake_source(tmp_path / "src", cases, mismatched={"ISPY1_1003"})
    out = conv.build(tmp_path / "src", tmp_path / "raw", n_test=3, seed=1)

    report = json.loads((out / "conversion_report.json").read_text())
    assert report["n_train"] == 7 and report["n_test"] == 3
    assert not set(report["test_cases"]) & {p.name.split("_000")[0] for p in (out / "imagesTr").iterdir()}
    assert "ISPY1_1003" in report["resampled"] and not report["excluded"]
    assert len(list((out / "imagesTr").glob("*.nii.gz"))) == 7 * 3
    assert len(list((out / "labelsTs").glob("*.nii.gz"))) == 3
    assert len(list((out / "baselines" / "resunet").glob("*.nii.gz"))) == 3

    ds = json.loads((out / "dataset.json").read_text())
    assert ds["numTraining"] == 7 and ds["labels"] == {"background": 0, "tumour": 1}
    manifest = json.loads((out / "run_manifest.json").read_text())
    assert manifest["model_tags"]["commercial_ok"] is True

    # every label sits on its image grid and is binary uint8
    for lbl in (out / "labelsTr").glob("*.nii.gz"):
        m = sitk.ReadImage(str(lbl))
        im = sitk.ReadImage(str(out / "imagesTr" / lbl.name.replace(".nii.gz", "_0000.nii.gz")))
        assert conv.same_grid(m, im) and m.GetPixelID() == sitk.sitkUInt8
        assert set(np.unique(sitk.GetArrayViewFromImage(m))) <= {0, 1}


def test_test_split_is_stable():
    cases = [f"c{i}" for i in range(50)]
    assert conv.pick_test(cases, 10, 42) == conv.pick_test(list(reversed(cases)), 10, 42)


def test_align_rejects_non_overlapping_mask():
    ref = _img((20, 20, 20))
    far = _cube_mask((20, 20, 20), 6, 14)
    far.SetOrigin((500.0, 500.0, 500.0))
    mask, reason = conv.align_mask(far, ref)
    assert mask is None and "empty" in reason


def test_metrics_known_values():
    a = np.zeros((10, 10, 10), np.uint8)
    b = a.copy()
    a[2:6, 2:6, 2:6] = 1
    b[2:6, 2:6, 3:7] = 1  # shifted by one voxel along x
    assert dice(a, a) == 1.0
    assert abs(dice(a, b) - 0.75) < 1e-9
    assert hd95(a, b, (1.0, 1.0, 1.0)) <= 1.0 + 1e-9
    assert np.isnan(hd95(a, np.zeros_like(a), (1.0, 1.0, 1.0)))
    m = case_metrics(_img((10, 10, 10), fill=a), _img((10, 10, 10), fill=a))
    assert m["dice"] == 1.0 and m["volume_abs_err_ml"] == 0.0
    lo, hi = bootstrap_ci([0.7, 0.8, 0.9])
    assert 0.7 - 1e-9 <= lo <= hi <= 0.9 + 1e-9


def test_evaluate_folder(tmp_path):
    ref, pred = tmp_path / "ref", tmp_path / "pred"
    ref.mkdir()
    pred.mkdir()
    for c in ("a", "b"):
        sitk.WriteImage(_cube_mask((12, 12, 12), 3, 9), str(ref / f"{c}.nii.gz"))
    sitk.WriteImage(_cube_mask((12, 12, 12), 3, 9), str(pred / "a.nii.gz"))
    res = evaluate_folder(pred, ref)
    assert res["summary"]["n_cases"] == 1 and res["missing_predictions"] == ["b.nii.gz"]
