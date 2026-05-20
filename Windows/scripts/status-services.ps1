#Requires -Version 5.1
<#
.SYNOPSIS
    Affiche l'état des services OPC UA
.DESCRIPTION
    Vérifie si les services sont en cours d'exécution et affiche leur état
#>

$ErrorActionPreference = "SilentlyContinue"

# Banner
Write-Host @"

╔═══════════════════════════════════════════════════════════════╗
║           SIMULATION OPC UA - ETAT DES SERVICES               ║
╚═══════════════════════════════════════════════════════════════╝

"@ -ForegroundColor Cyan

# Services à vérifier
$services = @(
    @{ Name = "Serveur OPC UA API"; Port = 8001; Url = "http://localhost:8001/" },
    @{ Name = "Historian API"; Port = 8002; Url = "http://localhost:8002/" },
    @{ Name = "CNC API"; Port = 8003; Url = "http://localhost:8003/" },
    @{ Name = "PLC & IIoT API"; Port = 8004; Url = "http://localhost:8004/" }
)

Write-Host "Verification des services..." -ForegroundColor Yellow
Write-Host ""

$allRunning = $true

foreach ($svc in $services) {
    $status = "ARRETE"
    $color = "Red"
    $processId = $null
    
    # Vérifier si le port est utilisé
    $conn = Get-NetTCPConnection -LocalPort $svc.Port -ErrorAction SilentlyContinue | 
            Where-Object { $_.State -eq "Listen" } | 
            Select-Object -First 1
    
    if ($conn) {
        $processId = $conn.OwningProcess
        
        # Tester la réponse HTTP
        try {
            $response = Invoke-WebRequest -Uri $svc.Url -TimeoutSec 2 -UseBasicParsing
            if ($response.StatusCode -eq 200) {
                $status = "EN LIGNE"
                $color = "Green"
            }
        } catch {
            $status = "ERREUR"
            $color = "Yellow"
        }
    } else {
        $allRunning = $false
    }
    
    # Affichage
    Write-Host "  $($svc.Name)" -NoNewline
    Write-Host " (port $($svc.Port)): " -NoNewline -ForegroundColor Gray
    Write-Host $status -ForegroundColor $color -NoNewline
    if ($processId) {
        Write-Host " [PID: $processId]" -ForegroundColor Gray
    } else {
        Write-Host ""
    }
}

Write-Host ""

# Vérifier le port OPC UA
Write-Host "Port OPC UA (4840): " -NoNewline
$opcConn = Get-NetTCPConnection -LocalPort 4840 -ErrorAction SilentlyContinue | 
           Where-Object { $_.State -eq "Listen" } | 
           Select-Object -First 1
if ($opcConn) {
    Write-Host "ACTIF" -ForegroundColor Green -NoNewline
    Write-Host " [PID: $($opcConn.OwningProcess)]" -ForegroundColor Gray
} else {
    Write-Host "INACTIF" -ForegroundColor Red
}

Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Gray

if ($allRunning) {
    Write-Host "Tous les services sont operationnels." -ForegroundColor Green
} else {
    Write-Host "Certains services ne sont pas demarres." -ForegroundColor Yellow
    Write-Host "Executez: .\scripts\start-services.ps1" -ForegroundColor Gray
}
