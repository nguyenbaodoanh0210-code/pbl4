// PBL4 Smart Outdoor Garden — ESP32-S3-DevKitC-1 Sensor + Pump Firmware
// Combines the verified VDK hardware wiring & calibration (GPIO 4 Relay Active-HIGH,
// GPIO 5 DHT22, GPIO 6 Capacitive Soil v2.0.0 ADC1, dry-run guard) with the
// PBL4 authenticated MQTT telemetry, replay-protected pump commands, and ACK contract.

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClient.h>
#include <WiFiClientSecure.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <math.h>
#include <time.h>

#ifdef PBL4_COMPILE_CHECK
#include "config.example.h"
#else
#include "config.h"
#endif

#ifndef MQTT_USE_TLS
#define MQTT_USE_TLS 0
#endif

#ifndef LIGHT_PIN
#define LIGHT_PIN -1
#endif

#ifndef MAX_PUMP_SECONDS
#define MAX_PUMP_SECONDS 120
#endif

#ifndef DRY_RUN_CHECK_MS
#define DRY_RUN_CHECK_MS 15000UL
#endif

#ifndef DRY_RUN_MIN_GAIN_PCT
#define DRY_RUN_MIN_GAIN_PCT 3.0f
#endif

#ifndef TELEMETRY_INTERVAL_MS
#define TELEMETRY_INTERVAL_MS 15000UL
#endif

static const unsigned long DHT_READ_INTERVAL_MS = 2500UL;
static const int DHT_MAX_FAIL_COUNT = 3;
static const unsigned long WIFI_RECONNECT_MS = 15000UL;
static const unsigned long MQTT_RECONNECT_MS = 5000UL;
static const unsigned long NTP_RETRY_MS = 30000UL;
static const unsigned long FEEDBACK_RETRY_MS = 1000UL;

DHT dht(DHT_PIN, DHTTYPE);

#if MQTT_USE_TLS
WiFiClientSecure netClient;
#else
WiFiClient netClient;
#endif
PubSubClient mqtt(netClient);

// Cached sensor readings (VDK transient-error tolerance for DHT22)
float lastTemp = NAN;
float lastHumidity = NAN;
bool dhtValid = false;
int dhtFailCount = 0;

// Pump & bounded lease state
bool pumpOn = false;
unsigned long pumpStartMs = 0;
unsigned long pumpDeadlineMs = 0;
unsigned long lastDryCheckMs = 0;
float soilAtDryCheck = NAN;

// Replay-protected command tracking
String lastCommandId;
String recentCommands[8];
uint8_t commandCursor = 0;
bool feedbackPending = false;

// Non-blocking timers
unsigned long lastDhtMs = 0;
unsigned long lastTelemetryMs = 0;
unsigned long lastWifiAttemptMs = 0;
unsigned long lastMqttAttemptMs = 0;
unsigned long lastNtpRetryMs = 0;
unsigned long lastFeedbackMs = 0;

void writeRelayPin(bool turnOn) {
  if (RELAY_ACTIVE_LOW) {
    digitalWrite(RELAY_PIN, turnOn ? LOW : HIGH);
  } else {
    digitalWrite(RELAY_PIN, turnOn ? HIGH : LOW);
  }
}

void stopRelay(const char* reason) {
  writeRelayPin(false);
  if (pumpOn) {
    pumpOn = false;
    pumpDeadlineMs = 0;
    feedbackPending = true;
    Serial.printf("[PUMP] OFF (%s)\n", reason);
  }
}

int readAdcAverage(int pin, int samples = 10) {
  long sum = 0;
  for (int i = 0; i < samples; ++i) {
    sum += analogRead(pin);
    delay(2);
  }
  return static_cast<int>(sum / samples);
}

float readSoilMoisturePercent(int* rawOut = nullptr) {
  int raw = readAdcAverage(SOIL_PIN, 10);
  if (rawOut) *rawOut = raw;
  // Detect disconnected or shorted probe instead of reporting bogus 0%/100%.
  if (raw <= 10 || raw >= 4090) {
    return NAN;
  }
  long pct = map(raw, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100);
  float clamped = constrain(static_cast<float>(pct), 0.0f, 100.0f);
  return roundf(clamped * 10.0f) / 10.0f;
}

float readCalibratedLightLux() {
#if LIGHT_PIN >= 0
  // Replace with calibrated lux curve only when a verified light sensor is wired.
  return NAN;
#else
  return NAN;
#endif
}

