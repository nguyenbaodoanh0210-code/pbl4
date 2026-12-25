#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClient.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <time.h>
#include <DHT.h>
#include "config.h"

// ============================================================
// GIÁ TRỊ MẶC ĐỊNH CHO MQTT & LDR (NẾU CHƯA KHAI BÁO TRONG config.h)
// ============================================================
#ifndef LDR_PIN
  #define LDR_PIN                34   // Chân ADC cho cảm biến ánh sáng LDR (đổi theo mạch thực tế)
#endif

#ifndef SENSOR_DEVICE_ID
  #define SENSOR_DEVICE_ID       "NODEMCU-CHILI-01"
#endif

#ifndef DEVICE_TOKEN
  #define DEVICE_TOKEN           "UP/maSoJ2+8pkBbYUiXqs5h/7cSqw5WvK2yaSaFw8jh6EMvMZuNrGfu5s+hyt8qG"
#endif

#ifndef MQTT_BROKER
  #define MQTT_BROKER            "test.mosquitto.org"
#endif

#ifndef MQTT_PORT
  #define MQTT_PORT              1883
#endif

#ifndef TOPIC_SENSORS
  #define TOPIC_SENSORS          "smart_greenhouse/24T_Nhat1/sensors"
#endif

#ifndef TOPIC_PUMP_CMD
  #define TOPIC_PUMP_CMD         "smart_garden/garden-outdoor-01/control"
#endif

#ifndef TOPIC_PUMP_STATUS
  #define TOPIC_PUMP_STATUS      "smart_garden/garden-outdoor-01/status"
#endif

#ifndef TOPIC_PUMP_HISTORY
  #define TOPIC_PUMP_HISTORY     "smart_garden/garden-outdoor-01/history"
#endif

#ifndef MQTT_SEND_INTERVAL_MS
  #define MQTT_SEND_INTERVAL_MS  15000
#endif

#ifndef MQTT_RECONNECT_MS
  #define MQTT_RECONNECT_MS      3000
#endif

// ============================================================
// KHỞI TẠO ĐỐI TƯỢNG & TRẠNG THÁI HỆ THỐNG
// ============================================================
DHT dht(DHT_PIN, DHTTYPE);

WiFiClient espClient;
PubSubClient mqttClient(espClient);

enum SystemState {
  STATE_IDLE,
  STATE_WATERING_STANDARD,
  STATE_WATERING_RESCUE,
  STATE_COOLDOWN,
  STATE_LOCKED_ERROR,
  STATE_MANUAL
};

SystemState currentState = STATE_IDLE;
bool pumpIsOn            = false;

// Lệnh điều khiển từ Web qua MQTT
bool appManualMode       = false;
bool appManualPumpCmd    = false;
bool appResetCmd         = false;

// Dữ liệu cảm biến
float soilMoisture       = 50.0;
float temperatureC       = 25.0;
float airHumidity        = 60.0;
float lightLux           = 0.0;
bool  dhtValid           = false;
int   dhtFailCount       = 0;

// Biến đếm thời gian (non-blocking)
unsigned long lastSensorReadTime    = 0;
unsigned long lastDhtReadTime       = 0;
unsigned long lastMqttPushTime      = 0;
unsigned long lastMqttReconnectTime = 0;
unsigned long lastWifiReconnectTime = 0;
unsigned long lastNtpSyncTime       = 0;
unsigned long stateStartTime        = 0;
unsigned long dryRunCheckTime       = 0;
unsigned long manualPumpStartTime   = 0;
float         moistureAtDryCheck    = 0.0;
bool          manualTimedOut        = false;

// Theo dõi phiên bơm để ghi lịch sử tưới
time_t        pumpStartEpoch        = 0;
unsigned long pumpStartMillis       = 0;
float         soilBefore            = 0.0;
String        pumpSessionType       = "AUTO_STANDARD";

