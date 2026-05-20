# Machine CNC - Documentation Technique

## Table des matières

1. [Introduction](#introduction)
2. [Architecture](#architecture)
3. [Technologie CNC](#technologie-cnc)
4. [Installation et Configuration](#installation-et-configuration)
5. [Structure du Code](#structure-du-code)
6. [Contrôle des Axes](#contrôle-des-axes)
7. [Broche et Outils](#broche-et-outils)
8. [Programmes G-Code](#programmes-g-code)
9. [API REST](#api-rest)
10. [Interface Web](#interface-web)
11. [Sécurité et Alarmes](#sécurité-et-alarmes)
12. [Dépannage](#dépannage)

---

## Introduction

La **Machine CNC** (Computer Numerical Control) est un simulateur de machine-outil à commande numérique. Elle permet de simuler les opérations d'usinage avec contrôle des axes, de la broche et des outils.

### Objectifs

- Simuler une machine CNC 3 axes (X, Y, Z)
- Contrôler la broche (vitesse, direction)
- Gérer les outils et changements d'outils
- Exécuter des programmes d'usinage
- Fournir une interface de supervision

### Cas d'utilisation

- Formation aux commandes numériques
- Tests de programmes G-Code
- Développement d'interfaces HMI
- Simulation de production

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      MACHINE CNC                                 │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Client OPC UA                            ││
│  │         Connexion au namespace CNC (ns=4)                   ││
│  └─────────────────────────────────────────────────────────────┘│
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │                    CONTRÔLEUR CNC                          │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐       │  │
│  │  │  Axe X  │  │  Axe Y  │  │  Axe Z  │  │ Broche  │       │  │
│  │  │ ±500mm  │  │ ±500mm  │  │ ±200mm  │  │ 24000RPM│       │  │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────┘       │  │
│  │                                                            │  │
│  │  ┌─────────────────────┐  ┌─────────────────────┐         │  │
│  │  │   Magasin Outils    │  │   Programmes        │         │  │
│  │  │   T1-T5             │  │   PROG001-003       │         │  │
│  │  └─────────────────────┘  └─────────────────────┘         │  │
│  └───────────────────────────────────────────────────────────┘  │
│                              │                                   │
│  ┌───────────────────────────┼───────────────────────────────┐  │
│  │           API REST        │        WebSocket              │  │
│  │         (port 8003)       │    (temps réel)               │  │
│  └───────────────────────────┴───────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Composants

| Composant | Description | Fichier |
|-----------|-------------|---------|
| Client Console | Client Python standalone | `client_cnc.py` |
| API REST | Interface FastAPI | `web_app_cnc/backend/main.py` |
| Dashboard Web | Interface Vue.js | `web_app_cnc/frontend/index.html` |

---

## Technologie CNC

### Qu'est-ce qu'une CNC ?

Une **CNC** (Commande Numérique par Calculateur) est une machine-outil pilotée par un ordinateur. Elle exécute des programmes pour usiner des pièces avec une grande précision.

### Types de machines CNC

| Type | Axes | Applications |
|------|------|--------------|
| Fraiseuse | 3-5 | Usinage de pièces prismatiques |
| Tour | 2-4 | Usinage de pièces de révolution |
| Centre d'usinage | 3-5 | Usinage complexe |
| Découpe laser/plasma | 2-3 | Découpe de tôles |
| Imprimante 3D | 3 | Fabrication additive |

### Axes de la machine

```
        Z+ (vertical)
         │
         │    Y+ (profondeur)
         │   /
         │  /
         │ /
         │/_________ X+ (horizontal)
        O
```

| Axe | Direction | Course | Résolution |
|-----|-----------|--------|------------|
| X | Horizontal | -100 à +500 mm | 0.001 mm |
| Y | Profondeur | -100 à +500 mm | 0.001 mm |
| Z | Vertical | -100 à +200 mm | 0.001 mm |

### États de la machine

| État | Description | LED |
|------|-------------|-----|
| Idle | En attente | Vert fixe |
| Running | Programme en cours | Vert clignotant |
| Error | Erreur détectée | Rouge |
| Emergency | Arrêt d'urgence | Rouge clignotant |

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
| namespace | `urn:simulation:cnc` | Namespace CNC |
| max_spindle_speed | 24000 RPM | Vitesse max broche |
| max_feed_rate | 10000 mm/min | Avance max |

#### Limites des axes

```python
AXIS_LIMITS = {
    "X": {"min": -100, "max": 500},
    "Y": {"min": -100, "max": 500},
    "Z": {"min": -100, "max": 200}
}
```

### Démarrage

#### Mode Console

```bash
cd "Controleur OPC UA"
python client_cnc.py
```

#### Mode API Web

```bash
cd "Controleur OPC UA/web_app_cnc/backend"
python main.py
```

L'API démarre sur `http://localhost:8003`

---

## Structure du Code

### client_cnc.py (Mode Console)

```python
class SimulateurCNC:
    def __init__(self, server_url):
        """Initialisation avec URL serveur"""
        
    async def connect(self):
        """Connexion au serveur OPC UA"""
        
    async def read_all_values(self):
        """Lecture de toutes les valeurs"""
        
    async def set_spindle_speed(self, speed):
        """Définir la vitesse de broche"""
        
    async def set_feed_rate(self, rate):
        """Définir l'avance"""
        
    def draw_machine_view(self, x, y, z, state):
        """Affichage graphique ASCII"""
        
    async def run_monitoring(self):
        """Boucle de surveillance"""
```

### web_app_cnc/backend/main.py (API)

```python
# Endpoints principaux
@app.post("/api/connect")      # Connexion
@app.post("/api/jog")          # Déplacement manuel
@app.post("/api/home")         # Retour origine
@app.post("/api/spindle")      # Contrôle broche
@app.post("/api/tools/{n}")    # Sélection outil
@app.post("/api/programs/{id}/run")  # Exécution programme
@app.post("/api/emergency")    # Arrêt urgence
```

---

## Contrôle des Axes

### Modes de déplacement

#### 1. Jog (Manuel)

Déplacement pas à pas contrôlé par l'opérateur.

```python
# Via API
POST /api/jog
{
    "axis": "x",
    "distance": 10.0,
    "feed_rate": 500
}
```

| Paramètre | Description | Unité |
|-----------|-------------|-------|
| axis | Axe à déplacer (x, y, z) | - |
| distance | Distance de déplacement | mm |
| feed_rate | Vitesse de déplacement | mm/min |

#### 2. Retour origine (Homing)

Retour à la position de référence (0, 0, 0).

```python
# Via API
POST /api/home
```

Séquence de homing :
1. Montée en Z (sécurité)
2. Déplacement X vers 0
3. Déplacement Y vers 0
4. Descente Z vers 0

#### 3. Déplacement programmé

Exécution de trajectoires définies dans un programme.

### Coordonnées

#### Système de coordonnées machine (MCS)

Position absolue par rapport à l'origine machine.

```
Position actuelle: X=150.000 Y=75.500 Z=-25.000
```

#### Système de coordonnées pièce (WCS)

Position relative à l'origine pièce (décalage programmable).

### Lecture des positions

```python
# Via API
GET /api/position

# Réponse
{
    "x": 150.0,
    "y": 75.5,
    "z": -25.0
}
```

### Limites de sécurité

```python
# Vérification avant déplacement
if new_pos < -100 or new_pos > 500:
    raise HTTPException(status_code=400, detail="Position hors limites")
```

---

## Broche et Outils

### Contrôle de la broche

#### Paramètres

| Paramètre | Plage | Unité |
|-----------|-------|-------|
| Vitesse | 0 - 24000 | RPM |
| Direction | CW / CCW | - |
| Puissance | 0 - 100 | % |

#### Commandes

```python
# Démarrer la broche
POST /api/spindle
{
    "speed": 3000,
    "direction": "CW"
}

# Arrêter la broche
POST /api/spindle/stop
```

#### Calcul de la vitesse de coupe

```
Vc = π × D × N / 1000

Vc : Vitesse de coupe (m/min)
D  : Diamètre outil (mm)
N  : Vitesse de rotation (RPM)
```

Exemple : Fraise Ø10mm à 3000 RPM
```
Vc = π × 10 × 3000 / 1000 = 94.2 m/min
```

### Gestion des outils

#### Magasin d'outils

| N° | Nom | Type | Diamètre |
|----|-----|------|----------|
| T1 | Fraise Ø10 | end_mill | 10 mm |
| T2 | Fraise Ø6 | end_mill | 6 mm |
| T3 | Foret Ø5 | drill | 5 mm |
| T4 | Foret Ø8 | drill | 8 mm |
| T5 | Fraise boule Ø8 | ball_mill | 8 mm |

#### Changement d'outil

```python
# Sélectionner l'outil T3
POST /api/tools/3

# Réponse
{
    "message": "Outil T3 sélectionné",
    "tool": {
        "number": 3,
        "name": "Foret Ø5",
        "type": "drill",
        "diameter": 5
    }
}
```

#### Séquence de changement

1. Arrêt de la broche
2. Montée en Z (position de sécurité)
3. Déplacement vers le changeur d'outils
4. Dépose de l'outil actuel
5. Prise du nouvel outil
6. Retour à la position de travail

---

## Programmes G-Code

### Introduction au G-Code

Le **G-Code** est le langage de programmation standard des machines CNC. Il définit les trajectoires, vitesses et opérations.

### Codes G principaux

| Code | Description | Exemple |
|------|-------------|---------|
| G0 | Déplacement rapide | `G0 X100 Y50 Z5` |
| G1 | Interpolation linéaire | `G1 X150 Y75 F100` |
| G2 | Interpolation circulaire CW | `G2 X50 Y0 I-25 J0` |
| G3 | Interpolation circulaire CCW | `G3 X50 Y0 I-25 J0` |
| G28 | Retour origine | `G28` |
| G90 | Coordonnées absolues | `G90` |
| G91 | Coordonnées relatives | `G91` |

### Codes M principaux

| Code | Description | Exemple |
|------|-------------|---------|
| M3 | Broche sens horaire | `M3 S3000` |
| M4 | Broche sens anti-horaire | `M4 S3000` |
| M5 | Arrêt broche | `M5` |
| M6 | Changement outil | `M6 T3` |
| M30 | Fin de programme | `M30` |

### Programmes disponibles

#### PROG001 - Carré 50x50

```gcode
; Programme: Carré 50x50mm
G90 G0 Z5           ; Mode absolu, montée sécurité
G0 X0 Y0            ; Origine
G1 Z0 F100          ; Descente
G1 X50 Y0 F100      ; Côté 1
G1 X50 Y50          ; Côté 2
G1 X0 Y50           ; Côté 3
G1 X0 Y0            ; Côté 4
G0 Z5               ; Remontée
M30                 ; Fin
```

#### PROG002 - Cercle R25

```gcode
; Programme: Cercle rayon 25mm
G90 G0 Z5
G0 X25 Y0
G1 Z0 F80
G2 X25 Y0 I-25 J0 F80  ; Cercle complet
G0 Z5
M30
```

#### PROG003 - Perçage grille 3x3

```gcode
; Programme: Grille de perçage
G90 G0 Z5
; Ligne 1
G0 X10 Y10
G1 Z-5 F50
G0 Z5
G0 X30 Y10
G1 Z-5 F50
G0 Z5
G0 X50 Y10
G1 Z-5 F50
G0 Z5
; ... (suite pour lignes 2 et 3)
M30
```

### Exécution d'un programme

```python
# Via API
POST /api/programs/PROG001/run

# Réponse
{
    "message": "Programme PROG001 démarré"
}
```

### Structure d'un programme

```python
programs = {
    "PROG001": {
        "name": "Carré 50x50",
        "description": "Usinage d'un carré de 50mm",
        "steps": [
            {"cmd": "G0", "x": 0, "y": 0, "z": 5},
            {"cmd": "G1", "x": 50, "y": 0, "z": 0, "f": 100},
            # ...
        ]
    }
}
```

---

## API REST

### Endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/status` | État complet de la CNC |
| POST | `/api/connect` | Connexion au serveur |
| POST | `/api/disconnect` | Déconnexion |
| GET | `/api/position` | Position actuelle |
| POST | `/api/jog` | Déplacement manuel |
| POST | `/api/home` | Retour origine |
| POST | `/api/spindle` | Contrôle broche |
| POST | `/api/spindle/stop` | Arrêt broche |
| GET | `/api/tools` | Liste des outils |
| POST | `/api/tools/{n}` | Sélection outil |
| GET | `/api/programs` | Liste des programmes |
| GET | `/api/programs/{id}` | Détails programme |
| POST | `/api/programs/{id}/run` | Exécuter programme |
| POST | `/api/stop` | Arrêt machine |
| POST | `/api/emergency` | Arrêt urgence |
| POST | `/api/reset` | Reset machine |
| GET | `/api/alarms` | Liste alarmes |
| DELETE | `/api/alarms` | Effacer alarmes |

### Exemples

#### État de la machine

```bash
curl http://localhost:8003/api/status
```

```json
{
    "connected": true,
    "values": {
        "State": "Idle",
        "CurrentProgram": "None",
        "SpindleSpeed": 0,
        "FeedRate": 0,
        "PositionX": 0,
        "PositionY": 0,
        "PositionZ": 0,
        "ToolNumber": 1
    },
    "alarms": [],
    "active_tool": 1
}
```

#### Déplacement Jog

```bash
curl -X POST http://localhost:8003/api/jog \
  -H "Content-Type: application/json" \
  -d '{"axis": "x", "distance": 50, "feed_rate": 500}'
```

---

## Interface Web

### Fonctionnalités

| Section | Description |
|---------|-------------|
| **Connexion** | Connexion/déconnexion |
| **Position axes** | Affichage X, Y, Z avec boutons Jog |
| **Broche** | Slider vitesse, boutons Start/Stop |
| **Vue XY** | Visualisation 2D de la position |
| **Outils** | Sélection rapide T1-T5 |
| **Programmes** | Liste et exécution |
| **Alarmes** | Affichage et acquittement |
| **Arrêt urgence** | Bouton rouge proéminent |

### Affichage des axes

```
┌─────────────────────────────────────┐
│  AXE X          mm                  │
│  ████████  150.000                  │
│  [X-]                    [X+]       │
├─────────────────────────────────────┤
│  AXE Y          mm                  │
│  ████████   75.500                  │
│  [Y-]                    [Y+]       │
├─────────────────────────────────────┤
│  AXE Z          mm                  │
│  ████████  -25.000                  │
│  [Z-]                    [Z+]       │
└─────────────────────────────────────┘
```

### Visualisation 2D

La vue XY montre la position de l'outil sur un plan :

```
  ┌────────────────────────────────┐
  │                                │
  │                                │
  │            ●                   │  ● = Position outil
  │                                │
  │                                │
  │                                │
  └────────────────────────────────┘
   X: 150.0  Y: 75.5
```

---

## Sécurité et Alarmes

### Niveaux de sécurité

| Niveau | Description | Action |
|--------|-------------|--------|
| Normal | Fonctionnement standard | Aucune |
| Warning | Attention requise | Notification |
| Error | Erreur détectée | Arrêt contrôlé |
| Emergency | Danger immédiat | Arrêt immédiat |

### Types d'alarmes

| Code | Description | Sévérité |
|------|-------------|----------|
| A001 | Limite axe X dépassée | Error |
| A002 | Limite axe Y dépassée | Error |
| A003 | Limite axe Z dépassée | Error |
| A010 | Surcharge broche | Warning |
| A011 | Surchauffe broche | Error |
| A020 | Collision détectée | Emergency |
| A030 | Arrêt urgence activé | Emergency |

### Arrêt d'urgence

```python
# Via API
POST /api/emergency

# Actions effectuées :
# 1. Arrêt immédiat de tous les mouvements
# 2. Arrêt de la broche
# 3. Passage en état "Emergency"
# 4. Enregistrement de l'alarme
```

### Reset après alarme

```python
# Via API
POST /api/reset

# Actions effectuées :
# 1. Effacement des alarmes
# 2. Passage en état "Idle"
# 3. Réinitialisation des paramètres
```

### Bonnes pratiques de sécurité

1. **Toujours vérifier les limites** avant un déplacement
2. **Tester les programmes** en mode simulation d'abord
3. **Vérifier l'outil** avant chaque opération
4. **Surveiller la broche** (température, vibrations)
5. **Garder l'arrêt d'urgence** accessible

---

## Dépannage

### Problèmes courants

#### La machine ne se connecte pas

**Vérifications** :
1. Le serveur OPC UA est-il démarré ?
2. Le namespace CNC existe-t-il ?

```bash
# Test de connexion
curl http://localhost:8003/api/status
```

#### Position incorrecte après homing

**Solution** :
```python
POST /api/home
```

Vérifier que les positions sont à 0 :
```json
{
    "PositionX": 0,
    "PositionY": 0,
    "PositionZ": 0
}
```

#### Programme ne s'exécute pas

**Vérifications** :
1. La machine est-elle en état "Idle" ?
2. Y a-t-il des alarmes actives ?
3. Le programme existe-t-il ?

```bash
# Vérifier l'état
curl http://localhost:8003/api/status

# Lister les programmes
curl http://localhost:8003/api/programs
```

#### Broche ne démarre pas

**Vérifications** :
1. Vitesse dans les limites (0-24000 RPM) ?
2. Pas d'alarme broche active ?

### Logs

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## Annexes

### Formules d'usinage

#### Vitesse de coupe

```
Vc = π × D × N / 1000
```

#### Avance par dent

```
fz = Vf / (N × z)

fz : Avance par dent (mm)
Vf : Avance (mm/min)
N  : Vitesse (RPM)
z  : Nombre de dents
```

#### Profondeur de passe

```
ap = Profondeur axiale (mm)
ae = Profondeur radiale (mm)
```

### Paramètres de coupe recommandés

| Matériau | Vc (m/min) | fz (mm) |
|----------|------------|---------|
| Aluminium | 200-400 | 0.1-0.2 |
| Acier doux | 80-120 | 0.05-0.1 |
| Acier inox | 40-80 | 0.03-0.08 |
| Plastique | 300-500 | 0.1-0.3 |

### Glossaire CNC

| Terme | Définition |
|-------|------------|
| **G-Code** | Langage de programmation CNC |
| **Jog** | Déplacement manuel |
| **Homing** | Retour à l'origine |
| **Spindle** | Broche (moteur de rotation) |
| **Feed Rate** | Vitesse d'avance |
| **RPM** | Tours par minute |
| **WCS** | Work Coordinate System |
| **MCS** | Machine Coordinate System |
