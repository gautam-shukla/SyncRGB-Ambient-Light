# SyncRGB Ambient Light

SyncRGB is a real-time screen color synchronization system that turns your phone into an ambient light source for your laptop or PC screen. It captures the average color of your screen and streams it to a connected device via a local web server.

## Features

- **Real-time Screen Capture**: High-performance capture using DXCam (Windows) and Grim (Linux Wayland/Hyprland) at up to 60 FPS.
- **Low Latency**: Optimized SSE stream to ensure lighting syncs in real-time with movies or games.
- **Wireless Display**: Connect any device with a web browser (phone, tablet) to use as an ambient light.
- **Smart Color Averaging**: Calculates dominant colors with brightness and saturation boosting for vivid lighting effects.
- **Cross-Platform**: Full support for both Windows and Linux (Wayland / X11).

## Prerequisites

- **Python 3.x**
- **Windows** (DXCam support) OR **Linux** (Wayland with `grim`, or X11)
- Devices connected to the same Wi-Fi/LAN network (or via USB tethering).

## Installation

### Linux
```bash
git clone https://github.com/shantoshdurai/SyncRGB-Ambient-Light.git
cd SyncRGB-Ambient-Light
./setup.sh
```

### Windows
1. Clone this repository or download the files.
2. Install the required dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

## Usage

### Linux
1. **Start the Server**:
   ```bash
   ./start_server.sh
   ```
   *(Or run directly: `.venv/bin/python server_fast.py`)*

2. **Connect Your Phone**:
   - The server terminal will display your reachable IP addresses (e.g., `http://10.79.162.155:5000`).
   - Open this URL in Chrome/Safari on your phone.
   - Tap **"Start Sync (Full Screen)"**.
   - Place the phone behind your monitor or laptop screen.

### Windows
1. **Start the Server**:
   Double-click `start_server.bat` (or run `python server_fast.py`).
2. **Connect Your Phone**:
   - Open the displayed IP URL on your mobile browser.
   - Tap full screen and enjoy.

## Troubleshooting

- **Firewall Issues**:
  - **Linux**: If your phone cannot connect, run `./fix_firewall.sh` to allow port 5000 (`sudo ufw allow 5000/tcp`).
  - **Windows**: Run `fix_firewall.bat` as Administrator.
- **Screen Capture Backend**:
  - `server_fast.py`: DXCam on Windows, Grim on Linux Wayland (recommended, 60 FPS).
  - `server.py`: Standard 15 FPS mode (MSS / Grim fallback).

## Project Structure

- `server_fast.py`: Optimized 60 FPS server (DXCam on Windows / Grim on Wayland).
- `server.py`: Standard 15 FPS server.
- `setup.sh`: Automated Linux venv and dependency installer.
- `start_server.sh`: Linux launcher script.
- `fix_firewall.sh`: Linux firewall helper (UFW / firewalld / iptables).
- `start_server.bat`: Windows launcher script.
- `fix_firewall.bat`: Windows Defender Firewall helper.
- `templates/index.html`: Web interface for the client device.
