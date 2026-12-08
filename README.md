# SyncRGB Ambient Light (ASUS TUF Keyboard + Phone Sync)

Real-time ambient screen lighting for **ASUS TUF** laptops—turns your built-in RGB keyboard (or any phone/tablet browser) into an ambient light that matches both the color and brightness of your screen in real time.

## Supported Laptops
- **ASUS TUF Gaming / Dash series** (F15, F17, A15, A17, etc.)
  - **Windows 10 / 11**: Direct control via ASUS System Control Interface (`\\.\ATKACPI`, `0x00100056` / `0x0010005A`). No Armoury Crate, G-Helper, or Admin rights required.
  - **Linux**: Via `asus-nb-wmi` (`/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode`).
- *Note: ASUS ROG laptops that use USB Aura HID instead of ATKACPI and non-ASUS laptops are not supported in this release.*

## Features
- **Vibrant Accent Mode (Default)**: Picks the dominant colorful accent on screen (ignoring black/white/grey washout), with `--mode average` available as an option.
- **Color + Intensity Aware**: Dark scenes stay dim or fade off; bright scenes and explosions pop at full brightness.
- **Safe for Your Laptop**: Uses volatile EC RAM updates (`0xB3`) instead of writing to BIOS flash (`0xB4`), so high-FPS video sync will not wear out NVRAM.
- **Smooth & Fast**: DXCam desktop duplication on Windows (with automatic MSS fallback) and Grim/MSS on Linux.
- **Multi-Monitor Friendly**: Automatically uses your display if you have one screen, or prompts you to pick which monitor to sync if you have multiple.
- **Hardware Brightness Compatible**: Use `Fn + Up / Down` anytime to scale the overall keyboard brightness on top of the live sync.

## Quick Start (Windows)
1. **Clone & install dependencies**:
   ```cmd
   git clone https://github.com/shantoshdurai/SyncRGB-Ambient-Light.git
   cd SyncRGB-Ambient-Light
   pip install -r requirements.txt
   ```
2. **Test your keyboard hardware**:
   ```cmd
   python tuf_keyboard.py --test
   ```
   *(Your keyboard should cycle Red → Green → Blue → White.)*
3. **Install the global `rgb` command** *(optional, recommended)*:
   Run `install_rgb.bat` (or double-click it). Then open any Command Prompt / PowerShell anywhere and simply type:
   ```cmd
   rgb
   ```
   Or run directly from the repo folder / double-click `start_keyboard_sync.bat`:
   ```cmd
   python keyboard_sync.py --fps 40 --smoothing 0.15 --threshold 1
   ```

## Useful Options
- `--mode vibrant` / `--mode average`: Vibrant accent color vs. full-screen average (prompts on startup if omitted).
- `--fps 40`: Target capture & update rate.
- `--smoothing 0.15`: Transition smoothness (`0.05` = slow fade, `1.0` = instant).
- `--saturation 1.6`: Color vibrancy boost.
- `--gain 1.45` / `--gamma 1.05`: Adjust overall brightness curve.
- `--threshold 1`: Minimum RGB delta before sending an update.
- `--monitor 0`: Skip the monitor prompt (`0` = primary, `1` = secondary).
- `--exit-color "#00c8ff"`: Set a static color when you press `Ctrl+C`.
- `--normalize`: Force every non-black scene to 100% brightness (legacy mode).
- `--bios-apply`: Use `0xB4` (save to BIOS) instead of `0xB3` (only if your firmware ignores `0xB3`).

### Permanently Change Your Boot Static Color
```cmd
python tuf_keyboard.py --color "#00c8ff" --save
```
*(Use `#000000` to keep the keyboard off at boot until you run `rgb`.)*

---

## Phone / Browser Ambient Light Mode
SyncRGB also includes the original local web server (`server_fast.py` / `server.py`) for streaming screen colors to a phone or tablet browser:
- **Windows**: `start_server.bat` (or `python server_fast.py`)
- **Linux**: `./setup.sh` then `./start_server.sh`
- **Firewall helpers**: `fix_firewall.bat` (Windows Admin) / `./fix_firewall.sh` (Linux)

## Project Structure
- `tuf_keyboard.py`: ASUS TUF keyboard RGB controller (`\\.\ATKACPI` on Windows, `asus-nb-wmi` on Linux).
- `keyboard_sync.py`: Real-time screen-to-keyboard ambient sync.
- `install_rgb.bat`: Installs the global `rgb` command on Windows.
- `start_keyboard_sync.bat`: One-click Windows launcher.
- `server_fast.py` / `server.py`: Local SSE server for phone/tablet ambient light mode.
- `templates/index.html`: Web client UI.
