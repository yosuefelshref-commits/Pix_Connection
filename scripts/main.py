import sys
import time
import logging
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_PATH = os.path.join(BASE_DIR, "development.log")

# Initialize centralized logging pipeline
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] (%(name)s) : %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, mode="w", delay=False),
        logging.StreamHandler(sys.stdout)                
    ]
)
logger = logging.getLogger("ROV_System.Main")

try:
    import pygame
except ImportError:
    logger.critical("Initialization aborted: Missing third-party dependency 'pygame'.")
    sys.exit(1)

def main():
    logger.info("Initializing ROV Control System Environment Framework...")
    
    pygame.init()
    pygame.joystick.init()

    # -------------------------------------------------------------------------
    # -------------------------------------------------------------------------
    # if pygame.joystick.get_count() == 0:
    #     logger.warning("Hardware abstraction layer notice: No hardware joysticks or gamepads detected.")
    #     logger.info("System loop idling. Connect an external gamepad configuration to authorize thrust loops.")
    #     return

    # joystick = pygame.joystick.Joystick(0)
    # joystick.init()
    # logger.info(f"Peripheral hardware device registered: {joystick.get_name()}")
    # -------------------------------------------------------------------------

    # Instantiate the dynamic network interface
    from connection import ROVConnection
    rov_link = ROVConnection()
    
    if not rov_link.establish_link():
        logger.critical("System initialization sequence failure: Telemetry hardware handshakes timed out.")
        return

    # Pass connection class dependency safely into controller and sensor nodes
    from control import ROVController
    from telemetry import ROVTelemetry
    
    rov_pilot = ROVController(rov_link)
    rov_sensors = ROVTelemetry(rov_link)
    
    rov_pilot.set_flight_mode("MANUAL")
    logger.info("Entering operational control runtime engine. Stream operational. Press Ctrl+C to disconnect.")

    try:
        while True:
            pygame.event.pump()
            
            # -------------------------------------------------------------------------
            # -------------------------------------------------------------------------
            axis_forward_back = 0
            axis_lateral      = 0
            axis_yaw          = 0
            axis_throttle     = 500  
            
            # if joystick.get_button(7):   # START button to arm motors
            #     rov_pilot.set_arming_state(arm_vehicle=True)
            # if joystick.get_button(6):   # SELECT button to safety-kill motors
            #     rov_pilot.set_arming_state(arm_vehicle=False)
            # -------------------------------------------------------------------------

            # Update ROV sensor payloads and output status strings
            rov_sensors.update_sensors()
            print(rov_sensors.get_telemetry_summary(), end="\r")

            # Continuously feed actuator commands to prevent vehicle safe mode drops
            rov_pilot.send_manual_thruster_inputs(
                x=axis_forward_back, 
                y=axis_lateral, 
                z=axis_throttle, 
                r=axis_yaw
            )
            time.sleep(0.1)

    except KeyboardInterrupt:
        logger.info("Hardware execution pause command intercepted via terminal operator request.")
    finally:
        if rov_pilot.is_armed:
            rov_pilot.set_arming_state(arm_vehicle=False)
        pygame.quit()
        logger.info("ROV workspace infrastructure engine shut down cleanly. Session terminated.")

if __name__ == "__main__":
    main()
