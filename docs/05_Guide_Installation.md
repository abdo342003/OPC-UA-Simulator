# Guide d'Installation et de Démarrage Rapide

## Table des matières

1. [Prérequis Système](#prérequis-système)
2. [Installation](#installation)
3. [Démarrage Rapide](#démarrage-rapide)
4. [Configuration Avancée](#configuration-avancée)
5. [Vérification de l'Installation](#vérification-de-linstallation)
6. [Résolution des Problèmes](#résolution-des-problèmes)
7. [Mise à Jour](#mise-à-jour)

---

## Prérequis Système

### Configuration minimale

| Composant | Minimum | Recommandé |
|-----------|---------|------------|
| **OS** | Windows 10 / Linux | Windows 11 / Ubuntu 22.04 |
| **Python** | 3.8 | 3.10+ |
| **RAM** | 4 GB | 8 GB |
| **Disque** | 500 MB | 2 GB |
| **Réseau** | Localhost | Ethernet |

### Logiciels requis

| Logiciel | Version | Téléchargement |
|----------|---------|----------------|
| Python | 3.8+ | [python.org](https://www.python.org/downloads/) |
| pip | 21.0+ | Inclus avec Python |
| Git (optionnel) | 2.x | [git-scm.com](https://git-scm.com/) |

### Vérification de Python

```bash
# Vérifier la version de Python
python --version
# ou
python3 --version

# Vérifier pip
pip --version
# ou
pip3 --version
```

---

## Installation

### Étape 1 : Télécharger le projet

```bash
# Si vous avez Git
git clone <url_du_projet> "Simulation OPC UA"

# Ou téléchargez et extrayez l'archive ZIP
```

### Étape 2 : Créer un environnement virtuel (recommandé)

```bash
# Windows
cd "Simulation OPC UA"
python -m venv venv
venv\Scripts\activate

# Linux/Mac
cd "Simulation OPC UA"
python3 -m venv venv
source venv/bin/activate
```

### Étape 3 : Installer les dépendances

```bash
pip install -r requirements.txt
```

#### Contenu de requirements.txt

```
asyncua>=1.0.0
fastapi>=0.100.0
uvicorn>=0.23.0
pydantic>=2.0.0
websockets>=11.0.0
```

### Étape 4 : Vérifier l'installation

```bash
# Tester l'import des modules
python -c "import asyncua; import fastapi; print('Installation OK')"
```

---

## Démarrage Rapide

### Option A : Mode Console (Simple)

Ouvrez **5 terminaux** et exécutez dans l'ordre :

#### Terminal 1 - Serveur OPC UA

```bash
cd "Simulation OPC UA/Serveur OPC UA"
python serveur_opcua.py
```

Attendez le message :
```
============================================================
Serveur OPC UA Simulation Industrielle
============================================================
Endpoint: opc.tcp://0.0.0.0:4840/freeopcua/server/
```

#### Terminal 2 - Client PLC

```bash
cd "Simulation OPC UA/Controleur OPC UA"
python client_plc.py
```

#### Terminal 3 - Client CNC

```bash
cd "Simulation OPC UA/Controleur OPC UA"
python client_cnc.py
```

#### Terminal 4 - Client IIoT

```bash
cd "Simulation OPC UA/Controleur OPC UA"
python client_iiot.py
```

#### Terminal 5 - Historian

```bash
cd "Simulation OPC UA/Controleur OPC UA"
python historian_opcua.py
```

### Option B : Mode Web (Recommandé)

Ouvrez **4 terminaux** pour les APIs :

#### Terminal 1 - API Serveur OPC UA (Port 8001)

```bash
cd "Simulation OPC UA/Serveur OPC UA/web_app/backend"
python main.py
```

#### Terminal 2 - API Historian (Port 8002)

```bash
cd "Simulation OPC UA/Controleur OPC UA/web_app_historian/backend"
python main.py
```

#### Terminal 3 - API CNC (Port 8003)

```bash
cd "Simulation OPC UA/Controleur OPC UA/web_app_cnc/backend"
python main.py
```

#### Terminal 4 - API PLC & IIoT (Port 8004)

```bash
cd "Simulation OPC UA/Controleur OPC UA/web_app_plc_iiot/backend"
python main.py
```

#### Ouvrir les Dashboards

Ouvrez les fichiers HTML dans votre navigateur :

| Application | Fichier |
|-------------|---------|
| Serveur OPC UA | `Serveur OPC UA/web_app/frontend/index.html` |
| Historian | `Controleur OPC UA/web_app_historian/frontend/index.html` |
| Machine CNC | `Controleur OPC UA/web_app_cnc/frontend/index.html` |
| PLC & IIoT | `Controleur OPC UA/web_app_plc_iiot/frontend/index.html` |

### Ordre de démarrage recommandé

```
1. API Serveur OPC UA (port 8001)
   └── Ouvrir le dashboard et cliquer "Démarrer"
   
2. API Historian (port 8002)
   └── Connecter et démarrer la collecte
   
3. API CNC (port 8003)
   └── Connecter à la machine
   
4. API PLC & IIoT (port 8004)
   └── Connecter aux équipements
```

---

## Configuration Avancée

### Modifier l'endpoint OPC UA

Dans `serveur_opcua.py` ou via l'API :

```python
# Fichier
endpoint = "opc.tcp://192.168.1.100:4840/freeopcua/server/"

# API
PUT http://localhost:8001/api/config
{
    "endpoint": "opc.tcp://192.168.1.100:4840/freeopcua/server/"
}
```

### Modifier les ports des APIs

Dans chaque fichier `main.py` :

```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)  # Modifier le port ici
```

### Configurer les seuils IIoT

Via l'API :

```bash
curl -X PUT http://localhost:8004/api/iiot/thresholds \
  -H "Content-Type: application/json" \
  -d '{
    "sensor": "temperature",
    "min_value": 10,
    "max_value": 40,
    "critical_max": 50
  }'
```

### Configurer l'intervalle de collecte Historian

```bash
curl -X PUT http://localhost:8002/api/config \
  -H "Content-Type: application/json" \
  -d '{"collection_interval": 5}'
```

### Accès réseau

Pour accéder aux APIs depuis d'autres machines :

1. **Modifier le host** dans les fichiers `main.py` :
   ```python
   uvicorn.run(app, host="0.0.0.0", port=8001)
   ```

2. **Ouvrir les ports** dans le pare-feu :
   - 4840 (OPC UA)
   - 8001-8004 (APIs REST)

3. **Modifier les URLs** dans les fichiers HTML :
   ```javascript
   const API_URL = 'http://192.168.1.100:8001';
   ```

---

## Vérification de l'Installation

### Test 1 : Serveur OPC UA

```bash
# Démarrer le serveur
python "Serveur OPC UA/serveur_opcua.py"

# Dans un autre terminal, tester la connexion
python -c "
import asyncio
from asyncua import Client

async def test():
    client = Client('opc.tcp://localhost:4840/freeopcua/server/')
    await client.connect()
    print('Connexion OK')
    await client.disconnect()

asyncio.run(test())
"
```

### Test 2 : APIs REST

```bash
# Serveur OPC UA
curl http://localhost:8001/
# Réponse: {"message":"Serveur OPC UA API","status":"online"}

# Historian
curl http://localhost:8002/
# Réponse: {"message":"Historian OPC UA API","status":"online"}

# CNC
curl http://localhost:8003/
# Réponse: {"message":"Machine CNC API","status":"online"}

# PLC & IIoT
curl http://localhost:8004/
# Réponse: {"message":"PLC & IIoT API","status":"online"}
```

### Test 3 : WebSocket

```javascript
// Dans la console du navigateur
const ws = new WebSocket('ws://localhost:8001/ws');
ws.onopen = () => console.log('WebSocket connecté');
ws.onmessage = (e) => console.log('Message:', JSON.parse(e.data));
```

### Test 4 : Cycle complet

1. Démarrer l'API Serveur OPC UA
2. Ouvrir le dashboard et cliquer "Démarrer"
3. Démarrer l'API PLC & IIoT
4. Ouvrir le dashboard et cliquer "Connecter"
5. Vérifier que les valeurs se mettent à jour

---

## Résolution des Problèmes

### Erreur : Module not found

```
ModuleNotFoundError: No module named 'asyncua'
```

**Solution** :
```bash
pip install asyncua
# ou
pip install -r requirements.txt
```

### Erreur : Port déjà utilisé

```
OSError: [Errno 98] Address already in use
```

**Solution** :
```bash
# Windows
netstat -ano | findstr :4840
taskkill /PID <PID> /F

# Linux
lsof -i :4840
kill -9 <PID>
```

### Erreur : Connexion refusée

```
ConnectionRefusedError: [Errno 111] Connection refused
```

**Vérifications** :
1. Le serveur OPC UA est-il démarré ?
2. L'URL est-elle correcte ?
3. Le pare-feu bloque-t-il le port ?

### Erreur : Namespace non trouvé

```
BadNoMatch: Namespace not found
```

**Solution** : Assurez-vous que le serveur OPC UA est démarré avec tous les namespaces créés.

### Dashboard ne se charge pas

**Vérifications** :
1. L'API backend est-elle démarrée ?
2. L'URL dans le fichier HTML est-elle correcte ?
3. CORS est-il activé sur l'API ?

### WebSocket ne se connecte pas

**Vérifications** :
1. L'API est-elle démarrée ?
2. Le port WebSocket est-il le même que l'API ?
3. Le navigateur bloque-t-il les connexions non sécurisées ?

### Base de données Historian corrompue

**Solution** :
```bash
# Supprimer et recréer
rm historian.db
python historian_opcua.py
```

---

## Mise à Jour

### Mettre à jour les dépendances

```bash
pip install --upgrade -r requirements.txt
```

### Mettre à jour le projet

```bash
git pull origin main
pip install -r requirements.txt
```

### Sauvegarder les données

```bash
# Sauvegarder la base Historian
cp historian.db historian_backup_$(date +%Y%m%d).db
```

---

## Scripts de Démarrage

### Windows - start_all.bat

```batch
@echo off
echo Demarrage de l'environnement OPC UA...

start "Serveur OPC UA" cmd /k "cd /d %~dp0\Serveur OPC UA\web_app\backend && python main.py"
timeout /t 3

start "Historian" cmd /k "cd /d %~dp0\Controleur OPC UA\web_app_historian\backend && python main.py"
start "CNC" cmd /k "cd /d %~dp0\Controleur OPC UA\web_app_cnc\backend && python main.py"
start "PLC IIoT" cmd /k "cd /d %~dp0\Controleur OPC UA\web_app_plc_iiot\backend && python main.py"

echo Tous les services sont demarres.
echo Ouvrez les fichiers index.html dans votre navigateur.
pause
```

### Linux - start_all.sh

```bash
#!/bin/bash
echo "Démarrage de l'environnement OPC UA..."

cd "$(dirname "$0")"

# Serveur OPC UA
cd "Serveur OPC UA/web_app/backend"
python main.py &
sleep 3

# Autres services
cd "../../../Controleur OPC UA/web_app_historian/backend"
python main.py &

cd "../web_app_cnc/backend"
python main.py &

cd "../web_app_plc_iiot/backend"
python main.py &

echo "Tous les services sont démarrés."
echo "Appuyez sur Ctrl+C pour arrêter."
wait
```

---

## Résumé des Ports

| Service | Port | Protocole |
|---------|------|-----------|
| Serveur OPC UA | 4840 | OPC UA TCP |
| API Serveur | 8001 | HTTP/WebSocket |
| API Historian | 8002 | HTTP/WebSocket |
| API CNC | 8003 | HTTP/WebSocket |
| API PLC & IIoT | 8004 | HTTP/WebSocket |

---

## Support

### Documentation

- `docs/01_Serveur_OPC_UA.md` - Documentation du serveur
- `docs/02_Historian_OPC_UA.md` - Documentation de l'Historian
- `docs/03_Machine_CNC.md` - Documentation de la CNC
- `docs/04_PLC_IIoT.md` - Documentation PLC & IIoT

### Ressources externes

- [OPC Foundation](https://opcfoundation.org/)
- [asyncua Documentation](https://python-opcua.readthedocs.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js Documentation](https://vuejs.org/)