String currentStatusMsg  = "Khoi dong he thong...";
String currentReasonCode = "NORMAL";
bool   currentAlertFlag  = false;
bool   statusChanged     = true;

// ============================================================
// 1. ĐỒNG BỘ GIỜ NTP (UTC ISO 8601), WIFI & MQTT
// ============================================================
void syncNtpTime() {
  configTime(0, 0, "pool.ntp.org", "time.nist.gov", "time.google.com");
  Serial.print("Dang dong bo NTP (UTC)");
  unsigned long t0 = millis();
  while (time(nullptr) < 1700000000 && millis() - t0 < 5000) {
    delay(250);
    Serial.print(".");
  }
  Serial.printf("\n[NTP] Epoch: %lld\n", (long long)time(nullptr));
}

bool getIsoTimestamp(char* outBuf, size_t bufSize) {
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo, 200)) return false;
  strftime(outBuf, bufSize, "%Y-%m-%dT%H:%M:%SZ", &timeinfo);
  return true;
}

void handleWiFiReconnect(unsigned long now) {
  if (WiFi.status() == WL_CONNECTED) return;
  if (now - lastWifiReconnectTime >= WIFI_RECONNECT_MS) {
    lastWifiReconnectTime = now;
    Serial.println("[WIFI] Mat ket noi, dang thu ket noi lai (non-blocking)...");
    WiFi.disconnect(false);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  }
}

void handleNtpSync(unsigned long now) {
  if (WiFi.status() != WL_CONNECTED) return;
  if (time(nullptr) >= 1700000000) return;
  if (now - lastNtpSyncTime >= NTP_RETRY_MS) {
    lastNtpSyncTime = now;
    Serial.println("[NTP] Chua co gio chuan, goi lai configTime()...");
    configTime(0, 0, "pool.ntp.org", "time.nist.gov", "time.google.com");
  }
}

void handleMqttReconnect(unsigned long now) {
  if (WiFi.status() != WL_CONNECTED) return;
  if (mqttClient.connected()) return;

  if (now - lastMqttReconnectTime >= MQTT_RECONNECT_MS) {
    lastMqttReconnectTime = now;
    Serial.print("[MQTT] Dang ket noi toi Broker... ");
    String clientId = "ESP32-SensorPump-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqttClient.connect(clientId.c_str())) {
      Serial.println("THANH CONG!");
      mqttClient.subscribe(TOPIC_PUMP_CMD);
      statusChanged = true;
    } else {
      Serial.printf("That bai (rc=%d)\n", mqttClient.state());
    }
  }
}

// ============================================================
// 2. PHẦN CỨNG BƠM, LỊCH SỬ & CẢM BIẾN
// ============================================================
const char* getPumpSessionType(SystemState s) {
  switch (s) {
    case STATE_WATERING_RESCUE:   return "AUTO_RESCUE";
    case STATE_MANUAL:            return "MANUAL";
    case STATE_WATERING_STANDARD:
    default:                      return "AUTO_STANDARD";
  }
}

void pushIrrigationHistory(unsigned long durationSec) {
  if (WiFi.status() != WL_CONNECTED || !mqttClient.connected()) {
    Serial.println("[HISTORY] Bo qua ghi lich su do mat ket noi mang/MQTT");
    return;
  }

  StaticJsonDocument<384> doc;
  doc["device_token"] = DEVICE_TOKEN;
  doc["device_id"]    = SENSOR_DEVICE_ID;
  doc["type"]         = pumpSessionType;

  if (pumpStartEpoch >= 1700000000) {
    doc["timestamp"] = (int64_t)pumpStartEpoch * 1000LL;
  } else {
    time_t nowEpoch = time(nullptr);
    if (nowEpoch >= 1700000000) {
      doc["timestamp"] = ((int64_t)nowEpoch - (int64_t)durationSec) * 1000LL;
    }
  }

  doc["durationSec"] = (int)durationSec;
  doc["soilBefore"]  = round(soilBefore * 10.0) / 10.0;
  doc["soilAfter"]   = round(soilMoisture * 10.0) / 10.0;

  char jsonBuffer[384];
  serializeJson(doc, jsonBuffer);

  if (mqttClient.publish(TOPIC_PUMP_HISTORY, jsonBuffer)) {
    Serial.printf("[HISTORY] Da gui lich su MQTT (%s, %lus, %.1f%% -> %.1f%%)\n",
                  pumpSessionType.c_str(), durationSec, soilBefore, soilMoisture);
  } else {
    Serial.println("[HISTORY] Loi gui lich su qua MQTT!");
  }
}

