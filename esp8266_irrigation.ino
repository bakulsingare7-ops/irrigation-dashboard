#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClient.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

String firebaseUrl = "https://irrigation-system-facff-default-rtdb.firebaseio.com";
String deviceId = "device_1";

const int soilMoisturePin = A0;
const int pumpRelayPin = D1;
const int dhtPin = D2;

bool manualPump = false;
bool pumpState = false;
String mode = "auto";

void setup() {
  Serial.begin(115200);
  pinMode(pumpRelayPin, OUTPUT);
  digitalWrite(pumpRelayPin, LOW);

  WiFi.begin(ssid, password);
  Serial.println("Connecting to WiFi...");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected");
}

void loop() {
  readAndSendData();
  delay(10000);
}

void readAndSendData() {
  int moistureRaw = analogRead(soilMoisturePin);
  int moisturePercent = map(moistureRaw, 1023, 0, 0, 100);
  moisturePercent = constrain(moisturePercent, 0, 100);

  float temperature = 25.0 + random(0, 20) / 10.0;
  int humidity = 40 + random(0, 20);

  if (mode == "auto" && moisturePercent < 30) {
    pumpState = true;
  } else if (mode == "auto") {
    pumpState = false;
  }

  digitalWrite(pumpRelayPin, pumpState ? HIGH : LOW);

  StaticJsonDocument<512> doc;
  doc["humidity"] = humidity;
  doc["lastSeen"] = String(millis());
  doc["manualPump"] = manualPump;
  doc["mode"] = mode;
  doc["moisture"] = moisturePercent;
  doc["pump"] = pumpState;
  doc["temperature"] = temperature;

  String payload;
  serializeJson(doc, payload);

  String endpoint = firebaseUrl + "/devices/" + deviceId + ".json";
  HTTPClient http;
  http.begin(endpoint);
  http.addHeader("Content-Type", "application/json");
  int httpCode = http.put(payload);

  if (httpCode > 0) {
    Serial.printf("Firebase upload ok: %d\n", httpCode);
  } else {
    Serial.printf("Firebase upload failed: %s\n", http.errorToString(httpCode).c_str());
  }
  http.end();
}
