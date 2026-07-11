import time
import logging
from pymavlink import mavutil

logger = logging.getLogger("ROV_System.Control")

class ROVController:
    """Manages mode switching, arming safety registers, and kinetic thruster mappings."""
    
    def __init__(self, connection_instance):
        self.connection = connection_instance
        self.master = connection_instance.get_master()
        self.is_armed = False

    def set_flight_mode(self, mode: str = "MANUAL") -> None:
        """Changes the vehicle navigation custom flight mode state."""
        if mode not in self.master.mode_mapping():
            logger.warning(f"Rejected flight mode swap command: '{mode}' is invalid for this vehicle frame.")
            return

        mode_id = self.master.mode_mapping()[mode]
        self.master.mav.set_mode_send(
            self.connection.target_system,
            mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
            mode_id
        )
        logger.info(f"Flight mode switch command issued -> {mode}")

    def set_arming_state(self, arm_vehicle: bool) -> None:
        """Toggles the safety state registers to power up or kill thruster operations."""
        state_value = 1 if arm_vehicle else 0
        state_string = "ARM" if arm_vehicle else "DISARM"
        
        logger.info(f"Issuing safety register command: {state_string}")
        self.master.mav.command_long_send(
            self.connection.target_system,
            self.connection.target_component,
            mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM,
            0,
            state_value,
            0, 0, 0, 0, 0, 0
        )
        time.sleep(2 if arm_vehicle else 1)
        self.is_armed = arm_vehicle
        logger.info(f"Vehicle telemetry safety flag confirmations changed: Armed = {self.is_armed}")

    def send_manual_thruster_inputs(self, x: int, y: int, z: int, r: int, buttons: int = 0) -> None:
        """Streams raw normalized spatial vectors [-1000 to 1000] to the actuator matrix."""
        self.master.mav.manual_control_send(
            self.connection.target_system,
            x, y, z, r, buttons
        )