void pollDht22(unsigned long now) {
  if (now - lastDhtMs < DHT_READ_INTERVAL_MS && lastDhtMs != 0) return;
  lastDhtMs = now;
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (isfinite(t) && isfinite(h)) {
    lastTemp = roundf(t * 10.0f) / 10.0f;
    lastHumidity = roundf(h * 10.0f) / 10.0f;
    dhtFailCount = 0;
    dhtValid = true;
  } else {
    dhtFailCount++;
    if (dhtFailCount >= DHT_MAX_FAIL_COUNT) {
      dhtValid = false;
    }
  }
}

void publishFeedback() {
  if (!mqtt.connected() || lastCommandId.length() == 0) return;
  StaticJsonDocument<512> msg;
  msg["device_id"] = DEVICE_ID;
  msg["device_token"] = DEVICE_TOKEN;
  msg["command_id"] = lastCommandId;
  msg["is_on"] = pumpOn;
  char buffer[512];
  serializeJson(msg, buffer, sizeof(buffer));
  String topic = String("smart_garden/") + GREENHOUSE_ID + "/pump/feedback";
  bool ok = mqtt.publish(topic.c_str(), buffer, false);
  feedbackPending = !ok;
  if (ok) {
    Serial.printf("[ACK] Published %s is_on=%s\n", lastCommandId.c_str(), pumpOn ? "true" : "false");
  }
}

void onCommand(char* topic, byte* payload, unsigned int length) {
  (void)topic;
  if (length > 1000) return;
  StaticJsonDocument<1024> msg;
  if (deserializeJson(msg, payload, length)) return;

  if (String(msg["device_id"] | "") != DEVICE_ID ||
      String(msg["greenhouse_id"] | "") != GREENHOUSE_ID ||
      String(msg["command_token"] | "") != DEVICE_TOKEN ||
      String(msg["actuator_type"] | "") != "PUMP" ||
      !msg["is_on"].is<bool>()) {
    return;
  }

  String id = msg["command_id"] | "";
  if (id.length() == 0 || id.length() > 50) return;
  if (id == lastCommandId) {
    publishFeedback();  // Duplicate command never extends the active lease.
    return;
  }
  for (const auto& seen : recentCommands) {
    if (seen == id) return;
  }

  long nowEpoch = time(nullptr);
  long issued = msg["issued_at"] | 0L;
  long expires = msg["expires_at"] | 0L;
  if (nowEpoch < 1700000000L || issued > nowEpoch + 5L || expires < nowEpoch ||
      expires - issued > 10L || expires < issued) {
    Serial.println("[PUMP] Rejected command: NTP unsynced or expired window");
    return;
  }

  bool requested = msg["is_on"];
  int seconds = msg["run_seconds"] | 0;
  if (requested && (!HARDWARE_VERIFIED || pumpOn || seconds < 1 || seconds > MAX_PUMP_SECONDS)) {
    Serial.printf("[PUMP] Rejected TURN_ON (verified=%d, active=%d, sec=%d)\n",
                  HARDWARE_VERIFIED ? 1 : 0, pumpOn ? 1 : 0, seconds);
    return;
  }

  lastCommandId = id;
  recentCommands[commandCursor++ % 8] = id;

  if (requested) {
    unsigned long nowMs = millis();
    pumpOn = true;
    pumpStartMs = nowMs;
    pumpDeadlineMs = nowMs + static_cast<unsigned long>(seconds) * 1000UL;
    lastDryCheckMs = nowMs;
    soilAtDryCheck = readSoilMoisturePercent();
    writeRelayPin(true);
    Serial.printf("[PUMP] ON for max %ds (cmd=%s)\n", seconds, id.c_str());
  } else {
    stopRelay("remote TURN_OFF");
  }

  feedbackPending = true;
  publishFeedback();
}

void publishTelemetry() {
  if (!mqtt.connected()) return;
  time_t nowEpoch = time(nullptr);
  if (!dhtValid || !isfinite(lastTemp) || !isfinite(lastHumidity) || nowEpoch < 1700000000) {
    Serial.printf("[SENSOR] Skip publish (dhtValid=%d, epoch=%lld)\n",
                  dhtValid ? 1 : 0, static_cast<long long>(nowEpoch));
    return;
  }

  int rawSoil = 0;
  float soil = readSoilMoisturePercent(&rawSoil);
  float lux = readCalibratedLightLux();

  char timestamp[30];
  struct tm utcTm;
  gmtime_r(&nowEpoch, &utcTm);
  strftime(timestamp, sizeof(timestamp), "%Y-%m-%dT%H:%M:%SZ", &utcTm);

  StaticJsonDocument<512> msg;
  msg["device_id"] = DEVICE_ID;
  msg["device_token"] = DEVICE_TOKEN;
  msg["timestamp"] = timestamp;
  msg["temperature"] = lastTemp;
  msg["humidity"] = lastHumidity;
  if (isfinite(soil)) msg["soil_moisture"] = soil;
  if (isfinite(lux)) msg["light_level"] = lux;

  char buffer[512];
  serializeJson(msg, buffer, sizeof(buffer));
  bool ok = mqtt.publish(SENSOR_TOPIC, buffer, false);
  String soilStr = isfinite(soil) ? String(soil, 1) : String("missing");
  Serial.printf("[TELEMETRY] %s | T=%.1fC H=%.1f%% Soil=%s (raw=%d) Pump=%s\n",
                ok ? "OK" : "FAIL",
                lastTemp,
                lastHumidity,
                soilStr.c_str(),
                rawSoil,
                pumpOn ? "ON" : "OFF");
}

