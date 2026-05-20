#Requires -Version 5.1
<#
.SYNOPSIS
    Arrête tous les services de l'environnement OPC UA
.DESCRIPTION
    Arrête proprement tous les processus Python liés aux services OPC UA
#>

param(
    [switch]$Force
)

$ErrorActionPreference = "SilentlyContinue"

# Banner
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║           SIMULATION OPC UA - ARRET DES SERVICES              ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Yellow

$RootPath = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$PIDFile = Join-Path $PSScriptRoot ".service_pids"

# Méthode 1: Utiliser le fichier PID
if (Test-Path $PIDFile) {
    Write-Host "Arret des services enregistres..." -ForegroundColor Cyan
    $pids = Get-Content $PIDFile | ConvertFrom-Json
    
    foreach ($svc in $pids.PSObject.Properties) {
        $processId = $svc.Value
        $name = $svc.Name
        
        try {
            $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
            if ($process) {
                Stop-Process -Id $processId -Force
                Write-Host "  [OK] $name (PID $processId) arrete" -ForegroundColor Green
            } else {
                Write-Host "  [INFO] $name (PID $processId) deja arrete" -ForegroundColor Gray
            }
        } catch {
            Write-Host "  [WARN] Impossible d'arreter $name (PID $processId)" -ForegroundColor Yellow
        }
    }
    
    Remove-Item $PIDFile -Force -ErrorAction SilentlyContinue
}

# Méthode 2: Arrêter tous les processus Python sur les ports concernés
Write-Host ""
Write-Host "Verification des ports..." -ForegroundColor Cyan

$ports = @(4840, 8001, 8002, 8003, 8004)

foreach ($port in $ports) {
    $connections = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue
    
    foreach ($conn in $connections) {
        if ($conn.OwningProcess -gt 0) {
            $process = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
            if ($process -and $process.ProcessName -eq "python") {
                Stop-Process -Id $conn.OwningProcess -Force -ErrorAction SilentlyContinue
                Write-Host "  [OK] Processus sur port $port (PID $($conn.OwningProcess)) arrete" -ForegroundColor Green
            }
        }
    }
}

# Méthode 3 (Force): Arrêter tous les processus Python liés à uvicorn/main.py
if ($Force) {
    Write-Host ""
    Write-Host "Mode Force: Arret de tous les processus Python uvicorn..." -ForegroundColor Yellow
    
    Get-Process python -ErrorAction SilentlyContinue | ForEach-Object {
        $cmdLine = (Get-CimInstance Win32_Process -Filter "ProcessId = $($_.Id)").CommandLine
        if ($cmdLine -match "main\.py" -or $cmdLine -match "uvicorn") {
            Stop-Process -Id $_.Id -Force
            Write-Host "  [OK] Python PID $($_.Id) arrete" -ForegroundColor Green
        }
    }
}

Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║                    SERVICES ARRETES                           ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Green

Write-Host "Tous les services ont ete arretes." -ForegroundColor Cyan
Write-Host "Pour redemarrer: .\Windows\scripts\start-services.ps1" -ForegroundColor Gray
