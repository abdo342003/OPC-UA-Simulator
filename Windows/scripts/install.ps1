#Requires -Version 5.1
<#
.SYNOPSIS
    Script d'installation de l'environnement OPC UA Simulation
.DESCRIPTION
    Ce script installe Python (si nécessaire), crée un environnement virtuel,
    installe les dépendances et configure les services.
.NOTES
    Auteur: Simulation OPC UA
    Version: 1.0
#>

param(
    [switch]$SkipPythonCheck,
    [switch]$Force,
    [string]$PythonVersion = "3.11"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# Couleurs pour l'affichage
function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

function Write-Step($message) {
    Write-Host "`n[" -NoNewline
    Write-Host "STEP" -ForegroundColor Cyan -NoNewline
    Write-Host "] $message"
}

function Write-Success($message) {
    Write-Host "[" -NoNewline
    Write-Host "OK" -ForegroundColor Green -NoNewline
    Write-Host "] $message"
}

function Write-Error($message) {
    Write-Host "[" -NoNewline
    Write-Host "ERROR" -ForegroundColor Red -NoNewline
    Write-Host "] $message"
}

function Write-Warning($message) {
    Write-Host "[" -NoNewline
    Write-Host "WARN" -ForegroundColor Yellow -NoNewline
    Write-Host "] $message"
}

# Banner
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║           SIMULATION OPC UA - INSTALLATION                    ║
║                                                               ║
║   Serveur OPC UA | Historian | CNC | PLC & IIoT              ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Cyan

# Définir le répertoire racine
$RootPath = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $RootPath) {
    $RootPath = Get-Location
}
Write-Host "Repertoire d'installation: $RootPath"

# ============================================================
# ÉTAPE 1: Vérification de Python
# ============================================================
Write-Step "Verification de Python..."

$PythonCmd = $null
$PythonPaths = @("python", "python3", "py")

foreach ($cmd in $PythonPaths) {
    try {
        $version = & $cmd --version 2>&1
        if ($version -match "Python (\d+)\.(\d+)") {
            $major = [int]$Matches[1]
            $minor = [int]$Matches[2]
            if ($major -ge 3 -and $minor -ge 8) {
                $PythonCmd = $cmd
                Write-Success "Python trouve: $version"
                break
            }
        }
    } catch {
        continue
    }
}

if (-not $PythonCmd -and -not $SkipPythonCheck) {
    Write-Warning "Python 3.8+ non trouve. Tentative d'installation..."
    
    # Télécharger Python
    $PythonInstaller = "$env:TEMP\python-installer.exe"
    $PythonUrl = "https://www.python.org/ftp/python/3.11.0/python-3.11.0-amd64.exe"
    
    Write-Host "Telechargement de Python $PythonVersion..."
    try {
        Invoke-WebRequest -Uri $PythonUrl -OutFile $PythonInstaller -UseBasicParsing
        Write-Success "Telechargement termine"
        
        Write-Host "Installation de Python (cela peut prendre quelques minutes)..."
        Start-Process -FilePath $PythonInstaller -ArgumentList "/quiet", "InstallAllUsers=1", "PrependPath=1", "Include_test=0" -Wait
        
        # Rafraîchir le PATH
        $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
        
        $PythonCmd = "python"
        Write-Success "Python installe avec succes"
        
        Remove-Item $PythonInstaller -Force -ErrorAction SilentlyContinue
    } catch {
        Write-Error "Impossible d'installer Python automatiquement."
        Write-Host "Veuillez installer Python 3.8+ manuellement depuis https://www.python.org/downloads/"
        exit 1
    }
}

# ============================================================
# ÉTAPE 2: Création de l'environnement virtuel
# ============================================================
Write-Step "Creation de l'environnement virtuel..."

$VenvPath = Join-Path $RootPath "venv"

if (Test-Path $VenvPath) {
    if ($Force) {
        Write-Warning "Suppression de l'ancien environnement virtuel..."
        Remove-Item -Recurse -Force $VenvPath
    } else {
        Write-Success "Environnement virtuel existant detecte"
    }
}

if (-not (Test-Path $VenvPath)) {
    Write-Host "Creation du venv..."
    & $PythonCmd -m venv $VenvPath
    Write-Success "Environnement virtuel cree"
}

# Activer le venv
$VenvActivate = Join-Path $VenvPath "Scripts\Activate.ps1"
if (Test-Path $VenvActivate) {
    . $VenvActivate
    Write-Success "Environnement virtuel active"
} else {
    Write-Error "Impossible d'activer l'environnement virtuel"
    exit 1
}

