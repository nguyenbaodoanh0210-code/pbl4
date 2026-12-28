#include <Arduino.h>
#include <WiFi.h>
#include <time.h>
#include <DHT.h>
#include <Firebase_ESP_Client.h>
#include "addons/RTDBHelper.h"
#include "config.h"

#ifndef LDR_PIN
  #define LDR_PIN 2
#endif
#ifndef LDR_INVERTED
  #define LDR_INVERTED false
#endif

DHT dht(DHT_PIN, DHTTYPE);

FirebaseData fbdo;
FirebaseAuth auth;
FirebaseConfig config;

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

// Lệnh điều khiển từ App qua Firebase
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
unsigned long lastFbPollTime        = 0;
unsigned long lastFbPushTime        = 0;
unsigned long lastWifiReconnectTime = 0;
unsigned long lastNtpSyncTime       = 0;
unsigned long stateStartTime        = 0;
unsigned long dryRunCheckTime       = 0;
unsigned long manualPumpStartTime   = 0;
float         moistureAtDryCheck    = 0.0;
int           autoPulseCount        = 0;
bool          manualTimedOut        = false;
bool          firebaseControlInit   = false;

// Theo dõi phiên bơm để ghi lịch sử tưới
time_t        pumpStartEpoch        = 0;
unsigned long pumpStartMillis       = 0;
float         soilBefore            = 0.0;
String        pumpSessionType       = "AUTO_STANDARD";

String currentStatusMsg  = "Khoi dong he thong...";
String currentReasonCode = "NORMAL";
bool   currentAlertFlag  = false;
bool   statusChanged     = true;

// Đường dẫn nhánh Firebase (khớp với App Android)
const String PATH_CONTROL = String(DEVICE_BASE_PATH) + "/control";
const String PATH_HISTORY = String(DEVICE_BASE_PATH) + "/history";

// ============================================================
// 1. ĐỒNG BỘ GIỜ NTP, WIFI & PHẦN CỨNG
// ============================================================
void syncNtpTime() {
  configTime(7 * 3600, 0, "time.google.com", "pool.ntp.org", "time.nist.gov");
  Serial.print("Dang dong bo NTP");
  unsigned long t0 = millis();
  while (time(nullptr) < 1700000000 && millis() - t0 < 5000) {
    delay(250);
    Serial.print(".");
  }
  Serial.printf("\n[NTP] Epoch: %lld\n", (long long)time(nullptr));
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
    configTime(7 * 3600, 0, "time.google.com", "pool.ntp.org", "time.nist.gov");
  }
}

const char* getPumpSessionType(SystemState s) {
  switch (s) {
    case STATE_WATERING_RESCUE:   return "AUTO_RESCUE";
    case STATE_MANUAL:            return "MANUAL";
    case STATE_WATERING_STANDARD:
    default:                      return "AUTO_STANDARD";
  }
}

void pushIrrigationHistory(unsigned long durationSec) {
  if (WiFi.status() != WL_CONNECTED || !Firebase.ready()) {
    Serial.println("[HISTORY] Bo qua ghi lich su do mat ket noi mang/Firebase");
    return;
  }

  FirebaseJson histJson;
  histJson.set("type", pumpSessionType);

  if (pumpStartEpoch >= 1700000000) {
    histJson.set("timestamp", (int64_t)pumpStartEpoch * 1000LL);
  } else {
    time_t nowEpoch = time(nullptr);
    if (nowEpoch >= 1700000000) {
      int64_t estStart = ((int64_t)nowEpoch - (int64_t)durationSec) * 1000LL;
      histJson.set("timestamp", estStart);
    } else {
      FirebaseJson serverTs;
      serverTs.set(".sv", "timestamp");
      histJson.set("timestamp", serverTs);
    }
  }

  histJson.set("durationSec", (int)durationSec);
  histJson.set("soilBefore",  round(soilBefore * 10.0) / 10.0);
  histJson.set("soilAfter",   round(soilMoisture * 10.0) / 10.0);

  if (!Firebase.RTDB.pushJSON(&fbdo, PATH_HISTORY, &histJson)) {
    Serial.printf("[LOI history %d] %s\n", fbdo.httpCode(), fbdo.errorReason().c_str());
  } else {
    Serial.printf("[HISTORY] Da ghi lich su (%s, %lus, %.1f%% -> %.1f%%)\n",
                  pumpSessionType.c_str(), durationSec, soilBefore, soilMoisture);
  }
}

