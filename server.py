import time
import threading
import numpy as np
import mss
import sys
from flask import Flask, render_template, Response, request

app = Flask(__name__)

# Global variable to store current color
current_color = "#000000"
lock = threading.Lock()
connected_clients = set()
clients_lock = threading.Lock()

def get_screen_color():
    global current_color
    print("Initializing Screen Capture...")
    
    with mss.mss() as sct:
        # Debug: Print all monitors
        print("Monitors found:", sct.monitors)
        
        # Select monitor - default to 1 (primary)
        monitor_idx = 1
        
        # Override with command line arg if provided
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
                # Capture screen
                sct_img = sct.grab(monitor)
                
                # Convert to numpy array (BGRA)
                img = np.array(sct_img)
                
                # 1. CROP BLACK BARS (Letterboxing)
                height = img.shape[0]
                crop_margin = int(height * 0.15)
                img_cropped = img[crop_margin : height - crop_margin, :, :3]
                
                # 2. SUBSAMPLE - MAXIMIZED FOR PERFORMANCE
                # 4K screens = 3840x2160. ::100 reduces to ~800 pixels total. 
                # This is super fast and enough for a single average color.
                pixels = img_cropped[::100, ::100, :]
                
                # 3. CALCULATE AVERAGE
                avg_color = np.mean(pixels, axis=(0, 1))
                b, g, r = avg_color
                
                # 4. VIBRANCY & BRIGHTNESS BOOST
                max_val = max(r, g, b)
                
                if max_val < 10:
                    r, g, b = 0, 0, 0
                else:
                    scale = 255.0 / max_val
                    r = min(255, r * scale)
                    g = min(255, g * scale)
                    b = min(255, b * scale)
                    
                    # Boost Saturation
                    min_val = min(r, g, b)
                    r = (r - min_val) * 1.2 + min_val
                    g = (g - min_val) * 1.2 + min_val
                    b = (b - min_val) * 1.2 + min_val
                    
                    r = min(255, max(0, r))
                    g = min(255, max(0, g))
                    b = min(255, max(0, b))

                # Format to hex
                with lock:
                    current_color = "#{:02x}{:02x}{:02x}".format(int(r), int(g), int(b))
                
                # Debug logging - only print if no clients are connected or periodically
                if not hasattr(get_screen_color, "frame_count"):
                     get_screen_color.frame_count = 0
                get_screen_color.frame_count += 1
                
                # Only print every 60 frames (~4 seconds) to save IO
                # Also print number of connected clients
                if get_screen_color.frame_count % 60 == 0:
                    with clients_lock:
                        num_clients = len(connected_clients)
                    # Use \r to overwrite line for cleaner output if supported, but simple print is safer
                    # print(f"Detected Color: {current_color} | Clients: {num_clients}")

            except Exception as e:
                print(f"Error capturing screen: {e}")
                time.sleep(1)
            
            # Cap capture rate - 15 FPS is the sweet spot for 4K movies + Sync
            # 30fps was causing lag, 15fps is still smooth for ambient light.
            elapsed = time.time() - last_time
            if elapsed < 0.066: 
                time.sleep(0.066 - elapsed)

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
            # SSE format
            yield f"data: {color}\n\n"
            time.sleep(0.066) # Send updates to client at ~15 FPS
    except GeneratorExit:
        # Client disconnected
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

if __name__ == '__main__':
    print("Starting Screen Sync Server...")
    print("Connect your phone/projector to:")
    
    # helper: print IPs
    import socket
    print("Available IP Addresses (Try these on your phones):")
    try:
        hostname = socket.gethostname()
        ips = socket.gethostbyname_ex(hostname)[2]
        for ip in ips:
             if not ip.startswith("127."):
                 print(f"  http://{ip}:5000")
    except Exception as e:
        print(f"  Could not detect IPs automatically ({e}).")
    
    # Also explicitly mention the one the user is looking for if different
    print("\nIf using USB Tethering, ensure your phones can reach this IP.")

    # Start capture thread
    t = threading.Thread(target=get_screen_color)
    t.daemon = True
    t.start()
    
    # Run server
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