void setPump(bool turnOn) {
  if (pumpIsOn != turnOn) {
    if (turnOn) {
      pumpStartMillis = millis();
      pumpStartEpoch  = time(nullptr);
      soilBefore      = soilMoisture;
      pumpSessionType = getPumpSessionType(currentState);
    } else {
      unsigned long durationMs = millis() - pumpStartMillis;
      if (durationMs >= HISTORY_MIN_PUMP_MS) {
        pushIrrigationHistory(durationMs / 1000);
      }
    }
    pumpIsOn = turnOn;
    statusChanged = true;
  }
  digitalWrite(RELAY_PIN, RELAY_ACTIVE_LOW ? (turnOn ? LOW : HIGH) : (turnOn ? HIGH : LOW));
}

int readAdcAverage(uint8_t pin, int samples = 10) {
  long sum = 0;
  for (int i = 0; i < samples; i++) {
    sum += analogRead(pin);
    delay(2);
  }
  return sum / samples;
}

void readAllSensors(unsigned long now, bool allowDhtRead = true) {
  int rawSoil = readAdcAverage(SOIL_PIN);
  soilMoisture = constrain((float)map(rawSoil, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100), 0.0f, 100.0f);

  int rawLdr = analogRead(LDR_PIN);
  lightLux = (float)rawLdr * (60000.0f / 4095.0f);

  if (allowDhtRead && (now - lastDhtReadTime >= DHT_READ_MS)) {
    lastDhtReadTime = now;
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    if (!isnan(t) && !isnan(h)) {
      temperatureC = t;
      airHumidity  = h;
      dhtValid     = true;
      dhtFailCount = 0;
    } else {
      dhtFailCount++;
      if (dhtFailCount >= DHT_MAX_FAIL_COUNT) {
        if (dhtValid) {
          Serial.printf("[DHT] Loi doc cam bien %d lan lien tiep -> dhtValid = false\n", dhtFailCount);
        }
        dhtValid = false;
      } else {
        Serial.printf("[DHT] Loi thoang qua (%d/%d), giu gia tri cu\n", dhtFailCount, DHT_MAX_FAIL_COUNT);
      }
    }
  }
}

void updateStatus(const String& msg, const String& reasonCode, bool isAlert = false) {
  if (msg != currentStatusMsg || reasonCode != currentReasonCode || isAlert != currentAlertFlag) {
    currentStatusMsg  = msg;
    currentReasonCode = reasonCode;
    currentAlertFlag  = isAlert;
    statusChanged     = true;
    Serial.printf("[STATUS%s][%s] %s | Dat: %.1f%% | Nhiet: %.1fC | AmKK: %.1f%% | Sang: %d Lux | Bom: %s\n",
                  isAlert ? "!" : "", reasonCode.c_str(), msg.c_str(), soilMoisture, temperatureC,
                  airHumidity, (int)lightLux, pumpIsOn ? "ON" : "OFF");
  }
}

const char* stateToString(SystemState s) {
  switch (s) {
    case STATE_IDLE:              return "IDLE";
    case STATE_WATERING_STANDARD: return "WATERING_STANDARD";
    case STATE_WATERING_RESCUE:   return "WATERING_RESCUE";
    case STATE_COOLDOWN:          return "COOLDOWN";
    case STATE_LOCKED_ERROR:      return "LOCKED_ERROR";
    case STATE_MANUAL:            return "MANUAL";
    default:                      return "UNKNOWN";
  }
}

