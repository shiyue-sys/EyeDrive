#!/usr/bin/env python3
"""Remap YOLO label ids from a downloaded dataset to phone/drink/smoke.

Example:
    python training/normalize_yolo_labels.py --dataset datasets/raw_driver --source-data datasets/raw_driver/data.yaml --output datasets/phone_drink_smoke
"""

# 统一数据集的标签

import argparse
import shutil
from pathlib import Path

import yaml


ALIASES = {
    "phone": "phone",
    "cellphone": "phone",
    "cell_phone": "phone",
    "mobile": "phone",
    "mobile_phone": "phone",
    "using_phone": "phone",
    "use_phone": "phone",
    "texting": "phone",
    "calling": "phone",
    "drink": "drink",
    "drinking": "drink",
    "cup": "drink",
    "bottle": "drink",
    "water_bottle": "drink",
    "smoke": "smoke",
    "smoking": "smoke",
    "cigarette": "smoke",
}
TARGET_NAMES = ["phone", "drink", "smoke"]
TARGET_TO_ID = {name: i for i, name in enumerate(TARGET_NAMES)}


def normalize_name(name):
    key = str(name).strip().lower().replace("-", "_").replace(" ", "_")
    return ALIASES.get(key)


def read_names(data_yaml):
    with open(data_yaml, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    names = data["names"]
    if isinstance(names, dict):
        return {int(k): str(v) for k, v in names.items()}
    return {i: str(v) for i, v in enumerate(names)}


def remap_label_file(src, dst, id_map):
    out_lines = []
    for line in src.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split()
        old_id = int(float(parts[0]))
        if old_id not in id_map:
            continue
        parts[0] = str(id_map[old_id])
        out_lines.append(" ".join(parts))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out_lines) + ("\n" if out_lines else ""), encoding="utf-8")


def copy_images(dataset, output):
    for split in ("train", "val", "test"):
        src_dir = dataset / "images" / split
        if not src_dir.exists():
            continue
        dst_dir = output / "images" / split
        dst_dir.mkdir(parents=True, exist_ok=True)
        for image in src_dir.iterdir():
            if image.is_file():
                shutil.copy2(image, dst_dir / image.name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", required=True, help="Source YOLO dataset root.")
    parser.add_argument("--source-data", required=True, help="Source data.yaml with original class names.")
    parser.add_argument("--output", required=True, help="Output YOLO dataset root.")
    args = parser.parse_args()

    dataset = Path(args.dataset).resolve()
    output = Path(args.output).resolve()
    source_names = read_names(args.source_data)

    id_map = {}
    for old_id, old_name in source_names.items():
        normalized = normalize_name(old_name)
        if normalized in TARGET_TO_ID:
            id_map[old_id] = TARGET_TO_ID[normalized]

    if not id_map:
        raise SystemExit("No source labels matched phone/drink/smoke aliases.")

    copy_images(dataset, output)

    for split in ("train", "val", "test"):
        src_dir = dataset / "labels" / split
        if not src_dir.exists():
            continue
        for label_file in src_dir.glob("*.txt"):
            dst = output / "labels" / split / label_file.name
            remap_label_file(label_file, dst, id_map)

    data_yaml = output / "data.yaml"
    data_yaml.write_text(
        "train: images/train\n"
        "val: images/val\n\n"
        "nc: 3\n"
        "names:\n"
        "  0: phone\n"
        "  1: drink\n"
        "  2: smoke\n",
        encoding="utf-8",
    )
    print(f"Wrote normalized dataset to {output}")


if __name__ == "__main__":
    main()
