# pull-all.ps1 — lanceur Windows de pull-all.sh (mise à jour de tous les dépôts HealthPlatform).
#
# Usage, depuis PowerShell :
#   .\Tools\repos\pull-all.ps1                 # fetch + mise à jour --ff-only de la branche courante
#   .\Tools\repos\pull-all.ps1 --fetch-only    # fetch seulement
#   .\Tools\repos\pull-all.ps1 --forge-only    # seulement les dépôts automatisés par la forge
#
# Pourquoi un lanceur : dans PowerShell, `bash` peut désigner C:\Windows\System32\bash.exe
# (WSL), qui ne voit ni les identifiants Git de Windows ni `gh`. On appelle donc
# explicitement le bash livré avec Git for Windows.

$ErrorActionPreference = 'Stop'

$git = (Get-Command git.exe -ErrorAction SilentlyContinue).Source
if (-not $git) { Write-Error "git.exe introuvable dans le PATH : installer Git for Windows." }

# git.exe vit dans <Git>\cmd, <Git>\bin ou <Git>\mingw64\bin selon l'installation.
$dir = Split-Path $git
$candidates = @(
    (Join-Path $dir '..\bin\bash.exe'),
    (Join-Path $dir '..\..\bin\bash.exe'),
    (Join-Path $dir 'bash.exe')
)
$bash = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $bash) { Write-Error "bash.exe de Git for Windows introuvable à côté de $git." }

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
& (Resolve-Path $bash) (Join-Path $PSScriptRoot 'pull-all.sh') @args
exit $LASTEXITCODE
