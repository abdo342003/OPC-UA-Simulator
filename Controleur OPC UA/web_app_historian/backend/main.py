"""
API REST pour le Serveur Historian OPC UA
Permet de gérer, configurer et visualiser les données historiques
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
import sqlite3
import csv
import io
from datetime import datetime, timedelta
from pathlib import Path
from asyncua import Client

app = FastAPI(
    title="Historian OPC UA - API",
    description="API de gestion de l'Historian OPC UA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# État global
historian_state = {
    "running": False,
    "collecting": False,
    "server_url": "opc.tcp://localhost:4840/freeopcua/server/",
    "db_path": "historian.db",
    "collection_interval": 1,
    "client": None,
    "namespaces": {},
    "nodes": {},
    "start_time": None,
    "records_collected": 0
}

# Configuration des tags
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
        "tags": ["State", "CurrentProgram", "SpindleSpeed", "FeedRate", 
                "PositionX", "PositionY", "PositionZ", "ToolNumber"]
    },
    "IIoT": {
        "namespace": "urn:simulation:iiot",
        "folder": "CapteurIIoT",
        "tags": ["Temperature", "Humidity", "Pressure", "Vibration", "EnergyConsumption"]
    }
}

websocket_clients: List[WebSocket] = []
collection_task = None


class HistorianConfig(BaseModel):
    server_url: Optional[str] = None
    db_path: Optional[str] = None
    collection_interval: Optional[int] = None


class QueryParams(BaseModel):
    equipment: Optional[str] = None
    tag_name: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    limit: Optional[int] = 100


def init_database():
    """Initialisation de la base de données"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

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

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_history_timestamp 
        ON history(timestamp)
    """)
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_history_equipment_tag 
        ON history(equipment, tag_name)
    """)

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

    conn.commit()
    conn.close()


def store_value(equipment: str, tag_name: str, value: Any, quality: str = "Good"):
    """Stockage d'une valeur"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO history (timestamp, equipment, tag_name, value, value_type, quality)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (datetime.now().isoformat(), equipment, tag_name, str(value), type(value).__name__, quality))
    conn.commit()
    conn.close()
    historian_state["records_collected"] += 1


async def collect_data():
    """Boucle de collecte des données"""
    while historian_state["collecting"]:
        if historian_state["client"]:
            for equipment, nodes in historian_state["nodes"].items():
                for tag_name, node in nodes.items():
                    try:
                        value = await node.read_value()
                        store_value(equipment, tag_name, value)
                    except Exception as e:
                        print(f"Erreur collecte {equipment}.{tag_name}: {e}")

            # Broadcast aux clients WebSocket
            await broadcast_live_data()

        await asyncio.sleep(historian_state["collection_interval"])


async def broadcast_live_data():
    """Diffuse les données en temps réel"""
    if not websocket_clients:
        return

    data = {"type": "live_data", "data": {}, "timestamp": datetime.now().isoformat()}

    for equipment, nodes in historian_state["nodes"].items():
        data["data"][equipment] = {}
        for tag_name, node in nodes.items():
            try:
                data["data"][equipment][tag_name] = await node.read_value()
            except:
                data["data"][equipment][tag_name] = None

    for client in websocket_clients:
        try:
            await client.send_json(data)
        except:
            pass


@app.on_event("startup")
async def startup():
    init_database()


@app.get("/")
async def root():
    return {"message": "Historian OPC UA API", "status": "online"}


@app.get("/api/status")
async def get_status():
    """État de l'Historian"""
    db_stats = get_database_stats()
    return {
        "running": historian_state["running"],
        "collecting": historian_state["collecting"],
        "server_url": historian_state["server_url"],
        "db_path": historian_state["db_path"],
        "collection_interval": historian_state["collection_interval"],
        "start_time": historian_state["start_time"],
        "records_collected": historian_state["records_collected"],
        "database": db_stats
    }


@app.post("/api/connect")
async def connect_to_server():
    """Connexion au serveur OPC UA"""
    if historian_state["running"]:
        raise HTTPException(status_code=400, detail="Déjà connecté")

    try:
        client = Client(historian_state["server_url"])
        await client.connect()

        root = client.nodes.objects
        historian_state["nodes"] = {}

        for equipment, config in TAG_CONFIG.items():
            try:
                ns_idx = await client.get_namespace_index(config["namespace"])
                historian_state["namespaces"][equipment] = ns_idx

                folder = await root.get_child([f"{ns_idx}:{config['folder']}"])
                historian_state["nodes"][equipment] = {}

                for tag in config["tags"]:
                    try:
                        node = await folder.get_child([f"{ns_idx}:{tag}"])
                        historian_state["nodes"][equipment][tag] = node
                    except:
                        pass
            except Exception as e:
                print(f"Namespace {equipment} non trouvé: {e}")

        historian_state["client"] = client
        historian_state["running"] = True
        historian_state["start_time"] = datetime.now().isoformat()

        return {"message": "Connecté au serveur OPC UA", "namespaces": list(historian_state["namespaces"].keys())}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/disconnect")
