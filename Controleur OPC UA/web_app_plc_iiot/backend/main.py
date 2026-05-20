"""
API REST pour PLC et Capteurs IIoT OPC UA
Permet de contrôler, configurer et monitorer le PLC et les capteurs IIoT
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import asyncio
from datetime import datetime
from asyncua import Client

app = FastAPI(
    title="PLC & IIoT - API",
    description="API de contrôle du PLC et des capteurs IIoT via OPC UA",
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
system_state = {
    "connected": False,
    "server_url": "opc.tcp://localhost:4840/freeopcua/server/",
    "client": None,
    "plc": {
        "namespace_idx": None,
        "nodes": {},
        "config": {
            "scan_time": 100,
            "watchdog_enabled": True,
            "auto_restart": False
        }
    },
    "iiot": {
        "namespace_idx": None,
        "nodes": {},
        "thresholds": {
            "temperature": {"min": 15, "max": 35, "critical_max": 45},
            "humidity": {"min": 20, "max": 80, "critical_max": 95},
            "pressure": {"min": 980, "max": 1050},
            "vibration": {"max": 2.0, "critical_max": 3.5}
        }
    },
    "alarms": [],
    "events": []
}

websocket_clients: List[WebSocket] = []


class PLCOutput(BaseModel):
    output: int
    value: bool


class IIoTThreshold(BaseModel):
    sensor: str
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    critical_max: Optional[float] = None


class PLCConfig(BaseModel):
    scan_time: Optional[int] = None
    watchdog_enabled: Optional[bool] = None
    auto_restart: Optional[bool] = None


async def check_alarms():
    """Vérifie les seuils et génère des alarmes"""
    if not system_state["connected"]:
        return

    thresholds = system_state["iiot"]["thresholds"]
    nodes = system_state["iiot"]["nodes"]

    for sensor, limits in thresholds.items():
        sensor_map = {
            "temperature": "Temperature",
            "humidity": "Humidity",
            "pressure": "Pressure",
            "vibration": "Vibration"
        }

        node_name = sensor_map.get(sensor)
        if node_name and node_name in nodes:
            try:
                value = await nodes[node_name].read_value()

                # Vérification des seuils
                alarm = None
                if "critical_max" in limits and value >= limits["critical_max"]:
                    alarm = {"type": "CRITICAL", "sensor": sensor, "value": value, "limit": limits["critical_max"]}
                elif "max" in limits and value >= limits["max"]:
                    alarm = {"type": "WARNING", "sensor": sensor, "value": value, "limit": limits["max"]}
                elif "min" in limits and value <= limits["min"]:
                    alarm = {"type": "WARNING", "sensor": sensor, "value": value, "limit": limits["min"]}

                if alarm:
                    alarm["timestamp"] = datetime.now().isoformat()
                    alarm["message"] = f"{sensor.capitalize()}: {value:.2f} (seuil: {alarm['limit']})"

                    # Éviter les doublons récents
                    recent = [a for a in system_state["alarms"][-10:] if a["sensor"] == sensor]
                    if not recent or (datetime.now() - datetime.fromisoformat(recent[-1]["timestamp"])).seconds > 30:
                        system_state["alarms"].append(alarm)

            except Exception as e:
                pass


async def broadcast_status():
    """Diffuse l'état du système"""
    if not websocket_clients or not system_state["connected"]:
        return

    try:
        plc_values = {}
        for name, node in system_state["plc"]["nodes"].items():
            try:
                plc_values[name] = await node.read_value()
            except:
                plc_values[name] = None

        iiot_values = {}
        for name, node in system_state["iiot"]["nodes"].items():
            try:
                iiot_values[name] = await node.read_value()
            except:
                iiot_values[name] = None

        await check_alarms()

        data = {
            "type": "system_status",
            "plc": plc_values,
            "iiot": iiot_values,
            "alarms_count": len(system_state["alarms"]),
            "timestamp": datetime.now().isoformat()
        }

        for client in websocket_clients:
            try:
                await client.send_json(data)
            except:
                pass
    except:
        pass


@app.get("/")
async def root():
    return {"message": "PLC & IIoT API", "status": "online"}


