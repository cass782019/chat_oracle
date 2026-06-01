# =====================================================================
# Adversarial Review Harness - Wrapper Windows (PowerShell)
# =====================================================================
# Acha o git-bash e delega pro install.sh. Passa flags adiante.
#   .\install.ps1                 instala
#   .\install.ps1 -DryRun         dry-run
#   .\install.ps1 -Force          sobrescreve payload
#   .\install.ps1 -NoSmoke        pula smoke test
#   .\install.ps1 -Uninstall      desinstala
# =====================================================================
[CmdletBinding()]
param(
    [switch]$DryRun,
    [switch]$Force,
    [switch]$NoSmoke,
    [switch]$Uninstall,
    [switch]$Help
)

$ErrorActionPreference = 'Stop'
$pkgDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$installSh = Join-Path $pkgDir 'install.sh'

function Fail($msg) {
    Write-Host "[erro] $msg" -ForegroundColor Red
    exit 1
}

if ($Help) {
    Get-Content $MyInvocation.MyCommand.Path | Select-Object -First 14 |
        ForEach-Object { $_ -replace '^# ?', '' }
    exit 0
}

if (-not (Test-Path $installSh)) {
    Fail "install.sh nao encontrado em $pkgDir - pacote incompleto?"
}

# --- localizar bash (git-bash) ---
$bash = $null
$cmd = Get-Command bash -ErrorAction SilentlyContinue
if ($cmd) { $bash = $cmd.Source }

if (-not $bash) {
    $candidates = @(
        "$env:ProgramFiles\Git\bin\bash.exe",
        "$env:ProgramFiles\Git\usr\bin\bash.exe",
        "${env:ProgramFiles(x86)}\Git\bin\bash.exe",
        "$env:LOCALAPPDATA\Programs\Git\bin\bash.exe"
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) { $bash = $c; break }
    }
}

if (-not $bash) {
    Write-Host "[erro] bash (git-bash) nao encontrado." -ForegroundColor Red
    Write-Host "       Instale o Git for Windows:  winget install Git.Git" -ForegroundColor Yellow
    Write-Host "       Depois rode este script de novo." -ForegroundColor Yellow
    exit 1
}

Write-Host "[ok]   bash encontrado: $bash" -ForegroundColor Green

# --- montar flags ---
$shArgs = @()
if ($DryRun)    { $shArgs += '--dry-run' }
if ($Force)     { $shArgs += '--force' }
if ($NoSmoke)   { $shArgs += '--no-smoke' }
if ($Uninstall) { $shArgs += '--uninstall' }

# --- converter caminho Windows -> POSIX para o bash ---
$installShPosix = $installSh -replace '\\', '/'
if ($installShPosix -match '^([A-Za-z]):(.*)$') {
    $installShPosix = '/' + $matches[1].ToLower() + $matches[2]
}

Write-Host "[..]   delegando para install.sh ..." -ForegroundColor DarkGray
Write-Host ""

& $bash $installShPosix @shArgs
$rc = $LASTEXITCODE

Write-Host ""
if ($rc -eq 0) {
    Write-Host "[ok]   install.ps1 concluido (exit 0)" -ForegroundColor Green
} else {
    Write-Host "[erro] install.sh saiu com codigo $rc" -ForegroundColor Red
}
exit $rc
