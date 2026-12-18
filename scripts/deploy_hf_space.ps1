param(
    [Parameter(Mandatory = $true)]
    [string]$SpaceUrl
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$staging = Join-Path $root '.taste-skill\hf-space-staging'
$python = Join-Path $root 'api\venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { $python = 'python' }

& $python (Join-Path $root 'scripts\prepare_hf_space.py') --output $staging
if ($LASTEXITCODE) { throw 'Khong tao duoc thu muc staging cho Hugging Face Spaces.' }

Push-Location $staging
try {
    if (-not (Test-Path '.git')) {
        git init -b main
        if ($LASTEXITCODE) { throw 'git init that bai.' }
    }
    $remotes = git remote
    if ($remotes -contains 'space') {
        git remote set-url space $SpaceUrl
    } else {
        git remote add space $SpaceUrl
    }
    git add -A
    $pending = git status --porcelain
    if ($pending) {
        git commit -m "deploy: PBL4 Smart Outdoor Garden (API + Web + MQTT + 6-class MobileNetV2)"
        if ($LASTEXITCODE) { throw 'git commit that bai.' }
    }
    Write-Output "Dang push len Hugging Face Space: $SpaceUrl ..."
    Write-Output "Neu duoc hoi mat khau, nhap Username Hugging Face va Access Token (quyen Write)."
    git push -u space main --force
    if ($LASTEXITCODE) { throw 'git push len Hugging Face Space that bai.' }
    Write-Output "Push thanh cong! Mo trang Space tren Hugging Face de xem Docker build va kiem tra /health."
} finally {
    Pop-Location
}
