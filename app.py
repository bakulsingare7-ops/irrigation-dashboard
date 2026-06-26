import os
import time
from datetime import datetime

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

DATABASE_URL = os.getenv(
    "FIREBASE_DATABASE_URL",
    "https://irrigation-system-facff-default-rtdb.firebaseio.com/",
)
DEVICE_ID = os.getenv("DEVICE_ID", "device_1")
CREDENTIALS_FILE = os.getenv("FIREBASE_CREDENTIALS", "serviceAccountKey.json")

firebase_admin = None
firebase_db = None
firebase_ready = False

try:
    import firebase_admin as firebase_admin_module
    from firebase_admin import credentials, db as firebase_db_module

    firebase_admin = firebase_admin_module
    firebase_db = firebase_db_module
except ImportError:  # pragma: no cover - environment may not have firebase-admin installed
    firebase_admin = None
    firebase_db = None

if firebase_admin and firebase_db:
    try:
        if os.path.exists(CREDENTIALS_FILE):
            cred = credentials.Certificate(CREDENTIALS_FILE)
            if not firebase_admin._apps:
                firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})
            firebase_ready = True
        else:
            app.logger.warning("serviceAccountKey.json not found, running in demo mode")
    except Exception as exc:  # pragma: no cover - depends on credentials file
        app.logger.warning(f"Firebase initialization failed: {exc}. Running in demo mode")


def _device_ref():
    return f"devices/{DEVICE_ID}"


def _history_ref():
    return f"history/{DEVICE_ID}"


def _get_firebase_data(path):
    if not firebase_ready:
        return None
    try:
        return firebase_db.reference(path).get() or {}
    except Exception as exc:  # pragma: no cover - runtime dependency
        app.logger.warning(f"Firebase read failed for {path}: {exc}")
        return None


def _set_firebase_data(path, value):
    if not firebase_ready:
        return False
    try:
        firebase_db.reference(path).set(value)
        return True
    except Exception as exc:  # pragma: no cover - runtime dependency
        app.logger.warning(f"Firebase write failed for {path}: {exc}")
        return False


def _now_ms():
    return str(int(time.time() * 1000))


# Demo in-memory fallback so the dashboard works even without Firebase credentials
DEMO_DATA = {
    "devices": {
        DEVICE_ID: {
            "humidity": 48,
            "lastSeen": _now_ms(),
            "manualPump": True,
            "mode": "auto",
            "moisture": 0,
            "pump": True,
            "temperature": 32.4,
        }
    },
    "history": {
        DEVICE_ID: {
            "16000": {
                "datetime": "01 Jan 1970 05:30:16 AM",
                "humidity": 32,
                "moisture": 0,
                "temperature": 33.2,
            },
            "19000": {
                "datetime": "01 Jan 1970 05:30:19 AM",
                "humidity": 37,
                "moisture": 0,
                "temperature": 32.7,
            },
            "21000": {
                "datetime": "01 Jan 1970 05:30:21 AM",
                "humidity": 36,
                "moisture": 0,
                "temperature": 33.9,
            },
            "24000": {
                "datetime": "01 Jan 1970 05:30:24 AM",
                "humidity": 41,
                "moisture": 15,
                "temperature": 32.8,
            },
            "27000": {
                "datetime": "01 Jan 1970 05:30:27 AM",
                "humidity": 44,
                "moisture": 18,
                "temperature": 32.5,
            },
        }
    },
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/data")
def get_data():
    remote = _get_firebase_data(_device_ref())
    if remote:
        return jsonify(remote)
    return jsonify(DEMO_DATA["devices"][DEVICE_ID])


@app.route("/api/pump", methods=["POST"])
def control_pump():
    payload = request.get_json(silent=True) or {}
    state = payload.get("state")
    if not isinstance(state, bool):
        return jsonify({"status": "error", "message": "state must be true or false"}), 400

    update = {
        "manualPump": state,
        "pump": state,
        "lastSeen": _now_ms(),
    }
    _set_firebase_data(_device_ref(), {**DEMO_DATA["devices"][DEVICE_ID], **update})
    DEMO_DATA["devices"][DEVICE_ID].update(update)
    return jsonify({"status": "ok", "pump": state, "device": DEMO_DATA["devices"][DEVICE_ID]})


@app.route("/api/control", methods=["POST"])
def control_device():
    payload = request.get_json(silent=True) or {}
    update = {}
    if "mode" in payload and payload["mode"] in {"auto", "manual"}:
        update["mode"] = payload["mode"]
    if "state" in payload and isinstance(payload["state"], bool):
        update["manualPump"] = payload["state"]
        update["pump"] = payload["state"]
    if not update:
        return jsonify({"status": "error", "message": "No valid control field provided"}), 400

    update["lastSeen"] = _now_ms()
    device_state = {**DEMO_DATA["devices"][DEVICE_ID], **update}
    _set_firebase_data(_device_ref(), device_state)
    DEMO_DATA["devices"][DEVICE_ID].update(update)
    return jsonify({"status": "ok", "device": DEMO_DATA["devices"][DEVICE_ID]})


@app.route("/api/history")
def history():
    remote = _get_firebase_data(_history_ref())
    if remote:
        items = list(remote.values())
        return jsonify(items[-20:])
    return jsonify(list(DEMO_DATA["history"][DEVICE_ID].values())[-20:])


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
