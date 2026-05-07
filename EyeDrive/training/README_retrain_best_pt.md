# Retrain `weights/best.pt`

This project contains YOLOv5 inference code but not the full YOLOv5 training app.
Use a complete Ultralytics YOLOv5 checkout for training, then copy the resulting
`runs/train/<name>/weights/best.pt` back to `EyeDrive/EyeDrive/weights/best.pt`.

## 1. Dataset format

Prepare a YOLO dataset:

```text
datasets/phone_drink_smoke/
  images/
    train/
    val/
  labels/
    train/
    val/
```

Every image needs a matching `.txt` file in `labels/<split>/`.
Each label line is:

```text
class_id x_center y_center width height
```

All box coordinates are normalized to `0..1`.

The target class order for this app is:

```text
0 phone
1 drink
2 smoke
```

## 2. Train

From the project root, run:

```powershell
cd "E:\BaiduNetdiskDownload\2026036126-参赛总文件夹\2026036126-02 素材与源码\EyeDrive--让AI读懂你的驾驶状态\EyeDrive\EyeDrive"

.\training\run_train_phone_drink_smoke.ps1 `
  -YoloV5Dir "D:\code\yolov5" `
  -DatasetRoot "E:\datasets\phone_drink_smoke" `
  -Epochs 100 `
  -Batch 16 `
  -InstallAfterTraining
```

The script fine-tunes from the current `weights/best.pt` by default. To train
from COCO-pretrained YOLOv5s instead, pass `-InitialWeights "D:\code\yolov5\yolov5s.pt"`.

## 3. Use the new weights

If you did not pass `-InstallAfterTraining`, copy the trained file manually:

```text
D:\code\yolov5\runs\train\eyedrive_phone_drink_smoke\weights\best.pt
```

to:

```text
EyeDrive/EyeDrive/weights/best.pt
```

## 4. Quick test without replacing the current model

You can point the app to a candidate weight file:

```powershell
$env:EYEDRIVE_WEIGHTS="D:\code\yolov5\runs\train\eyedrive_phone_drink_smoke\weights\best.pt"
python main_new.py
```

Optional inference knobs:

```powershell
$env:EYEDRIVE_CONF_THRES="0.25"
$env:EYEDRIVE_IOU_THRES="0.45"
$env:EYEDRIVE_DEVICE="0"
```