@app.get("/api/status")
async def get_status():
    """État complet du système"""
    plc_values = {}
    iiot_values = {}

    if system_state["connected"]:
        for name, node in system_state["plc"]["nodes"].items():
            try:
                plc_values[name] = await node.read_value()
            except:
                plc_values[name] = None

        for name, node in system_state["iiot"]["nodes"].items():
            try:
                iiot_values[name] = await node.read_value()
            except:
                iiot_values[name] = None

    return {
        "connected": system_state["connected"],
        "server_url": system_state["server_url"],
        "plc": {
            "values": plc_values,
            "config": system_state["plc"]["config"]
        },
        "iiot": {
            "values": iiot_values,
            "thresholds": system_state["iiot"]["thresholds"]
        },
        "alarms_count": len(system_state["alarms"])
    }


@app.post("/api/connect")
async def connect():
    """Connexion au serveur OPC UA"""
    if system_state["connected"]:
        raise HTTPException(status_code=400, detail="Déjà connecté")

    try:
        client = Client(system_state["server_url"])
        await client.connect()

        root = client.nodes.objects

        # PLC
        try:
            plc_ns = await client.get_namespace_index("urn:simulation:plc")
            system_state["plc"]["namespace_idx"] = plc_ns
            plc_folder = await root.get_child([f"{plc_ns}:PLC"])

            system_state["plc"]["nodes"] = {
                "Status": await plc_folder.get_child([f"{plc_ns}:Status"]),
                "CycleCount": await plc_folder.get_child([f"{plc_ns}:CycleCount"]),
                "Input1": await plc_folder.get_child([f"{plc_ns}:Input1"]),
                "Input2": await plc_folder.get_child([f"{plc_ns}:Input2"]),
                "Output1": await plc_folder.get_child([f"{plc_ns}:Output1"]),
                "Output2": await plc_folder.get_child([f"{plc_ns}:Output2"]),
            }
        except Exception as e:
            print(f"Erreur PLC: {e}")

        # IIoT
        try:
            iiot_ns = await client.get_namespace_index("urn:simulation:iiot")
            system_state["iiot"]["namespace_idx"] = iiot_ns
            iiot_folder = await root.get_child([f"{iiot_ns}:CapteurIIoT"])

            system_state["iiot"]["nodes"] = {
                "Temperature": await iiot_folder.get_child([f"{iiot_ns}:Temperature"]),
                "Humidity": await iiot_folder.get_child([f"{iiot_ns}:Humidity"]),
                "Pressure": await iiot_folder.get_child([f"{iiot_ns}:Pressure"]),
                "Vibration": await iiot_folder.get_child([f"{iiot_ns}:Vibration"]),
                "EnergyConsumption": await iiot_folder.get_child([f"{iiot_ns}:EnergyConsumption"]),
            }
        except Exception as e:
            print(f"Erreur IIoT: {e}")

        system_state["client"] = client
        system_state["connected"] = True

        system_state["events"].append({
            "timestamp": datetime.now().isoformat(),
            "type": "CONNECTION",
            "message": "Connexion établie"
        })

        return {"message": "Connecté", "plc_ns": system_state["plc"]["namespace_idx"], "iiot_ns": system_state["iiot"]["namespace_idx"]}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/disconnect")
async def disconnect():
    """Déconnexion"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    await system_state["client"].disconnect()
    system_state["client"] = None
    system_state["connected"] = False
    system_state["plc"]["nodes"] = {}
    system_state["iiot"]["nodes"] = {}

    return {"message": "Déconnecté"}


# ===== PLC Endpoints =====

@app.get("/api/plc/status")
async def get_plc_status():
    """État du PLC"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    values = {}
    for name, node in system_state["plc"]["nodes"].items():
        try:
            values[name] = await node.read_value()
        except:
            values[name] = None

    return {"values": values, "config": system_state["plc"]["config"]}


