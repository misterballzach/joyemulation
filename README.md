# Switch Remote Play (Host & Client)

This program enables a user to play long-distance local co-op on a Nintendo Switch. It reads inputs from a connected gamepad on a remote PC, sends them over the internet, and emulates a Nintendo Switch Pro Controller on the host PC over Bluetooth.

## Components

- **`client.py`**: Runs on the remote user's computer. It reads gamepad inputs (Xbox, PS, Generic) and sends them over UDP to the server to minimize latency.
- **`server.py`**: Runs on the host PC physically near the Nintendo Switch. It receives the inputs over UDP and emulates a Nintendo Switch Pro Controller over Bluetooth directly to the Switch console.

## ⚠️ Requirements & Limitations

- **Host PC (Running `server.py`) MUST run Linux**. Emulating a Switch controller over Bluetooth requires advanced MAC spoofing and L2CAP sockets that are strictly not supported by Windows or macOS Bluetooth stacks. A Raspberry Pi running Raspberry Pi OS or a PC running Ubuntu works best.
- **Client PC (Running `client.py`) can run on ANY OS** (Windows, macOS, Linux).
- Port forwarding must be set up on the Host's router to allow incoming UDP packets over the internet.

---

## 🛠️ Setup Instructions

### 1. Host Setup (Near the Switch)

1. Ensure the Host PC is running Linux and has a compatible Bluetooth adapter.
2. Install `nxbt` (the Switch Bluetooth emulation library) and required dependencies.
   ```bash
   sudo pip3 install nxbt
   ```
   *(Note: Depending on your Linux distribution, you might need to install `libdbus-1-dev` and `libdbus-glib-1-dev` first using `apt-get`.)*
3. Run the server script using root privileges (required for Bluetooth stack access):
   ```bash
   sudo python3 server.py
   ```
4. Find the Host PC's public IP address (e.g., using `curl ifconfig.me`) and provide it to the client. Ensure UDP Port `5005` is forwarded on your router to the Host PC.

### 2. Client Setup (Remote Player)

1. Connect your preferred gamepad (Xbox, PlayStation, etc.) via USB or Bluetooth to your PC.
2. Install `pygame` (used to capture the controller input):
   ```bash
   pip3 install pygame
   ```
3. Run the client script, providing the Host's IP address:
   ```bash
   python3 client.py <HOST_IP_ADDRESS>
   ```
   *(Replace `<HOST_IP_ADDRESS>` with the IP given to you by the Host.)*

### 3. Connecting to the Switch

Once both scripts are running:
1. On the physical Nintendo Switch, go to **Controllers** -> **Change Grip/Order**.
2. The emulated controller should connect automatically within a few seconds.

---

## Technical Details

- **Protocol**: UDP. This is used instead of TCP to prevent packet queuing during minor network lag, ensuring the lowest possible input delay.
- **Tick Rate**: The client currently reads and sends inputs at roughly 60Hz.

## Default Key Mapping (Xbox Controller Reference)
- A -> B
- B -> A
- X -> Y
- Y -> X
- BACK -> MINUS
- START -> PLUS
- Right Trigger -> ZR
- Left Trigger -> ZL