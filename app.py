from flask import Flask, render_template, jsonify, request
import firebase_admin
from firebase_admin import credentials, db
import time

app = Flask(__name__)

# Firebase init
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://irrigation-system-facff-default-rtdb.firebaseio.com/"
})

# Home page
@app.route("/")
def index():
    return render_template("index.html")

# Get latest data
@app.route("/api/data")
def get_data():
    ref = db.reference("devices/device_1")
    data = ref.get()
    return jsonify(data)

# Toggle pump
@app.route("/api/pump", methods=["POST"])
def control_pump():
    state = request.json.get("state")
    db.reference("devices/device_1/manualPump").set(state)
    return jsonify({"status": "ok", "pump": state})

# Get history (basic)
@app.route("/api/history")
def history():
    ref = db.reference("devices/device_1/logs")
    data = ref.get() or {}
    return jsonify(list(data.values())[-20:])

if __name__ == "__main__":
    app.run(debug=True)
