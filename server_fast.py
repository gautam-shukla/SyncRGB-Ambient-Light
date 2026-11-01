import os
import sys
import time
import shutil
import socket
import threading
import subprocess
import numpy as np
from flask import Flask, render_template, Response, request

# Optional capture backends
try:
    import dxcam
except Exception:
    dxcam = None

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
    """Calculates vibrancy and saturation boost for ambient lighting."""
    max_val = max(r, g, b)
    if max_val < 10:
        return "#000000"

    # Brightness scale
    scale = 255.0 / max_val
    r = min(255.0, r * scale)
    g = min(255.0, g * scale)
    b = min(255.0, b * scale)

    # Saturation boost
    min_val = min(r, g, b)
    r = (r - min_val) * 1.2 + min_val
    g = (g - min_val) * 1.2 + min_val
    b = (b - min_val) * 1.2 + min_val

    r = min(255, max(0, int(r)))
    g = min(255, max(0, int(g)))
    b = min(255, max(0, int(b)))
    return "#{:02x}{:02x}{:02x}".format(r, g, b)


def parse_ppm(raw_bytes):
    """Parses binary PPM image (P6) from grim."""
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
    """Detects available monitors on Wayland/Hyprland."""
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
    """High-performance capture on Linux Wayland using grim (zwlr_screencopy)."""
    global current_color
    output_name = resolve_wayland_monitor()

    cmd = ["grim", "-t", "ppm"]
    if output_name:
        cmd.extend(["-o", output_name])
        print(f"Capture Engine: Grim (Wayland - High Performance) on output: {output_name}")
    else:
        print("Capture Engine: Grim (Wayland - High Performance) on full display")
    cmd.append("-")

    target_fps = 60
    interval = 1.0 / target_fps

    while True:
        t0 = time.perf_counter()
        try:
            res = subprocess.run(cmd, capture_output=True, timeout=1.0)
            if res.returncode == 0 and len(res.stdout) > 20:
                img = parse_ppm(res.stdout)
                if img is not None:
                    height = img.shape[0]
                    crop_margin = int(height * 0.15)
                    # Subsample aggressively for 60 FPS performance
                    pixels = img[crop_margin : height - crop_margin : 50, ::50, :]
                    avg_color = np.mean(pixels, axis=(0, 1))
                    r, g, b = avg_color
                    new_color = boost_color(r, g, b)
                    with lock:
                        current_color = new_color
        except Exception as e:
            time.sleep(0.01)

        elapsed = time.perf_counter() - t0
        sleep_time = interval - elapsed
        if sleep_time > 0.001:
            time.sleep(sleep_time)


def get_screen_color_dxcam():
    """High-performance capture on Windows using DXCam."""
    global current_color
    print("Starting background capture service (DXCam)...")

    target_idx = 0
    if len(sys.argv) > 1:
        try:
            target_idx = int(sys.argv[1])
        except ValueError:
            pass

    try:
        camera = dxcam.create(output_idx=target_idx, output_color="BGR")
    except Exception as e:
        print(f"Error initializing DXCam: {e}")
        return

    if camera is None:
        print("Camera not found.")
        return

    camera.start(target_fps=60, video_mode=True)
    print("Capture Engine: High Performance Mode (DXCam 60 FPS)")

    while True:
        try:
            img = camera.get_latest_frame()
            if img is None:
                time.sleep(0.001)
                continue

            height = img.shape[0]
            crop_margin = int(height * 0.15)
            pixels = img[crop_margin : height - crop_margin : 50, ::50, :]
            avg_color = np.mean(pixels, axis=(0, 1))
            b, g, r = avg_color

            new_color = boost_color(r, g, b)
            with lock:
                current_color = new_color
        except Exception as e:
            time.sleep(0.005)


def get_screen_color_mss():
    """Fallback capture using MSS."""
    global current_color
    print("Starting fallback capture service (MSS)...")

    if mss is None:
        print("Error: mss module is not installed.")
        return

    monitor_idx = 1
    if len(sys.argv) > 1:
        try:
            monitor_idx = int(sys.argv[1])
        except ValueError:
            pass

    with mss.mss() as sct:
        if len(sct.monitors) <= monitor_idx:
            monitor_idx = 1
        if len(sct.monitors) <= 1:
            print("Error: No monitors detected by MSS.")
            return

        monitor = sct.monitors[monitor_idx]
        print(f"Capture Engine: MSS on monitor {monitor_idx}: {monitor}")

        while True:
            t0 = time.perf_counter()
            try:
                sct_img = sct.grab(monitor)
                img = np.array(sct_img)
                height = img.shape[0]
                crop_margin = int(height * 0.15)
                pixels = img[crop_margin : height - crop_margin : 50, ::50, :3]
                avg_color = np.mean(pixels, axis=(0, 1))
                b, g, r = avg_color
                new_color = boost_color(r, g, b)
                with lock:
                    current_color = new_color
            except Exception as e:
                time.sleep(0.02)

            elapsed = time.perf_counter() - t0
            sleep_time = (1.0 / 60.0) - elapsed
            if sleep_time > 0.001:
                time.sleep(sleep_time)


def generate_color_stream(client_ip):
    # Register client
    with clients_lock:
        connected_clients.add(client_ip)
        print(f"\n[+] New Connection: {client_ip}")
        print(f"    Total Connected Devices: {len(connected_clients)}")

    try:
        while True:
            with lock:
                color = current_color
            yield f"data: {color}\n\n"
            time.sleep(0.016)  # Update phone at ~60 FPS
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
    """Detects available network IPv4 addresses including Wi-Fi, Ethernet, and USB Tethering."""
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
    print("=============================================")
    print("      HIGH-PERFORMANCE SYNC SERVER           ")
    print("=============================================")
    print("Connect your phone to:")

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
            # Prefer USB tethering if available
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

    print("\nNOTE: With multiple network interfaces or USB Tethering,")
    print("ensure your phone is connected to the corresponding IP from above.")

    # Start capture thread with best available engine
    if sys.platform == 'win32' and dxcam is not None:
        capture_fn = get_screen_color_dxcam
    elif shutil.which("grim") is not None:
        capture_fn = get_screen_color_grim
    elif mss is not None:
        capture_fn = get_screen_color_mss
    else:
        print("Error: No screen capture backend available (need dxcam, grim, or mss).")
        sys.exit(1)

    t = threading.Thread(target=capture_fn, daemon=True)
    t.start()

    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
