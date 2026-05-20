"""
State persistence module for OPC UA simulators
Provides save/load functionality for simulator state to survive restarts
"""

import json
import pickle
import logging
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime
from dataclasses import asdict, dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class SimulatorState:
    """Base class for simulator state"""

    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0"
    component_name: str = "unknown"
    data: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2, default=str)

    @classmethod
    def from_json(cls, json_str: str) -> "SimulatorState":
        """Create from JSON string"""
        data = json.loads(json_str)
        return cls(**data)


@dataclass
class PLCState(SimulatorState):
    """PLC Simulator State"""

    component_name: str = "PLC"
    data: Dict[str, Any] = field(
        default_factory=lambda: {
            "input_1": False,
            "input_2": False,
            "output_1": False,
            "output_2": False,
            "cycle_count": 0,
            "status": "IDLE",
        }
    )


@dataclass
class ControllerState(SimulatorState):
    """Controller Simulator State"""

    component_name: str = "Controller"
    data: Dict[str, Any] = field(
        default_factory=lambda: {
            "mode": "Auto",
            "setpoint": 0.0,
            "process_value": 0.0,
            "output": 0.0,
            "integral": 0.0,
            "last_error": 0.0,
        }
    )


@dataclass
class CNCState(SimulatorState):
    """CNC Simulator State"""

    component_name: str = "CNC"
    data: Dict[str, Any] = field(
        default_factory=lambda: {
            "state": "Idle",
            "current_program": "None",
            "x_position": 0.0,
            "y_position": 0.0,
            "z_position": 0.0,
            "spindle_speed": 0,
            "feed_rate": 0,
            "tool_number": 0,
        }
    )


@dataclass
class IIoTState(SimulatorState):
    """IIoT Simulator State"""

    component_name: str = "IIoT"
    data: Dict[str, Any] = field(
        default_factory=lambda: {
            "temperature": 25.0,
            "humidity": 50.0,
            "pressure": 1013.25,
            "vibration": 0.0,
            "energy_consumption": 0.0,
            "last_update": None,
        }
    )


class StatePersistence:
    """Manages saving and loading of simulator state"""

    def __init__(self, state_dir: str = "./state", use_json: bool = True):
        """
        Initialize state persistence
        
        Args:
            state_dir: Directory to store state files
            use_json: Use JSON format (else pickle)
        """
        self.state_dir = Path(state_dir)
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self.use_json = use_json
        logger.info(f"State persistence initialized at {self.state_dir}")

    def save_state(self, state: SimulatorState) -> bool:
        """
        Save simulator state to file
        
        Args:
            state: SimulatorState object to save
        
        Returns:
            True if successful, False otherwise
        """
        try:
            filename = f"{state.component_name.lower()}_state"
            filepath = self.state_dir / f"{filename}.json" if self.use_json else filename + ".pkl"

            if self.use_json:
                with open(filepath, "w") as f:
                    f.write(state.to_json())
            else:
                with open(filepath, "wb") as f:
                    pickle.dump(state, f)

            logger.info(f"State saved: {filepath}")
            return True

        except Exception as e:
            logger.error(f"Failed to save state for {state.component_name}: {e}")
            return False

    def load_state(self, component_name: str, state_class: type) -> Optional[SimulatorState]:
        """
        Load simulator state from file
        
        Args:
            component_name: Name of component (e.g., "PLC", "Controller")
            state_class: SimulatorState subclass to deserialize into
        
        Returns:
            SimulatorState object or None if not found/error
        """
        try:
            filename = f"{component_name.lower()}_state"
            filepath = self.state_dir / f"{filename}.json" if self.use_json else filename + ".pkl"

            if not filepath.exists():
                logger.warning(f"No saved state found for {component_name}")
                return None

            if self.use_json:
                with open(filepath, "r") as f:
                    state = state_class.from_json(f.read())
            else:
                with open(filepath, "rb") as f:
                    state = pickle.load(f)

            logger.info(f"State loaded: {filepath}")
            return state

        except Exception as e:
            logger.error(f"Failed to load state for {component_name}: {e}")
            return None

    def save_all_states(self, states: Dict[str, SimulatorState]) -> bool:
        """Save multiple simulator states"""
        results = [self.save_state(state) for state in states.values()]
        return all(results)

    def load_all_states(self) -> Dict[str, SimulatorState]:
        """Load all available simulator states"""
        states = {}
        
        state_classes = {
            "PLC": PLCState,
            "Controller": ControllerState,
            "CNC": CNCState,
            "IIoT": IIoTState,
        }

        for name, state_class in state_classes.items():
            state = self.load_state(name, state_class)
            if state:
                states[name] = state

        logger.info(f"Loaded {len(states)} saved states")
        return states

    def clear_state(self, component_name: str) -> bool:
        """Clear saved state for a component"""
        try:
            filename = f"{component_name.lower()}_state"
            filepath = self.state_dir / f"{filename}.json" if self.use_json else filename + ".pkl"

            if filepath.exists():
                filepath.unlink()
                logger.info(f"State cleared: {filepath}")
                return True
            
            return False

        except Exception as e:
            logger.error(f"Failed to clear state for {component_name}: {e}")
            return False

    def clear_all_states(self) -> bool:
        """Clear all saved states"""
        try:
            for filepath in self.state_dir.glob("*.json" if self.use_json else "*.pkl"):
                filepath.unlink()
            
            logger.info("All saved states cleared")
            return True

        except Exception as e:
            logger.error(f"Failed to clear all states: {e}")
            return False

    def get_state_info(self) -> Dict[str, Any]:
        """Get information about saved states"""
        info = {
            "state_dir": str(self.state_dir),
            "format": "json" if self.use_json else "pickle",
            "states": [],
        }

        for filepath in self.state_dir.glob("*_state.*"):
            try:
                stat = filepath.stat()
                info["states"].append({
                    "file": filepath.name,
                    "size_bytes": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                })
            except Exception as e:
                logger.error(f"Error reading state file info: {e}")

        return info


# Global persistence instance
persistence = StatePersistence(state_dir="./state", use_json=True)


async def save_simulator_state_on_shutdown(states: Dict[str, SimulatorState]):
    """Save all simulator states before shutdown"""
    logger.info("Saving simulator states...")
    success = persistence.save_all_states(states)
    if success:
        logger.info("✓ All simulator states saved successfully")
    else:
        logger.error("✗ Some simulator states failed to save")


async def restore_simulator_state_on_startup() -> Dict[str, SimulatorState]:
    """Restore simulator states on startup"""
    logger.info("Restoring simulator states...")
    states = persistence.load_all_states()
    if states:
        logger.info(f"✓ Restored {len(states)} simulator states")
    else:
        logger.info("No previous states found, starting with defaults")
    return states


if __name__ == "__main__":
    # Test state persistence
    import asyncio

    # Create test states
    plc_state = PLCState(data={"cycle_count": 42, "output_1": True})
    controller_state = ControllerState(data={"setpoint": 50.0, "process_value": 48.5})

    # Save states
    persistence.save_state(plc_state)
    persistence.save_state(controller_state)

    # Load states
    loaded_plc = persistence.load_state("PLC", PLCState)
    if loaded_plc:
        print(f"Loaded PLC state: {loaded_plc.to_dict()}")

    # Get state info
    info = persistence.get_state_info()
    print(f"State info: {json.dumps(info, indent=2)}")

    # Clear states
    persistence.clear_all_states()
