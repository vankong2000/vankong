$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
Write-Host "[1/4] Checking Python and winget..."
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python 3.10+ is required. Install it from python.org, then rerun." }
Write-Host "[2/4] Installing FFmpeg and Blender (if winget is available)..."
if (Get-Command winget -ErrorAction SilentlyContinue) {
  winget install --id Gyan.FFmpeg --exact --accept-package-agreements --accept-source-agreements
  winget install --id BlenderFoundation.Blender --exact --accept-package-agreements --accept-source-agreements
} else {
  Write-Warning "winget unavailable: install FFmpeg and Blender manually; Python engine setup will continue."
}
Write-Host "[3/4] Creating environment and installing engine..."
py -3 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel
& .\.venv\Scripts\python.exe -m pip install -e .
& .\.venv\Scripts\python.exe -m pip install pytest
Write-Host "[4/4] Verifying Python dependencies..."
& .\.venv\Scripts\python.exe -c "import cv2, numpy, yaml, if_oxygen; print('Python dependencies: OK')"
& .\.venv\Scripts\python.exe -m pytest -q
Write-Host "IF OXYGEN setup complete. Activate with: .\.venv\Scripts\Activate.ps1"
