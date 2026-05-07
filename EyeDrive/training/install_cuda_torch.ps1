param(
    [string]$Python = "python",
    [string]$DownloadDir = "E:\BaiduNetdiskDownload\torch_wheels",
    [switch]$SkipDownload
)

$ErrorActionPreference = "Stop"

$PythonTag = (& $Python -c "import sys; print(f'cp{sys.version_info.major}{sys.version_info.minor}')").Trim()
if ($PythonTag -ne "cp38") {
    throw "This installer is for Python 3.8 wheels, but the selected Python is $PythonTag."
}

New-Item -ItemType Directory -Force -Path $DownloadDir | Out-Null

$Wheels = @(
    @{
        Name = "torch-2.4.1+cu121-cp38-cp38-win_amd64.whl"
        Url = "https://download-r2.pytorch.org/whl/cu121/torch-2.4.1%2Bcu121-cp38-cp38-win_amd64.whl"
    },
    @{
        Name = "torchvision-0.19.1+cu121-cp38-cp38-win_amd64.whl"
        Url = "https://download-r2.pytorch.org/whl/cu121/torchvision-0.19.1%2Bcu121-cp38-cp38-win_amd64.whl"
    }
)

$WheelPaths = @()
foreach ($Wheel in $Wheels) {
    $Target = Join-Path $DownloadDir $Wheel.Name
    $WheelPaths += $Target

    if ($SkipDownload -and (Test-Path -LiteralPath $Target)) {
        Write-Host "Using existing wheel: $Target"
        continue
    }

    Write-Host "Downloading $($Wheel.Name)"
    & curl.exe `
        --location `
        --fail `
        --retry 20 `
        --retry-delay 5 `
        --connect-timeout 30 `
        --http1.1 `
        --ssl-no-revoke `
        -k `
        --continue-at - `
        --output $Target `
        $Wheel.Url

    if ($LASTEXITCODE -ne 0) {
        throw "Download failed: $($Wheel.Url)"
    }
}

& $Python -m pip install --force-reinstall --no-deps $WheelPaths
if ($LASTEXITCODE -ne 0) {
    throw "PyTorch CUDA wheel installation failed."
}

& $Python -c "import torch; print('torch=' + torch.__version__); print('cuda_available=' + str(torch.cuda.is_available())); print('torch_cuda=' + str(torch.version.cuda)); print('gpu0=' + (torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'NONE'))"
if ($LASTEXITCODE -ne 0) {
    throw "CUDA verification failed."
}
