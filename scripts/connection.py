import logging
from pymavlink import mavutil

logger = logging.getLogger("ROV_System.Connection")

class ROVConnection:
    """Handles the low-level MAVLink socket initialization and heartbeat verification."""
    
    # The connection string is now a default parameter directly inside the constructor!
    def __init__(self, connection_string: str = "udpin:127.0.0.1:14551"):
        self.connection_string = connection_string
        self.master = None
        self.target_system = None
        self.target_component = None

    def establish_link(self, timeout: int = 10) -> bool:
        """Initializes the MAVLink link and waits for the vehicle heartbeat."""
        logger.info(f"Initializing MAVLink connection on string: {self.connection_string}")
        try:
            self.master = mavutil.mavlink_connection(self.connection_string, source_system=255)
            logger.info("Awaiting initial vehicle heartbeat packet...")
            
            msg = self.master.wait_heartbeat(timeout=timeout)
            if msg is None:
                logger.error(f"Connection timeout: No heartbeat detected within {timeout} seconds.")
                return False
                
            self.target_system = msg.get_srcSystem()
            self.target_component = msg.get_srcComponent()
            
            # Link properties updated dynamically on the master connection object
            self.master.target_system = self.target_system
            self.master.target_component = self.target_component
            
            logger.info(f"Link established successfully. System ID: {self.target_system} | Component ID: {self.target_component}")
            return True
            
        except Exception as e:
            logger.critical(f"Unexpected structural failure during link establishment: {str(e)}")
            return False

    def get_master(self):
        """Returns the active MAVLink connection instance."""
        return self.master