void enterCooldown(unsigned long now) {
  setPump(false);
  currentState   = STATE_COOLDOWN;
  stateStartTime = now;
  updateStatus("Dang cho nuoc ngam...", "COOLDOWN");
}

// ============================================================
// 3. GIAO TIẾP MQTT VỚI WEB (NHẬN LỆNH & GỬI CẢM BIẾN / TRẠNG THÁI)
// ============================================================
void onMqttMessage(char* topic, byte* payload, unsigned int length) {
  char message[320];
  if (length >= sizeof(message)) length = sizeof(message) - 1;
  memcpy(message, payload, length);
  message[length] = '\0';

  StaticJsonDocument<320> doc;
  if (deserializeJson(doc, message)) return;

  if (strcmp(topic, TOPIC_PUMP_CMD) == 0) {
    // Hỗ trợ cả schema của Web (control_mode / is_on / reset_error) và schema cũ (mode / manualPump / resetError)
    const char* mode = doc["control_mode"] | doc["mode"];
    if (mode) {
      bool newManualMode = (strcmp(mode, "MANUAL") == 0);
      if (!newManualMode) {
        manualTimedOut = false;
      }
      appManualMode = newManualMode;
    }

    if (doc.containsKey("is_on") || doc.containsKey("manualPump")) {
      bool cmdOn = doc.containsKey("is_on") ? doc["is_on"].as<bool>() : doc["manualPump"].as<bool>();
      if (cmdOn) {
        manualTimedOut = false;
      }
      appManualPumpCmd = cmdOn;
    }

    if (doc["reset_error"] | doc["resetError"] | false) {
      appResetCmd = true;
    }

    statusChanged = true;
    Serial.printf("[MQTT CMD] mode=%s | pump=%s | reset=%s\n",
                  appManualMode ? "MANUAL" : "AUTO",
                  appManualPumpCmd ? "ON" : "OFF",
                  appResetCmd ? "YES" : "NO");
  }
}

void publishSensorsToMqtt() {
  if (WiFi.status() != WL_CONNECTED || !mqttClient.connected()) return;
  if (!dhtValid) return;

  char isoTs[32];
  if (!getIsoTimestamp(isoTs, sizeof(isoTs))) {
    Serial.println("[NTP] Chua co thoi gian UTC nen tam bo qua goi tin cam bien.");
    return;
  }

  StaticJsonDocument<384> doc;
  doc["device_token"]  = DEVICE_TOKEN;
  doc["device_id"]     = SENSOR_DEVICE_ID;
  doc["timestamp"]     = isoTs;
  doc["temperature"]   = serialized(String(temperatureC, 1));
  doc["humidity"]      = serialized(String(airHumidity, 1));
  doc["soil_moisture"] = serialized(String(soilMoisture, 1));
  doc["light_level"]   = (int)lightLux;

  char jsonBuffer[384];
  serializeJson(doc, jsonBuffer);

  if (mqttClient.publish(TOPIC_SENSORS, jsonBuffer)) {
    Serial.println("[MQTT] Da gui du lieu cam bien thanh cong!");
  } else {
    Serial.println("[MQTT] Loi gui du lieu cam bien!");
  }
}