void setPump(bool turnOn) {
  if (pumpIsOn != turnOn) {
    if (turnOn) {
      // Bắt đầu phiên bơm (OFF -> ON)
      pumpStartMillis = millis();
      pumpStartEpoch  = time(nullptr);
      soilBefore      = soilMoisture;
      pumpSessionType = getPumpSessionType(currentState);
    } else {
      // Kết thúc phiên bơm (ON -> OFF)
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

  int rawLdr = readAdcAverage(LDR_PIN, 10);
  if (LDR_INVERTED) {
    rawLdr = 4095 - rawLdr;
  }
  lightLux = (float)rawLdr * (60000.0f / 4095.0f);

  // Chỉ đọc DHT22 khi đủ chu kỳ >= 2.5s và không xen ngang tác vụ mạng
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
// 2. ĐỒNG BỘ FIREBASE (CONTROL <-> SENSORS & STATUS)
// ============================================================
void ensureControlPathInitialized() {
  if (firebaseControlInit || WiFi.status() != WL_CONNECTED || !Firebase.ready()) return;

  if (!Firebase.RTDB.pathExisted(&fbdo, PATH_CONTROL)) {
    FirebaseJson initCtrl;
    initCtrl.set("mode", "AUTO");
    initCtrl.set("manualPump", false);
    initCtrl.set("resetError", false);
    if (Firebase.RTDB.setJSON(&fbdo, PATH_CONTROL, &initCtrl)) {
      firebaseControlInit = true;
    }
  } else {
    firebaseControlInit = true;
  }
}

void pollControlFromFirebase() {
  if (WiFi.status() != WL_CONNECTED || !Firebase.ready()) return;
  ensureControlPathInitialized();

  if (Firebase.RTDB.getJSON(&fbdo, PATH_CONTROL)) {
    FirebaseJson &json = fbdo.jsonObject();
    FirebaseJsonData res;

    if (json.get(res, "mode") && res.type == "string") {
      bool newManualMode = (res.stringValue == "MANUAL");
      if (!newManualMode) {
        manualTimedOut = false;
      }
      appManualMode = newManualMode;
    }
    if (json.get(res, "manualPump") && res.type == "boolean") {
      if (res.boolValue) {
        manualTimedOut = false;
      }
      appManualPumpCmd = res.boolValue;
    }
    if (json.get(res, "resetError") && res.type == "boolean" && res.boolValue) {
      appResetCmd = true;
    }
  }
}

void pushSensorsAndStatusToFirebase(unsigned long now) {
  if (WiFi.status() != WL_CONNECTED || !Firebase.ready()) return;

  FirebaseJson serverTs;
  serverTs.set(".sv", "timestamp");

  // 1. Nhánh sensors
  FirebaseJson sensorJson;
  sensorJson.set("soilMoisture", round(soilMoisture * 10.0) / 10.0);
  sensorJson.set("temperature",  round(temperatureC * 10.0) / 10.0);
  sensorJson.set("airHumidity",  round(airHumidity * 10.0) / 10.0);
  sensorJson.set("lightLux",     (int)lightLux);
  sensorJson.set("lastUpdated",  serverTs);
  sensorJson.set("dhtValid",     dhtValid);

  // 2. Nhánh status
  int cooldownLeft = 0;
  if (currentState == STATE_COOLDOWN && now - stateStartTime < COOLDOWN_MS) {
    cooldownLeft = (int)((COOLDOWN_MS - (now - stateStartTime) + 999) / 1000);
  }

  FirebaseJson statusJson;
  statusJson.set("pumpOn",               pumpIsOn);
  statusJson.set("state",                stateToString(currentState));
  statusJson.set("message",              currentStatusMsg);
  statusJson.set("reasonCode",           currentReasonCode);
  statusJson.set("alert",                currentAlertFlag);
  statusJson.set("lockedError",          currentState == STATE_LOCKED_ERROR);
  statusJson.set("cooldownRemainingSec", cooldownLeft);
  statusJson.set("lastUpdated",          serverTs);

  // Gộp 2 nhánh vào 1 request updateNode duy nhất tại DEVICE_BASE_PATH
  FirebaseJson rootJson;
  rootJson.set("sensors", sensorJson);
  rootJson.set("status",  statusJson);

  if (!Firebase.RTDB.updateNode(&fbdo, DEVICE_BASE_PATH, &rootJson)) {
    Serial.printf("[LOI updateNode %d] %s\n", fbdo.httpCode(), fbdo.errorReason().c_str());
  }

  statusChanged = false;
}

// ============================================================
// 3. MA TRẬN QUYẾT ĐỊNH 4 TẦNG + CHẾ ĐỘ THỦ CÔNG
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
      if (WiFi.status() == WL_CONNECTED && Firebase.ready()) {
        FirebaseJson ctrlResetJson;
        ctrlResetJson.set("resetError", false);
        ctrlResetJson.set("manualPump", false);
        ctrlResetJson.set("mode", "AUTO");
        if (!Firebase.RTDB.updateNode(&fbdo, PATH_CONTROL, &ctrlResetJson)) {
          Serial.printf("[LOI reset control %d] %s\n", fbdo.httpCode(), fbdo.errorReason().c_str());
        }
      }
      currentState   = STATE_IDLE;
      autoPulseCount = 0;
      updateStatus("Da Reset he thong, san sang hoat dong", "NORMAL");
    } else {
      updateStatus("CANH BAO: Het nuoc / loi cam bien!", "DRY_RUN_LOCKED", true);
      return;
    }
  }
  if (appResetCmd) {
    appResetCmd = false;
    if (WiFi.status() == WL_CONNECTED && Firebase.ready()) {
      Firebase.RTDB.setBool(&fbdo, PATH_CONTROL + "/resetError", false);
    }
  }

  // TẦNG 1B: CHẾ ĐỘ BƠM THỦ CÔNG (MANUAL OVERRIDE)
  if (appManualMode) {
    currentState   = STATE_MANUAL;
    autoPulseCount = 0;

    if (appManualPumpCmd) {
      if (!pumpIsOn) {
        manualPumpStartTime = now;
        manualTimedOut = false;
      } else if (now - manualPumpStartTime >= MAX_MANUAL_PUMP_MS) {
        manualTimedOut   = true;
        appManualPumpCmd = false;
        setPump(false);
        updateStatus("Da tu dong tat bom thu cong (qua 5 phut)", "MANUAL_TIMEOUT", true);
        if (WiFi.status() == WL_CONNECTED && Firebase.ready()) {
          Firebase.RTDB.setBool(&fbdo, PATH_CONTROL + "/manualPump", false);
        }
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
    currentState   = STATE_IDLE;
    autoPulseCount = 0;
    statusChanged  = true;
  }

  // GIÁM SÁT CHU KỲ BƠM ĐANG CHẠY (Bật 5s -> Tắt & chờ 10s kiểm tra lại)
  if (currentState == STATE_WATERING_RESCUE) {
    if (now - stateStartTime >= RESCUE_PUMP_MS) {
      enterCooldown(now);
    }
    return;
  }

  if (currentState == STATE_WATERING_STANDARD) {
    if ((now - stateStartTime >= STANDARD_PUMP_MS) || (soilMoisture >= SOIL_TARGET_PCT)) {
      enterCooldown(now);
    }
    return;
  }

  // TẦNG 2: CHỐNG NGẬP ÚNG (CHỜ NƯỚC NGẤM 10s RỒI KIỂM TRA LẠI)
  if (currentState == STATE_COOLDOWN) {
    setPump(false);
    if (now - stateStartTime >= COOLDOWN_MS) {
      currentState = STATE_IDLE;
    } else {
      updateStatus("Dang cho nuoc ngam (10s)...", "COOLDOWN");
      return;
    }
  }

  // TẦNG 4A: TƯỚI CỨU NGUY (< 15%, bỏ qua Tầng 3, bật 5s rồi nghỉ 10s)
  if (soilMoisture < SOIL_CRITICAL_PCT) {
    currentState   = STATE_WATERING_RESCUE;
    stateStartTime = now;
    setPump(true);
    updateStatus("KHAN CAP: Dat kho kiet, bom cuu nguy 5s!", "WATERING_RESCUE", true);
    return;
  }

  // TẦNG 3: CHẶN TƯỚI BẢO VỆ SINH HỌC (15% - 40%)
  if (soilMoisture >= SOIL_CRITICAL_PCT && soilMoisture < SOIL_DRY_MAX_PCT) {
    if (dhtValid) {
      if (temperatureC > TEMP_HOT_C) {
        setPump(false);
        autoPulseCount = 0;
        updateStatus("Tam hoan: Nhiet do qua cao, tranh soc nhiet", "BLOCK_TEMP_HIGH");
        return;
      }
      if (airHumidity > AIR_HUM_HIGH_PCT) {
        setPump(false);
        autoPulseCount = 0;
        updateStatus("Tam hoan: Do am khong khi cao, tranh nam", "BLOCK_HUMIDITY_HIGH");
        return;
      }
      if (temperatureC < TEMP_COLD_C) {
        setPump(false);
        autoPulseCount = 0;
        updateStatus("Tam hoan: Nhiet do qua thap", "BLOCK_TEMP_LOW");
        return;
      }
    }

    // Kiểm tra chống chạy khô sau DRY_RUN_MAX_PULSES nhịp (5s bật + 10s kiểm tra lại)
    if (autoPulseCount == 0) {
      moistureAtDryCheck = soilMoisture;
    } else if (autoPulseCount >= DRY_RUN_MAX_PULSES) {
      if ((soilMoisture - moistureAtDryCheck) < MIN_MOISTURE_GAIN) {
        setPump(false);
        autoPulseCount = 0;
        currentState   = STATE_LOCKED_ERROR;
        updateStatus("CANH BAO: Het nuoc / loi cam bien!", "DRY_RUN_LOCKED", true);
        return;
      }
      autoPulseCount     = 0;
      moistureAtDryCheck = soilMoisture;
    }

    // TẦNG 4B: TƯỚI TIÊU CHUẨN (15% - 40% & thời tiết an toàn -> bật 5s rồi nghỉ 10s)
    autoPulseCount++;
    currentState   = STATE_WATERING_STANDARD;
    stateStartTime = now;
    setPump(true);
    updateStatus("Dang tuoi tieu chuan (5s)...", "WATERING_STANDARD");
    return;
  }

  // MẶC ĐỊNH: ĐẤT ĐỦ ẨM (>= 40%)
  setPump(false);
  autoPulseCount = 0;
  currentState   = STATE_IDLE;
  updateStatus("Do am dat on dinh", "NORMAL");
}

// ============================================================
// 4. SETUP & LOOP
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

  config.database_url     = DATABASE_URL;
  config.signer.test_mode = true;
  Firebase.begin(&config, &auth);
  Firebase.reconnectWiFi(true);

  // Tự khởi tạo nhánh control mặc định nếu chưa có (khi đã có mạng)
  ensureControlPathInitialized();

  readAllSensors(millis(), false);
}

void loop() {
  unsigned long now = millis();

  // Đọc cảm biến trước các tác vụ mạng/Firebase để tránh xung đột timing 1-wire của DHT22
  if (now - lastSensorReadTime >= SENSOR_READ_MS) {
    lastSensorReadTime = now;
    readAllSensors(now, true);
  }

  handleWiFiReconnect(now);
  handleNtpSync(now);

  if (now - lastFbPollTime >= FB_POLL_CTRL_MS) {
    lastFbPollTime = now;
    pollControlFromFirebase();
  }

  evaluateDecisionMatrix(now);

  if (statusChanged || (now - lastFbPushTime >= FB_PUSH_DATA_MS)) {
    lastFbPushTime = now;
    pushSensorsAndStatusToFirebase(now);
  }
}