void setup() {
  writeRelayPin(false);
  pinMode(RELAY_PIN, OUTPUT);
  writeRelayPin(false);  // Guarantee relay OFF before any network activity

  Serial.begin(115200);
  delay(200);
  Serial.println("\n=== PBL4 ESP32-S3 Sensor + Pump Node ===");

  analogReadResolution(12);
  analogSetPinAttenuation(SOIL_PIN, ADC_11db);
  dht.begin();

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  configTime(0, 0, "pool.ntp.org", "time.nist.gov", "time.google.com");

#if MQTT_USE_TLS
  // For strict CA verification, call netClient.setCACert(ROOT_CA_PEM) instead.
  netClient.setInsecure();
#endif
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
  mqtt.setSocketTimeout(2);
  mqtt.setBufferSize(1200);
  mqtt.setCallback(onCommand);
}

void loop() {
  unsigned long now = millis();

  // 1. Read DHT22 first (1-Wire timing safety)
  pollDht22(now);

  // 2. Enforce independent pump safety limits (lease deadline, disconnect, dry-run)
  if (pumpOn) {
    if (WiFi.status() != WL_CONNECTED || !mqtt.connected()) {
      stopRelay("network/MQTT lost");
    } else if (static_cast<long>(now - pumpDeadlineMs) >= 0) {
      stopRelay("lease expired");
    } else if (DRY_RUN_MIN_GAIN_PCT > 0.0f &&
               isfinite(soilAtDryCheck) &&
               now - lastDryCheckMs >= DRY_RUN_CHECK_MS) {
      float currentSoil = readSoilMoisturePercent();
      if (isfinite(currentSoil) && (currentSoil - soilAtDryCheck) < DRY_RUN_MIN_GAIN_PCT) {
        stopRelay("dry-run protection: soil gain < threshold");
      } else {
        lastDryCheckMs = now;
        soilAtDryCheck = currentSoil;
      }
    }
  }

  // 3. Non-blocking Wi-Fi & NTP recovery
  if (WiFi.status() != WL_CONNECTED && now - lastWifiAttemptMs >= WIFI_RECONNECT_MS) {
    lastWifiAttemptMs = now;
    Serial.println("[WIFI] Reconnecting...");
    WiFi.disconnect(false);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }
  if (WiFi.status() == WL_CONNECTED && time(nullptr) < 1700000000 &&
      now - lastNtpRetryMs >= NTP_RETRY_MS) {
    lastNtpRetryMs = now;
    configTime(0, 0, "pool.ntp.org", "time.nist.gov", "time.google.com");
  }

  // 4. Non-blocking MQTT reconnect (only when pump is safely OFF)
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected() && !pumpOn &&
      now - lastMqttAttemptMs >= MQTT_RECONNECT_MS) {
    lastMqttAttemptMs = now;
    bool connected = (strlen(MQTT_USERNAME) > 0)
                         ? mqtt.connect(DEVICE_ID, MQTT_USERNAME, MQTT_PASSWORD)
                         : mqtt.connect(DEVICE_ID);
    if (connected) {
      String cmdTopic = String("smart_garden/") + GREENHOUSE_ID + "/control";
      mqtt.subscribe(cmdTopic.c_str());
      Serial.printf("[MQTT] Connected; subscribed %s\n", cmdTopic.c_str());
      publishFeedback();
    }
  }

  mqtt.loop();

  // 5. Retry pending pump ACK feedback
  if (feedbackPending && now - lastFeedbackMs >= FEEDBACK_RETRY_MS) {
    lastFeedbackMs = now;
    publishFeedback();
  }

  // 6. Periodic sensor telemetry
  if (mqtt.connected() && (lastTelemetryMs == 0 || now - lastTelemetryMs >= TELEMETRY_INTERVAL_MS)) {
    lastTelemetryMs = now;
    publishTelemetry();
  }

  delay(5);
}
