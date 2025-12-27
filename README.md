# SyncRGB Ambient Light

SyncRGB is a real-time screen color synchronization system that turns your phone into an ambient light source for your laptop or PC screen. It captures the average color of your screen and streams it to a connected device via a local web server.

## Features

- **Real-time Screen Capture**: Uses high-performance screen capture (DXCam) to analyze screen content.
- **Low Latency**: Optimized for speed to ensure lighting syncs perfectly with movies or games.
- **Wireless Display**: Connect any device with a web browser (phone, tablet) to use as an ambient light.
- **Smart Color Averaging**: Calculates dominant colors with brightness and saturation boosting for vivid lighting effects.

## Prerequisites

- **Python 3.x**
- **Windows** (for DXCam support)
- Devices connected to the same Wi-Fi/LAN network (or via USB tethering).

## Installation

1.  Clone this repository or download the files.
2.  Install the required dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Start the Server**:
    Double-click `start_server.bat`
    *OR*
    Run in terminal:
    ```bash
    python server_fast.py
    ```

2.  **Connect Your Device**:
    - The server console will display your local IP address (e.g., `http://192.168.1.5:5000`).
    - Open this URL in the web browser on your phone.
    - Tap the screen to go full-screen.
    - Place the phone behind your monitor/laptop for the ambient light effect.

## Troubleshooting

-   **Firewall Issues**: If your phone cannot connect, run `fix_firewall.bat` as Administrator to allow connections on port 5000.
-   **Performance**: `server_fast.py` uses DXCam for maximum performance. If you encounter issues, you can try the fallback `server.py` which uses `mss`.

## Project Structure

-   `server_fast.py`: Optimized server using DXCam (Recommended).
-   `server.py`: Standard server using MSS (Fallback).
-   `templates/index.html`: Web interface for the client device.
-   `start_server.bat`: Quick execution script.
-   `fix_firewall.bat`: Helper to open port 5000.

