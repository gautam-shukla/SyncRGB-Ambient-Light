# SyncRGB Ambient Light

Real-time screen color sync with two simple folders:

| Folder | What it does |
|---|---|
| **`asus-keyboard-sync/`** | Syncs your **ASUS TUF** laptop's built-in RGB keyboard to your screen |
| **`phone-screen-sync/`** | Streams your screen color to any **phone / tablet browser** over Wi-Fi |

---

## 1. ASUS TUF Keyboard Sync (`asus-keyboard-sync/`)

### Windows (2 Steps)
1. **Download**: Click the green **Code** button above → **Download ZIP** → extract anywhere.
2. **Install**: Open `asus-keyboard-sync/` and double-click **`install_rgb.bat`** (auto-installs Python if missing + all packages).

### Linux (3 Steps)
```bash
git clone https://github.com/shantoshdurai/SyncRGB-Ambient-Light.git
cd SyncRGB-Ambient-Light/asus-keyboard-sync
chmod +x install_rgb.sh && ./install_rgb.sh
```

### How to Use
- Open **Command Prompt / Terminal** anywhere and type:
  ```bash
  rgb
  ```
  *(Or on Windows, double-click `asus-keyboard-sync/start_keyboard_sync.bat`.)*
- Pick your monitor (if you have 2+) and mode (**1 = Vibrant**, **2 = Average**).
- Use **`Fn + Up / Down`** anytime to adjust brightness, and **`Ctrl + C`** to stop.

> **Supported laptops:** ASUS TUF Gaming / Dash (`F15`, `F17`, `A15`, `A17`) on Windows 10/11 and Linux (`asus-nb-wmi`). Updates RAM only (safe for BIOS memory).

---

## 2. Phone / Browser Sync (`phone-screen-sync/`)

- **Windows:** Open `phone-screen-sync/` and double-click **`start_server.bat`** (run `fix_firewall.bat` as Admin if your phone can't connect).
- **Linux:**
  ```bash
  cd SyncRGB-Ambient-Light/phone-screen-sync
  ./setup.sh && ./start_server.sh
  ```
- Open the displayed `http://...` URL on your phone browser.

---

<details>
<summary>Advanced flags &amp; troubleshooting</summary>

- `rgb --mode vibrant` / `rgb --mode average` — Skip the mode prompt
- `rgb --monitor 0` — Skip the monitor prompt (`0` = primary, `1` = secondary)
- `rgb --fps 40` — Target update speed
- `rgb --smoothing 0.15` — Transition smoothness (`0.05` slow fade .. `1.0` instant)
- `rgb --exit-color "#00c8ff"` — Set a static color when you press `Ctrl + C`
- `rgb --bios-apply` — Use `0xB4` instead of `0xB3` if your TUF BIOS ignores `0xB3`
- `python asus-keyboard-sync/tuf_keyboard.py --test` — Quick Red/Green/Blue/White test
- `python asus-keyboard-sync/tuf_keyboard.py --color "#00c8ff" --save` — Change boot static color

**Keyboard not changing color?**
1. Turn off **Windows Settings → Personalization → Dynamic Lighting**.
2. Turn off **Armoury Crate** Aura Sync / set it to Static.
3. Press **`Fn + Up`** to make sure brightness isn't `0`.

</details>