# ============================================================
# ÉTAPE 3: Mise à jour de pip
# ============================================================
Write-Step "Mise a jour de pip..."

& python -m pip install --upgrade pip --quiet
Write-Success "pip mis a jour"

# ============================================================
# ÉTAPE 4: Installation des dépendances
# ============================================================
Write-Step "Installation des dependances..."

$RequirementsFile = Join-Path $RootPath "requirements.txt"

if (Test-Path $RequirementsFile) {
    Write-Host "Installation depuis requirements.txt..."
    & pip install -r $RequirementsFile --quiet
    Write-Success "Dependances installees depuis requirements.txt"
} else {
    Write-Host "Installation des packages individuellement..."
    $packages = @(
        "asyncua>=1.0.0",
        "fastapi>=0.100.0",
        "uvicorn>=0.23.0",
        "pydantic>=2.0.0",
        "websockets>=11.0.0"
    )
    
    foreach ($pkg in $packages) {
        Write-Host "  Installation de $pkg..."
        & pip install $pkg --quiet
    }
    Write-Success "Toutes les dependances installees"
}

# ============================================================
# ÉTAPE 5: Vérification de l'installation
# ============================================================
Write-Step "Verification de l'installation..."

$testCode = @"
import asyncua
import fastapi
import uvicorn
import pydantic
print('OK')
"@

$result = & python -c $testCode 2>&1
if ($result -eq "OK") {
    Write-Success "Tous les modules sont correctement installes"
} else {
    Write-Error "Erreur lors de la verification: $result"
    exit 1
}

# ============================================================
# ÉTAPE 6: Création des raccourcis
# ============================================================
Write-Step "Creation des raccourcis..."

$ShortcutsPath = Join-Path $RootPath "shortcuts"
if (-not (Test-Path $ShortcutsPath)) {
    New-Item -ItemType Directory -Path $ShortcutsPath | Out-Null
}

# Créer un fichier batch pour démarrer facilement
$StartAllBat = Join-Path $ShortcutsPath "Demarrer_Tout.bat"
@"
@echo off
cd /d "$RootPath"
call venv\Scripts\activate.bat
start "Serveur OPC UA" cmd /k "cd /d "$RootPath\Serveur OPC UA\web_app\backend" && python main.py"
timeout /t 3 /nobreak >nul
start "Historian" cmd /k "cd /d "$RootPath\Controleur OPC UA\web_app_historian\backend" && python main.py"
start "CNC" cmd /k "cd /d "$RootPath\Controleur OPC UA\web_app_cnc\backend" && python main.py"
start "PLC IIoT" cmd /k "cd /d "$RootPath\Controleur OPC UA\web_app_plc_iiot\backend" && python main.py"
echo.
echo Tous les services sont demarres!
echo.
echo Dashboards disponibles:
echo   - Serveur OPC UA: Ouvrir "Serveur OPC UA\web_app\frontend\index.html"
echo   - Historian:      Ouvrir "Controleur OPC UA\web_app_historian\frontend\index.html"
echo   - CNC:            Ouvrir "Controleur OPC UA\web_app_cnc\frontend\index.html"
echo   - PLC IIoT:       Ouvrir "Controleur OPC UA\web_app_plc_iiot\frontend\index.html"
echo.
pause
"@ | Out-File -FilePath $StartAllBat -Encoding ASCII

Write-Success "Raccourcis crees dans $ShortcutsPath"

# ============================================================
# ÉTAPE 7: Résumé
# ============================================================
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║                  INSTALLATION TERMINEE                        ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Green

Write-Host "Resume de l'installation:" -ForegroundColor Cyan
Write-Host "  - Python:              $PythonCmd"
Write-Host "  - Environnement:       $VenvPath"
Write-Host "  - Dependances:         Installees"
Write-Host ""
Write-Host "Pour demarrer les services:" -ForegroundColor Yellow
Write-Host "  1. Executez: .\Windows\scripts\start-services.ps1"
Write-Host "  2. Ou double-cliquez sur: shortcuts\Demarrer_Tout.bat"
Write-Host ""
Write-Host "Ports utilises:" -ForegroundColor Yellow
Write-Host "  - OPC UA Server:  4840"
Write-Host "  - API Serveur:    8001"
Write-Host "  - API Historian:  8002"
Write-Host "  - API CNC:        8003"
Write-Host "  - API PLC/IIoT:   8004"
Write-Host ""
