# Simulation OPC UA — structure

| Folder | Role |
|--------|------|
| **Windows/scripts/** | `.bat` / `.ps1` — Python venv install, start local web APIs |
| **Linux/scripts/** | `.sh` — pip install, Docker Compose start/stop/status |
| **docker/** | `docker-compose.yml`, `Dockerfile*` (build context = app root `..`) |
| **docs/** | User guides + `CONFIG.md`, `DOCKER.md`, `CI_CD.md`, … |
| **Serveur OPC UA/** | OPC UA server + dashboard backend |
| **Controleur OPC UA/** | PLC, CNC, IIoT, historian clients + dashboards |
| **tests/** | Pytest suite |

Root files (`config.py`, `logging_setup.py`, `requirements.txt`) are shared runtime entrypoints used by clients and Docker builds.

**Authors:** ENNAJI Mohamed, Abdellah ERRAOUI, Hajar MAARAF
