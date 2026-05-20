"""
Client OPC UA - Simulateur Capteurs IIoT
Simule des capteurs industriels IoT avec:
- Température
- Humidité
- Pression
- Vibration
- Consommation énergétique
- Gestion automatique des reconnexions
"""

import asyncio
import logging
from datetime import datetime
from resilient_client import ResilientOPCUAClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class SimulateurIIoT(ResilientOPCUAClient):
    def __init__(self, server_url="opc.tcp://localhost:4840/freeopcua/server/"):
        super().__init__(
            server_url=server_url,
            namespace_uri="urn:simulation:iiot",
            max_retries=5,
        )

        # Seuils d'alarme
        self.alarms = {
            "temperature": {"low": 15, "high": 35, "critical": 45},
            "humidity": {"low": 20, "high": 80, "critical": 90},
            "pressure": {"low": 980, "high": 1050, "critical": 1080},
            "vibration": {"low": 0, "high": 2.0, "critical": 3.5},
        }

        # Historique pour tendances
        self.history = {
            "temperature": [],
            "humidity": [],
            "pressure": [],
            "vibration": [],
            "energy": []
        }
        self.history_max_size = 20

    @property
    def name(self) -> str:
        return "IIoT"

    async def _initialize_nodes(self):
        """Récupération des nodes IIoT"""
        root = self.client.nodes.objects
        iiot_folder = await root.get_child([f"{self.namespace_idx}:CapteurIIoT"])

        self.nodes["temperature"] = await iiot_folder.get_child([f"{self.namespace_idx}:Temperature"])
        self.nodes["humidity"] = await iiot_folder.get_child([f"{self.namespace_idx}:Humidity"])
        self.nodes["pressure"] = await iiot_folder.get_child([f"{self.namespace_idx}:Pressure"])
        self.nodes["vibration"] = await iiot_folder.get_child([f"{self.namespace_idx}:Vibration"])
        self.nodes["energy"] = await iiot_folder.get_child([f"{self.namespace_idx}:EnergyConsumption"])
        self.nodes["timestamp"] = await iiot_folder.get_child([f"{self.namespace_idx}:LastUpdate"])
        logger.info(f"[{self.name}] Nodes initialized successfully")

    async def read_all_values(self):
        """Lecture de toutes les valeurs des capteurs"""
        values = {}
        for name in self.nodes.keys():
            values[name] = await self.safe_read_value(name)
        return values

    def check_alarm(self, sensor: str, value: float) -> str:
        """Vérification des seuils d'alarme"""
        if sensor not in self.alarms:
            return "OK"

        thresholds = self.alarms[sensor]
        if value >= thresholds["critical"] or value <= thresholds["low"] - 10:
            return "CRITICAL"
        elif value >= thresholds["high"] or value <= thresholds["low"]:
            return "WARNING"
        return "OK"

    def get_alarm_symbol(self, status: str) -> str:
        """Symbole d'alarme"""
        symbols = {
            "OK": "✓",
            "WARNING": "⚠",
            "CRITICAL": "✗"
        }
        return symbols.get(status, "?")

    def add_to_history(self, sensor: str, value: float):
        """Ajout à l'historique"""
        if sensor in self.history:
            self.history[sensor].append(value)
            if len(self.history[sensor]) > self.history_max_size:
                self.history[sensor].pop(0)

    def draw_sparkline(self, sensor: str, width: int = 20) -> str:
        """Génère un mini-graphique de tendance"""
        data = self.history.get(sensor, [])
        if len(data) < 2:
            return "-" * width

        min_val = min(data)
        max_val = max(data)
        range_val = max_val - min_val if max_val != min_val else 1

        chars = " ▁▂▃▄▅▆▇█"
        line = ""

        # Échantillonnage si nécessaire
        step = max(1, len(data) // width)
        sampled = data[::step][-width:]

        for val in sampled:
            normalized = (val - min_val) / range_val
            idx = int(normalized * (len(chars) - 1))
            line += chars[idx]

        return line.ljust(width)

    def draw_gauge(self, value: float, min_val: float, max_val: float, width: int = 20) -> str:
        """Dessine une jauge horizontale"""
        normalized = (value - min_val) / (max_val - min_val)
        normalized = max(0, min(1, normalized))
        filled = int(normalized * width)
        return "█" * filled + "░" * (width - filled)

    async def run_monitoring(self):
        """Boucle de surveillance IIoT"""
        self.running = True
        cycle = 0

        while self.running:
            cycle += 1

            try:
                # Lecture des valeurs
                values = await self.read_all_values()

                # Mise à jour historique
                for sensor in ["temperature", "humidity", "pressure", "vibration", "energy"]:
                    val = values.get(sensor)
                    if val is not None:
                        self.add_to_history(sensor, val)

                # Vérification alarmes
                temp_status = self.check_alarm("temperature", values.get("temperature", 0))
                humid_status = self.check_alarm("humidity", values.get("humidity", 0))
                press_status = self.check_alarm("pressure", values.get("pressure", 0))
                vibr_status = self.check_alarm("vibration", values.get("vibration", 0))

                # Affichage état
                print("\n" + "=" * 60)
                print(f"[Cycle {cycle}] État Capteurs IIoT - {datetime.now().strftime('%H:%M:%S')}")
                print("=" * 60)

                print(f"\n📊 Température: {values.get('temperature', 0):.1f}°C {self.get_alarm_symbol(temp_status)} {temp_status}")
                print(f"   {self.draw_gauge(values.get('temperature', 0), 10, 50, 30)}")
                print(f"   Tendance: {self.draw_sparkline('temperature')}")

                print(f"\n💧 Humidité: {values.get('humidity', 0):.1f}% {self.get_alarm_symbol(humid_status)} {humid_status}")
                print(f"   {self.draw_gauge(values.get('humidity', 0), 0, 100, 30)}")
                print(f"   Tendance: {self.draw_sparkline('humidity')}")

                print(f"\n⚖️  Pression: {values.get('pressure', 0):.1f} hPa {self.get_alarm_symbol(press_status)} {press_status}")
                print(f"   {self.draw_gauge(values.get('pressure', 0), 950, 1100, 30)}")
                print(f"   Tendance: {self.draw_sparkline('pressure')}")

                print(f"\n📈 Vibration: {values.get('vibration', 0):.2f} mm/s {self.get_alarm_symbol(vibr_status)} {vibr_status}")
                print(f"   {self.draw_gauge(values.get('vibration', 0), 0, 5, 30)}")
                print(f"   Tendance: {self.draw_sparkline('vibration')}")

                print(f"\n⚡ Consommation: {values.get('energy', 0):.1f} kWh")
                print(f"   Tendance: {self.draw_sparkline('energy')}")

                print(f"\n🕐 Dernière mise à jour: {values.get('timestamp', 'N/A')}")

            except Exception as e:
                logger.error(f"[{self.name}] Error in monitoring loop: {e}")

            await asyncio.sleep(2)

    def stop(self):
        self.running = False


async def main():
    iiot = SimulateurIIoT()

    print("=" * 60)
    print("Simulateur Capteurs IIoT - Client OPC UA")
    print("=" * 60)

    try:
        if not await iiot.connect_with_retry():
            print("❌ Impossible de se connecter au serveur OPC UA")
            return

        # Start health check
        health_task = asyncio.create_task(iiot.maintain_connection())

        print("\n✓ Capteurs IIoT connectés et prêts")
        print("Appuyez sur Ctrl+C pour arrêter")
        print("=" * 60)

        await iiot.run_monitoring()

    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt des capteurs IIoT par l'utilisateur")
        iiot.stop()
    except Exception as e:
        logger.error(f"Erreur: {e}")
    finally:
        await iiot.disconnect()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Capteurs IIoT arrêtés")
