"""`oncotwin-ml` command line.

    oncotwin-ml build-ispy1-expert --src data/raw/ispy1_tumor_seg_radiomics [--out data/nnUNet_raw]
    oncotwin-ml evaluate --ref <labelsTs> --pred "nnU-Net fold 0=<pred dir>" --pred "ResUNet=<dir>" --out <dir>
    oncotwin-ml pack --dataset-dir data/nnUNet_raw/Dataset501_ISPY1Expert --out data/colab
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from oncotwin_ml import paths


def _build(args: argparse.Namespace) -> int:
    from oncotwin_ml.convert.ispy1_expert import build

    out_root = Path(args.out) if args.out else paths.nnunet_dirs()["nnUNet_raw"]
    out = build(Path(args.src), out_root, n_test=args.n_test, seed=args.seed, overwrite=args.overwrite)
    report = (out / "conversion_report.json").read_text(encoding="utf-8")
    print(f"Wrote {out}\n{report}")
    return 0


def _evaluate(args: argparse.Namespace) -> int:
    from oncotwin_ml.evaluate.seg_metrics import evaluate_folder, to_markdown, write_report

    results = {}
    for spec in args.pred:
        name, _, folder = spec.partition("=")
        if not folder:
            name, folder = Path(spec).name, spec
        results[name] = evaluate_folder(Path(folder), Path(args.ref))
        if results[name]["missing_predictions"]:
            print(f"warning: {name}: {len(results[name]['missing_predictions'])} cases have no prediction",
                  file=sys.stderr)
    write_report(results, Path(args.out))
    print(to_markdown(results))
    return 0


def _pack(args: argparse.Namespace) -> int:
    src = Path(args.dataset_dir)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    # .nii.gz files are already compressed, so the zip is about the same size as the folder.
    archive = shutil.make_archive(str(out / src.name), "zip", root_dir=src.parent, base_dir=src.name)
    print(f"Wrote {archive} ({Path(archive).stat().st_size / 1e9:.2f} GB). Upload it to Google Drive: "
          "MyDrive/oncotwin/")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="oncotwin-ml", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build-ispy1-expert", help="Build nnU-Net Dataset501 from ISPY1-Tumor-SEG-Radiomics")
    b.add_argument("--src", required=True)
    b.add_argument("--out", help="nnUNet_raw folder (default: from ONCOTWIN_DATA / nnUNet_raw)")
    b.add_argument("--n-test", type=int, default=30)
    b.add_argument("--seed", type=int, default=42)
    b.add_argument("--overwrite", action="store_true")
    b.set_defaults(func=_build)

    e = sub.add_parser("evaluate", help="Dice / HD95 / volume error vs reference masks")
    e.add_argument("--ref", required=True, help="folder of reference masks (e.g. labelsTs)")
    e.add_argument("--pred", required=True, action="append", help="NAME=FOLDER, repeatable")
    e.add_argument("--out", required=True)
    e.set_defaults(func=_evaluate)

    p = sub.add_parser("pack", help="Zip a dataset folder for upload to Google Drive")
    p.add_argument("--dataset-dir", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(func=_pack)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
