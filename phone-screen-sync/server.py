import os
import sys
import time
import shutil
import socket
import threading
import subprocess
import numpy as np
from flask import Flask, render_template, Response, request

try:
    import mss
except Exception:
    mss = None

app = Flask(__name__)

# Global variable to store current color
current_color = "#000000"
lock = threading.Lock()
connected_clients = set()
clients_lock = threading.Lock()


def boost_color(r, g, b):
    max_val = max(r, g, b)
    if max_val < 10:
        return "#000000"

    scale = 255.0 / max_val
    r = min(255.0, r * scale)
    g = min(255.0, g * scale)
    b = min(255.0, b * scale)

    # Boost Saturation
    min_val = min(r, g, b)
    r = (r - min_val) * 1.2 + min_val
    g = (g - min_val) * 1.2 + min_val
    b = (b - min_val) * 1.2 + min_val

    r = min(255, max(0, int(r)))
    g = min(255, max(0, int(g)))
    b = min(255, max(0, int(b)))
    return "#{:02x}{:02x}{:02x}".format(r, g, b)


def parse_ppm(raw_bytes):
    pos = 0

    def next_token():
        nonlocal pos
        while pos < len(raw_bytes) and raw_bytes[pos:pos+1] in (b' ', b'\t', b'\r', b'\n'):
            pos += 1
        if pos < len(raw_bytes) and raw_bytes[pos:pos+1] == b'#':
            while pos < len(raw_bytes) and raw_bytes[pos:pos+1] not in (b'\r', b'\n'):
                pos += 1
            return next_token()
        start = pos
        while pos < len(raw_bytes) and raw_bytes[pos:pos+1] not in (b' ', b'\t', b'\r', b'\n'):
            pos += 1
        return raw_bytes[start:pos]

    magic = next_token()
    if magic != b'P6':
        return None
    w = int(next_token())
    h = int(next_token())
    _ = next_token()
    if pos < len(raw_bytes) and raw_bytes[pos:pos+1] in (b' ', b'\t', b'\r', b'\n'):
        pos += 1
    data = raw_bytes[pos:pos + w * h * 3]
    return np.frombuffer(data, dtype=np.uint8).reshape((h, w, 3))


def resolve_wayland_monitor():
    monitor_arg = None
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--port':
            i += 2
            continue
        elif args[i].startswith('--port='):
            i += 1
            continue
        else:
            monitor_arg = args[i]
            break

    if monitor_arg and not monitor_arg.isdigit():
        return monitor_arg

    try:
        res = subprocess.run(["hyprctl", "monitors", "-j"], capture_output=True, text=True, timeout=2)
        if res.returncode == 0:
            import json
            mons = json.loads(res.stdout)
            real_mons = [m for m in mons if m.get("name") != "phone-display"]
            candidates = real_mons if real_mons else mons

            if monitor_arg and monitor_arg.isdigit():
                idx = int(monitor_arg)
                if 0 <= idx < len(candidates):
                    return candidates[idx].get("name")

            for m in candidates:
                if m.get("focused"):
                    return m.get("name")
            if candidates:
                return candidates[0].get("name")
    except Exception:
        pass
    return None


def get_screen_color_grim():
    global current_color
    output_name = resolve_wayland_monitor()

    cmd = ["grim", "-t", "ppm"]
    if output_name:
        cmd.extend(["-o", output_name])
        print(f"Capturing Wayland Output: {output_name}")
    else:
        print("Capturing entire Wayland display")
    cmd.append("-")

    while True:
        last_time = time.time()
        try:
            res = subprocess.run(cmd, capture_output=True, timeout=1.0)
            if res.returncode == 0 and len(res.stdout) > 20:
                img = parse_ppm(res.stdout)
                if img is not None:
                    height = img.shape[0]
                    crop_margin = int(height * 0.15)
                    pixels = img[crop_margin : height - crop_margin : 100, ::100, :]
                    avg_color = np.mean(pixels, axis=(0, 1))
                    r, g, b = avg_color
                    new_color = boost_color(r, g, b)
                    with lock:
                        current_color = new_color
        except Exception as e:
            print(f"Error capturing screen: {e}")
            time.sleep(1)

        # 15 FPS standard mode
        elapsed = time.time() - last_time
        if elapsed < 0.066:
            time.sleep(0.066 - elapsed)


