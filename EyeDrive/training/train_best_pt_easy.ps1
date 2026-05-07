param(
    [switch]$NoInstall
)

$ErrorActionPreference = "Stop"

# =========================
# Edit only this block.
# =========================
$YoloV5Dir = "D:\code\yolov5"
$DatasetRoot = "E:\BaiduNetdiskDownload\dataset"
$Python = "C:\Users\86173\.conda\envs\python3.8\python.exe"
$Device = "0"
$Epochs = 100
$Batch = 8
$Img = 640
$WorkDir = "E:\BaiduNetdiskDownload\eyedrive_yolo_work"

# Leave empty for a fresh fine-tune from EyeDrive\weights\best.pt.
# To continue an interrupted run, set this to:
# D:\code\yolov5\runs\train\eyedrive_vocdata\weights\last.pt
$ResumeCheckpoint = ""

# Optional extra YOLOv5 train.py args, for example:
# "--workers 4"
$ExtraArgs = ""

# Keep $true if you want the trained best.pt to replace EyeDrive\weights\best.pt.
$InstallAfterTraining = $true
# =========================
# Do not edit below unless you know what you are changing.
# =========================

if ($NoInstall) {
    $InstallAfterTraining = $false
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TrainScript = Join-Path $ScriptDir "run_train_vocdata.ps1"

if (-not (Test-Path -LiteralPath $TrainScript)) {
    throw "run_train_vocdata.ps1 was not found: $TrainScript"
}

Write-Host "EyeDrive easy training launcher"
Write-Host "YOLOv5 dir : $YoloV5Dir"
Write-Host "Dataset    : $DatasetRoot"
Write-Host "Python     : $Python"
Write-Host "Device     : $Device"
Write-Host "Epochs     : $Epochs"
Write-Host "Batch      : $Batch"
Write-Host "Image size : $Img"
Write-Host "Work dir   : $WorkDir"
if (-not [string]::IsNullOrWhiteSpace($ResumeCheckpoint)) {
    Write-Host "Resume     : $ResumeCheckpoint"
}
Write-Host "Install    : $InstallAfterTraining"

$TrainArgs = @(
    "-YoloV5Dir", $YoloV5Dir,
    "-DatasetRoot", $DatasetRoot,
    "-Python", $Python,
    "-Device", $Device,
    "-Epochs", $Epochs,
    "-Batch", $Batch,
    "-Img", $Img,
    "-WorkDir", $WorkDir
)

if (-not [string]::IsNullOrWhiteSpace($ResumeCheckpoint)) {
    $TrainArgs += @("-ResumeCheckpoint", $ResumeCheckpoint)
}

if (-not [string]::IsNullOrWhiteSpace($ExtraArgs)) {
    $TrainArgs += @("-ExtraArgs", $ExtraArgs)
}

if ($InstallAfterTraining) {
    $TrainArgs += "-InstallAfterTraining"
}

& $TrainScript @TrainArgs
