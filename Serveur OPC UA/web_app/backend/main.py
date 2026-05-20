"""
API REST pour le Serveur OPC UA
Permet de gérer, configurer et monitorer le serveur OPC UA
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
import json
from datetime import datetime
from asyncua import Server, ua

app = FastAPI(
    title="Serveur OPC UA - API",
    description="API de gestion du serveur OPC UA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# État global du serveur
server_state = {
    "running": False,
    "endpoint": "opc.tcp://0.0.0.0:4840/freeopcua/server/",
    "server": None,
    "namespaces": {},
    "nodes": {},
    "clients_connected": 0,
    "start_time": None,
    "config": {
        "security_policy": "NoSecurity",
        "update_interval": 1000,
        "server_name": "Serveur Simulation OPC UA"
    }
}

# WebSocket connections
websocket_clients: List[WebSocket] = []


class ServerConfig(BaseModel):
    endpoint: Optional[str] = None
    server_name: Optional[str] = None
    update_interval: Optional[int] = None
    security_policy: Optional[str] = None


class NodeValue(BaseModel):
    namespace: str
    node_name: str
    value: Any


class NamespaceCreate(BaseModel):
    name: str
    uri: str


async def broadcast_state():
    """Diffuse l'état du serveur à tous les clients WebSocket"""
    if websocket_clients:
        state_data = {
            "type": "server_state",
            "data": {
                "running": server_state["running"],
                "endpoint": server_state["endpoint"],
                "namespaces": list(server_state["namespaces"].keys()),
                "clients_connected": server_state["clients_connected"],
                "start_time": server_state["start_time"],
                "uptime": (datetime.now() - datetime.fromisoformat(server_state["start_time"])).total_seconds() if server_state["start_time"] else 0
            },
            "timestamp": datetime.now().isoformat()
        }
        for client in websocket_clients:
            try:
                await client.send_json(state_data)
            except:
                pass


@app.get("/")
async def root():
    return {"message": "Serveur OPC UA API", "status": "online"}


@app.get("/api/status")
async def get_status():
    """Récupère l'état du serveur"""
    return {
        "running": server_state["running"],
        "endpoint": server_state["endpoint"],
        "namespaces": list(server_state["namespaces"].keys()),
        "nodes_count": sum(len(nodes) for nodes in server_state["nodes"].values()),
        "clients_connected": server_state["clients_connected"],
        "start_time": server_state["start_time"],
        "config": server_state["config"]
    }


@app.post("/api/server/start")
async def start_server():
    """Démarre le serveur OPC UA"""
    if server_state["running"]:
        raise HTTPException(status_code=400, detail="Serveur déjà en cours d'exécution")

    try:
        server = Server()
        await server.init()
        server.set_endpoint(server_state["endpoint"])
        server.set_server_name(server_state["config"]["server_name"])
        server.set_security_policy([ua.SecurityPolicyType.NoSecurity])

        # Création des namespaces par défaut
        ns_plc = await server.register_namespace("urn:simulation:plc")
        ns_ctrl = await server.register_namespace("urn:simulation:controleur")
        ns_cnc = await server.register_namespace("urn:simulation:cnc")
        ns_iiot = await server.register_namespace("urn:simulation:iiot")

        server_state["namespaces"] = {
            "PLC": ns_plc,
            "Controleur": ns_ctrl,
            "CNC": ns_cnc,
            "IIoT": ns_iiot
        }

        # Création des nodes par défaut
        objects = server.nodes.objects
        server_state["nodes"] = {}

        # PLC nodes
        plc_folder = await objects.add_folder(ns_plc, "PLC")
        server_state["nodes"]["PLC"] = {
            "Status": await plc_folder.add_variable(ns_plc, "Status", "Running"),
            "CycleCount": await plc_folder.add_variable(ns_plc, "CycleCount", 0),
            "Input1": await plc_folder.add_variable(ns_plc, "Input1", False),
            "Input2": await plc_folder.add_variable(ns_plc, "Input2", False),
            "Output1": await plc_folder.add_variable(ns_plc, "Output1", False),
            "Output2": await plc_folder.add_variable(ns_plc, "Output2", False),
        }

        # Controleur nodes
        ctrl_folder = await objects.add_folder(ns_ctrl, "Controleur")
        server_state["nodes"]["Controleur"] = {
            "Mode": await ctrl_folder.add_variable(ns_ctrl, "Mode", "Auto"),
            "Setpoint": await ctrl_folder.add_variable(ns_ctrl, "Setpoint", 50.0),
            "ProcessValue": await ctrl_folder.add_variable(ns_ctrl, "ProcessValue", 48.5),
            "Error": await ctrl_folder.add_variable(ns_ctrl, "Error", 0.0),
            "Output": await ctrl_folder.add_variable(ns_ctrl, "Output", 0.0),
        }

        # CNC nodes
        cnc_folder = await objects.add_folder(ns_cnc, "MachineCNC")
        server_state["nodes"]["CNC"] = {
            "State": await cnc_folder.add_variable(ns_cnc, "State", "Idle"),
            "CurrentProgram": await cnc_folder.add_variable(ns_cnc, "CurrentProgram", "None"),
            "SpindleSpeed": await cnc_folder.add_variable(ns_cnc, "SpindleSpeed", 0.0),
            "FeedRate": await cnc_folder.add_variable(ns_cnc, "FeedRate", 0.0),
            "PositionX": await cnc_folder.add_variable(ns_cnc, "PositionX", 0.0),
            "PositionY": await cnc_folder.add_variable(ns_cnc, "PositionY", 0.0),
            "PositionZ": await cnc_folder.add_variable(ns_cnc, "PositionZ", 0.0),
            "ToolNumber": await cnc_folder.add_variable(ns_cnc, "ToolNumber", 1),
        }

        # IIoT nodes
        iiot_folder = await objects.add_folder(ns_iiot, "CapteurIIoT")
        server_state["nodes"]["IIoT"] = {
            "Temperature": await iiot_folder.add_variable(ns_iiot, "Temperature", 25.0),
            "Humidity": await iiot_folder.add_variable(ns_iiot, "Humidity", 45.0),
            "Pressure": await iiot_folder.add_variable(ns_iiot, "Pressure", 1013.25),
            "Vibration": await iiot_folder.add_variable(ns_iiot, "Vibration", 0.5),
            "EnergyConsumption": await iiot_folder.add_variable(ns_iiot, "EnergyConsumption", 0.0),
        }

        # Rendre certains nodes inscriptibles
        for ns_name, nodes in server_state["nodes"].items():
            for node in nodes.values():
                await node.set_writable()

        await server.start()
        server_state["server"] = server
        server_state["running"] = True
        server_state["start_time"] = datetime.now().isoformat()

        await broadcast_state()

        return {"message": "Serveur démarré", "endpoint": server_state["endpoint"]}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/server/stop")
