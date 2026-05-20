"""
Client OPC UA - Contrôleur Générique
Simule un contrôleur de processus avec:
- Régulation PID
- Modes Auto/Manuel
- Gestion des consignes
- Gestion automatique des reconnexions
"""

import asyncio
import logging
from resilient_client import ResilientOPCUAClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class SimulateurControleur(ResilientOPCUAClient):
    def __init__(self, server_url="opc.tcp://localhost:4840/freeopcua/server/"):
        super().__init__(
            server_url=server_url,
            namespace_uri="urn:simulation:controleur",
            max_retries=5,
        )

        # Paramètres PID
        self.kp = 1.0
        self.ki = 0.1
        self.kd = 0.05
        self.integral = 0.0
        self.last_error = 0.0

    @property
    def name(self) -> str:
        return "Controller"

    async def _initialize_nodes(self):
        """Récupération des nodes Contrôleur"""
        root = self.client.nodes.objects
        ctrl_folder = await root.get_child([f"{self.namespace_idx}:Controleur"])

        self.nodes["mode"] = await ctrl_folder.get_child([f"{self.namespace_idx}:Mode"])
        self.nodes["setpoint"] = await ctrl_folder.get_child([f"{self.namespace_idx}:Setpoint"])
        self.nodes["process_value"] = await ctrl_folder.get_child([f"{self.namespace_idx}:ProcessValue"])
        self.nodes["error"] = await ctrl_folder.get_child([f"{self.namespace_idx}:Error"])
        self.nodes["output"] = await ctrl_folder.get_child([f"{self.namespace_idx}:Output"])
        logger.info(f"[{self.name}] Nodes initialized successfully")

    async def read_all_values(self):
        """Lecture de toutes les valeurs du contrôleur"""
        values = {}
        for name in self.nodes.keys():
            values[name] = await self.safe_read_value(name)
        return values

    async def set_setpoint(self, value: float):
        """Définir la consigne"""
        await self.safe_write_value("setpoint", value)

    async def set_mode(self, mode: str):
        """Définir le mode (Auto/Manuel)"""
        if mode in ["Auto", "Manuel"]:
            await self.safe_write_value("mode", mode)

    def calculate_pid(self, setpoint: float, process_value: float, dt: float = 1.0) -> float:
        """Calcul PID avec anti-windup"""
        error = setpoint - process_value

        # Terme proportionnel
        p_term = self.kp * error

        # Terme intégral avec anti-windup
        self.integral += error * dt
        self.integral = max(-100, min(100, self.integral))
        i_term = self.ki * self.integral

        # Terme dérivé
        derivative = (error - self.last_error) / dt
        d_term = self.kd * derivative
        self.last_error = error

        # Sortie PID
        output = p_term + i_term + d_term
        return max(-100, min(100, output))

    async def run_control_loop(self):
        """Boucle de contrôle principale"""
        self.running = True
        cycle = 0

        while self.running:
            cycle += 1

            try:
                # Lecture des valeurs
                values = await self.read_all_values()
                mode = values.get("mode", "Unknown")
                setpoint = values.get("setpoint", 0.0) or 0.0
                pv = values.get("process_value", 0.0) or 0.0
                error = values.get("error", 0.0) or 0.0
                output = values.get("output", 0.0) or 0.0

                # Affichage état
                print(f"\n[Cycle {cycle}] État Contrôleur:")
                print(f"  Mode: {mode}")
                print(f"  Consigne (SP): {setpoint:.2f}")
                print(f"  Valeur Process (PV): {pv:.2f}")
                print(f"  Erreur: {error:.2f}")
                print(f"  Sortie: {output:.2f}")

                # Calcul PID local (pour affichage)
                if mode == "Auto":
                    pid_output = self.calculate_pid(setpoint, pv)
                    print(f"  PID calculé: {pid_output:.2f}")

                # Barre de progression
                bar_width = 40
                pv_normalized = max(0, min(100, pv))
                sp_normalized = max(0, min(100, setpoint))
                pv_pos = int(pv_normalized / 100 * bar_width)
                sp_pos = int(sp_normalized / 100 * bar_width)

                bar = ["-"] * bar_width
                if sp_pos < bar_width:
                    bar[sp_pos] = "|"
                if pv_pos < bar_width:
                    bar[pv_pos] = "*"
                print(f"  [{''.join(bar)}] (* = PV, | = SP)")

            except Exception as e:
                logger.error(f"[{self.name}] Error in control loop: {e}")

            await asyncio.sleep(2)

    def stop(self):
        self.running = False


async def main():
    controleur = SimulateurControleur()

    print("=" * 60)
    print("Simulateur Contrôleur - Client OPC UA")
    print("=" * 60)

    try:
        if not await controleur.connect_with_retry():
            print("❌ Impossible de se connecter au serveur OPC UA")
            return

        # Start health check
        health_task = asyncio.create_task(controleur.maintain_connection())

        print("\n✓ Contrôleur connecté et prêt")
        print("Appuyez sur Ctrl+C pour arrêter")
        print("=" * 60)

        await controleur.run_control_loop()

    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt du Contrôleur par l'utilisateur")
        controleur.stop()
    except Exception as e:
        logger.error(f"Erreur: {e}")
    finally:
        await controleur.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Contrôleur arrêté")