@app.get("/api/plc/inputs")
async def get_plc_inputs():
    """Lecture des entrées"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    return {
        "Input1": await system_state["plc"]["nodes"]["Input1"].read_value(),
        "Input2": await system_state["plc"]["nodes"]["Input2"].read_value()
    }


@app.get("/api/plc/outputs")
async def get_plc_outputs():
    """Lecture des sorties"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    return {
        "Output1": await system_state["plc"]["nodes"]["Output1"].read_value(),
        "Output2": await system_state["plc"]["nodes"]["Output2"].read_value()
    }


@app.post("/api/plc/outputs")
async def set_plc_output(cmd: PLCOutput):
    """Écriture d'une sortie"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    if cmd.output not in [1, 2]:
        raise HTTPException(status_code=400, detail="Sortie invalide (1 ou 2)")

    node_name = f"Output{cmd.output}"
    await system_state["plc"]["nodes"][node_name].write_value(cmd.value)

    system_state["events"].append({
        "timestamp": datetime.now().isoformat(),
        "type": "PLC_OUTPUT",
        "message": f"Output{cmd.output} = {cmd.value}"
    })

    return {"message": f"Output{cmd.output} = {cmd.value}"}


@app.put("/api/plc/config")
async def update_plc_config(config: PLCConfig):
    """Mise à jour de la configuration PLC"""
    if config.scan_time is not None:
        system_state["plc"]["config"]["scan_time"] = config.scan_time
    if config.watchdog_enabled is not None:
        system_state["plc"]["config"]["watchdog_enabled"] = config.watchdog_enabled
    if config.auto_restart is not None:
        system_state["plc"]["config"]["auto_restart"] = config.auto_restart

    return {"message": "Configuration mise à jour", "config": system_state["plc"]["config"]}


# ===== IIoT Endpoints =====

@app.get("/api/iiot/sensors")
async def get_iiot_sensors():
    """Lecture de tous les capteurs"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    values = {}
    for name, node in system_state["iiot"]["nodes"].items():
        try:
            values[name] = await node.read_value()
        except:
            values[name] = None

    return {"sensors": values, "thresholds": system_state["iiot"]["thresholds"]}


@app.get("/api/iiot/sensors/{sensor_name}")
async def get_iiot_sensor(sensor_name: str):
    """Lecture d'un capteur spécifique"""
    if not system_state["connected"]:
        raise HTTPException(status_code=400, detail="Non connecté")

    if sensor_name not in system_state["iiot"]["nodes"]:
        raise HTTPException(status_code=404, detail="Capteur non trouvé")

    value = await system_state["iiot"]["nodes"][sensor_name].read_value()
    threshold_key = sensor_name.lower()
    threshold = system_state["iiot"]["thresholds"].get(threshold_key, {})

    return {
        "name": sensor_name,
        "value": value,
        "threshold": threshold,
        "timestamp": datetime.now().isoformat()
    }


@app.put("/api/iiot/thresholds")
async def update_threshold(threshold: IIoTThreshold):
    """Mise à jour des seuils"""
    if threshold.sensor not in system_state["iiot"]["thresholds"]:
        system_state["iiot"]["thresholds"][threshold.sensor] = {}

    if threshold.min_value is not None:
        system_state["iiot"]["thresholds"][threshold.sensor]["min"] = threshold.min_value
    if threshold.max_value is not None:
        system_state["iiot"]["thresholds"][threshold.sensor]["max"] = threshold.max_value
    if threshold.critical_max is not None:
        system_state["iiot"]["thresholds"][threshold.sensor]["critical_max"] = threshold.critical_max

    return {"message": "Seuil mis à jour", "thresholds": system_state["iiot"]["thresholds"]}


# ===== Alarmes =====

@app.get("/api/alarms")
async def get_alarms():
    """Liste des alarmes"""
    return {"alarms": system_state["alarms"][-50:], "count": len(system_state["alarms"])}


@app.delete("/api/alarms")
async def clear_alarms():
    """Effacement des alarmes"""
    count = len(system_state["alarms"])
    system_state["alarms"] = []
    return {"message": f"{count} alarmes effacées"}


@app.get("/api/events")
async def get_events():
    """Liste des événements"""
    return {"events": system_state["events"][-50:]}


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
    uvicorn.run(app, host="0.0.0.0", port=8004)
