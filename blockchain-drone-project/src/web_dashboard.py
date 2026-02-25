"""Web-based dashboard for the Blockchain-Drone Communication System."""

import sys
import traceback
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template

sys.path.insert(0, str(Path(__file__).resolve().parent))

from blockchain_client import BlockchainClient

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = PROJECT_ROOT / "src" / "templates"

app = Flask(__name__, template_folder=str(TEMPLATE_DIR))

DRONE_IDS = ["DRONE-1", "DRONE-2", "DRONE-3"]

# Initialise client once at startup (not per-request) to avoid threading issues
_client = BlockchainClient()

# In-memory communication log
tx_log = []
MAX_LOG = 50
_last_record_count = 0


@app.route("/")
def index():
    return render_template("dashboard.html")


@app.route("/api/status")
def api_status():
    global _last_record_count

    try:
        record_count = _client.get_record_count()
    except Exception as e:
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500

    drones = []
    for did in DRONE_IDS:
        try:
            data = _client.get_latest_data(did)
            drones.append({
                "id": data["drone_id"],
                "x": data["x"],
                "y": data["y"],
                "z": data["z"],
                "battery": data["battery"],
                "timestamp": data["timestamp"],
                "time_str": datetime.fromtimestamp(data["timestamp"]).strftime("%H:%M:%S"),
            })
        except Exception:
            drones.append({
                "id": did, "x": 0, "y": 0, "z": 0,
                "battery": 0, "timestamp": 0, "time_str": "--:--:--",
            })

    # Detect new records and add to the communication log
    if record_count > _last_record_count:
        for d in drones:
            if d["timestamp"] > 0:
                tx_log.insert(0, {
                    "time": d["time_str"],
                    "drone": d["id"],
                    "msg": f"pos=({d['x']},{d['y']},{d['z']}) bat={d['battery']}%",
                })
        _last_record_count = record_count
        while len(tx_log) > MAX_LOG:
            tx_log.pop()

    return jsonify({
        "drones": drones,
        "record_count": record_count,
        "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "tx_log": tx_log[:30],
    })


if __name__ == "__main__":
    print("=" * 50)
    print("  Blockchain-Drone Web Dashboard")
    print("  Open http://127.0.0.1:5000 in your browser")
    print("=" * 50)
    # threaded=False avoids Web3 session sharing issues across threads
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=False)