async def disconnect_from_server():
    """Déconnexion du serveur"""
    global collection_task

    if not historian_state["running"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    historian_state["collecting"] = False
    if collection_task:
        collection_task.cancel()

    await historian_state["client"].disconnect()
    historian_state["client"] = None
    historian_state["running"] = False
    historian_state["nodes"] = {}

    return {"message": "Déconnecté"}


@app.post("/api/collection/start")
async def start_collection():
    """Démarre la collecte"""
    global collection_task

    if not historian_state["running"]:
        raise HTTPException(status_code=400, detail="Non connecté au serveur")

    if historian_state["collecting"]:
        raise HTTPException(status_code=400, detail="Collecte déjà en cours")

    historian_state["collecting"] = True
    collection_task = asyncio.create_task(collect_data())

    return {"message": "Collecte démarrée"}


@app.post("/api/collection/stop")
async def stop_collection():
    """Arrête la collecte"""
    global collection_task

    if not historian_state["collecting"]:
        raise HTTPException(status_code=400, detail="Collecte non active")

    historian_state["collecting"] = False
    if collection_task:
        collection_task.cancel()

    return {"message": "Collecte arrêtée"}


@app.put("/api/config")
async def update_config(config: HistorianConfig):
    """Met à jour la configuration"""
    if config.server_url:
        historian_state["server_url"] = config.server_url
    if config.db_path:
        historian_state["db_path"] = config.db_path
        init_database()
    if config.collection_interval:
        historian_state["collection_interval"] = config.collection_interval

    return {"message": "Configuration mise à jour"}


@app.get("/api/history")
async def query_history(
    equipment: Optional[str] = None,
    tag_name: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 100
):
    """Requête sur l'historique"""
    conn = sqlite3.connect(historian_state["db_path"])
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
        params.append(start_time)
    if end_time:
        query += " AND timestamp <= ?"
        params.append(end_time)

    query += " ORDER BY timestamp DESC LIMIT ?"
    params.append(limit)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    return {
        "count": len(rows),
        "data": [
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
    }


@app.get("/api/statistics/{equipment}/{tag_name}")
async def get_statistics(
    equipment: str,
    tag_name: str,
    hours: int = 1
):
    """Statistiques sur une période"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

    start_time = (datetime.now() - timedelta(hours=hours)).isoformat()

    cursor.execute("""
        SELECT 
            MIN(CAST(value AS REAL)) as min_val,
            MAX(CAST(value AS REAL)) as max_val,
            AVG(CAST(value AS REAL)) as avg_val,
            COUNT(*) as count
        FROM history 
        WHERE equipment = ? AND tag_name = ? 
        AND timestamp >= ?
        AND value_type IN ('int', 'float', 'bool')
    """, (equipment, tag_name, start_time))

    row = cursor.fetchone()
    conn.close()

    if row and row[3] > 0:
        return {
            "equipment": equipment,
            "tag_name": tag_name,
            "period_hours": hours,
            "min": row[0],
            "max": row[1],
            "avg": round(row[2], 2) if row[2] else None,
            "count": row[3]
        }
    return {"equipment": equipment, "tag_name": tag_name, "count": 0}


@app.get("/api/trend/{equipment}/{tag_name}")
async def get_trend(equipment: str, tag_name: str, points: int = 50):
    """Données de tendance pour graphique"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

    cursor.execute("""
        SELECT timestamp, value FROM history 
        WHERE equipment = ? AND tag_name = ?
        ORDER BY timestamp DESC LIMIT ?
    """, (equipment, tag_name, points))

    rows = cursor.fetchall()
    conn.close()

    return {
        "equipment": equipment,
        "tag_name": tag_name,
        "data": [{"timestamp": row[0], "value": row[1]} for row in reversed(rows)]
    }


@app.get("/api/equipments")
async def get_equipments():
    """Liste des équipements avec tags"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT equipment, tag_name FROM history
        ORDER BY equipment, tag_name
    """)

    rows = cursor.fetchall()
    conn.close()

    result = {}
    for equipment, tag_name in rows:
        if equipment not in result:
            result[equipment] = []
        result[equipment].append(tag_name)

    return result


def get_database_stats():
    """Statistiques de la base de données"""
    try:
        conn = sqlite3.connect(historian_state["db_path"])
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM history")
        total_records = cursor.fetchone()[0]

        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM history")
        time_range = cursor.fetchone()

        conn.close()

        db_size = Path(historian_state["db_path"]).stat().st_size if Path(historian_state["db_path"]).exists() else 0

        return {
            "total_records": total_records,
            "first_record": time_range[0],
            "last_record": time_range[1],
            "db_size_mb": round(db_size / (1024 * 1024), 2)
        }
    except:
        return {"total_records": 0, "db_size_mb": 0}


@app.get("/api/export/csv")
async def export_csv(
    equipment: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None
):
    """Export CSV"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

    query = "SELECT timestamp, equipment, tag_name, value, value_type, quality FROM history WHERE 1=1"
    params = []

    if equipment:
        query += " AND equipment = ?"
        params.append(equipment)
    if start_time:
        query += " AND timestamp >= ?"
        params.append(start_time)
    if end_time:
        query += " AND timestamp <= ?"
        params.append(end_time)

    query += " ORDER BY timestamp DESC LIMIT 10000"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["timestamp", "equipment", "tag_name", "value", "value_type", "quality"])
    writer.writerows(rows)

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=historian_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
    )


@app.delete("/api/history")
async def clear_history(before_date: Optional[str] = None):
    """Supprime l'historique"""
    conn = sqlite3.connect(historian_state["db_path"])
    cursor = conn.cursor()

    if before_date:
        cursor.execute("DELETE FROM history WHERE timestamp < ?", (before_date,))
    else:
        cursor.execute("DELETE FROM history")

    deleted = cursor.rowcount
    conn.commit()
    conn.close()

    return {"message": f"{deleted} enregistrements supprimés"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket pour les données en temps réel"""
    await websocket.accept()
    websocket_clients.append(websocket)

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
