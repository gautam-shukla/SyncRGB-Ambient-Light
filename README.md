# SyncRGB (ASUS TUF Keyboard Ambient Light)

Syncs your **ASUS TUF** laptop's built-in RGB keyboard to match the colors and brightness on your screen in real time.

## Setup (Windows — 3 Steps)

1. **Install Python** (if you don't have it):
   Download from [python.org](https://www.python.org/downloads/) — **check "Add Python to PATH"** during install.
2. **Download this project**:
   Click the green **Code** button above → **Download ZIP** → extract the folder anywhere.
3. **Install**:
   Double-click **`install_rgb.bat`** and wait for it to finish.

## Setup (Linux — 3 Steps)

```bash
git clone https://github.com/shantoshdurai/SyncRGB-Ambient-Light.git
cd SyncRGB-Ambient-Light
chmod +x install_rgb.sh && ./install_rgb.sh
```

## How to Use (Windows & Linux)

- Open your terminal / Command Prompt anywhere and type:
  ```bash
  rgb
  ```
  *(On Windows, you can also double-click **`start_keyboard_sync.bat`** inside the folder.)*
- Pick your monitor (if you have 2+) and mode (**1 = Vibrant**, **2 = Average**).
- Use **`Fn + Up / Down`** anytime to adjust brightness.
- Press **`Ctrl + C`** to stop.

> **Supported laptops:** ASUS TUF Gaming / Dash (`F15`, `F17`, `A15`, `A17`) on Windows 10/11 and Linux (`asus-nb-wmi`). Safe for your laptop (updates RAM only, does not wear out BIOS memory).

---

<details>
<summary>Advanced options &amp; Phone Mode</summary>

### Extra Flags
- `rgb --mode vibrant` / `rgb --mode average` — Skip the mode prompt
- `rgb --monitor 0` — Skip the monitor prompt (`0` = primary, `1` = secondary)
- `rgb --fps 40` — Target update speed
- `rgb --smoothing 0.15` — Transition smoothness (`0.05` slow fade .. `1.0` instant)
- `rgb --exit-color "#00c8ff"` — Set a static color when you press `Ctrl + C`
- `python tuf_keyboard.py --test` — Quick Red/Green/Blue/White hardware test
- `python tuf_keyboard.py --color "#00c8ff" --save` — Permanently change boot static color

### Phone / Browser Mode
Stream screen colors to a phone or tablet on the same Wi-Fi:
- **Windows:** Double-click `start_server.bat`
- **Linux:** `./setup.sh` then `./start_server.sh`

</details>
