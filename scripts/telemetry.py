import logging
import math
from pymavlink import mavutil

logger = logging.getLogger("ROV_System.Telemetry")

class ROVTelemetry:
    """Manages non-blocking telemetry collection and tracks live ROV sensor data."""
    
    def __init__(self, connection_instance):
        self.master = connection_instance.get_master()
        self.depth = 0.0
        self.heading = 0.0
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

    def update_sensors(self) -> None:
        """Polls the incoming MAVLink cache buffers to update internal ROV states."""
        # 1. Read Attitude (Roll, Pitch, Yaw)
        attitude_msg = self.master.recv_match(type="ATTITUDE", blocking=False)
        if attitude_msg:
            self.roll = math.degrees(attitude_msg.roll)
            self.pitch = math.degrees(attitude_msg.pitch)
            self.yaw = math.degrees(attitude_msg.yaw)

        # 2. Read HUD Data (Depth and Compass Heading)
        hud_msg = self.master.recv_match(type="VFR_HUD", blocking=False)
        if hud_msg:
            self.depth = hud_msg.alt  # Negative values represent depth underwater in ArduSub
            self.heading = hud_msg.heading

    def get_telemetry_summary(self) -> str:
        """Formats the current sensor states into a clean status dashboard string."""
        return (f"ROV State | Depth: {self.depth:.2f}m | Heading: {self.heading:.1f}° | "
                f"Roll: {self.roll:.1f}° | Pitch: {self.pitch:.1f}°")