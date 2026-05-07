#!/usr/bin/env python3
"""One-click EyeDrive YOLOv5 training launcher.

Edit the config block below, then run this file. It prepares the VOCData
dataset config, starts YOLOv5 training, and optionally installs the trained
best.pt back into EyeDrive/weights/best.pt.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime
from pathlib import Path


# =========================
# Edit only this block.
# =========================
YOLOV5_DIR = r"D:\code\yolov5"
DATASET_ROOT = r"E:\BaiduNetdiskDownload\dataset"
PYTHON = r"C:\Users\86173\.conda\envs\python3.8\python.exe"
DEVICE = "0"
EPOCHS = 100
BATCH = 8
IMG = 640
NAME = "eyedrive_vocdata"
WORK_DIR = r"E:\BaiduNetdiskDownload\eyedrive_yolo_work"

# Leave empty for a fresh fine-tune from EyeDrive\weights\best.pt.
# To continue an interrupted run, set this to:
# r"D:\code\yolov5\runs\train\eyedrive_vocdata\weights\last.pt"
RESUME_CHECKPOINT = ""

# Optional extra YOLOv5 train.py args, for example:
# EXTRA_ARGS = ["--workers", "4"]
EXTRA_ARGS: list[str] = []

# Keep True if the trained best.pt should replace EyeDrive\weights\best.pt.
INSTALL_AFTER_TRAINING = True

# Keep True if you double-click this file and want the console to stay open.
PAUSE_AT_END = True
# =========================
# Do not edit below unless you know what you are changing.
# =========================


def run(cmd: list[str], cwd: Path | None = None, env: dict[str, str] | None = None) -> None:
    print("\n> " + " ".join(f'"{x}"' if " " in x else x for x in cmd))
    result = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {result.returncode}")


def check_cuda(python: str, device: str, env: dict[str, str]) -> None:
    if not device or device.lower() == "cpu":
        return

    code = (
        "import sys, torch; "
        "print('torch=' + torch.__version__); "
        "print('cuda_available=' + str(torch.cuda.is_available())); "
        "print('torch_cuda=' + str(torch.version.cuda)); "
        "print('gpu_count=' + str(torch.cuda.device_count())); "
        "print('gpu0=' + (torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NONE')); "
        "sys.exit(0 if torch.cuda.is_available() else 1)"
    )
    run([python, "-c", code], env=env)


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent
    yolo_dir = Path(YOLOV5_DIR).resolve()
    dataset_root = Path(DATASET_ROOT).resolve()
    work_dir = Path(WORK_DIR).resolve()
    python = str(Path(PYTHON).resolve()) if Path(PYTHON).exists() else PYTHON

    train_py = yolo_dir / "train.py"
    if not train_py.exists():
        raise FileNotFoundError(f"YOLOv5 train.py was not found: {train_py}")

    if not (dataset_root / "VOCData").exists():
        raise FileNotFoundError(f"VOCData folder was not found: {dataset_root / 'VOCData'}")

    work_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"
    env["WANDB_MODE"] = "disabled"

    print("EyeDrive Python training launcher")
    print(f"YOLOv5 dir : {yolo_dir}")
    print(f"Dataset    : {dataset_root}")
    print(f"Python     : {python}")
    print(f"Device     : {DEVICE}")
    print(f"Epochs     : {EPOCHS}")
    print(f"Batch      : {BATCH}")
    print(f"Image size : {IMG}")
    print(f"Work dir   : {work_dir}")
    print(f"Install    : {INSTALL_AFTER_TRAINING}")
    if RESUME_CHECKPOINT:
        print(f"Resume     : {RESUME_CHECKPOINT}")

    prepare_py = script_dir / "prepare_vocdata_for_yolov5.py"
    run(
        [
            python,
            str(prepare_py),
            "--dataset-root",
            str(dataset_root),
            "--output-dir",
            str(work_dir),
        ],
        env=env,
    )

    data_yaml = work_dir / "vocdata_eyedrive.yaml"

    source_cfg = project_root / "models" / "yolov5s.yaml"
    cfg_path = work_dir / "yolov5s_eyedrive.yaml"
    shutil.copy2(source_cfg, cfg_path)

    source_weights = project_root / "weights" / "best.pt"
    local_initial_weights = work_dir / "initial_weights.pt"
    shutil.copy2(source_weights, local_initial_weights)

    resume_checkpoint = Path(RESUME_CHECKPOINT).resolve() if RESUME_CHECKPOINT else None
    if resume_checkpoint and not resume_checkpoint.exists():
        raise FileNotFoundError(f"Resume checkpoint was not found: {resume_checkpoint}")

    check_cuda(python, DEVICE, env)

    train_args = [
        python,
        "train.py",
        "--img",
        str(IMG),
        "--batch",
        str(BATCH),
        "--epochs",
        str(EPOCHS),
        "--data",
        str(data_yaml),
        "--cfg",
        str(cfg_path),
        "--weights",
        str(local_initial_weights),
        "--device",
        DEVICE,
        "--name",
        NAME,
        "--exist-ok",
    ]

    if resume_checkpoint:
        train_args += ["--resume", str(resume_checkpoint)]
    train_args += EXTRA_ARGS

    run(train_args, cwd=yolo_dir, env=env)

    trained_best = yolo_dir / "runs" / "train" / NAME / "weights" / "best.pt"
    if not trained_best.exists():
        raise FileNotFoundError(f"Training finished but best.pt was not found: {trained_best}")

    print(f"\nNew best.pt: {trained_best}")

    if INSTALL_AFTER_TRAINING:
        target = project_root / "weights" / "best.pt"
        backup = project_root / "weights" / f"best.backup_{datetime.now():%Y%m%d_%H%M%S}.pt"
        shutil.copy2(target, backup)
        shutil.copy2(trained_best, target)
        print(f"Installed new weights to: {target}")
        print(f"Previous weights backed up to: {backup}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nERROR: {exc}")
        raise
    finally:
        if PAUSE_AT_END:
            input("\nPress Enter to exit...")
