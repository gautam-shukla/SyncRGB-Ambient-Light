# ASUS TUF Keyboard Sync

Syncs your **ASUS TUF** laptop's RGB keyboard to your screen in real time.

## Windows
1. Open **`windows/`** and double-click **`install_rgb.bat`** (auto-installs Python if missing + all packages).
2. Open **Command Prompt** anywhere and type:
   ```cmd
   rgb
   ```
   *(Or double-click **`windows/start_keyboard_sync.bat`**.)*

## Linux
```bash
cd linux
chmod +x install_rgb.sh && ./install_rgb.sh
rgb
```

- Pick monitor (if 2+) and mode (**1 = Vibrant**, **2 = Average**).
- **`Fn + Up / Down`** adjusts brightness · **`Ctrl + C`** stops.
