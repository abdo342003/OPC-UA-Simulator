"""
Historian OPC UA - Collecteur de données historiques
Collecte et stocke les données de tous les équipements:
- PLC, Contrôleur, Machine CNC, Capteurs IIoT
- Stockage SQLite local
- Export CSV
- Visualisation des tendances
- Requêtes historiques
"""

import asyncio
import logging
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from asyncua import Client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HistorianOPCUA:
    def __init__(self, server_url=None, db_path="historian.db"):
        if server_url is None:
            server_url = os.getenv("OPC_SERVER_URL", "opc.tcp://localhost:4840/freeopcua/server/")
        self.server_url = server_url
        self.client = Client(server_url)
        self.db_path = db_path
        self.namespaces = {}
        self.nodes = {}
        self.running = False
        self.collection_interval = 1  # secondes

        # Configuration des tags à collecter
        self.tag_config = {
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
                "tags": ["State", "CurrentProgram", "SpindleSpeed", "FeedRate", 
                        "PositionX", "PositionY", "PositionZ", "ToolNumber"]
            },
            "IIoT": {
                "namespace": "urn:simulation:iiot",
                "folder": "CapteurIIoT",
                "tags": ["Temperature", "Humidity", "Pressure", "Vibration", "EnergyConsumption"]
            }
        }

    def init_database(self):
        """Initialisation de la base de données SQLite"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Table principale des données historiques
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                equipment TEXT NOT NULL,
                tag_name TEXT NOT NULL,
                value TEXT,
                value_type TEXT,
                quality TEXT DEFAULT 'Good'
            )
        """)

        # Index pour les requêtes rapides
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_timestamp 
            ON history(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_history_equipment_tag 
            ON history(equipment, tag_name)
        """)

        # Table des événements/alarmes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                equipment TEXT NOT NULL,
                event_type TEXT NOT NULL,
                message TEXT,
                severity TEXT DEFAULT 'INFO'
            )
        """)

        # Table des statistiques agrégées (par heure)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS hourly_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour_timestamp DATETIME,
                equipment TEXT NOT NULL,
                tag_name TEXT NOT NULL,
                min_value REAL,
                max_value REAL,
                avg_value REAL,
                count INTEGER
            )
        """)

        conn.commit()
        conn.close()
        logger.info(f"Base de données initialisée: {self.db_path}")

    async def connect(self):
        """Connexion au serveur OPC UA et découverte des nodes"""
        await self.client.connect()
        logger.info(f"Historian connecté au serveur: {self.server_url}")

        root = self.client.nodes.objects

        # Découverte des namespaces et nodes
        for equipment, config in self.tag_config.items():
            try:
                ns_idx = await self.client.get_namespace_index(config["namespace"])
                self.namespaces[equipment] = ns_idx
                logger.info(f"Namespace {equipment} trouvé: ns={ns_idx}")

                folder = await root.get_child([f"{ns_idx}:{config['folder']}"])
                self.nodes[equipment] = {}

                for tag in config["tags"]:
                    try:
                        node = await folder.get_child([f"{ns_idx}:{tag}"])
                        self.nodes[equipment][tag] = node
                        logger.info(f"  Tag découvert: {equipment}.{tag}")
                    except Exception as e:
                        logger.warning(f"  Tag non trouvé: {equipment}.{tag} - {e}")

            except Exception as e:
                logger.error(f"Erreur namespace {equipment}: {e}")

    async def disconnect(self):
        """Déconnexion du serveur"""
        await self.client.disconnect()
        logger.info("Historian déconnecté")

    def store_value(self, equipment: str, tag_name: str, value: Any, quality: str = "Good"):
        """Stockage d'une valeur dans la base de données"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        value_type = type(value).__name__
        value_str = str(value)

        cursor.execute("""
            INSERT INTO history (timestamp, equipment, tag_name, value, value_type, quality)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), equipment, tag_name, value_str, value_type, quality))

        conn.commit()
        conn.close()

    def store_event(self, equipment: str, event_type: str, message: str, severity: str = "INFO"):
        """Stockage d'un événement"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO events (timestamp, equipment, event_type, message, severity)
            VALUES (?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), equipment, event_type, message, severity))

        conn.commit()
        conn.close()

    async def collect_all_values(self) -> Dict[str, Dict[str, Any]]:
        """Collecte de toutes les valeurs"""
        all_values = {}

        for equipment, tags in self.nodes.items():
            all_values[equipment] = {}
            for tag_name, node in tags.items():
                try:
                    value = await node.read_value()
                    all_values[equipment][tag_name] = value
                    self.store_value(equipment, tag_name, value)
                except Exception as e:
                    logger.error(f"Erreur lecture {equipment}.{tag_name}: {e}")
                    all_values[equipment][tag_name] = None

        return all_values

    def query_history(self, equipment: str = None, tag_name: str = None,
                      start_time: datetime = None, end_time: datetime = None,
                      limit: int = 100) -> List[Dict]:
        """Requête sur l'historique"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = "SELECT timestamp, equipment, tag_name, value, value_type, quality FROM history WHERE 1=1"
        params = []

        if equipment:
            query += " AND equipment = ?"
            params.append(equipment)
        if tag_name:
            query += " AND tag_name = ?"
            params.append(tag_name)
        if start_time:
            query += " AND timestamp >= ?"
            params.append(start_time.isoformat())
        if end_time:
            query += " AND timestamp <= ?"
            params.append(end_time.isoformat())

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return [
            {
                "timestamp": row[0],
                "equipment": row[1],
                "tag_name": row[2],
                "value": row[3],
                "value_type": row[4],
                "quality": row[5]
            }
            for row in rows
        ]

    def get_statistics(self, equipment: str, tag_name: str, 
                       start_time: datetime = None, end_time: datetime = None) -> Dict:
        """Calcul des statistiques sur une période"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if not start_time:
            start_time = datetime.now() - timedelta(hours=1)
        if not end_time:
            end_time = datetime.now()

        cursor.execute("""
            SELECT 
                MIN(CAST(value AS REAL)) as min_val,
                MAX(CAST(value AS REAL)) as max_val,
                AVG(CAST(value AS REAL)) as avg_val,
                COUNT(*) as count
            FROM history 
            WHERE equipment = ? AND tag_name = ? 
            AND timestamp >= ? AND timestamp <= ?
            AND value_type IN ('int', 'float', 'bool')
        """, (equipment, tag_name, start_time.isoformat(), end_time.isoformat()))

        row = cursor.fetchone()
        conn.close()

        if row and row[3] > 0:
            return {
                "min": row[0],
                "max": row[1],
                "avg": row[2],
                "count": row[3]
            }
        return {"min": None, "max": None, "avg": None, "count": 0}

    def export_to_csv(self, filename: str, equipment: str = None, 
                      start_time: datetime = None, end_time: datetime = None):
        """Export des données vers CSV"""
        import csv

        data = self.query_history(equipment=equipment, start_time=start_time, 
                                  end_time=end_time, limit=10000)

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["timestamp", "equipment", "tag_name", 
                                                    "value", "value_type", "quality"])
            writer.writeheader()
            writer.writerows(data)

        logger.info(f"Export CSV: {filename} ({len(data)} enregistrements)")

    def draw_trend(self, equipment: str, tag_name: str, width: int = 60, height: int = 10):
        """Affichage d'une tendance ASCII"""
        data = self.query_history(equipment=equipment, tag_name=tag_name, limit=width)

        if not data:
            print("  Pas de données disponibles")
            return

        # Extraction des valeurs numériques
        values = []
        for d in reversed(data):
            try:
                values.append(float(d["value"]))
            except (ValueError, TypeError):
                pass

        if len(values) < 2:
            print("  Pas assez de données numériques")
            return

        min_val = min(values)
        max_val = max(values)
        range_val = max_val - min_val if max_val != min_val else 1

        # Dessin du graphique
        print(f"\n  Tendance: {equipment}.{tag_name}")
        print(f"  {max_val:.2f} ┤")

        for row in range(height - 1, -1, -1):
            threshold = min_val + (row / (height - 1)) * range_val
            line = "        │"
            for val in values[-width:]:
                if val >= threshold:
                    line += "█"
                else:
                    line += " "
            print(line)

        print(f"  {min_val:.2f} ┴" + "─" * min(len(values), width))
        print(f"        └{'─' * min(len(values), width)}→ temps")

    def get_database_stats(self) -> Dict:
        """Statistiques de la base de données"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM history")
        total_records = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM events")
        total_events = cursor.fetchone()[0]

        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM history")
        time_range = cursor.fetchone()

        cursor.execute("""
            SELECT equipment, COUNT(*) 
            FROM history 
            GROUP BY equipment
        """)
        by_equipment = dict(cursor.fetchall())

        conn.close()

        # Taille du fichier
        db_size = Path(self.db_path).stat().st_size if Path(self.db_path).exists() else 0

        return {
            "total_records": total_records,
            "total_events": total_events,
            "first_record": time_range[0],
            "last_record": time_range[1],
            "by_equipment": by_equipment,
            "db_size_mb": round(db_size / (1024 * 1024), 2)
        }

    async def run_collection(self):
        """Boucle principale de collecte"""
        self.running = True
        cycle = 0

        while self.running:
            cycle += 1

            # Collecte des valeurs
            values = await self.collect_all_values()

            # Affichage dashboard
            print("\n" + "=" * 80)
            print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] HISTORIAN OPC UA - Cycle {cycle}")
            print("=" * 80)

            # Affichage des valeurs collectées
            for equipment, tags in values.items():
                print(f"\n  📦 {equipment}:")
                for tag, value in tags.items():
                    if value is not None:
                        print(f"      {tag}: {value}")

            # Statistiques DB
            if cycle % 10 == 0:
                stats = self.get_database_stats()
                print(f"\n  📊 Base de données:")
                print(f"      Enregistrements: {stats['total_records']}")
                print(f"      Événements: {stats['total_events']}")
                print(f"      Taille: {stats['db_size_mb']} MB")

            # Tendance température (exemple)
            if cycle % 5 == 0 and "IIoT" in self.nodes:
                self.draw_trend("IIoT", "Temperature", width=40, height=6)

            await asyncio.sleep(self.collection_interval)

    def stop(self):
        self.running = False


async def interactive_menu(historian: HistorianOPCUA):
    """Menu interactif pour les requêtes"""
    print("\n" + "=" * 60)
    print("HISTORIAN OPC UA - Menu Interactif")
    print("=" * 60)
    print("Commandes:")
    print("  query <equipment> <tag> [limit]  - Requête historique")
    print("  stats <equipment> <tag>          - Statistiques")
    print("  trend <equipment> <tag>          - Afficher tendance")
    print("  export <filename>                - Export CSV")
    print("  dbstats                          - Stats base de données")
    print("  quit                             - Quitter")
    print("=" * 60)


async def main():
    historian = HistorianOPCUA()

    print("=" * 80)
    print("HISTORIAN OPC UA - Collecteur de Données Historiques")
    print("=" * 80)

    # Initialisation DB
    historian.init_database()

    try:
        await historian.connect()
        print("\nHistorian connecté et prêt")
        print(f"Base de données: {historian.db_path}")
        print(f"Intervalle de collecte: {historian.collection_interval}s")
        print("\nAppuyez sur Ctrl+C pour arrêter")
        print("=" * 80)

        # Lancement de la collecte
        await historian.run_collection()

    except KeyboardInterrupt:
        historian.stop()
        print("\n\nArrêt de l'Historian...")

        # Export final
        export_file = f"historian_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        historian.export_to_csv(export_file)
        print(f"Export final: {export_file}")

        # Stats finales
        stats = historian.get_database_stats()
        print(f"\nStatistiques finales:")
        print(f"  Total enregistrements: {stats['total_records']}")
        print(f"  Taille DB: {stats['db_size_mb']} MB")

    except Exception as e:
        logger.error(f"Erreur: {e}")
    finally:
        await historian.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nHistorian arrêté par l'utilisateur")
