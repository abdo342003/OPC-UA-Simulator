@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title Installation OPC UA Simulation

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                                                               ║
echo ║           SIMULATION OPC UA - INSTALLATION                    ║
echo ║                                                               ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

:: Définir le répertoire racine
set "ROOT_PATH=%~dp0..\.."
cd /d "%ROOT_PATH%"

echo Repertoire d'installation: %ROOT_PATH%
echo.

:: ============================================================
:: ÉTAPE 1: Vérification de Python
:: ============================================================
echo [STEP] Verification de Python...

where python >nul 2>&1
if %errorlevel% equ 0 (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo [OK] Python trouve: !PYTHON_VERSION!
    set "PYTHON_CMD=python"
    goto :python_found
)

where python3 >nul 2>&1
if %errorlevel% equ 0 (
    for /f "tokens=2" %%i in ('python3 --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo [OK] Python3 trouve: !PYTHON_VERSION!
    set "PYTHON_CMD=python3"
    goto :python_found
)

where py >nul 2>&1
if %errorlevel% equ 0 (
    for /f "tokens=2" %%i in ('py --version 2^>^&1') do set PYTHON_VERSION=%%i
    echo [OK] Py trouve: !PYTHON_VERSION!
    set "PYTHON_CMD=py"
    goto :python_found
)

echo [ERROR] Python non trouve!
echo.
echo Veuillez installer Python 3.8+ depuis:
echo https://www.python.org/downloads/
echo.
echo Assurez-vous de cocher "Add Python to PATH" lors de l'installation.
echo.
pause
exit /b 1

:python_found

:: ============================================================
:: ÉTAPE 2: Création de l'environnement virtuel
:: ============================================================
echo.
echo [STEP] Creation de l'environnement virtuel...

set "VENV_PATH=%ROOT_PATH%\venv"

if exist "%VENV_PATH%" (
    echo [INFO] Environnement virtuel existant detecte
) else (
    echo Creation du venv...
    %PYTHON_CMD% -m venv "%VENV_PATH%"
    if %errorlevel% neq 0 (
        echo [ERROR] Impossible de creer l'environnement virtuel
        pause
        exit /b 1
    )
    echo [OK] Environnement virtuel cree
)

:: Activer le venv
call "%VENV_PATH%\Scripts\activate.bat"
echo [OK] Environnement virtuel active

:: ============================================================
:: ÉTAPE 3: Mise à jour de pip
:: ============================================================
echo.
echo [STEP] Mise a jour de pip...
python -m pip install --upgrade pip --quiet
echo [OK] pip mis a jour

:: ============================================================
:: ÉTAPE 4: Installation des dépendances
:: ============================================================
echo.
echo [STEP] Installation des dependances...

if exist "%ROOT_PATH%\requirements.txt" (
    echo Installation depuis requirements.txt...
    pip install -r "%ROOT_PATH%\requirements.txt" --quiet
    if %errorlevel% neq 0 (
        echo [ERROR] Erreur lors de l'installation des dependances
        pause
        exit /b 1
    )
    echo [OK] Dependances installees
) else (
    echo Installation des packages individuellement...
    pip install asyncua --quiet
    pip install fastapi --quiet
    pip install uvicorn --quiet
    pip install pydantic --quiet
    pip install websockets --quiet
    echo [OK] Packages installes
)

:: ============================================================
:: ÉTAPE 5: Vérification
:: ============================================================
echo.
echo [STEP] Verification de l'installation...

python -c "import asyncua; import fastapi; import uvicorn; print('OK')" 2>nul
if %errorlevel% equ 0 (
    echo [OK] Tous les modules sont correctement installes
) else (
    echo [ERROR] Erreur lors de la verification
    pause
    exit /b 1
)

:: ============================================================
:: Résumé
:: ============================================================
echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                  INSTALLATION TERMINEE                        ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo Resume de l'installation:
echo   - Python:              %PYTHON_CMD% (%PYTHON_VERSION%)
echo   - Environnement:       %VENV_PATH%
echo   - Dependances:         Installees
echo.
echo Pour demarrer les services:
echo   - Double-cliquez sur: Windows\scripts\start-all.bat
echo   - Ou executez: Windows\scripts\start-services.ps1
echo.
echo Ports utilises:
echo   - OPC UA Server:  4840
echo   - API Serveur:    8001
echo   - API Historian:  8002
echo   - API CNC:        8003
echo   - API PLC/IIoT:   8004
echo.

pause
