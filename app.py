from flask import Flask, render_template_string, jsonify
import subprocess

app = Flask(__name__)

# List of real packages map
PACKAGES = {
    "tablet_uploader": "echo 'Simulated tablet-uploader install'", # Replace with actual install command if available
    "micro": "pkg install micro -y"
}

@app.route('/')
def home():
    with open('/data/data/com.termux/files/home/tur/tur/mouseos/index.html', 'r') as f:
        html_content = f.read()
    return render_template_string(html_content)

@app.route('/install/<app_id>', methods=['POST'])
def install_app(app_id):
    if app_id in PACKAGES:
        try:
            # Executes the installer command in the Termux terminal background
            result = subprocess.run(PACKAGES[app_id], shell=True, capture_output=True, text=True)
            if result.returncode == 0:
                return jsonify({"status": "success", "message": f"Successfully installed {app_id}!"})
            else:
                return jsonify({"status": "error", "message": result.stderr})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    return jsonify({"status": "error", "message": "Package not found"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
