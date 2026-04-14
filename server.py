import socket
import json
import time
import sys

try:
    import nxbt
except ImportError:
    print("Error: nxbt is not installed. This script MUST run on Linux.")
    print("Install it with: sudo pip3 install nxbt")
    sys.exit(1)

# Configuration
# Listen on all interfaces
BIND_IP = "0.0.0.1"
# Use 0.0.0.0 to listen on all interfaces
BIND_IP = "0.0.0.0"
BIND_PORT = 5005

def main():
    print("Starting Nintendo Switch Bluetooth Emulator Server...")

    # Initialize nxbt
    nx = nxbt.Nxbt()

    # Create a Switch Pro Controller
    print("Creating emulated Pro Controller...")
    controller_index = nx.create_controller(
        nxbt.PRO_CONTROLLER,
        reconnect_address=nx.get_switch_addresses()
    )

    print("Waiting for connection to Nintendo Switch. Go to 'Controllers' -> 'Change Grip/Order' on your Switch.")
    nx.wait_for_connection(controller_index)
    print("Connected to Switch!")

    # Setup UDP Socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((BIND_IP, BIND_PORT))

    print(f"Listening for Gamepad Client on UDP port {BIND_PORT}...")

    try:
        while True:
            # Receive data from client
            data, addr = sock.recvfrom(1024) # buffer size is 1024 bytes

            try:
                packet = json.loads(data.decode('utf-8'))

                # nxbt expects an input dictionary. We've formatted it correctly on the client side.
                # However, we need to map our booleans and ints to what nxbt's set_controller_input expects.
                # nxbt packet structure is very similar to what we built:
                nx.set_controller_input(controller_index, packet)

            except json.JSONDecodeError:
                print("Received malformed packet.")
            except Exception as e:
                # Log other errors but keep loop running
                print(f"Error applying inputs: {e}")

    except KeyboardInterrupt:
        print("\nExiting...")
    finally:
        print("Cleaning up emulated controller...")
        # Note: clean up might take a second.
        try:
            nx.remove_controller(controller_index)
        except:
            pass
        sock.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        BIND_PORT = int(sys.argv[1])
        print(f"Set Server PORT to {BIND_PORT} from command line.")
    main()
