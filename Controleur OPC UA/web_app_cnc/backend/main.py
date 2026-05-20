"""
API REST pour la Machine CNC OPC UA
Permet de contrôler, configurer et monitorer la machine CNC
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
import math
from datetime import datetime
from asyncua import Client

app = FastAPI(
    title="Machine CNC - API",
    description="API de contrôle de la machine CNC via OPC UA",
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
cnc_state = {
    "connected": False,
    "server_url": "opc.tcp://localhost:4840/freeopcua/server/",
    "client": None,
    "namespace_idx": None,
    "nodes": {},
    "programs": {
        "PROG001": {
            "name": "Carré 50x50",
            "description": "Usinage d'un carré de 50mm",
            "steps": [
                {"cmd": "G0", "x": 0, "y": 0, "z": 5},
                {"cmd": "G1", "x": 50, "y": 0, "z": 0, "f": 100},
                {"cmd": "G1", "x": 50, "y": 50, "z": 0, "f": 100},
                {"cmd": "G1", "x": 0, "y": 50, "z": 0, "f": 100},
                {"cmd": "G1", "x": 0, "y": 0, "z": 0, "f": 100},
                {"cmd": "G0", "x": 0, "y": 0, "z": 5},
            ]
        },
        "PROG002": {
            "name": "Cercle R25",
            "description": "Usinage d'un cercle de rayon 25mm",
            "steps": [
                {"cmd": "G0", "x": 25, "y": 0, "z": 5},
                {"cmd": "G2", "x": 25, "y": 0, "i": -25, "j": 0, "f": 80},
                {"cmd": "G0", "x": 0, "y": 0, "z": 5},
            ]
        },
        "PROG003": {
            "name": "Perçage grille 3x3",
            "description": "Perçage de 9 trous en grille",
            "steps": [
                {"cmd": "G0", "x": 10, "y": 10, "z": 5},
                {"cmd": "G1", "z": -5, "f": 50},
                {"cmd": "G0", "z": 5},
                {"cmd": "G0", "x": 30, "y": 10},
                {"cmd": "G1", "z": -5, "f": 50},
                {"cmd": "G0", "z": 5},
                {"cmd": "G0", "x": 50, "y": 10},
                {"cmd": "G1", "z": -5, "f": 50},
                {"cmd": "G0", "z": 5},
            ]
        }
    },
    "tools": [
        {"number": 1, "name": "Fraise Ø10", "type": "end_mill", "diameter": 10},
        {"number": 2, "name": "Fraise Ø6", "type": "end_mill", "diameter": 6},
        {"number": 3, "name": "Foret Ø5", "type": "drill", "diameter": 5},
        {"number": 4, "name": "Foret Ø8", "type": "drill", "diameter": 8},
        {"number": 5, "name": "Fraise boule Ø8", "type": "ball_mill", "diameter": 8},
    ],
    "alarms": [],
    "job_history": []
}

websocket_clients: List[WebSocket] = []


class CNCCommand(BaseModel):
    command: str
    value: Optional[Any] = None


class JogCommand(BaseModel):
    axis: str
    distance: float
    feed_rate: float = 500


class SpindleCommand(BaseModel):
    speed: float
    direction: str = "CW"


class ProgramRun(BaseModel):
    program_id: str


async def broadcast_status():
    """Diffuse l'état de la CNC"""
    if not websocket_clients or not cnc_state["connected"]:
        return

    try:
        data = await get_cnc_values()
        for client in websocket_clients:
            try:
                await client.send_json({
                    "type": "cnc_status",
                    "data": data,
                    "timestamp": datetime.now().isoformat()
                })
            except:
                pass
    except:
        pass


async def get_cnc_values() -> Dict:
    """Récupère les valeurs actuelles de la CNC"""
    if not cnc_state["connected"]:
        return {}

    values = {}
    for name, node in cnc_state["nodes"].items():
        try:
            values[name] = await node.read_value()
        except:
            values[name] = None
    return values