def get_screen_color_mss():
    global current_color
    print("Initializing Screen Capture (MSS)...")

    if mss is None:
        print("Error: mss module is not installed.")
        return

    with mss.mss() as sct:
        print("Monitors found:", sct.monitors)
        monitor_idx = 1
        if len(sys.argv) > 1:
            try:
                monitor_idx = int(sys.argv[1])
                print(f"User selected Monitor {monitor_idx}")
            except ValueError:
                print("Invalid monitor index provided, defaulting to 1")

        if len(sct.monitors) <= monitor_idx:
            print(f"Error: Monitor {monitor_idx} not found! Defaulting to 1.")
            monitor_idx = 1

        if len(sct.monitors) <= 1:
            print("Error: No monitors detected!")
            return

        monitor = sct.monitors[monitor_idx]
        print(f"Capturing Monitor {monitor_idx}: {monitor}")

        while True:
            last_time = time.time()
            try:
                sct_img = sct.grab(monitor)
                img = np.array(sct_img)
                height = img.shape[0]
                crop_margin = int(height * 0.15)
                img_cropped = img[crop_margin : height - crop_margin, :, :3]
                pixels = img_cropped[::100, ::100, :]
                avg_color = np.mean(pixels, axis=(0, 1))
                b, g, r = avg_color
                new_color = boost_color(r, g, b)
                with lock:
                    current_color = new_color
            except Exception as e:
                print(f"Error capturing screen: {e}")
                time.sleep(1)

            elapsed = time.time() - last_time
            if elapsed < 0.066:
                time.sleep(0.066 - elapsed)


def get_screen_color():
    if os.environ.get("WAYLAND_DISPLAY") and shutil.which("grim"):
        get_screen_color_grim()
    else:
        get_screen_color_mss()


def generate_color_stream(client_ip):
    with clients_lock:
        connected_clients.add(client_ip)
        print(f"\n[+] New Connection: {client_ip}")
        print(f"    Total Connected Devices: {len(connected_clients)}")

    try:
        while True:
            with lock:
                color = current_color
            yield f"data: {color}\n\n"
            time.sleep(0.066)  # ~15 FPS
    except GeneratorExit:
        with clients_lock:
            connected_clients.discard(client_ip)
            print(f"\n[-] Device Disconnected: {client_ip}")
            print(f"    Total Connected Devices: {len(connected_clients)}")
    except Exception as e:
        with clients_lock:
            connected_clients.discard(client_ip)
            print(f"\n[!] Connection Error ({client_ip}): {e}")


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/stream')
def stream():
    client_ip = request.remote_addr
    return Response(generate_color_stream(client_ip), mimetype="text/event-stream")


def get_available_ips():
    ips = set()
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                ips.add(ip)
    except Exception:
        pass

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
    except Exception:
        pass

    if sys.platform.startswith("linux"):
        try:
            res = subprocess.run(["ip", "-br", "addr"], capture_output=True, text=True, timeout=1)
            for line in res.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 3 and parts[1].upper() in ("UP", "UNKNOWN"):
                    for addr in parts[2:]:
                        ip = addr.split("/")[0]
                        if "." in ip and not ip.startswith("127.") and not ip.startswith("172.17."):
                            ips.add(ip)
        except Exception:
            pass

    return sorted(list(ips))


if __name__ == '__main__':
    print("Starting Screen Sync Server...")
    print("Connect your phone/projector to:")

    port = int(os.environ.get("PORT", 5000))
    for i, arg in enumerate(sys.argv):
        if arg == '--port' and i + 1 < len(sys.argv):
            try:
                port = int(sys.argv[i + 1])
            except ValueError:
                pass
        elif arg.startswith('--port='):
            try:
                port = int(arg.split('=')[1])
            except ValueError:
                pass

    ips = get_available_ips()
    primary_url = None
    if ips:
        for ip in ips:
            url = f"http://{ip}:{port}"
            print(f"  {url}")
            if not primary_url or ip.startswith("10.121."):
                primary_url = url
    else:
        primary_url = f"http://localhost:{port}"
        print(f"  {primary_url}")

    if shutil.which("qrencode") and primary_url:
        print("\nScan QR Code with your phone camera:")
        try:
            subprocess.run(["qrencode", "-t", "ansiutf8", primary_url], timeout=2)
        except Exception:
            pass

    print("\nIf using USB Tethering, ensure your phones can reach this IP.")

    t = threading.Thread(target=get_screen_color)
    t.daemon = True
    t.start()

    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
