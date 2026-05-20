"""
Serveur OPC UA - Simulation industrielle
Ce serveur expose des namespaces pour différents équipements industriels:
- PLC (Automate programmable)
- Contrôleur générique
- Machine CNC
- Capteurs IIoT
"""

import asyncio
import logging
from datetime import datetime
from asyncua import Server, ua

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ServeurOPCUA:
    def __init__(self, endpoint="opc.tcp://0.0.0.0:4840/freeopcua/server/"):
        self.endpoint = endpoint
        self.server = Server()
        self.namespaces = {}
        self.nodes = {}

    async def init(self):
        await self.server.init()
        self.server.set_endpoint(self.endpoint)
        self.server.set_server_name("Serveur Simulation OPC UA")

        # Configuration de la sécurité (mode None pour la simulation)
        self.server.set_security_policy([ua.SecurityPolicyType.NoSecurity])

        # Création des namespaces pour chaque type d'équipement
        self.namespaces["PLC"] = await self.server.register_namespace("urn:simulation:plc")
        self.namespaces["Controleur"] = await self.server.register_namespace("urn:simulation:controleur")
        self.namespaces["CNC"] = await self.server.register_namespace("urn:simulation:cnc")
        self.namespaces["IIoT"] = await self.server.register_namespace("urn:simulation:iiot")

        # Création des objets racine pour chaque namespace
        objects = self.server.nodes.objects

        # === PLC ===
        plc_folder = await objects.add_folder(self.namespaces["PLC"], "PLC")
        self.nodes["plc_status"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "Status", "Running"
        )
        self.nodes["plc_cycle_count"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "CycleCount", 0
        )
        self.nodes["plc_input_1"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "Input1", False
        )
        self.nodes["plc_input_2"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "Input2", False
        )
        self.nodes["plc_output_1"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "Output1", False
        )
        self.nodes["plc_output_2"] = await plc_folder.add_variable(
            self.namespaces["PLC"], "Output2", False
        )
        await self.nodes["plc_output_1"].set_writable()
        await self.nodes["plc_output_2"].set_writable()

        # === Contrôleur ===
        ctrl_folder = await objects.add_folder(self.namespaces["Controleur"], "Controleur")
        self.nodes["ctrl_mode"] = await ctrl_folder.add_variable(
            self.namespaces["Controleur"], "Mode", "Auto"
        )
        self.nodes["ctrl_setpoint"] = await ctrl_folder.add_variable(
            self.namespaces["Controleur"], "Setpoint", 50.0
        )
        self.nodes["ctrl_process_value"] = await ctrl_folder.add_variable(
            self.namespaces["Controleur"], "ProcessValue", 48.5
        )
        self.nodes["ctrl_error"] = await ctrl_folder.add_variable(
            self.namespaces["Controleur"], "Error", 0.0
        )
        self.nodes["ctrl_output"] = await ctrl_folder.add_variable(
            self.namespaces["Controleur"], "Output", 0.0
        )
        await self.nodes["ctrl_setpoint"].set_writable()
        await self.nodes["ctrl_mode"].set_writable()

        # === Machine CNC ===
        cnc_folder = await objects.add_folder(self.namespaces["CNC"], "MachineCNC")
        self.nodes["cnc_state"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "State", "Idle"
        )
        self.nodes["cnc_program"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "CurrentProgram", "None"
        )
        self.nodes["cnc_spindle_speed"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "SpindleSpeed", 0.0
        )
        self.nodes["cnc_feed_rate"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "FeedRate", 0.0
        )
        self.nodes["cnc_x_pos"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "PositionX", 0.0
        )
        self.nodes["cnc_y_pos"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "PositionY", 0.0
        )
        self.nodes["cnc_z_pos"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "PositionZ", 0.0
        )
        self.nodes["cnc_tool_number"] = await cnc_folder.add_variable(
            self.namespaces["CNC"], "ToolNumber", 1
        )
        await self.nodes["cnc_spindle_speed"].set_writable()
        await self.nodes["cnc_feed_rate"].set_writable()

        # === IIoT Capteurs ===
        iiot_folder = await objects.add_folder(self.namespaces["IIoT"], "CapteurIIoT")
        self.nodes["iiot_temperature"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "Temperature", 25.0
        )
        self.nodes["iiot_humidity"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "Humidity", 45.0
        )
        self.nodes["iiot_pressure"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "Pressure", 1013.25
        )
        self.nodes["iiot_vibration"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "Vibration", 0.5
        )
        self.nodes["iiot_energy"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "EnergyConsumption", 0.0
        )
        self.nodes["iiot_timestamp"] = await iiot_folder.add_variable(
            self.namespaces["IIoT"], "LastUpdate", datetime.now().isoformat()
        )

        logger.info("Serveur OPC UA initialisé avec tous les namespaces")

    async def start(self):
        await self.server.start()
        logger.info(f"Serveur OPC UA démarré sur {self.endpoint}")

    async def stop(self):
        await self.server.stop()
        logger.info("Serveur OPC UA arrêté")

    async def update_simulation(self):
        """Mise à jour des valeurs simulées"""
        import random
        import math

        cycle = 0
        while True:
            cycle += 1

            # Mise à jour PLC
            await self.nodes["plc_cycle_count"].write_value(cycle)
            await self.nodes["plc_input_1"].write_value(random.choice([True, False]))
            await self.nodes["plc_input_2"].write_value(random.choice([True, False]))

            # Mise à jour Contrôleur (simulation PID simple)
            setpoint = await self.nodes["ctrl_setpoint"].read_value()
            pv = await self.nodes["ctrl_process_value"].read_value()
            error = setpoint - pv
            await self.nodes["ctrl_error"].write_value(error)
            new_pv = pv + (error * 0.1) + random.uniform(-0.5, 0.5)
            await self.nodes["ctrl_process_value"].write_value(round(new_pv, 2))
            await self.nodes["ctrl_output"].write_value(round(error * 2, 2))

            # Mise à jour CNC (simulation de mouvement)
            state = await self.nodes["cnc_state"].read_value()
            if state == "Running":
                x = await self.nodes["cnc_x_pos"].read_value()
                y = await self.nodes["cnc_y_pos"].read_value()
                await self.nodes["cnc_x_pos"].write_value(round(x + math.sin(cycle * 0.1) * 0.5, 3))
                await self.nodes["cnc_y_pos"].write_value(round(y + math.cos(cycle * 0.1) * 0.5, 3))

            # Mise à jour IIoT
            await self.nodes["iiot_temperature"].write_value(
                round(25 + random.uniform(-2, 2) + math.sin(cycle * 0.05) * 3, 2)
            )
            await self.nodes["iiot_humidity"].write_value(
                round(45 + random.uniform(-5, 5), 2)
            )
            await self.nodes["iiot_pressure"].write_value(
                round(1013.25 + random.uniform(-5, 5), 2)
            )
            await self.nodes["iiot_vibration"].write_value(
                round(0.5 + random.uniform(0, 1), 3)
            )
            energy = await self.nodes["iiot_energy"].read_value()
            await self.nodes["iiot_energy"].write_value(round(energy + random.uniform(0.1, 0.5), 2))
            await self.nodes["iiot_timestamp"].write_value(datetime.now().isoformat())

            await asyncio.sleep(1)


async def main():
    serveur = ServeurOPCUA()
    await serveur.init()
    await serveur.start()

    print("=" * 60)
    print("Serveur OPC UA Simulation Industrielle")
    print("=" * 60)
    print(f"Endpoint: {serveur.endpoint}")
    print("\nNamespaces disponibles:")
    for name, idx in serveur.namespaces.items():
        print(f"  - {name}: ns={idx}")
    print("\nAppuyez sur Ctrl+C pour arrêter le serveur")
    print("=" * 60)

    try:
        await serveur.update_simulation()
    except asyncio.CancelledError:
        pass
    finally:
        await serveur.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServeur arrêté par l'utilisateur")