void publishStatusToMqtt(unsigned long now) {
  if (WiFi.status() != WL_CONNECTED || !mqttClient.connected()) return;

  int cooldownLeft = 0;
  if (currentState == STATE_COOLDOWN && now - stateStartTime < COOLDOWN_MS) {
    cooldownLeft = (COOLDOWN_MS - (now - stateStartTime)) / 1000;
  }

  StaticJsonDocument<448> doc;
  doc["device_token"]         = DEVICE_TOKEN;
  doc["device_id"]            = SENSOR_DEVICE_ID;
  doc["pumpOn"]               = pumpIsOn;
  doc["state"]                = stateToString(currentState);
  doc["message"]              = currentStatusMsg;
  doc["reasonCode"]           = currentReasonCode;
  doc["alert"]                = currentAlertFlag;
  doc["lockedError"]          = (currentState == STATE_LOCKED_ERROR);
  doc["cooldownRemainingSec"] = cooldownLeft;
  doc["dhtValid"]             = dhtValid;

  char jsonBuffer[448];
  serializeJson(doc, jsonBuffer);

  if (!mqttClient.publish(TOPIC_PUMP_STATUS, jsonBuffer)) {
    Serial.println("[MQTT] Loi gui trang thai bom!");
  }

  statusChanged = false;
}

// ============================================================
// 4. MA TRẬN QUYẾT ĐỊNH 4 TẦNG + CHẾ ĐỘ THỦ CÔNG
// ============================================================
void evaluateDecisionMatrix(unsigned long now) {
  // TẦNG 1A: AN TOÀN PHẦN CỨNG (KHÓA LỖI HẾT NƯỚC / CẢM BIẾN)
  if (currentState == STATE_LOCKED_ERROR) {
    setPump(false);
    if (appResetCmd) {
      appResetCmd      = false;
      appManualPumpCmd = false;
      appManualMode    = false;
      manualTimedOut   = false;
      currentState     = STATE_IDLE;
      updateStatus("Da Reset he thong, san sang hoat dong", "NORMAL");
    } else {
      updateStatus("CANH BAO: Het nuoc / loi cam bien!", "DRY_RUN_LOCKED", true);
      return;
    }
  }
  if (appResetCmd) {
    appResetCmd = false;
  }

  // TẦNG 1B: CHẾ ĐỘ BƠM THỦ CÔNG (MANUAL OVERRIDE)
  if (appManualMode) {
    currentState = STATE_MANUAL;

    if (appManualPumpCmd) {
      if (!pumpIsOn) {
        manualPumpStartTime = now;
        manualTimedOut = false;
      } else if (now - manualPumpStartTime >= MAX_MANUAL_PUMP_MS) {
        manualTimedOut   = true;
        appManualPumpCmd = false;
        setPump(false);
        updateStatus("Da tu dong tat bom thu cong (qua 5 phut)", "MANUAL_TIMEOUT", true);
        return;
      }
      setPump(true);
      updateStatus("Che do Thu cong: Dang BAT bom", "MANUAL_ON");
    } else {
      setPump(false);
      if (manualTimedOut) {
        updateStatus("Da tu dong tat bom thu cong (qua 5 phut)", "MANUAL_TIMEOUT", true);
      } else {
        updateStatus("Che do Thu cong: Dang TAT bom", "MANUAL_OFF");
      }
    }
    return;
  } else if (currentState == STATE_MANUAL) {
    manualTimedOut = false;
    setPump(false);
    currentState = STATE_IDLE;
    statusChanged = true;
  }

  // GIÁM SÁT CHU KỲ BƠM ĐANG CHẠY
  if (currentState == STATE_WATERING_RESCUE) {
    if (now - stateStartTime >= RESCUE_PUMP_MS) {
      enterCooldown(now);
    }
    return;
  }

  if (currentState == STATE_WATERING_STANDARD) {
    if (now - dryRunCheckTime >= DRY_RUN_CHECK_MS) {
      if ((soilMoisture - moistureAtDryCheck) < MIN_MOISTURE_GAIN) {
        setPump(false);
        currentState = STATE_LOCKED_ERROR;
        updateStatus("CANH BAO: Het nuoc / loi cam bien!", "DRY_RUN_LOCKED", true);
        return;
      }
      dryRunCheckTime    = now;
      moistureAtDryCheck = soilMoisture;
    }

    if (soilMoisture >= SOIL_TARGET_PCT) {
      enterCooldown(now);
    }
    return;
  }

  // TẦNG 2: CHỐNG NGẬP ÚNG (CHỜ NƯỚC NGẤM 60s)
  if (currentState == STATE_COOLDOWN) {
    setPump(false);
    if (now - stateStartTime >= COOLDOWN_MS) {
      currentState = STATE_IDLE;
    } else {
      updateStatus("Dang cho nuoc ngam...", "COOLDOWN");
      return;
    }
  }

  // TẦNG 4A: TƯỚI CỨU NGUY (< 15%, bỏ qua Tầng 3)
  if (soilMoisture < SOIL_CRITICAL_PCT) {
    currentState   = STATE_WATERING_RESCUE;
    stateStartTime = now;
    setPump(true);
    updateStatus("KHAN CAP: Dat kho kiet, bom 3s!", "WATERING_RESCUE", true);
    return;
  }

  // TẦNG 3: CHẶN TƯỚI BẢO VỆ SINH HỌC (15% - 40%)
  if (soilMoisture >= SOIL_CRITICAL_PCT && soilMoisture < SOIL_DRY_MAX_PCT) {
    if (dhtValid) {
      if (temperatureC > TEMP_HOT_C) {
        setPump(false);
        updateStatus("Tam hoan: Nhiet do qua cao, tranh soc nhiet", "BLOCK_TEMP_HIGH");
        return;
      }
      if (airHumidity > AIR_HUM_HIGH_PCT) {
        setPump(false);
        updateStatus("Tam hoan: Do am khong khi cao, tranh nam", "BLOCK_HUMIDITY_HIGH");
        return;
      }
      if (temperatureC < TEMP_COLD_C) {
        setPump(false);
        updateStatus("Tam hoan: Nhiet do qua thap", "BLOCK_TEMP_LOW");
        return;
      }
    }

    // TẦNG 4B: TƯỚI TIÊU CHUẨN (15% - 40% & thời tiết an toàn)
    currentState       = STATE_WATERING_STANDARD;
    stateStartTime     = now;
    dryRunCheckTime    = now;
    moistureAtDryCheck = soilMoisture;
    setPump(true);
    updateStatus("Dang tuoi tieu chuan...", "WATERING_STANDARD");
    return;
  }

  // MẶC ĐỊNH: ĐẤT ĐỦ ẨM (>= 40%)
  setPump(false);
  currentState = STATE_IDLE;
  updateStatus("Do am dat on dinh", "NORMAL");
}

