"""
Centralized configuration management for OPC UA simulation system
Loads configuration from environment variables and .env file
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Optional, Any
from dataclasses import dataclass, field

try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings

# Load .env file if it exists
from dotenv import load_dotenv

env_file = Path(__file__).parent / ".env"
if env_file.exists():
    load_dotenv(env_file)


@dataclass
class OPCUAServerConfig:
    """OPC UA Server Configuration"""

    url: str = os.getenv("OPC_SERVER_URL", "opc.tcp://localhost:4840/freeopcua/server/")
    host: str = os.getenv("OPC_SERVER_HOST", "0.0.0.0")
    port: int = int(os.getenv("OPC_SERVER_PORT", 4840))
    namespace_prefix: str = os.getenv("OPC_NAMESPACE_PREFIX", "urn:simulation")
    security_policy: str = os.getenv("OPC_SECURITY_POLICY", "NoSecurity")
    session_timeout: int = int(os.getenv("OPC_SESSION_TIMEOUT", 30000))


@dataclass
class ClientConfig:
    """Client Configuration"""

    max_retries: int = int(os.getenv("CLIENT_MAX_RETRIES", 5))
    retry_delay: float = float(os.getenv("CLIENT_RETRY_DELAY", 2.0))
    max_retry_delay: float = float(os.getenv("CLIENT_MAX_RETRY_DELAY", 30.0))
    timeout: int = int(os.getenv("CLIENT_TIMEOUT", 15))
    health_check_interval: int = int(os.getenv("CLIENT_HEALTH_CHECK_INTERVAL", 30))


@dataclass
class HistorianConfig:
    """Historian Configuration"""

    db_path: str = os.getenv("HISTORIAN_DB_PATH", "./historian.db")
    collection_interval: int = int(os.getenv("HISTORIAN_COLLECTION_INTERVAL", 1))
    batch_size: int = int(os.getenv("HISTORIAN_BATCH_SIZE", 100))
    retention_days: int = int(os.getenv("HISTORIAN_RETENTION_DAYS", 90))


@dataclass
class WebConfig:
    """Web API Configuration"""

    host: str = os.getenv("WEB_HOST", "0.0.0.0")
    port: int = int(os.getenv("WEB_API_PORT", 8001))
    cors_origins: List[str] = field(
        default_factory=lambda: json.loads(
            os.getenv("WEB_CORS_ALLOWED_ORIGINS", '["http://localhost:3000"]')
        )
    )
    title: str = os.getenv("WEB_API_TITLE", "OPC UA Simulation Server")
    version: str = os.getenv("WEB_API_VERSION", "1.0.0")
    debug: bool = os.getenv("WEB_API_DEBUG", "False").lower() == "true"


@dataclass
class LoggingConfig:
    """Logging Configuration"""

    level: str = os.getenv("LOG_LEVEL", "INFO")
    format: str = os.getenv(
        "LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_path: str = os.getenv("LOG_FILE_PATH", "./logs/simulation.log")
    max_bytes: int = int(os.getenv("LOG_MAX_BYTES", 10485760))  # 10MB
    backup_count: int = int(os.getenv("LOG_BACKUP_COUNT", 5))
    to_file: bool = os.getenv("LOG_TO_FILE", "True").lower() == "true"
    to_console: bool = os.getenv("LOG_TO_CONSOLE", "True").lower() == "true"


@dataclass
class SimulationConfig:
    """Simulation Parameters"""

    plc_cycle_time: float = float(os.getenv("SIM_PLC_CYCLE_TIME", 2.0))
    controller_cycle_time: float = float(os.getenv("SIM_CONTROLLER_CYCLE_TIME", 2.0))
    cnc_cycle_time: float = float(os.getenv("SIM_CNC_CYCLE_TIME", 1.0))
    iiot_cycle_time: float = float(os.getenv("SIM_IIOT_CYCLE_TIME", 2.0))

    # PID Parameters
    pid_kp: float = float(os.getenv("SIM_PID_KP", 1.0))
    pid_ki: float = float(os.getenv("SIM_PID_KI", 0.1))
    pid_kd: float = float(os.getenv("SIM_PID_KD", 0.05))


@dataclass
class FeatureFlags:
    """Feature Flags"""

    historian_enabled: bool = os.getenv("FEATURE_HISTORIAN_ENABLED", "True").lower() == "true"
    web_dashboards_enabled: bool = (
        os.getenv("FEATURE_WEB_DASHBOARDS_ENABLED", "True").lower() == "true"
    )
    alarms_enabled: bool = os.getenv("FEATURE_ALARMS_ENABLED", "True").lower() == "true"
    trending_enabled: bool = os.getenv("FEATURE_TRENDING_ENABLED", "True").lower() == "true"


@dataclass
class AppConfig:
    """Main Application Configuration"""

    environment: str = os.getenv("ENVIRONMENT", "development")
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    testing: bool = os.getenv("TESTING", "False").lower() == "true"

    # Sub-configurations
    server: OPCUAServerConfig = field(default_factory=OPCUAServerConfig)
    client: ClientConfig = field(default_factory=ClientConfig)
    historian: HistorianConfig = field(default_factory=HistorianConfig)
    web: WebConfig = field(default_factory=WebConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    simulation: SimulationConfig = field(default_factory=SimulationConfig)
    features: FeatureFlags = field(default_factory=FeatureFlags)

    def __post_init__(self):
        """Initialize logging based on configuration"""
        self._setup_logging()

    def _setup_logging(self):
        """Configure logging system"""
        # Ensure log directory exists
        log_dir = Path(self.logging.file_path).parent
        log_dir.mkdir(parents=True, exist_ok=True)

        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(getattr(logging, self.logging.level))

        # Console handler
        if self.logging.to_console:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(logging.Formatter(self.logging.format))
            logger.addHandler(console_handler)

        # File handler
        if self.logging.to_file:
            from logging.handlers import RotatingFileHandler

            file_handler = RotatingFileHandler(
                self.logging.file_path,
                maxBytes=self.logging.max_bytes,
                backupCount=self.logging.backup_count,
            )
            file_handler.setFormatter(logging.Formatter(self.logging.format))
            logger.addHandler(file_handler)

    def to_dict(self) -> dict:
        """Convert configuration to dictionary"""
        return {
            "environment": self.environment,
            "debug": self.debug,
            "testing": self.testing,
            "server": vars(self.server),
            "client": vars(self.client),
            "historian": vars(self.historian),
            "web": {
                "host": self.web.host,
                "port": self.web.port,
                "title": self.web.title,
                "version": self.web.version,
            },
            "logging": {
                "level": self.logging.level,
                "to_file": self.logging.to_file,
                "to_console": self.logging.to_console,
            },
            "features": vars(self.features),
        }

    def validate(self) -> None:
        """Validate configuration"""
        assert self.environment in ["development", "staging", "production"], \
            "Environment must be: development, staging, or production"

        assert 0 <= self.client.max_retries <= 100, \
            "max_retries must be between 0 and 100"

        assert 0 < self.historian.collection_interval <= 60, \
            "collection_interval must be between 1 and 60 seconds"

        assert 1024 <= self.client.timeout <= 300, \
            "timeout must be between 1024ms and 300s"

        assert 0 < self.web.port <= 65535, \
            "port must be between 1 and 65535"

        logging.info("✓ Configuration validated successfully")


# Global configuration instance
config = AppConfig()
config.validate()

# Convenience access
server_config = config.server
client_config = config.client
historian_config = config.historian
web_config = config.web
logging_config = config.logging
simulation_config = config.simulation
features = config.features


if __name__ == "__main__":
    # Display current configuration
    import json

    print("=" * 60)
    print("OPC UA Simulation System Configuration")
    print("=" * 60)
    print(json.dumps(config.to_dict(), indent=2))
