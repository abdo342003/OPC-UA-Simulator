# Historian OPC UA - Documentation Technique

## Table des matières

1. [Introduction](#introduction)
2. [Architecture](#architecture)
3. [Technologie et Concepts](#technologie-et-concepts)
4. [Installation et Configuration](#installation-et-configuration)
5. [Structure du Code](#structure-du-code)
6. [Base de Données](#base-de-données)
7. [API REST](#api-rest)
8. [Interface Web](#interface-web)
9. [Collecte de Données](#collecte-de-données)
10. [Requêtes et Analyses](#requêtes-et-analyses)
11. [Export et Rapports](#export-et-rapports)
12. [Dépannage](#dépannage)

---

## Introduction

L'**Historian OPC UA** est un système de collecte et d'archivage des données historiques provenant du serveur OPC UA. Il permet de stocker, analyser et visualiser l'évolution des variables industrielles dans le temps.

### Objectifs

- Collecter automatiquement les données de tous les équipements
- Stocker les données dans une base SQLite locale
- Fournir des outils de requête et d'analyse
- Visualiser les tendances historiques
- Exporter les données au format CSV

### Cas d'utilisation

- Analyse de performance des équipements
- Détection de tendances et anomalies
- Rapports de production
- Audit et traçabilité
- Maintenance prédictive

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      HISTORIAN OPC UA                            │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Client OPC UA                            ││
│  │         Connexion au serveur OPC UA (port 4840)             ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                   Moteur de Collecte                        ││
│  │    - Lecture périodique des tags                            ││
│  │    - Détection des changements                              ││
│  │    - Horodatage précis                                      ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                   Base de Données SQLite                    ││
│  │    - Table history (données brutes)                         ││
│  │    - Table events (événements/alarmes)                      ││
│  │    - Table hourly_stats (agrégations)                       ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │           API REST        │        WebSocket              │  │
│  │         (port 8002)       │    (temps réel)               │  │
│  └───────────────────────────┴───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Dashboard Web     │
                    │   - Tendances       │
                    │   - Requêtes        │
                    │   - Export CSV      │
                    └─────────────────────┘
```

### Composants

| Composant | Description | Fichier |
|-----------|-------------|---------|
| Historian Console | Client Python standalone | `historian_opcua.py` |
| API REST | Interface FastAPI | `web_app_historian/backend/main.py` |
| Dashboard Web | Interface Vue.js | `web_app_historian/frontend/index.html` |
| Base de données | SQLite | `historian.db` |

---

## Technologie et Concepts

### Qu'est-ce qu'un Historian ?

Un **Historian** (ou Process Historian) est un système spécialisé dans la collecte et le stockage de données de processus industriels. Contrairement aux bases de données traditionnelles, il est optimisé pour :

- **Haute fréquence d'écriture** : Milliers de points par seconde
- **Compression des données** : Réduction de l'espace de stockage
- **Requêtes temporelles** : Analyse sur des plages de temps
- **Agrégations** : Calculs statistiques (min, max, moyenne)

### Concepts clés

#### 1. Tag
Un **tag** est une variable surveillée. Chaque tag a :
- Un nom unique (ex: `IIoT.Temperature`)
- Un type de données (float, int, bool, string)
- Une fréquence d'échantillonnage

#### 2. Échantillonnage
La **fréquence d'échantillonnage** détermine à quelle vitesse les données sont collectées.

| Fréquence | Usage |
|-----------|-------|
| 100 ms | Contrôle rapide |
| 1 s | Supervision standard |
| 10 s | Tendances lentes |
| 1 min | Données environnementales |

#### 3. Qualité des données
Chaque valeur a un indicateur de **qualité** :

| Qualité | Description |
|---------|-------------|
| Good | Valeur valide |
| Bad | Erreur de lecture |
| Uncertain | Valeur douteuse |

#### 4. Compression
Techniques de réduction des données :

- **Deadband** : Ignorer les petites variations
- **Swinging Door** : Compression par interpolation linéaire
- **Exception** : Stocker uniquement les changements significatifs

### Technologies utilisées

| Technologie | Usage |
|-------------|-------|
| **asyncua** | Client OPC UA asynchrone |
| **SQLite** | Base de données embarquée |
| **FastAPI** | API REST asynchrone |
| **Chart.js** | Graphiques de tendances |

---

## Installation et Configuration

### Prérequis

| Composant | Version |
|-----------|---------|
| Python | 3.8+ |
| SQLite | 3.x (inclus avec Python) |

### Installation

```bash
pip install asyncua fastapi uvicorn
```

### Configuration

#### Paramètres par défaut

| Paramètre | Valeur | Description |
|-----------|--------|-------------|
| server_url | `opc.tcp://localhost:4840/...` | URL du serveur OPC UA |
| db_path | `historian.db` | Chemin de la base de données |
| collection_interval | 1 seconde | Intervalle de collecte |

#### Configuration des tags

Les tags à collecter sont définis dans `TAG_CONFIG` :

```python
TAG_CONFIG = {
    "PLC": {
        "namespace": "urn:simulation:plc",
        "folder": "PLC",
        "tags": ["Status", "CycleCount", "Input1", "Input2", "Output1", "Output2"]
    },
    "Controleur": {
        "namespace": "urn:simulation:controleur",
        "folder": "Controleur",
        "tags": ["Mode", "Setpoint", "ProcessValue", "Error", "Output"]
    },
    "CNC": {
        "namespace": "urn:simulation:cnc",
        "folder": "MachineCNC",
        "tags": ["State", "SpindleSpeed", "FeedRate", "PositionX", "PositionY", "PositionZ"]
    },
    "IIoT": {
        "namespace": "urn:simulation:iiot",
        "folder": "CapteurIIoT",
        "tags": ["Temperature", "Humidity", "Pressure", "Vibration", "EnergyConsumption"]
    }
}
```

### Démarrage

#### Mode Console

```bash
cd "Controleur OPC UA"
python historian_opcua.py
```

#### Mode API Web

```bash
cd "Controleur OPC UA/web_app_historian/backend"
python main.py
```

L'API démarre sur `http://localhost:8002`

---

## Structure du Code

### historian_opcua.py (Mode Console)

```python
class HistorianOPCUA:
    def __init__(self, server_url, db_path):
        """Initialisation avec URL serveur et chemin DB"""
        
    def init_database(self):
        """Création des tables SQLite"""
        
    async def connect(self):
        """Connexion au serveur OPC UA et découverte des nodes"""
        
    async def collect_all_values(self):
        """Collecte de toutes les valeurs"""
        
    def store_value(self, equipment, tag_name, value, quality):
        """Stockage d'une valeur dans la DB"""
        
    def query_history(self, equipment, tag_name, start_time, end_time):
        """Requête sur l'historique"""
        
    def get_statistics(self, equipment, tag_name, start_time, end_time):
        """Calcul des statistiques"""
        
    def export_to_csv(self, filename):
        """Export CSV"""
        
    async def run_collection(self):
        """Boucle principale de collecte"""
```

### Flux d'exécution

```
1. init_database() : Création/vérification des tables
2. connect() : Connexion OPC UA et découverte des tags
3. run_collection() : Boucle infinie
   ├── collect_all_values() : Lecture des tags
   ├── store_value() : Stockage en DB
   └── broadcast_live_data() : Envoi WebSocket
4. export_to_csv() : Export à l'arrêt
```

---

## Base de Données

### Schéma SQLite

#### Table `history`

Stockage des données brutes.

```sql
CREATE TABLE history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    equipment TEXT NOT NULL,
    tag_name TEXT NOT NULL,
    value TEXT,
    value_type TEXT,
    quality TEXT DEFAULT 'Good'
);

CREATE INDEX idx_history_timestamp ON history(timestamp);
CREATE INDEX idx_history_equipment_tag ON history(equipment, tag_name);
```

| Colonne | Type | Description |
|---------|------|-------------|
| id | INTEGER | Clé primaire auto-incrémentée |
| timestamp | DATETIME | Horodatage de la mesure |
| equipment | TEXT | Nom de l'équipement (PLC, CNC, etc.) |
| tag_name | TEXT | Nom du tag |
| value | TEXT | Valeur (stockée en texte) |
| value_type | TEXT | Type Python (int, float, bool, str) |
| quality | TEXT | Qualité de la donnée |

#### Table `events`

Stockage des événements et alarmes.

```sql
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    equipment TEXT NOT NULL,
    event_type TEXT NOT NULL,
    message TEXT,
    severity TEXT DEFAULT 'INFO'
);
```

| Colonne | Type | Description |
|---------|------|-------------|
| id | INTEGER | Clé primaire |
| timestamp | DATETIME | Horodatage |
| equipment | TEXT | Équipement concerné |
| event_type | TEXT | Type d'événement |
| message | TEXT | Description |
| severity | TEXT | Sévérité (INFO, WARNING, ERROR, CRITICAL) |

#### Table `hourly_stats`

Agrégations horaires pour optimiser les requêtes.

```sql
CREATE TABLE hourly_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hour_timestamp DATETIME,
    equipment TEXT NOT NULL,
    tag_name TEXT NOT NULL,
    min_value REAL,
    max_value REAL,
    avg_value REAL,
    count INTEGER
);
```

### Requêtes SQL utiles

#### Dernières valeurs

```sql
SELECT equipment, tag_name, value, timestamp
FROM history
WHERE timestamp > datetime('now', '-1 hour')
ORDER BY timestamp DESC;
```

#### Statistiques sur une période

```sql
SELECT 
    equipment,
    tag_name,
    MIN(CAST(value AS REAL)) as min_val,
    MAX(CAST(value AS REAL)) as max_val,
    AVG(CAST(value AS REAL)) as avg_val,
    COUNT(*) as count
FROM history
WHERE equipment = 'IIoT' 
  AND tag_name = 'Temperature'
  AND timestamp >= datetime('now', '-24 hours')
GROUP BY equipment, tag_name;
```

#### Tendance horaire

```sql
SELECT 
    strftime('%Y-%m-%d %H:00', timestamp) as hour,
    AVG(CAST(value AS REAL)) as avg_value
FROM history
WHERE equipment = 'IIoT' AND tag_name = 'Temperature'
GROUP BY hour
ORDER BY hour;
```

---

## API REST

### Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/status` | État de l'Historian |
| POST | `/api/connect` | Connexion au serveur OPC UA |
| POST | `/api/disconnect` | Déconnexion |
| POST | `/api/collection/start` | Démarrer la collecte |
| POST | `/api/collection/stop` | Arrêter la collecte |
| PUT | `/api/config` | Modifier la configuration |
| GET | `/api/history` | Requête historique |
| GET | `/api/statistics/{equipment}/{tag}` | Statistiques |
| GET | `/api/trend/{equipment}/{tag}` | Données de tendance |
| GET | `/api/equipments` | Liste des équipements |
| GET | `/api/export/csv` | Export CSV |
| DELETE | `/api/history` | Supprimer l'historique |

### Exemples

#### Requête historique

```bash
curl "http://localhost:8002/api/history?equipment=IIoT&tag_name=Temperature&limit=100"
```

Réponse :
```json
{
  "count": 100,
  "data": [
    {
      "timestamp": "2024-01-15T10:30:00",
      "equipment": "IIoT",
      "tag_name": "Temperature",
      "value": "25.5",
      "value_type": "float",
      "quality": "Good"
    }
  ]
}
```

#### Statistiques

```bash
curl "http://localhost:8002/api/statistics/IIoT/Temperature?hours=24"
```

Réponse :
```json
{
  "equipment": "IIoT",
  "tag_name": "Temperature",
  "period_hours": 24,
  "min": 22.3,
  "max": 28.7,
  "avg": 25.12,
  "count": 86400
}
```

#### Données de tendance

```bash
curl "http://localhost:8002/api/trend/IIoT/Temperature?points=50"
```

Réponse :
```json
{
  "equipment": "IIoT",
  "tag_name": "Temperature",
  "data": [
    {"timestamp": "2024-01-15T10:00:00", "value": "25.1"},
    {"timestamp": "2024-01-15T10:01:00", "value": "25.3"}
  ]
}
```

---

## Interface Web

### Fonctionnalités

| Section | Description |
|---------|-------------|
| **Connexion** | Connexion/déconnexion au serveur OPC UA |
| **Collecte** | Démarrer/arrêter la collecte, configurer l'intervalle |
| **Base de données** | Statistiques (enregistrements, taille) |
| **Export** | Export CSV, suppression de l'historique |
| **Données temps réel** | Affichage des valeurs actuelles |
| **Tendances** | Graphique Chart.js interactif |
| **Historique** | Tableau avec filtres et pagination |

### Graphique de tendance

Le graphique utilise **Chart.js** pour afficher l'évolution des valeurs :

```javascript
const chart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: timestamps,
        datasets: [{
            label: 'Temperature',
            data: values,
            borderColor: '#3b82f6',
            fill: true,
            tension: 0.4
        }]
    },
    options: {
        responsive: true,
        scales: {
            x: { display: false },
            y: { grid: { color: '#374151' } }
        }
    }
});
```

---

## Collecte de Données

### Processus de collecte

```
┌─────────────────────────────────────────────────────────────┐
│                    CYCLE DE COLLECTE                         │
├─────────────────────────────────────────────────────────────┤
│  1. Lecture des nodes OPC UA                                │
│     └── Pour chaque équipement/tag configuré                │
│                                                              │
│  2. Validation des données                                   │
│     └── Vérification de la qualité                          │
│                                                              │
│  3. Stockage en base de données                             │
│     └── INSERT INTO history (...)                           │
│                                                              │
│  4. Diffusion WebSocket                                      │
│     └── Envoi aux clients connectés                         │
│                                                              │
│  5. Attente (collection_interval)                           │
│     └── asyncio.sleep(1)                                    │
│                                                              │
│  6. Retour à l'étape 1                                      │
└─────────────────────────────────────────────────────────────┘
```

### Performance

| Métrique | Valeur typique |
|----------|----------------|
| Tags collectés | 25 |
| Intervalle | 1 seconde |
| Enregistrements/heure | 90 000 |
| Enregistrements/jour | 2 160 000 |
| Taille DB/jour | ~100 MB |

### Optimisations

1. **Batch inserts** : Grouper les insertions
2. **Compression** : Activer la compression SQLite
3. **Purge automatique** : Supprimer les données anciennes
4. **Agrégations** : Pré-calculer les statistiques horaires

---

## Requêtes et Analyses

### Types de requêtes

#### 1. Requête brute
Récupération des données telles que stockées.

```python
data = historian.query_history(
    equipment="IIoT",
    tag_name="Temperature",
    start_time=datetime.now() - timedelta(hours=1),
    end_time=datetime.now(),
    limit=1000
)
```

#### 2. Requête agrégée
Calcul de statistiques sur une période.

```python
stats = historian.get_statistics(
    equipment="IIoT",
    tag_name="Temperature",
    start_time=datetime.now() - timedelta(hours=24),
    end_time=datetime.now()
)
# Retourne: {"min": 22.3, "max": 28.7, "avg": 25.12, "count": 86400}
```

#### 3. Requête de tendance
Données échantillonnées pour graphique.

```python
trend = historian.get_trend(
    equipment="IIoT",
    tag_name="Temperature",
    points=50
)
```

### Filtres disponibles

| Filtre | Description |
|--------|-------------|
| equipment | Filtrer par équipement |
| tag_name | Filtrer par tag |
| start_time | Date/heure de début |
| end_time | Date/heure de fin |
| limit | Nombre maximum de résultats |
| quality | Filtrer par qualité |

---

## Export et Rapports

### Export CSV

#### Via API

```bash
curl -o export.csv "http://localhost:8002/api/export/csv?equipment=IIoT"
```

#### Via Python

```python
historian.export_to_csv(
    filename="export_2024.csv",
    equipment="IIoT",
    start_time=datetime(2024, 1, 1),
    end_time=datetime(2024, 1, 31)
)
```

### Format CSV

```csv
timestamp,equipment,tag_name,value,value_type,quality
2024-01-15T10:30:00,IIoT,Temperature,25.5,float,Good
2024-01-15T10:30:00,IIoT,Humidity,45.2,float,Good
2024-01-15T10:30:01,IIoT,Temperature,25.6,float,Good
```

### Rapports automatiques

Exemple de script de rapport journalier :

```python
import schedule
from datetime import datetime, timedelta

def daily_report():
    yesterday = datetime.now() - timedelta(days=1)
    today = datetime.now()
    
    # Export des données
    historian.export_to_csv(
        f"report_{yesterday.strftime('%Y%m%d')}.csv",
        start_time=yesterday,
        end_time=today
    )
    
    # Statistiques
    for equipment in ["PLC", "CNC", "IIoT"]:
        stats = historian.get_statistics(equipment, start_time=yesterday)
        print(f"{equipment}: {stats}")

schedule.every().day.at("00:00").do(daily_report)
```

---

## Dépannage

### Problèmes courants

#### La collecte ne démarre pas

**Causes possibles** :
1. Serveur OPC UA non démarré
2. Mauvaise URL de connexion
3. Tags non trouvés

**Solution** :
```bash
# Vérifier que le serveur OPC UA est accessible
python -c "from asyncua import Client; import asyncio; asyncio.run(Client('opc.tcp://localhost:4840/freeopcua/server/').connect())"
```

#### Base de données trop volumineuse

**Solution** : Purger les anciennes données

```python
# Supprimer les données de plus de 30 jours
historian.clear_history(
    before_date=(datetime.now() - timedelta(days=30)).isoformat()
)
```

Ou via API :
```bash
curl -X DELETE "http://localhost:8002/api/history?before_date=2024-01-01"
```

#### Performances dégradées

**Optimisations** :
1. Augmenter l'intervalle de collecte
2. Réduire le nombre de tags
3. Activer les index SQLite
4. Utiliser VACUUM pour compacter la DB

```sql
VACUUM;
ANALYZE;
```

### Logs

Activer les logs détaillés :

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Vérification de l'intégrité

```sql
-- Vérifier l'intégrité de la base
PRAGMA integrity_check;

-- Statistiques de la base
SELECT 
    equipment,
    COUNT(*) as records,
    MIN(timestamp) as first_record,
    MAX(timestamp) as last_record
FROM history
GROUP BY equipment;
```

---

## Annexes

### Dimensionnement

| Durée de rétention | Tags | Intervalle | Taille estimée |
|--------------------|------|------------|----------------|
| 1 jour | 25 | 1s | 100 MB |
| 1 semaine | 25 | 1s | 700 MB |
| 1 mois | 25 | 1s | 3 GB |
| 1 an | 25 | 1s | 36 GB |

### Bonnes pratiques

1. **Sauvegardes régulières** : Copier `historian.db` quotidiennement
2. **Purge automatique** : Configurer une rétention maximale
3. **Monitoring** : Surveiller la taille de la DB
4. **Index** : Maintenir les index à jour avec ANALYZE
5. **Compression** : Utiliser des agrégations pour les données anciennes

### Glossaire

| Terme | Définition |
|-------|------------|
| **Tag** | Variable surveillée |
| **Échantillonnage** | Fréquence de collecte |
| **Deadband** | Seuil de variation minimale |
| **Agrégation** | Calcul statistique sur une période |
| **Rétention** | Durée de conservation des données |
