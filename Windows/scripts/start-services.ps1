#Requires -Version 5.1
<#
.SYNOPSIS
    Démarre tous les services de l'environnement OPC UA
.DESCRIPTION
    Lance le serveur OPC UA et tous les clients/APIs dans des processus séparés
.PARAMETER Service
    Service spécifique à démarrer (all, server, historian, cnc, plc)
#>

param(
    [ValidateSet("all", "server", "historian", "cnc", "plc")]
    [string]$Service = "all"
)

$ErrorActionPreference = "Stop"

# Banner
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║           SIMULATION OPC UA - DEMARRAGE DES SERVICES          ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Cyan

# Définir le répertoire racine
$RootPath = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$VenvPath = Join-Path $RootPath "venv"
$VenvPython = Join-Path $VenvPath "Scripts\python.exe"

# Vérifier l'environnement virtuel
if (-not (Test-Path $VenvPython)) {
    Write-Host "[ERROR] Environnement virtuel non trouve. Executez d'abord install.ps1" -ForegroundColor Red
    exit 1
}

# Fonction pour démarrer un service
function Start-OPCService {
    param(
        [string]$Name,
        [string]$Path,
        [int]$Port
    )
    
    Write-Host "Demarrage de $Name (port $Port)..." -ForegroundColor Yellow
    
    $scriptPath = Join-Path $RootPath $Path
    
    if (-not (Test-Path $scriptPath)) {
        Write-Host "  [WARN] Fichier non trouve: $scriptPath" -ForegroundColor Yellow
        return $null
    }
    
    $process = Start-Process -FilePath $VenvPython `
        -ArgumentList $scriptPath `
        -WorkingDirectory (Split-Path $scriptPath) `
        -WindowStyle Normal `
        -PassThru
    
    Start-Sleep -Seconds 2
    
    if ($process.HasExited) {
        Write-Host "  [ERROR] Le service $Name a echoue au demarrage" -ForegroundColor Red
        return $null
    }
    
    Write-Host "  [OK] $Name demarre (PID: $($process.Id))" -ForegroundColor Green
    return $process
}

# Stocker les PIDs
$global:ServicePIDs = @{}

# Démarrer les services selon le paramètre
switch ($Service) {
    "all" {
        # Serveur OPC UA API
        $proc = Start-OPCService -Name "Serveur OPC UA API" `
            -Path "Serveur OPC UA\web_app\backend\main.py" `
            -Port 8001
        if ($proc) { $global:ServicePIDs["server"] = $proc.Id }
        
        Start-Sleep -Seconds 3
        
        # Historian API
        $proc = Start-OPCService -Name "Historian API" `
            -Path "Controleur OPC UA\web_app_historian\backend\main.py" `
            -Port 8002
        if ($proc) { $global:ServicePIDs["historian"] = $proc.Id }
        
        # CNC API
        $proc = Start-OPCService -Name "CNC API" `
            -Path "Controleur OPC UA\web_app_cnc\backend\main.py" `
            -Port 8003
        if ($proc) { $global:ServicePIDs["cnc"] = $proc.Id }
        
        # PLC & IIoT API
        $proc = Start-OPCService -Name "PLC & IIoT API" `
            -Path "Controleur OPC UA\web_app_plc_iiot\backend\main.py" `
            -Port 8004
        if ($proc) { $global:ServicePIDs["plc"] = $proc.Id }
    }
    "server" {
        $proc = Start-OPCService -Name "Serveur OPC UA API" `
            -Path "Serveur OPC UA\web_app\backend\main.py" `
            -Port 8001
        if ($proc) { $global:ServicePIDs["server"] = $proc.Id }
    }
    "historian" {
        $proc = Start-OPCService -Name "Historian API" `
            -Path "Controleur OPC UA\web_app_historian\backend\main.py" `
            -Port 8002
        if ($proc) { $global:ServicePIDs["historian"] = $proc.Id }
    }
    "cnc" {
        $proc = Start-OPCService -Name "CNC API" `
            -Path "Controleur OPC UA\web_app_cnc\backend\main.py" `
            -Port 8003
        if ($proc) { $global:ServicePIDs["cnc"] = $proc.Id }
    }
    "plc" {
        $proc = Start-OPCService -Name "PLC & IIoT API" `
            -Path "Controleur OPC UA\web_app_plc_iiot\backend\main.py" `
            -Port 8004
        if ($proc) { $global:ServicePIDs["plc"] = $proc.Id }
    }
}

# Sauvegarder les PIDs dans un fichier
$PIDFile = Join-Path $PSScriptRoot ".service_pids"
$global:ServicePIDs | ConvertTo-Json | Out-File $PIDFile

# Résumé
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║                    SERVICES DEMARRES                          ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Green

Write-Host "Services actifs:" -ForegroundColor Cyan
foreach ($svc in $global:ServicePIDs.Keys) {
    Write-Host "  - $svc : PID $($global:ServicePIDs[$svc])"
}

Write-Host ""
Write-Host "URLs des APIs:" -ForegroundColor Yellow
Write-Host "  - Serveur OPC UA: http://localhost:8001"
Write-Host "  - Historian:      http://localhost:8002"
Write-Host "  - CNC:            http://localhost:8003"
Write-Host "  - PLC & IIoT:     http://localhost:8004"

Write-Host ""
Write-Host "Dashboards Web:" -ForegroundColor Yellow
Write-Host "  - Serveur:   $RootPath\Serveur OPC UA\web_app\frontend\index.html"
Write-Host "  - Historian: $RootPath\Controleur OPC UA\web_app_historian\frontend\index.html"
Write-Host "  - CNC:       $RootPath\Controleur OPC UA\web_app_cnc\frontend\index.html"
Write-Host "  - PLC/IIoT:  $RootPath\Controleur OPC UA\web_app_plc_iiot\frontend\index.html"

Write-Host ""
Write-Host "Pour arreter les services: .\Windows\scripts\stop-services.ps1" -ForegroundColor Cyan
