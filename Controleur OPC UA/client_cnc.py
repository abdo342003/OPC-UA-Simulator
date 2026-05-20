"""
Client OPC UA - Simulateur Machine CNC
Simule une machine à commande numérique avec:
- Contrôle de broche
- Positionnement XYZ
- Gestion des programmes
- Changement d'outils
- Gestion automatique des reconnexions
"""

import asyncio
import logging
from resilient_client import ResilientOPCUAClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class SimulateurCNC(ResilientOPCUAClient):
    def __init__(self, server_url="opc.tcp://localhost:4840/freeopcua/server/"):
        super().__init__(
            server_url=server_url,
            namespace_uri="urn:simulation:cnc",
            max_retries=5,
        )

        # État local CNC
        self.programs = {
            "PROG001": [
                {"cmd": "G0", "x": 0, "y": 0, "z": 5},
                {"cmd": "G1", "x": 50, "y": 0, "z": 0, "f": 100},
                {"cmd": "G1", "x": 50, "y": 50, "z": 0, "f": 100},
                {"cmd": "G1", "x": 0, "y": 50, "z": 0, "f": 100},
                {"cmd": "G1", "x": 0, "y": 0, "z": 0, "f": 100},
                {"cmd": "G0", "x": 0, "y": 0, "z": 5},
            ],
            "PROG002": [
                {"cmd": "G0", "x": 0, "y": 0, "z": 10},
                {"cmd": "G1", "x": 100, "y": 100, "z": -5, "f": 200},
                {"cmd": "G0", "x": 0, "y": 0, "z": 10},
            ]
        }
        self.current_program_index = 0

    @property
    def name(self) -> str:
        return "CNC"

    async def _initialize_nodes(self):
        """Récupération des nodes CNC"""
        root = self.client.nodes.objects
        cnc_folder = await root.get_child([f"{self.namespace_idx}:MachineCNC"])

        self.nodes["state"] = await cnc_folder.get_child([f"{self.namespace_idx}:State"])
        self.nodes["program"] = await cnc_folder.get_child([f"{self.namespace_idx}:CurrentProgram"])
        self.nodes["spindle_speed"] = await cnc_folder.get_child([f"{self.namespace_idx}:SpindleSpeed"])
        self.nodes["feed_rate"] = await cnc_folder.get_child([f"{self.namespace_idx}:FeedRate"])
        self.nodes["x_pos"] = await cnc_folder.get_child([f"{self.namespace_idx}:PositionX"])
        self.nodes["y_pos"] = await cnc_folder.get_child([f"{self.namespace_idx}:PositionY"])
        self.nodes["z_pos"] = await cnc_folder.get_child([f"{self.namespace_idx}:PositionZ"])
        self.nodes["tool_number"] = await cnc_folder.get_child([f"{self.namespace_idx}:ToolNumber"])
        logger.info(f"[{self.name}] Nodes initialized successfully")

    async def read_all_values(self):
        """Lecture de toutes les valeurs de la CNC"""
        values = {}
        for name in self.nodes.keys():
            values[name] = await self.safe_read_value(name)
        return values

    async def set_spindle_speed(self, speed: float):
        """Définir la vitesse de broche"""
        await self.safe_write_value("spindle_speed", speed)

    async def set_feed_rate(self, rate: float):
        """Définir l'avance"""
        await self.safe_write_value("feed_rate", rate)

    def draw_machine_view(self, x: float, y: float, z: float, state: str):
        """Affichage graphique ASCII de la position"""
        width = 30
        height = 15

        # Normalisation des coordonnées
        x_norm = int((x / 100) * (width - 1))
        y_norm = int((y / 100) * (height - 1))
        x_norm = max(0, min(width - 1, x_norm))
        y_norm = max(0, min(height - 1, y_norm))

        print("\n  +" + "-" * width + "+")
        for row in range(height - 1, -1, -1):
            line = "  |"
            for col in range(width):
                if col == x_norm and row == y_norm:
                    line += "●" if state == "Running" else "○"
                else:
                    line += " "
            line += "|"
            if row == height - 1:
                line += f" Z={z:.1f}"
            print(line)
        print("  +" + "-" * width + "+")
        print(f"   X: 0{' ' * (width - 6)}100")

    async def run_monitoring(self):
        """Boucle de surveillance CNC"""
        self.running = True
        cycle = 0

        while self.running:
            cycle += 1

            try:
                # Lecture des valeurs
                values = await self.read_all_values()

                # Affichage état
                print("\n" + "=" * 50)
                print(f"[Cycle {cycle}] État Machine CNC")
                print("=" * 50)
                print(f"  État: {values.get('state', 'Unknown')}")
                print(f"  Programme: {values.get('program', 'N/A')}")
                print(f"  Outil: T{values.get('tool_number', 0)}")
                print(f"  Broche: {values.get('spindle_speed', 0):.0f} RPM")
                print(f"  Avance: {values.get('feed_rate', 0):.0f} mm/min")
                print(f"\n  Position:")
                print(f"    X: {values.get('x_pos', 0):.3f} mm")
                print(f"    Y: {values.get('y_pos', 0):.3f} mm")
                print(f"    Z: {values.get('z_pos', 0):.3f} mm")

                # Vue graphique
                self.draw_machine_view(
                    values.get('x_pos', 0),
                    values.get('y_pos', 0),
                    values.get('z_pos', 0),
                    values.get('state', 'Unknown')
                )

            except Exception as e:
                logger.error(f"[{self.name}] Error in monitoring loop: {e}")

            await asyncio.sleep(1)

    def stop(self):
        self.running = False


async def main():
    cnc = SimulateurCNC()

    print("=" * 60)
    print("Simulateur Machine CNC - Client OPC UA")
    print("=" * 60)

    try:
        if not await cnc.connect_with_retry():
            print("❌ Impossible de se connecter au serveur OPC UA")
            return

        # Start health check
        health_task = asyncio.create_task(cnc.maintain_connection())

        print("\n✓ CNC connectée et prête")
        print("Appuyez sur Ctrl+C pour arrêter")
        print("=" * 60)

        await cnc.run_monitoring()

    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt de la CNC par l'utilisateur")
        cnc.stop()
    except Exception as e:
        logger.error(f"Erreur: {e}")
    finally:
        await cnc.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 CNC arrêtée")
