from flask import Flask, render_template_string, Response, request, jsonify
import subprocess
import time
import os

app = Flask(__name__)

# Force Flask to target the exact X11 server instance running MouseOS
os.environ["DISPLAY"] = ":1"

SYSTEM_ROOT = "/data/data/com.termux/files/home/tur/tur/mouseos"
UI_PATH = os.path.join(SYSTEM_ROOT, "ui.html")

@app.route('/')
def home():
    """Serves the master wrapper canvas layer."""
    try:
        with open(UI_PATH, 'r') as f:
            return render_template_string(f.read())
    except FileNotFoundError:
        return "<h1>MouseOS Streamer Fault</h1><p>ui.html not found.</p>", 404

def capture_desktop():
    """Continuously screengrabs the active X11 display and yields JPEG frames."""
    frame_cache = "/tmp/mouseos_live.jpg"
    os.makedirs("/tmp", exist_ok=True)
    
    while True:
        # Fast, silent screen capture utilizing scrot directly from the frame buffer
        subprocess.run(f"scrot -z -q 40 {frame_cache}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        if os.path.exists(frame_cache):
            with open(frame_cache, "rb") as f:
                jpeg_data = f.read()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg_data + b'\r\n')
        time.sleep(0.05) # Maintains smooth playback without overheating your tablet

@app.route('/desktop_feed')
def desktop_feed():
    """Broadcasts the live desktop frame stream as an MJPEG video feed."""
    return Response(capture_desktop(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/input', methods=['POST'])
def handle_input():
    """Translates incoming web touches directly into native XFCE mouse actions."""
    data = request.get_json() or {}
    x = data.get('x')
    y = data.get('y')
    
    if x is not None and y is not None:
        # Move mouse and instantly fire a native primary click via xdotool
        cmd = f"xdotool mousemove {x} {y} click 1"
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return jsonify({"status": "success"})
        
    return jsonify({"status": "error", "message": "Invalid mapping payload"}), 400

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=False)

