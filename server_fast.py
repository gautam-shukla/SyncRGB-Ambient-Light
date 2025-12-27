import time
import threading
import numpy as np
import dxcam
import sys
from flask import Flask, render_template, Response, request

app = Flask(__name__)

# Global variable to store current color
current_color = "#000000"
lock = threading.Lock()
connected_clients = set()
clients_lock = threading.Lock()

def get_screen_color_dxcam():
    global current_color
    print("Starting background capture service...")
    
    # Initialize DXCam
    target_idx = 0
    
    try:
        # Create camera instance
        camera = dxcam.create(output_idx=target_idx, output_color="BGR")
    except Exception as e:
        print(f"Error initializing DXCam: {e}")
        return

    if camera is None:
        print("Camera not found.")
        return

    # START BACKGROUND CAPTURE
    # High Performance Mode requested by user
    camera.start(target_fps=60, video_mode=True)
    print("Capture Engine: High Performance Mode (60 FPS)")

    while True:
        try:
            # Non-blocking fetch of the latest frame
            img = camera.get_latest_frame()  
            
            # If no frame yet, just wait slightly
            if img is None:
                time.sleep(0.001)
                continue
                
            # 1. CROP (Letterboxing 15%)
            height = img.shape[0]
            crop_margin = int(height * 0.15)
            # 2. SUBSAMPLE (Aggressive)
            # Keep aggressive subsampling (::50) to ensure we can hit 60 FPS easily
            pixels = img[crop_margin : height - crop_margin : 50, ::50, :]
            
            # 3. AVERAGE
            avg_color = np.mean(pixels, axis=(0, 1))
            b, g, r = avg_color
            
            # 4. BOOST
            max_val = max(r, g, b)
            if max_val < 10:
                r, g, b = 0, 0, 0
            else:
                scale = 255.0 / max_val
                r = min(255, r * scale)
                g = min(255, g * scale)
                b = min(255, b * scale)
                
                # Saturation
                min_val = min(r, g, b)
                r = (r - min_val) * 1.2 + min_val
                g = (g - min_val) * 1.2 + min_val
                b = (b - min_val) * 1.2 + min_val
                
                r = min(255, max(0, r))
                g = min(255, max(0, g))
                b = min(255, max(0, b))

            with lock:
                current_color = "#{:02x}{:02x}{:02x}".format(int(r), int(g), int(b))
            
        except Exception as e:
            time.sleep(0.01)
            
        # Minimal sleep to keep loop tight for max responsiveness
        time.sleep(0.005)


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
            time.sleep(0.016) # Update phone at ~60 FPS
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
    print("=============================================")
    print("      HIGH-PERFORMANCE SYNC SERVER           ")
    print("=============================================")
    print("Connect your phone to:")
    
    import socket
    print("Available IP Addresses (Try these on your phones):")
    try:
        hostname = socket.gethostname()
        ips = socket.gethostbyname_ex(hostname)[2]
        for ip in ips:
             # Skip localhost for mobile usage
             if not ip.startswith("127."):
                 print(f"  http://{ip}:5000")
    except Exception as e:
        print(f"  Could not detect IPs automatically ({e}). See 'ipconfig' output above.")
        
    print("\nNOTE: With multiple USB devices, each phone might need to use a DIFFERENT IP from the list above.")
    print("Check which IP works for which phone.")
        
    t = threading.Thread(target=get_screen_color_dxcam)
    t.daemon = True
    t.start()
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