// ============================================================
// 5. SETUP & LOOP
// ============================================================
void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);

  pinMode(RELAY_PIN, OUTPUT);
  setPump(false);
  dht.begin();

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Dang ket noi WiFi");
  unsigned long wifiStart = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - wifiStart < WIFI_CONNECT_TIMEOUT_MS) {
    delay(300);
    Serial.print(".");
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\n[OK] WiFi IP: %s\n", WiFi.localIP().toString().c_str());
    syncNtpTime();
  } else {
    Serial.println("\n[WARN] Khong ket noi duoc WiFi trong 15s, chuyen sang che do offline an toan!");
  }

  mqttClient.setBufferSize(512);
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setCallback(onMqttMessage);

  readAllSensors(millis(), false);
}

void loop() {
  unsigned long now = millis();

  if (now - lastSensorReadTime >= SENSOR_READ_MS) {
    lastSensorReadTime = now;
    readAllSensors(now, true);
  }

  handleWiFiReconnect(now);
  handleNtpSync(now);
  handleMqttReconnect(now);
  if (mqttClient.connected()) {
    mqttClient.loop();
  }

  evaluateDecisionMatrix(now);

  if (statusChanged) {
    publishStatusToMqtt(now);
  }

  if (now - lastMqttPushTime >= MQTT_SEND_INTERVAL_MS || lastMqttPushTime == 0) {
    lastMqttPushTime = now;
    publishSensorsToMqtt();
    publishStatusToMqtt(now);
  }
}