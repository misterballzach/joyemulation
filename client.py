import pygame
import socket
import json
import time
import sys

# Configuration
# The IP address of the server (Host App). Update this to the host's actual IP.
SERVER_IP = "127.0.0.1"
SERVER_PORT = 5005

def init_joystick():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("No joystick/gamepad detected. Please connect one and try again.")
        sys.exit(1)

    joystick = pygame.joystick.Joystick(0)
    joystick.init()
    print(f"Connected to: {joystick.get_name()}")
    return joystick

def build_switch_packet(joystick):
    """
    Maps standard PC gamepad inputs to the layout expected by nxbt.
    The layout expected by nxbt for a Pro Controller matches standard switch layout:
    A, B, X, Y, L, R, ZL, ZR, PLUS, MINUS, HOME, CAPTURE, DPAD_UP, DPAD_DOWN, DPAD_LEFT, DPAD_RIGHT
    LS_X, LS_Y, RS_X, RS_Y
    """
    # Note: Button mapping heavily depends on the specific gamepad connected to the PC (Xbox vs PS vs Generic).
    # This is a generic standard Xbox-like mapping for pygame.

    # Pygame button indices (standard XInput mapping):
    # 0: A (Switch B)
    # 1: B (Switch A)
    # 2: X (Switch Y)
    # 3: Y (Switch X)
    # 4: L
    # 5: R
    # 6: BACK/SELECT (Switch MINUS)
    # 7: START (Switch PLUS)
    # 8: L3 (Left Stick Click)
    # 9: R3 (Right Stick Click)
    # 10: Guide/Xbox Button (Switch HOME)

    # Axes:
    # 0: Left Stick X (-1 to 1)
    # 1: Left Stick Y (-1 to 1)
    # 2: Right Stick X (-1 to 1)
    # 3: Right Stick Y (-1 to 1)
    # 4: L2 / ZL (0 to 1, or -1 to 1)
    # 5: R2 / ZR (0 to 1, or -1 to 1)

    # D-Pad (hats):
    # hat 0: (x, y) where x is -1, 0, 1 and y is -1, 0, 1

    buttons = {}

    # Try to safely get button states, fallback to False if index out of bounds
    def get_button(idx):
        if idx < joystick.get_numbuttons():
            return joystick.get_button(idx)
        return False

    def get_axis(idx):
        if idx < joystick.get_numaxes():
            return joystick.get_axis(idx)
        return 0.0

    def get_hat(idx):
        if idx < joystick.get_numhats():
            return joystick.get_hat(idx)
        return (0, 0)

    # Map to Nintendo Switch Layout (Note: A/B and X/Y are physically swapped on Xbox vs Switch)
    # Here we map physical bottom button to Switch B, physical right to Switch A, etc.
    buttons["B"] = get_button(0)
    buttons["A"] = get_button(1)
    buttons["Y"] = get_button(2)
    buttons["X"] = get_button(3)
    buttons["L"] = get_button(4)
    buttons["R"] = get_button(5)
    buttons["ZL"] = get_axis(4) > 0.5 or get_button(6) # sometimes triggers are buttons or axes
    buttons["ZR"] = get_axis(5) > 0.5 or get_button(7)
    buttons["MINUS"] = get_button(6)  # commonly BACK/SELECT
    buttons["PLUS"] = get_button(7)   # commonly START
    buttons["HOME"] = get_button(10)
    buttons["CAPTURE"] = get_button(11) if joystick.get_numbuttons() > 11 else False

    # D-Pad
    hat = get_hat(0)
    buttons["DPAD_LEFT"] = hat[0] == -1
    buttons["DPAD_RIGHT"] = hat[0] == 1
    buttons["DPAD_UP"] = hat[1] == 1
    buttons["DPAD_DOWN"] = hat[1] == -1

    # Analog Sticks
    # nxbt expects values from -100 to 100 for sticks.
    ls_x = get_axis(0)
    ls_y = get_axis(1) * -1 # Pygame Y is inverted compared to what you'd expect on a stick (down is positive)
    rs_x = get_axis(2)
    rs_y = get_axis(3) * -1

    # Add deadzone and convert to percentage (-100 to 100)
    def apply_deadzone_and_scale(val, deadzone=0.1):
        if abs(val) < deadzone:
            return 0
        return int(val * 100)

    buttons["L_STICK"] = {
        "PRESSED": get_button(8),
        "X_VALUE": apply_deadzone_and_scale(ls_x),
        "Y_VALUE": apply_deadzone_and_scale(ls_y)
    }

    buttons["R_STICK"] = {
        "PRESSED": get_button(9),
        "X_VALUE": apply_deadzone_and_scale(rs_x),
        "Y_VALUE": apply_deadzone_and_scale(rs_y)
    }

    return buttons

def main():
    print(f"Starting Gamepad Client...")
    print(f"Will send input data to UDP Server at {SERVER_IP}:{SERVER_PORT}")

    joystick = init_joystick()

    # Setup UDP Socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    clock = pygame.time.Clock()

    print("Sending inputs. Press Ctrl+C to quit.")

    try:
        while True:
            # Pump events to update joystick state
            pygame.event.pump()

            # Read inputs and map them
            packet = build_switch_packet(joystick)

            # Serialize to JSON and send over UDP
            data = json.dumps(packet).encode('utf-8')
            sock.sendto(data, (SERVER_IP, SERVER_PORT))

            # Run at roughly 60 updates per second
            clock.tick(60)

    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        sock.close()
        pygame.quit()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        SERVER_IP = sys.argv[1]
        print(f"Set Server IP to {SERVER_IP} from command line.")
    if len(sys.argv) > 2:
        SERVER_PORT = int(sys.argv[2])
        print(f"Set Server PORT to {SERVER_PORT} from command line.")

    main()
