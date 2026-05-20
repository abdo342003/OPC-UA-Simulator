# PLC & Capteurs IIoT - Documentation Technique

## Table des matières

1. [Introduction](#introduction)
2. [Architecture](#architecture)
3. [Technologie PLC](#technologie-plc)
4. [Technologie IIoT](#technologie-iiot)
5. [Installation et Configuration](#installation-et-configuration)
6. [Structure du Code](#structure-du-code)
7. [Entrées/Sorties PLC](#entréessorties-plc)
8. [Capteurs IIoT](#capteurs-iiot)
9. [Seuils et Alarmes](#seuils-et-alarmes)
10. [API REST](#api-rest)
11. [Interface Web](#interface-web)
12. [Dépannage](#dépannage)

---

## Introduction

Ce module combine deux composants essentiels de l'automatisation industrielle :

- **PLC** (Programmable Logic Controller) : Automate programmable pour le contrôle logique
- **IIoT** (Industrial Internet of Things) : Capteurs connectés pour la surveillance environnementale

### Objectifs

- Simuler un automate programmable avec entrées/sorties
- Collecter des données de capteurs industriels
- Gérer les seuils et alarmes
- Fournir une interface de supervision unifiée

### Cas d'utilisation

- Formation à l'automatisme
- Tests d'intégration SCADA
- Prototypage IoT industriel
- Développement d'applications de monitoring

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      PLC & IIoT SYSTEM                           │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Client OPC UA                            ││
│  │    Connexion aux namespaces PLC (ns=2) et IIoT (ns=5)       ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│  ┌───────────────────────────┴───────────────────────────────┐  │
│  │                                                            │  │
│  │  ┌─────────────────────┐    ┌─────────────────────────┐   │  │
│  │  │        PLC          │    │       CAPTEURS IIoT     │   │  │
│  │  │  ┌─────┐  ┌─────┐   │    │  ┌─────┐  ┌─────┐       │   │  │
│  │  │  │ I1  │  │ I2  │   │    │  │Temp │  │Humid│       │   │  │
│  │  │  └─────┘  └─────┘   │    │  └─────┘  └─────┘       │   │  │
│  │  │  ┌─────┐  ┌─────┐   │    │  ┌─────┐  ┌─────┐       │   │  │
│  │  │  │ Q1  │  │ Q2  │   │    │  │Press│  │Vibr │       │   │  │
│  │  │  └─────┘  └─────┘   │    │  └─────┘  └─────┘       │   │  │
│  │  └─────────────────────┘    └─────────────────────────┘   │  │
│  │                                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │        Gestionnaire d'Alarmes                              │  │
│  │    - Vérification des seuils                               │  │
│  │    - Génération des alarmes                                │  │
│  │    - Historique des événements                             │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │           API REST        │        WebSocket              │  │
│  │         (port 8004)       │    (temps réel)               │  │
│  └───────────────────────────┴───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Composants

| Composant | Description | Fichier |
|-----------|-------------|---------|
| Client PLC | Client Python standalone | `client_plc.py` |
| Client IIoT | Client Python standalone | `client_iiot.py` |
| API REST | Interface FastAPI unifiée | `web_app_plc_iiot/backend/main.py` |
| Dashboard Web | Interface Vue.js | `web_app_plc_iiot/frontend/index.html` |

---

## Technologie PLC

### Qu'est-ce qu'un PLC ?

Un **PLC** (Programmable Logic Controller) ou **API** (Automate Programmable Industriel) est un dispositif électronique programmable destiné à la commande de processus industriels.

### Caractéristiques principales

| Caractéristique | Description |
|-----------------|-------------|
| **Temps réel** | Exécution cyclique déterministe |
| **Robustesse** | Conçu pour environnements industriels |
| **Modularité** | Extension par modules E/S |
| **Programmation** | Ladder, FBD, ST, IL, SFC |

### Cycle de fonctionnement

```
┌─────────────────────────────────────────────────────────────┐
│                    CYCLE AUTOMATE                            │
├─────────────────────────────────────────────────────────────┤
│  1. LECTURE DES ENTRÉES                                     │
│     └── Acquisition de l'état des capteurs                  │
│                                                              │
│  2. EXÉCUTION DU PROGRAMME                                  │
│     └── Traitement logique (AND, OR, timers, etc.)          │
│                                                              │
│  3. ÉCRITURE DES SORTIES                                    │
│     └── Commande des actionneurs                            │
│                                                              │
│  4. COMMUNICATION                                            │
│     └── Échange avec supervision (OPC UA)                   │
│                                                              │
│  5. DIAGNOSTIC                                               │
│     └── Vérification du système                             │
│                                                              │
│  ──────────────────────────────────────────────────────────  │
│  Temps de cycle typique: 10-100 ms                          │
└─────────────────────────────────────────────────────────────┘
```

### Types d'entrées/sorties

#### Entrées digitales (DI)

| Type | Description | Exemple |
|------|-------------|---------|
| Contact sec | Interrupteur, bouton | Bouton marche/arrêt |
| Capteur 2 fils | Détecteur inductif | Présence pièce |
| Capteur 3 fils | Détecteur PNP/NPN | Fin de course |

#### Sorties digitales (DO)

| Type | Description | Exemple |
|------|-------------|---------|
| Relais | Contact libre de potentiel | Contacteur moteur |
| Transistor | Sortie statique | Électrovanne |
| Triac | Charge AC | Résistance chauffante |

### Logique combinatoire

#### Opérateurs de base

| Opérateur | Symbole | Description |
|-----------|---------|-------------|
| AND | & | ET logique |
| OR | \| | OU logique |
| NOT | ! | NON logique |
| XOR | ^ | OU exclusif |

#### Exemple de logique

```
Output1 = Input1 AND Input2
Output2 = Input1 OR Input2
```

En Ladder :
```
     I1      I2      Q1
──┤ ├──┤ ├──( )──    ; Q1 = I1 AND I2

     I1      Q2
──┤ ├──┬──( )──      ; Q2 = I1 OR I2
        │
     I2 │
──┤ ├──┘
```

---

## Technologie IIoT

### Qu'est-ce que l'IIoT ?

L'**IIoT** (Industrial Internet of Things) désigne l'application des technologies IoT dans le contexte industriel. Il permet la collecte, l'analyse et l'exploitation des données de capteurs connectés.

### Caractéristiques principales

| Caractéristique | Description |
|-----------------|-------------|
| **Connectivité** | Protocoles industriels (OPC UA, MQTT, Modbus) |
| **Edge Computing** | Traitement local des données |
| **Cloud** | Stockage et analyse centralisés |
| **Analytics** | Maintenance prédictive, optimisation |

### Types de capteurs

#### Capteurs de température

| Type | Plage | Précision | Application |
|------|-------|-----------|-------------|
| Thermocouple | -200 à +1800°C | ±1°C | Fours, hautes températures |
| PT100/PT1000 | -200 à +850°C | ±0.1°C | Process, laboratoire |
| Thermistance | -50 à +150°C | ±0.5°C | Électronique, HVAC |
| Infrarouge | -40 à +1000°C | ±1% | Sans contact |

#### Capteurs d'humidité

| Type | Plage | Précision |
|------|-------|-----------|
| Capacitif | 0-100% RH | ±2% |
| Résistif | 20-90% RH | ±3% |

#### Capteurs de pression

| Type | Plage | Application |
|------|-------|-------------|
| Piézorésistif | 0-1000 bar | Hydraulique |
| Capacitif | 0-100 mbar | Process |
| Piézoélectrique | Dynamique | Vibrations |

#### Capteurs de vibration

| Type | Plage | Fréquence |
|------|-------|-----------|
| Accéléromètre | ±50 g | 0.5-10 kHz |
| Vélocimètre | 0-100 mm/s | 10-1000 Hz |

### Architecture IIoT typique

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Capteurs   │───▶│   Gateway   │───▶│    Cloud    │
│  (Edge)     │    │   (Edge)    │    │  (Analyse)  │
└─────────────┘    └─────────────┘    └─────────────┘
      │                  │                  │
      │                  │                  │
      ▼                  ▼                  ▼
  Acquisition       Agrégation         Stockage
  Filtrage          Protocoles         Analytics
  Calibration       Sécurité           Dashboard
```

---

## Installation et Configuration

### Prérequis

| Composant | Version |
|-----------|---------|
| Python | 3.8+ |
| Serveur OPC UA | Démarré |

### Installation

```bash
pip install asyncua fastapi uvicorn
```

### Configuration

#### Paramètres par défaut

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| server_url | `opc.tcp://localhost:4840/...` | URL du serveur |
| plc_namespace | `urn:simulation:plc` | Namespace PLC |
| iiot_namespace | `urn:simulation:iiot` | Namespace IIoT |

#### Configuration des seuils IIoT

```python
THRESHOLDS = {
    "temperature": {
        "min": 15,
        "max": 35,
        "critical_max": 45
    },
    "humidity": {
        "min": 20,
        "max": 80,
        "critical_max": 95
    },
    "pressure": {
        "min": 980,
        "max": 1050
    },
    "vibration": {
        "max": 2.0,
        "critical_max": 3.5
    }
}
```

#### Configuration PLC

```python
PLC_CONFIG = {
    "scan_time": 100,        # ms
    "watchdog_enabled": True,
    "auto_restart": False
}
```

### Démarrage

#### Mode Console (séparé)

```bash
# Terminal 1 - PLC
cd "Controleur OPC UA"
python client_plc.py

# Terminal 2 - IIoT
python client_iiot.py
```

#### Mode API Web (unifié)

```bash
cd "Controleur OPC UA/web_app_plc_iiot/backend"
python main.py
```

L'API démarre sur `http://localhost:8004`

---

## Structure du Code

### client_plc.py

```python
class SimulateurPLC:
    def __init__(self, server_url):
        """Initialisation"""
        
    async def connect(self):
        """Connexion au namespace PLC"""
        
    async def read_all_values(self):
        """Lecture des E/S"""
        
    async def write_output(self, output_num, value):
        """Écriture d'une sortie"""
        
    async def run_logic(self):
        """Exécution de la logique PLC"""
```

### client_iiot.py

```python
class SimulateurIIoT:
    def __init__(self, server_url):
        """Initialisation avec seuils d'alarme"""
        
    async def connect(self):
        """Connexion au namespace IIoT"""
        
    async def read_all_values(self):
        """Lecture des capteurs"""
        
    def check_alarm(self, sensor, value):
        """Vérification des seuils"""
        
    async def run_monitoring(self):
        """Boucle de surveillance"""
```

### web_app_plc_iiot/backend/main.py

```python
# Endpoints PLC
@app.get("/api/plc/status")
@app.get("/api/plc/inputs")
@app.get("/api/plc/outputs")
@app.post("/api/plc/outputs")
@app.put("/api/plc/config")

# Endpoints IIoT
@app.get("/api/iiot/sensors")
@app.get("/api/iiot/sensors/{name}")
@app.put("/api/iiot/thresholds")

# Alarmes
@app.get("/api/alarms")
@app.delete("/api/alarms")
```

---

## Entrées/Sorties PLC

### Variables disponibles

| Variable | Type | Accès | Description |
|----------|------|-------|-------------|
| Status | String | R | État du PLC |
| CycleCount | Int32 | R | Compteur de cycles |
| Input1 | Boolean | R | Entrée digitale 1 |
| Input2 | Boolean | R | Entrée digitale 2 |
| Output1 | Boolean | R/W | Sortie digitale 1 |
| Output2 | Boolean | R/W | Sortie digitale 2 |

### Lecture des entrées

```python
# Via API
GET /api/plc/inputs

# Réponse
{
    "Input1": true,
    "Input2": false
}
```

### Écriture des sorties

```python
# Via API
POST /api/plc/outputs
{
    "output": 1,
    "value": true
}

# Réponse
{
    "message": "Output1 = True"
}
```

### Logique implémentée

Le simulateur PLC implémente une logique simple :

```python
# Output1 = Input1 AND Input2
output_1 = input_1 and input_2

# Output2 = Input1 OR Input2
output_2 = input_1 or input_2
```

### Configuration du PLC

| Paramètre | Description | Valeur par défaut |
|-----------|-------------|-------------------|
| scan_time | Temps de cycle (ms) | 100 |
| watchdog_enabled | Surveillance active | True |
| auto_restart | Redémarrage auto | False |

```python
# Via API
PUT /api/plc/config
{
    "scan_time": 50,
    "watchdog_enabled": true,
    "auto_restart": false
}
```

---

## Capteurs IIoT

### Variables disponibles

| Variable | Type | Unité | Plage typique |
|----------|------|-------|---------------|
| Temperature | Float | °C | 15 - 45 |
| Humidity | Float | % | 20 - 80 |
| Pressure | Float | hPa | 980 - 1050 |
| Vibration | Float | g | 0 - 5 |
| EnergyConsumption | Float | kWh | 0 - ∞ |

### Lecture des capteurs

```python
# Tous les capteurs
GET /api/iiot/sensors

# Réponse
{
    "sensors": {
        "Temperature": 25.5,
        "Humidity": 45.2,
        "Pressure": 1013.25,
        "Vibration": 0.5,
        "EnergyConsumption": 123.45
    },
    "thresholds": {...}
}
```

```python
# Un capteur spécifique
GET /api/iiot/sensors/Temperature

# Réponse
{
    "name": "Temperature",
    "value": 25.5,
    "threshold": {
        "min": 15,
        "max": 35,
        "critical_max": 45
    },
    "timestamp": "2024-01-15T10:30:00"
}
```

### Interprétation des valeurs

#### Température

| Plage | État | Action |
|-------|------|--------|
| < 15°C | Basse | Vérifier chauffage |
| 15-35°C | Normal | Aucune |
| 35-45°C | Élevée | Surveiller |
| > 45°C | Critique | Alarme + action |

#### Vibration

| Plage | État | Signification |
|-------|------|---------------|
| < 0.5 g | Excellent | Machine en bon état |
| 0.5-2.0 g | Normal | Fonctionnement standard |
| 2.0-3.5 g | Attention | Maintenance préventive |
| > 3.5 g | Critique | Arrêt recommandé |

#### Pression atmosphérique

| Plage | Conditions |
|-------|------------|
| < 1000 hPa | Basse pression (dépression) |
| 1000-1020 hPa | Normal |
| > 1020 hPa | Haute pression (anticyclone) |

---

## Seuils et Alarmes

### Configuration des seuils

```python
# Via API
PUT /api/iiot/thresholds
{
    "sensor": "temperature",
    "min_value": 10,
    "max_value": 40,
    "critical_max": 50
}
```

### Types d'alarmes

| Type | Sévérité | Description |
|------|----------|-------------|
| WARNING | Moyenne | Seuil dépassé |
| CRITICAL | Haute | Seuil critique dépassé |

### Logique de détection

```python
def check_alarm(sensor, value):
    thresholds = THRESHOLDS[sensor]
    
    if value >= thresholds.get("critical_max", float('inf')):
        return "CRITICAL"
    elif value >= thresholds.get("max", float('inf')):
        return "WARNING"
    elif value <= thresholds.get("min", float('-inf')):
        return "WARNING"
    
    return "OK"
```

### Structure d'une alarme

```json
{
    "timestamp": "2024-01-15T10:30:00",
    "type": "WARNING",
    "sensor": "temperature",
    "value": 36.5,
    "limit": 35,
    "message": "Temperature: 36.50 (seuil: 35)"
}
```

### Gestion des alarmes

```python
# Liste des alarmes
GET /api/alarms

# Réponse
{
    "alarms": [...],
    "count": 5
}

# Effacer les alarmes
DELETE /api/alarms

# Réponse
{
    "message": "5 alarmes effacées"
}
```

### Anti-rebond

Pour éviter les alarmes répétitives, un délai minimum de 30 secondes est appliqué entre deux alarmes du même capteur.

```python
recent = [a for a in alarms[-10:] if a["sensor"] == sensor]
if not recent or (now - recent[-1]["timestamp"]).seconds > 30:
    alarms.append(new_alarm)
```

---

## API REST

### Endpoints

#### Système

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/status` | État complet |
| POST | `/api/connect` | Connexion |
| POST | `/api/disconnect` | Déconnexion |

#### PLC

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/plc/status` | État du PLC |
| GET | `/api/plc/inputs` | Lecture entrées |
| GET | `/api/plc/outputs` | Lecture sorties |
| POST | `/api/plc/outputs` | Écriture sortie |
| PUT | `/api/plc/config` | Configuration |

#### IIoT

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/iiot/sensors` | Tous les capteurs |
| GET | `/api/iiot/sensors/{name}` | Un capteur |
| PUT | `/api/iiot/thresholds` | Modifier seuils |

#### Alarmes

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/alarms` | Liste alarmes |
| DELETE | `/api/alarms` | Effacer alarmes |
| GET | `/api/events` | Historique événements |

### Exemples

#### État complet

```bash
curl http://localhost:8004/api/status
```

```json
{
    "connected": true,
    "plc": {
        "values": {
            "Status": "Running",
            "CycleCount": 12345,
            "Input1": true,
            "Input2": false,
            "Output1": false,
            "Output2": true
        },
        "config": {
            "scan_time": 100,
            "watchdog_enabled": true,
            "auto_restart": false
        }
    },
    "iiot": {
        "values": {
            "Temperature": 25.5,
            "Humidity": 45.2,
            "Pressure": 1013.25,
            "Vibration": 0.5,
            "EnergyConsumption": 123.45
        },
        "thresholds": {...}
    },
    "alarms_count": 0
}
```

#### Basculer une sortie

```bash
# Activer Output1
curl -X POST http://localhost:8004/api/plc/outputs \
  -H "Content-Type: application/json" \
  -d '{"output": 1, "value": true}'
```

---

## Interface Web

### Fonctionnalités

| Section | Description |
|---------|-------------|
| **Connexion** | Boutons Connecter/Déconnecter |
| **PLC - État** | Status, compteur de cycles |
| **PLC - E/S** | LEDs et boutons pour I/O |
| **PLC - Config** | Paramètres modifiables |
| **IIoT - Température** | Jauge circulaire avec seuils |
| **IIoT - Humidité/Pression** | Barres de progression |
| **IIoT - Vibration/Énergie** | Valeurs numériques |
| **Alarmes** | Liste avec acquittement |

### Affichage des E/S PLC

```
┌─────────────────────────────────────────┐
│  ENTRÉES              SORTIES           │
│  ┌─────────────┐      ┌─────────────┐   │
│  │ I1  ● ON    │      │ Q1  ○ OFF   │   │
│  │ I2  ○ OFF   │      │ Q2  ● ON    │   │
│  └─────────────┘      └─────────────┘   │
│                       [Toggle] [Toggle] │
└─────────────────────────────────────────┘
```

### Jauge de température

```
        ┌───────────────┐
       ╱                 ╲
      │    ┌───────┐      │
      │    │ 25.5  │      │
      │    │  °C   │      │
      │    └───────┘      │
       ╲                 ╱
        └───────────────┘
         Min: 15  Max: 35
```

### Indicateurs de couleur

| Couleur | Signification |
|---------|---------------|
| 🟢 Vert | Normal |
| 🟡 Jaune | Attention |
| 🔴 Rouge | Alarme/Critique |
| ⚪ Gris | Inactif/Déconnecté |

---

## Dépannage

### Problèmes courants

#### Connexion impossible

**Vérifications** :
1. Serveur OPC UA démarré ?
2. Namespaces PLC et IIoT créés ?

```bash
curl http://localhost:8004/api/status
```

#### Valeurs non mises à jour

**Causes possibles** :
1. WebSocket déconnecté
2. Serveur OPC UA surchargé

**Solution** : Rafraîchir la page ou reconnecter

#### Alarmes non générées

**Vérifications** :
1. Seuils correctement configurés ?
2. Valeurs dans les plages de test ?

```bash
curl http://localhost:8004/api/iiot/sensors
```

#### Sorties PLC ne changent pas

**Vérifications** :
1. Connexion active ?
2. Nodes inscriptibles ?

```bash
curl -X POST http://localhost:8004/api/plc/outputs \
  -H "Content-Type: application/json" \
  -d '{"output": 1, "value": true}'
```

### Logs

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Tests de connectivité

```bash
# Test API
curl http://localhost:8004/

# Test connexion OPC UA
curl -X POST http://localhost:8004/api/connect

# Test lecture PLC
curl http://localhost:8004/api/plc/status

# Test lecture IIoT
curl http://localhost:8004/api/iiot/sensors
```

---

## Annexes

### Normes et standards

| Norme | Description |
|-------|-------------|
| IEC 61131-3 | Langages de programmation PLC |
| IEC 62541 | OPC Unified Architecture |
| ISO 13849 | Sécurité des machines |
| IEC 62443 | Cybersécurité industrielle |

### Protocoles industriels

| Protocole | Usage |
|-----------|-------|
| OPC UA | Communication universelle |
| Modbus | Protocole série/TCP simple |
| PROFINET | Ethernet industriel Siemens |
| EtherNet/IP | Ethernet industriel Rockwell |
| MQTT | IoT léger pub/sub |

### Glossaire

| Terme | Définition |
|-------|------------|
| **PLC** | Programmable Logic Controller |
| **API** | Automate Programmable Industriel |
| **DI** | Digital Input (entrée digitale) |
| **DO** | Digital Output (sortie digitale) |
| **AI** | Analog Input (entrée analogique) |
| **AO** | Analog Output (sortie analogique) |
| **IIoT** | Industrial Internet of Things |
| **SCADA** | Supervisory Control And Data Acquisition |
| **HMI** | Human Machine Interface |
| **RTU** | Remote Terminal Unit |

### Schéma de câblage type

```
┌─────────────────────────────────────────────────────────────┐
│                     ARMOIRE ÉLECTRIQUE                       │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐                  │
│  │ Alim    │    │   PLC   │    │  E/S    │                  │
│  │ 24V DC  │───▶│  CPU    │◀──▶│ Modules │                  │
│  └─────────┘    └─────────┘    └─────────┘                  │
│       │              │              │                        │
│       │              │              │                        │
│       ▼              ▼              ▼                        │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                    Borniers                          │    │
│  │  I1  I2  I3  I4  Q1  Q2  Q3  Q4  +24V  0V  PE       │    │
│  └─────────────────────────────────────────────────────┘    │
│       │   │   │   │   │   │   │   │                         │
└───────┼───┼───┼───┼───┼───┼───┼───┼─────────────────────────┘
        │   │   │   │   │   │   │   │
        ▼   ▼   ▼   ▼   ▼   ▼   ▼   ▼
     Capteurs      Actionneurs
```

### Calculs utiles

#### Consommation énergétique

```
E = P × t

E : Énergie (kWh)
P : Puissance (kW)
t : Temps (h)
```

#### Conversion température

```
°F = (°C × 9/5) + 32
°C = (°F - 32) × 5/9
K = °C + 273.15
```

#### Pression

```
1 bar = 100 kPa = 14.5 psi
1 atm = 1013.25 hPa = 101.325 kPa
```