@app.get("/")
async def root():
    return {"message": "Machine CNC API", "status": "online"}


@app.get("/api/status")
async def get_status():
    """État complet de la CNC"""
    values = await get_cnc_values() if cnc_state["connected"] else {}
    return {
        "connected": cnc_state["connected"],
        "server_url": cnc_state["server_url"],
        "values": values,
        "alarms": cnc_state["alarms"],
        "active_tool": values.get("ToolNumber", 1),
        "tools_count": len(cnc_state["tools"]),
        "programs_count": len(cnc_state["programs"])
    }


@app.post("/api/connect")
async def connect():
    """Connexion au serveur OPC UA"""
    if cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Déjà connecté")

    try:
        client = Client(cnc_state["server_url"])
        await client.connect()

        ns_idx = await client.get_namespace_index("urn:simulation:cnc")
        cnc_state["namespace_idx"] = ns_idx

        root = client.nodes.objects
        cnc_folder = await root.get_child([f"{ns_idx}:MachineCNC"])

        cnc_state["nodes"] = {
            "State": await cnc_folder.get_child([f"{ns_idx}:State"]),
            "CurrentProgram": await cnc_folder.get_child([f"{ns_idx}:CurrentProgram"]),
            "SpindleSpeed": await cnc_folder.get_child([f"{ns_idx}:SpindleSpeed"]),
            "FeedRate": await cnc_folder.get_child([f"{ns_idx}:FeedRate"]),
            "PositionX": await cnc_folder.get_child([f"{ns_idx}:PositionX"]),
            "PositionY": await cnc_folder.get_child([f"{ns_idx}:PositionY"]),
            "PositionZ": await cnc_folder.get_child([f"{ns_idx}:PositionZ"]),
            "ToolNumber": await cnc_folder.get_child([f"{ns_idx}:ToolNumber"]),
        }

        cnc_state["client"] = client
        cnc_state["connected"] = True

        return {"message": "Connecté à la CNC", "namespace": ns_idx}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/disconnect")
async def disconnect():
    """Déconnexion"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["client"].disconnect()
    cnc_state["client"] = None
    cnc_state["connected"] = False
    cnc_state["nodes"] = {}

    return {"message": "Déconnecté"}


@app.get("/api/position")
async def get_position():
    """Position actuelle des axes"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    return {
        "x": await cnc_state["nodes"]["PositionX"].read_value(),
        "y": await cnc_state["nodes"]["PositionY"].read_value(),
        "z": await cnc_state["nodes"]["PositionZ"].read_value()
    }


@app.post("/api/jog")
async def jog(cmd: JogCommand):
    """Déplacement manuel (jog)"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    axis_map = {"x": "PositionX", "y": "PositionY", "z": "PositionZ"}
    if cmd.axis.lower() not in axis_map:
        raise HTTPException(status_code=400, detail="Axe invalide")

    node_name = axis_map[cmd.axis.lower()]
    current = await cnc_state["nodes"][node_name].read_value()
    new_pos = current + cmd.distance

    # Limites de sécurité
    if new_pos < -100 or new_pos > 500:
        raise HTTPException(status_code=400, detail="Position hors limites")

    await cnc_state["nodes"][node_name].write_value(new_pos)
    await cnc_state["nodes"]["FeedRate"].write_value(cmd.feed_rate)

    return {"axis": cmd.axis, "new_position": new_pos}


@app.post("/api/home")
async def home():
    """Retour à l'origine"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["nodes"]["PositionX"].write_value(0.0)
    await cnc_state["nodes"]["PositionY"].write_value(0.0)
    await cnc_state["nodes"]["PositionZ"].write_value(0.0)
    await cnc_state["nodes"]["State"].write_value("Idle")

    return {"message": "Retour origine effectué"}


