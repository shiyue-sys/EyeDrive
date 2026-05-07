#!/usr/bin/env python3
"""Create YOLOv5 data files for the bundled VOCData-style dataset."""

# 将数据集转成 YOLOv5 可读的配置

import argparse
from pathlib import Path


CLASS_NAMES = ["face", "smoke", "phone", "drink"]


def read_split(split_file):
    return [line.strip() for line in split_file.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_abs_list(items, dataset_root, output_file):
    lines = []
    for item in items:
        image_path = (dataset_root / item).resolve()
        if not image_path.exists():
            raise FileNotFoundError(f"Missing image from split list: {image_path}")
        lines.append(image_path.as_posix())
    output_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-root", default=r"E:\BaiduNetdiskDownload\dataset", help="Dataset root containing VOCData.")
    parser.add_argument("--output-dir", default=None, help="Directory for generated train/val txt and yaml.")
    args = parser.parse_args()

    dataset_root = Path(args.dataset_root).resolve()
    voc_root = dataset_root / "VOCData"
    if not voc_root.exists():
        raise SystemExit(f"VOCData folder not found: {voc_root}")

    output_dir = Path(args.output_dir).resolve() if args.output_dir else Path(__file__).resolve().parent
    output_dir.mkdir(parents=True, exist_ok=True)

    train_items = read_split(voc_root / "train.txt")
    val_items = read_split(voc_root / "val.txt")

    train_abs = output_dir / "vocdata_train_abs.txt"
    val_abs = output_dir / "vocdata_val_abs.txt"
    data_yaml = output_dir / "vocdata_eyedrive.yaml"

    write_abs_list(train_items, dataset_root, train_abs)
    write_abs_list(val_items, dataset_root, val_abs)

    names_block = "\n".join(f"  {i}: {name}" for i, name in enumerate(CLASS_NAMES))
    data_yaml.write_text(
        f"train: {train_abs.as_posix()}\n"
        f"val: {val_abs.as_posix()}\n\n"
        f"nc: {len(CLASS_NAMES)}\n"
        f"names:\n{names_block}\n",
        encoding="utf-8",
    )

    print(f"train images: {len(train_items)}")
    print(f"val images: {len(val_items)}")
    print(f"wrote: {data_yaml}")


if __name__ == "__main__":
    main()
