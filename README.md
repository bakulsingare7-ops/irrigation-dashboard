# irrigation-dashboard

A beautiful Flask dashboard for monitoring an ESP8266-based irrigation system with live sensor stats, charts, and pump control.

## Features
- Live humidity, temperature, moisture, and pump status
- Beautiful dashboard UI with charts and recent activity
- Firebase-compatible API endpoints for reading and updating device state
- ESP8266 Arduino sketch example for publishing data to Firebase

## Run locally
```bash
pip install flask firebase-admin python-dotenv
python app.py
```
Then open http://localhost:5000

## Firebase setup
- Place your Firebase service account JSON file as serviceAccountKey.json
- Or set the environment variables:
  - FIREBASE_DATABASE_URL
  - FIREBASE_CREDENTIALS
  - DEVICE_ID

## ESP8266 notes
- Update the Wi-Fi credentials in esp8266_irrigation.ino
- The sketch writes to:
  - /devices/device_1.json
- The dashboard reads from:
  - /devices/device_1
  - /history/device_1