@app.post("/api/spindle")
async def set_spindle(cmd: SpindleCommand):
    """Contrôle de la broche"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    if cmd.speed < 0 or cmd.speed > 24000:
        raise HTTPException(status_code=400, detail="Vitesse hors limites (0-24000 RPM)")

    await cnc_state["nodes"]["SpindleSpeed"].write_value(cmd.speed)

    return {"message": f"Broche à {cmd.speed} RPM", "direction": cmd.direction}


@app.post("/api/spindle/stop")
async def stop_spindle():
    """Arrêt de la broche"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["nodes"]["SpindleSpeed"].write_value(0.0)

    return {"message": "Broche arrêtée"}


@app.get("/api/tools")
async def get_tools():
    """Liste des outils"""
    return {"tools": cnc_state["tools"]}


@app.post("/api/tools/{tool_number}")
async def select_tool(tool_number: int):
    """Sélection d'un outil"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    tool = next((t for t in cnc_state["tools"] if t["number"] == tool_number), None)
    if not tool:
        raise HTTPException(status_code=404, detail="Outil non trouvé")

    await cnc_state["nodes"]["ToolNumber"].write_value(tool_number)

    return {"message": f"Outil T{tool_number} sélectionné", "tool": tool}


@app.get("/api/programs")
async def get_programs():
    """Liste des programmes"""
    return {
        "programs": [
            {"id": pid, "name": prog["name"], "description": prog["description"], "steps": len(prog["steps"])}
            for pid, prog in cnc_state["programs"].items()
        ]
    }


@app.get("/api/programs/{program_id}")
async def get_program(program_id: str):
    """Détails d'un programme"""
    if program_id not in cnc_state["programs"]:
        raise HTTPException(status_code=404, detail="Programme non trouvé")

    return {"id": program_id, **cnc_state["programs"][program_id]}


@app.post("/api/programs/{program_id}/run")
async def run_program(program_id: str):
    """Exécution d'un programme"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    if program_id not in cnc_state["programs"]:
        raise HTTPException(status_code=404, detail="Programme non trouvé")

    await cnc_state["nodes"]["CurrentProgram"].write_value(program_id)
    await cnc_state["nodes"]["State"].write_value("Running")

    cnc_state["job_history"].append({
        "program": program_id,
        "started": datetime.now().isoformat(),
        "status": "running"
    })

    return {"message": f"Programme {program_id} démarré"}


@app.post("/api/stop")
async def stop_machine():
    """Arrêt de la machine"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["nodes"]["State"].write_value("Idle")
    await cnc_state["nodes"]["SpindleSpeed"].write_value(0.0)
    await cnc_state["nodes"]["CurrentProgram"].write_value("None")

    return {"message": "Machine arrêtée"}


@app.post("/api/emergency")
async def emergency_stop():
    """Arrêt d'urgence"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["nodes"]["State"].write_value("Emergency")
    await cnc_state["nodes"]["SpindleSpeed"].write_value(0.0)

    cnc_state["alarms"].append({
        "timestamp": datetime.now().isoformat(),
        "type": "EMERGENCY",
        "message": "Arrêt d'urgence activé"
    })

    return {"message": "ARRÊT D'URGENCE ACTIVÉ"}


@app.post("/api/reset")
async def reset_machine():
    """Reset de la machine"""
    if not cnc_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await cnc_state["nodes"]["State"].write_value("Idle")
    cnc_state["alarms"] = []

    return {"message": "Machine réinitialisée"}


@app.get("/api/alarms")
async def get_alarms():
    """Liste des alarmes"""
    return {"alarms": cnc_state["alarms"]}


@app.delete("/api/alarms")
async def clear_alarms():
    """Effacement des alarmes"""
    cnc_state["alarms"] = []
    return {"message": "Alarmes effacées"}


@app.get("/api/history")
async def get_job_history():
    """Historique des jobs"""
    return {"history": cnc_state["job_history"][-20:]}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket pour les mises à jour en temps réel"""
    await websocket.accept()
    websocket_clients.append(websocket)

    try:
        while True:
            await broadcast_status()
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