async def stop_server():
    """Arrête le serveur OPC UA"""
    if not server_state["running"]:
        raise HTTPException(status_code=400, detail="Serveur non démarré")

    try:
        await server_state["server"].stop()
        server_state["server"] = None
        server_state["running"] = False
        server_state["start_time"] = None

        await broadcast_state()

        return {"message": "Serveur arrêté"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/config")
async def update_config(config: ServerConfig):
    """Met à jour la configuration du serveur"""
    if config.endpoint:
        server_state["endpoint"] = config.endpoint
    if config.server_name:
        server_state["config"]["server_name"] = config.server_name
    if config.update_interval:
        server_state["config"]["update_interval"] = config.update_interval
    if config.security_policy:
        server_state["config"]["security_policy"] = config.security_policy

    return {"message": "Configuration mise à jour", "config": server_state["config"]}


@app.get("/api/namespaces")
async def get_namespaces():
    """Liste tous les namespaces"""
    return {
        "namespaces": [
            {"name": name, "index": idx}
            for name, idx in server_state["namespaces"].items()
        ]
    }


@app.get("/api/nodes")
async def get_nodes():
    """Liste tous les nodes par namespace"""
    if not server_state["running"]:
        raise HTTPException(status_code=400, detail="Serveur non démarré")

    result = {}
    for ns_name, nodes in server_state["nodes"].items():
        result[ns_name] = []
        for node_name, node in nodes.items():
            try:
                value = await node.read_value()
                result[ns_name].append({
                    "name": node_name,
                    "value": value,
                    "type": type(value).__name__
                })
            except:
                result[ns_name].append({
                    "name": node_name,
                    "value": None,
                    "type": "unknown"
                })

    return result


@app.get("/api/nodes/{namespace}")
async def get_namespace_nodes(namespace: str):
    """Liste les nodes d'un namespace spécifique"""
    if not server_state["running"]:
        raise HTTPException(status_code=400, detail="Serveur non démarré")

    if namespace not in server_state["nodes"]:
        raise HTTPException(status_code=404, detail="Namespace non trouvé")

    nodes = server_state["nodes"][namespace]
    result = []
    for node_name, node in nodes.items():
        try:
            value = await node.read_value()
            result.append({
                "name": node_name,
                "value": value,
                "type": type(value).__name__
            })
        except:
            result.append({
                "name": node_name,
                "value": None,
                "type": "unknown"
            })

    return {"namespace": namespace, "nodes": result}


@app.put("/api/nodes/{namespace}/{node_name}")
async def update_node_value(namespace: str, node_name: str, value: NodeValue):
    """Met à jour la valeur d'un node"""
    if not server_state["running"]:
        raise HTTPException(status_code=400, detail="Serveur non démarré")

    if namespace not in server_state["nodes"]:
        raise HTTPException(status_code=404, detail="Namespace non trouvé")

    if node_name not in server_state["nodes"][namespace]:
        raise HTTPException(status_code=404, detail="Node non trouvé")

    try:
        node = server_state["nodes"][namespace][node_name]
        await node.write_value(value.value)
        return {"message": "Valeur mise à jour", "namespace": namespace, "node": node_name, "value": value.value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket pour les mises à jour en temps réel"""
    await websocket.accept()
    websocket_clients.append(websocket)

    try:
        while True:
            # Envoi périodique de l'état
            if server_state["running"]:
                nodes_data = {}
                for ns_name, nodes in server_state["nodes"].items():
                    nodes_data[ns_name] = {}
                    for node_name, node in nodes.items():
                        try:
                            nodes_data[ns_name][node_name] = await node.read_value()
                        except:
                            nodes_data[ns_name][node_name] = None

                await websocket.send_json({
                    "type": "nodes_update",
                    "data": nodes_data,
                    "timestamp": datetime.now().isoformat()
                })

            await asyncio.sleep(1)

    except WebSocketDisconnect:
        websocket_clients.remove(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
