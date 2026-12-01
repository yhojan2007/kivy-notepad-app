# Genera el APK de Notepad con Flet.
# Uso (desde la raíz del proyecto):
#   .\build_apk.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (Test-Path ".\venv\Scripts\Activate.ps1") {
    . .\venv\Scripts\Activate.ps1
}

Write-Host "Compilando APK (puede tardar varios minutos la primera vez)..."
flet build apk -v

Write-Host ""
Write-Host "Si terminó bien, busca los .apk en: build\apk\"
Get-ChildItem -Path "build\apk" -Filter "*.apk" -Recurse -ErrorAction SilentlyContinue |
    ForEach-Object { Write-Host " - $($_.FullName)" }
