# Serveur OPC UA - Documentation Technique

## Table des matières

1. [Introduction](#introduction)
2. [Architecture](#architecture)
3. [Technologie OPC UA](#technologie-opc-ua)
4. [Installation et Configuration](#installation-et-configuration)
5. [Structure du Code](#structure-du-code)
6. [API REST](#api-rest)
7. [Interface Web](#interface-web)
8. [Namespaces et Nodes](#namespaces-et-nodes)
9. [Sécurité](#sécurité)
10. [Dépannage](#dépannage)

---

## Introduction

Le **Serveur OPC UA** est le composant central de l'environnement de simulation industrielle. Il expose des données et des services via le protocole OPC UA (Open Platform Communications Unified Architecture), permettant à différents clients (PLC, CNC, IIoT, Historian) de se connecter et d'échanger des informations.

### Objectifs

- Simuler un serveur OPC UA industriel
- Exposer des variables pour différents équipements (PLC, Contrôleur, CNC, IIoT)
- Permettre la lecture et l'écriture de données en temps réel
- Fournir une interface web de gestion

### Cas d'utilisation

- Tests de développement d'applications OPC UA
- Formation aux technologies industrielles
- Prototypage de solutions IIoT
- Validation d'architectures SCADA

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      SERVEUR OPC UA                              │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Endpoint OPC UA                          ││
│  │              opc.tcp://0.0.0.0:4840/freeopcua/server/       ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│  ┌───────────┬───────────┬───────────┬───────────┐              │
│  │ Namespace │ Namespace │ Namespace │ Namespace │              │
│  │    PLC    │   Ctrl    │    CNC    │   IIoT    │              │
│  │   ns=2    │   ns=3    │   ns=4    │   ns=5    │              │
│  └───────────┴───────────┴───────────┴───────────┘              │
│                              │                                   │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                   Simulation Engine                         ││
│  │         (Mise à jour automatique des valeurs)               ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
   ┌────▼────┐           ┌─────▼─────┐          ┌─────▼─────┐
   │  Client │           │  Client   │          │    API    │
   │   PLC   │           │    CNC    │          │   REST    │
   └─────────┘           └───────────┘          └───────────┘
```

### Composants

| Composant | Description | Fichier |
|-----------|-------------|---------|
| Serveur OPC UA | Serveur principal asyncua | `serveur_opcua.py` |
| API REST | Interface FastAPI | `web_app/backend/main.py` |
| Dashboard Web | Interface Vue.js | `web_app/frontend/index.html` |

---

## Technologie OPC UA

### Qu'est-ce que OPC UA ?

**OPC UA** (Open Platform Communications Unified Architecture) est un standard industriel pour l'échange de données machine-to-machine. C'est le successeur de OPC Classic (OPC DA, OPC HDA, OPC A&E).

### Caractéristiques principales

| Caractéristique | Description |
|-----------------|-------------|
| **Indépendance plateforme** | Fonctionne sur Windows, Linux, embarqué |
| **Sécurité intégrée** | Authentification, chiffrement, signatures |
| **Modèle d'information** | Structure hiérarchique orientée objet |
| **Transport** | TCP binaire ou HTTPS/WebSocket |
| **Découverte** | Services de découverte automatique |

### Concepts clés

#### 1. Endpoint
Point d'accès au serveur OPC UA. Format : `opc.tcp://[host]:[port]/[path]`

```
opc.tcp://localhost:4840/freeopcua/server/
```

#### 2. Namespace
Espace de noms pour organiser les nodes. Chaque namespace a un URI unique et un index numérique.

| Index | URI | Description |
|-------|-----|-------------|
| 0 | `http://opcfoundation.org/UA/` | Namespace OPC UA standard |
| 1 | `urn:freeopcua:python:server` | Namespace serveur |
| 2 | `urn:simulation:plc` | Namespace PLC |
| 3 | `urn:simulation:controleur` | Namespace Contrôleur |
| 4 | `urn:simulation:cnc` | Namespace CNC |
| 5 | `urn:simulation:iiot` | Namespace IIoT |

#### 3. Node
Élément de base du modèle d'information. Types de nodes :

- **Object** : Conteneur pour d'autres nodes
- **Variable** : Valeur lisible/inscriptible
- **Method** : Fonction appelable
- **ObjectType** : Définition de type d'objet
- **VariableType** : Définition de type de variable

#### 4. NodeId
Identifiant unique d'un node. Format : `ns=<index>;<type>=<valeur>`

Exemples :
- `ns=2;s=PLC.Status` (string identifier)
- `ns=2;i=1001` (numeric identifier)

### Bibliothèque utilisée : asyncua

```python
# Installation
pip install asyncua

# Import
from asyncua import Server, Client, ua
```

**asyncua** est une implémentation Python asynchrone du protocole OPC UA, basée sur asyncio.

---

## Installation et Configuration

### Prérequis

| Composant | Version minimale |
|-----------|------------------|
| Python | 3.8+ |
| pip | 21.0+ |

### Installation des dépendances

```bash
# Depuis le dossier racine
pip install -r requirements.txt

# Ou installation manuelle
pip install asyncua>=1.0.0
pip install fastapi>=0.100.0
pip install uvicorn>=0.23.0
```

### Configuration du serveur

#### Paramètres par défaut

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| Endpoint | `opc.tcp://0.0.0.0:4840/freeopcua/server/` | Adresse d'écoute |
| Nom du serveur | `Serveur Simulation OPC UA` | Nom affiché |
| Politique de sécurité | `NoSecurity` | Mode simulation |
| Intervalle de mise à jour | 1000 ms | Fréquence de simulation |

#### Modification de la configuration

Dans `serveur_opcua.py` :

```python
class ServeurOPCUA:
    def __init__(self, endpoint="opc.tcp://0.0.0.0:4840/freeopcua/server/"):
        self.endpoint = endpoint
        # Modifier ici pour changer l'endpoint
```

### Démarrage

#### Mode Console

```bash
cd "Serveur OPC UA"
python serveur_opcua.py
```

Sortie attendue :
```
============================================================
Serveur OPC UA Simulation Industrielle
============================================================
Endpoint: opc.tcp://0.0.0.0:4840/freeopcua/server/

Namespaces disponibles:
  - PLC: ns=2
  - Controleur: ns=3
  - CNC: ns=4
  - IIoT: ns=5

Appuyez sur Ctrl+C pour arrêter le serveur
============================================================
```

#### Mode API Web

```bash
cd "Serveur OPC UA/web_app/backend"
python main.py
```

Le serveur API démarre sur `http://localhost:8001`

---

## Structure du Code

### serveur_opcua.py

```python
class ServeurOPCUA:
    """Classe principale du serveur OPC UA"""
    
    def __init__(self, endpoint):
        """Initialisation avec l'endpoint"""
        
    async def init(self):
        """Configuration du serveur et création des namespaces"""
        
    async def start(self):
        """Démarrage du serveur"""
        
    async def stop(self):
        """Arrêt du serveur"""
        
    async def update_simulation(self):
        """Boucle de mise à jour des valeurs simulées"""
```

### Flux d'exécution

```
1. Création de l'instance ServeurOPCUA
2. init() : Configuration et création des namespaces/nodes
3. start() : Démarrage du serveur OPC UA
4. update_simulation() : Boucle infinie de mise à jour
5. stop() : Arrêt propre du serveur
```

### Création d'un namespace

```python
# Enregistrement du namespace
ns_idx = await server.register_namespace("urn:simulation:plc")

# Création d'un dossier
plc_folder = await objects.add_folder(ns_idx, "PLC")

# Création d'une variable
status_node = await plc_folder.add_variable(ns_idx, "Status", "Running")

# Rendre la variable inscriptible
await status_node.set_writable()
```

---

## API REST

### Endpoints disponibles

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/status` | État du serveur |
| POST | `/api/server/start` | Démarrer le serveur |
| POST | `/api/server/stop` | Arrêter le serveur |
| PUT | `/api/config` | Modifier la configuration |
| GET | `/api/namespaces` | Liste des namespaces |
| GET | `/api/nodes` | Liste de tous les nodes |
| GET | `/api/nodes/{namespace}` | Nodes d'un namespace |
| PUT | `/api/nodes/{namespace}/{node}` | Modifier une valeur |

### Exemples d'utilisation

#### Obtenir l'état du serveur

```bash
curl http://localhost:8001/api/status
```

Réponse :
```json
{
  "running": true,
  "endpoint": "opc.tcp://0.0.0.0:4840/freeopcua/server/",
  "namespaces": ["PLC", "Controleur", "CNC", "IIoT"],
  "nodes_count": 25,
  "clients_connected": 2,
  "start_time": "2024-01-15T10:30:00",
  "config": {
    "security_policy": "NoSecurity",
    "update_interval": 1000,
    "server_name": "Serveur Simulation OPC UA"
  }
}
```

#### Démarrer le serveur

```bash
curl -X POST http://localhost:8001/api/server/start
```

#### Modifier une valeur

```bash
curl -X PUT http://localhost:8001/api/nodes/PLC/Output1 \
  -H "Content-Type: application/json" \
  -d '{"namespace": "PLC", "node_name": "Output1", "value": true}'
```

### WebSocket

Connexion WebSocket pour les mises à jour en temps réel :

```javascript
const ws = new WebSocket('ws://localhost:8001/ws');

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === 'nodes_update') {
        console.log('Nouvelles valeurs:', data.data);
    }
};
```

---

## Interface Web

### Fonctionnalités du Dashboard

| Section | Fonctionnalités |
|---------|-----------------|
| **État du serveur** | Affichage de l'endpoint, uptime, nombre de nodes |
| **Contrôles** | Démarrer/Arrêter le serveur |
| **Configuration** | Nom du serveur, intervalle de mise à jour, sécurité |
| **Statistiques** | Nombre de namespaces, nodes, clients connectés |
| **Namespaces & Nodes** | Navigation par onglets, affichage des valeurs, modification |

### Technologies utilisées

| Technologie | Usage |
|-------------|-------|
| **Vue.js 3** | Framework JavaScript réactif |
| **TailwindCSS** | Framework CSS utilitaire |
| **Lucide Icons** | Icônes SVG |
| **WebSocket** | Mises à jour en temps réel |

### Capture d'écran conceptuelle

```
┌─────────────────────────────────────────────────────────────┐
│  🖥️ Serveur OPC UA          [● En ligne]                   │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ État        │  │ Config      │  │ Stats       │         │
│  │ Endpoint:.. │  │ Nom: ...    │  │ NS: 4       │         │
│  │ Uptime: ... │  │ Interval:.. │  │ Nodes: 25   │         │
│  │ [Démarrer]  │  │ [Appliquer] │  │ Clients: 2  │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
├─────────────────────────────────────────────────────────────┤
│  [PLC] [Controleur] [CNC] [IIoT]                            │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ Node          │ Type    │ Valeur      │ Actions        ││
│  │ Status        │ str     │ Running     │ [Modifier]     ││
│  │ CycleCount    │ int     │ 1523        │ [Modifier]     ││
│  │ Input1        │ bool    │ TRUE        │ [Modifier]     ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

## Namespaces et Nodes

### PLC (ns=2)

| Node | Type | Accès | Description |
|------|------|-------|-------------|
| Status | String | R | État du PLC (Running/Stopped) |
| CycleCount | Int32 | R | Compteur de cycles |
| Input1 | Boolean | R | Entrée digitale 1 |
| Input2 | Boolean | R | Entrée digitale 2 |
| Output1 | Boolean | R/W | Sortie digitale 1 |
| Output2 | Boolean | R/W | Sortie digitale 2 |

### Contrôleur (ns=3)

| Node | Type | Accès | Description |
|------|------|-------|-------------|
| Mode | String | R/W | Mode de fonctionnement (Auto/Manuel) |
| Setpoint | Float | R/W | Consigne |
| ProcessValue | Float | R | Valeur du processus |
| Error | Float | R | Erreur (SP - PV) |
| Output | Float | R | Sortie du contrôleur |

### CNC (ns=4)

| Node | Type | Accès | Description |
|------|------|-------|-------------|
| State | String | R | État (Idle/Running/Error) |
| CurrentProgram | String | R | Programme en cours |
| SpindleSpeed | Float | R/W | Vitesse de broche (RPM) |
| FeedRate | Float | R/W | Avance (mm/min) |
| PositionX | Float | R | Position axe X (mm) |
| PositionY | Float | R | Position axe Y (mm) |
| PositionZ | Float | R | Position axe Z (mm) |
| ToolNumber | Int32 | R | Numéro d'outil actif |

### IIoT (ns=5)

| Node | Type | Accès | Description |
|------|------|-------|-------------|
| Temperature | Float | R | Température (°C) |
| Humidity | Float | R | Humidité (%) |
| Pressure | Float | R | Pression (hPa) |
| Vibration | Float | R | Vibration (g) |
| EnergyConsumption | Float | R | Consommation (kWh) |

---

## Sécurité

### Modes de sécurité OPC UA

| Mode | Description | Usage |
|------|-------------|-------|
| None | Pas de sécurité | Développement, tests |
| Sign | Signature des messages | Intégrité |
| SignAndEncrypt | Signature + chiffrement | Production |

### Configuration actuelle

Le serveur de simulation utilise le mode **NoSecurity** pour faciliter les tests :

```python
server.set_security_policy([ua.SecurityPolicyType.NoSecurity])
```

### Recommandations pour la production

1. **Activer le chiffrement** : Basic256Sha256
2. **Utiliser des certificats** : X.509
3. **Authentification** : Username/Password ou certificat client
4. **Pare-feu** : Limiter l'accès au port 4840

---

## Dépannage

### Problèmes courants

#### Le serveur ne démarre pas

```
Erreur: Address already in use
```

**Solution** : Un autre processus utilise le port 4840
```bash
# Windows
netstat -ano | findstr :4840
taskkill /PID <PID> /F

# Linux
lsof -i :4840
kill -9 <PID>
```

#### Client ne peut pas se connecter

**Vérifications** :
1. Le serveur est-il démarré ?
2. L'endpoint est-il correct ?
3. Le pare-feu bloque-t-il le port 4840 ?

```bash
# Test de connexion
telnet localhost 4840
```

#### Valeurs non mises à jour

**Vérifications** :
1. La boucle de simulation est-elle active ?
2. Le client a-t-il un abonnement actif ?

### Logs

Activer les logs détaillés :

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Outils de diagnostic

| Outil | Description |
|-------|-------------|
| **UaExpert** | Client OPC UA graphique (gratuit) |
| **Prosys OPC UA Browser** | Navigateur de serveurs OPC UA |
| **Wireshark** | Analyse du trafic réseau |

---

## Annexes

### Références

- [OPC Foundation](https://opcfoundation.org/)
- [asyncua Documentation](https://python-opcua.readthedocs.io/)
- [OPC UA Specification](https://reference.opcfoundation.org/)

### Glossaire

| Terme | Définition |
|-------|------------|
| **Endpoint** | Point d'accès au serveur OPC UA |
| **Namespace** | Espace de noms pour organiser les nodes |
| **Node** | Élément de base du modèle d'information |
| **NodeId** | Identifiant unique d'un node |
| **Subscription** | Abonnement aux changements de valeurs |
| **MonitoredItem** | Élément surveillé dans un abonnement |
