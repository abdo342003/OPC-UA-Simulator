"""
Client OPC UA - Simulateur PLC (Automate Programmable)
Simule un automate programmable industriel avec:
- Entrées/Sorties digitales
- Compteurs de cycles
- Logique de contrôle basique
- Gestion automatique des reconnexions
"""

import asyncio
import logging
from resilient_client import ResilientOPCUAClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class SimulateurPLC(ResilientOPCUAClient):
    def __init__(self, server_url="opc.tcp://localhost:4840/freeopcua/server/"):
        super().__init__(
            server_url=server_url,
            namespace_uri="urn:simulation:plc",
            max_retries=5,
        )

    @property
    def name(self) -> str:
        return "PLC"

    async def _initialize_nodes(self):
        """Récupération des nodes PLC"""
        root = self.client.nodes.objects
        plc_folder = await root.get_child([f"{self.namespace_idx}:PLC"])

        self.nodes["status"] = await plc_folder.get_child([f"{self.namespace_idx}:Status"])
        self.nodes["cycle_count"] = await plc_folder.get_child([f"{self.namespace_idx}:CycleCount"])
        self.nodes["input_1"] = await plc_folder.get_child([f"{self.namespace_idx}:Input1"])
        self.nodes["input_2"] = await plc_folder.get_child([f"{self.namespace_idx}:Input2"])
        self.nodes["output_1"] = await plc_folder.get_child([f"{self.namespace_idx}:Output1"])
        self.nodes["output_2"] = await plc_folder.get_child([f"{self.namespace_idx}:Output2"])
        logger.info(f"[{self.name}] Nodes initialized successfully")

    async def read_all_values(self):
        """Lecture de toutes les valeurs du PLC"""
        values = {}
        for name in self.nodes.keys():
            values[name] = await self.safe_read_value(name)
        return values

    async def write_output(self, output_num: int, value: bool):
        """Écriture sur une sortie"""
        if output_num == 1:
            await self.safe_write_value("output_1", value)
        elif output_num == 2:
            await self.safe_write_value("output_2", value)

    async def run_logic(self):
        """Exécution de la logique PLC simulée"""
        self.running = True
        cycle = 0

        while self.running:
            cycle += 1

            try:
                # Lecture des entrées
                input_1 = await self.safe_read_value("input_1", False)
                input_2 = await self.safe_read_value("input_2", False)

                # Logique simple: Output1 = Input1 AND Input2
                output_1 = input_1 and input_2
                await self.write_output(1, output_1)

                # Logique: Output2 = Input1 OR Input2
                output_2 = input_1 or input_2
                await self.write_output(2, output_2)

                # Affichage état
                values = await self.read_all_values()
                print(f"\n[Cycle {cycle}] État PLC:")
                print(f"  Status: {values['status']}")
                print(f"  Cycle serveur: {values['cycle_count']}")
                print(f"  Entrées: I1={values['input_1']}, I2={values['input_2']}")
                print(f"  Sorties: O1={values['output_1']}, O2={values['output_2']}")

            except Exception as e:
                logger.error(f"[{self.name}] Error in logic loop: {e}")

            await asyncio.sleep(2)

    def stop(self):
        self.running = False


async def main():
    plc = SimulateurPLC()

    print("=" * 60)
    print("Simulateur PLC - Client OPC UA")
    print("=" * 60)

    try:
        if not await plc.connect_with_retry():
            print("❌ Impossible de se connecter au serveur OPC UA")
            return

        # Start health check
        health_task = asyncio.create_task(plc.maintain_connection())

        print("\n✓ PLC connecté et prêt")
        print("Appuyez sur Ctrl+C pour arrêter")
        print("=" * 60)

        await plc.run_logic()

    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt du PLC par l'utilisateur")
        plc.stop()
    except Exception as e:
        logger.error(f"Erreur: {e}")
    finally:
        await plc.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 PLC arrêté")
