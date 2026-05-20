# Docker

Build context is the **parent directory** (app root) so images include `Serveur OPC UA/` and `Controleur OPC UA/`.

```bash
cd docker
docker compose build
docker compose up -d
```

Or use: `../Linux/scripts/start-all.sh`
