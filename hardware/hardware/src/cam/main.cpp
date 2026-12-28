#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include <WiFiClient.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ========================================================================================================
// 1. CẤU HÌNH MẠNG & ĐỊNH DANH THIẾT BỊ (ESP32-S3 CHỈ DÙNG CHO CAMERA)
// ========================================================================================================
const char* WIFI_SSID        = "HAN";
const char* WIFI_PASSWORD    = "19112006";

const char* SERVER_IP        = "192.168.137.1";
const int   SERVER_PORT      = 8000;

const char* GREENHOUSE_ID    = "garden-outdoor-01";
const char* CAMERA_DEVICE_ID = "ESP32CAM-LETTUCE-01";
const char* DEVICE_TOKEN     = "UP/maSoJ2+8pkBbYUiXqs5h/7cSqw5WvK2yaSaFw8jh6EMvMZuNrGfu5s+hyt8qG";

// MQTT Broker & Topic lệnh Camera
const char* MQTT_BROKER      = "test.mosquitto.org";
const int   MQTT_PORT        = 1883;
const char* TOPIC_CAMERA_CMD = "smart_garden/garden-outdoor-01/camera/cmd";

// ========================================================================================================
// 2. SƠ ĐỒ CHÂN CAMERA (ESP32-S3 N16R8)
// ========================================================================================================
#define PWDN_GPIO_NUM        -1
#define RESET_GPIO_NUM       -1
#define XCLK_GPIO_NUM        15
#define SIOD_GPIO_NUM        4
#define SIOC_GPIO_NUM        5
#define Y9_GPIO_NUM          16
#define Y8_GPIO_NUM          17
#define Y7_GPIO_NUM          18
#define Y6_GPIO_NUM          12
#define Y5_GPIO_NUM          10
#define Y4_GPIO_NUM          8
#define Y3_GPIO_NUM          9
#define Y2_GPIO_NUM          11
#define VSYNC_GPIO_NUM       6
#define HREF_GPIO_NUM        7
#define PCLK_GPIO_NUM        13

#define FLASH_LED_PIN        -1

// ========================================================================================================
// 3. BIẾN TOÀN CỤC
// ========================================================================================================
WiFiClient espClient;
PubSubClient mqttClient(espClient);

const unsigned long MQTT_RETRY_INTERVAL_MS   = 3000;
const unsigned long WIFI_RETRY_INTERVAL_MS   = 10000;
const unsigned long HTTP_RESPONSE_TIMEOUT_MS = 30000;
const size_t        UPLOAD_CHUNK_BYTES       = 2048;

unsigned long lastMqttRetryTime = 0;
unsigned long lastWifiRetryTime = 0;
bool cameraReady = false;

volatile bool pendingCapture = false;
char pendingCaptureId[64]    = "";
char pendingTriggerType[24]  = "MANUAL";

// ========================================================================================================
// 4. KHỞI TẠO CAMERA
// ========================================================================================================
bool initCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer   = LEDC_TIMER_0;
  config.pin_d0       = Y2_GPIO_NUM;
  config.pin_d1       = Y3_GPIO_NUM;
  config.pin_d2       = Y4_GPIO_NUM;
  config.pin_d3       = Y5_GPIO_NUM;
  config.pin_d4       = Y6_GPIO_NUM;
  config.pin_d5       = Y7_GPIO_NUM;
  config.pin_d6       = Y8_GPIO_NUM;
  config.pin_d7       = Y9_GPIO_NUM;
  config.pin_xclk     = XCLK_GPIO_NUM;
  config.pin_pclk     = PCLK_GPIO_NUM;
  config.pin_vsync    = VSYNC_GPIO_NUM;
  config.pin_href     = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn     = PWDN_GPIO_NUM;
  config.pin_reset    = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  if (psramFound()) {
    config.frame_size   = FRAMESIZE_SVGA;
    config.jpeg_quality = 10;
    config.fb_count     = 2;
    config.grab_mode    = CAMERA_GRAB_LATEST;
  } else {
    config.frame_size   = FRAMESIZE_VGA;
    config.jpeg_quality = 16;
    config.fb_count     = 1;
  }

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("[CAMERA] Khoi tao THAT BAI! Ma loi: 0x%x\n", err);
    return false;
  }
  Serial.println(F("[CAMERA] Khoi tao camera THANH CONG!"));
  return true;
}

// ========================================================================================================
// 5. KẾT NỐI WI-FI
// ========================================================================================================
void setupWiFi() {
  if (WiFi.status() == WL_CONNECTED) return;

  Serial.println();
  Serial.print(F("[WiFi] Dang ket noi vao mang: "));
  Serial.println(WIFI_SSID);

  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int retry = 0;
  while (WiFi.status() != WL_CONNECTED && retry < 30) {
    delay(500);
    Serial.print(F("."));
    retry++;
  }

  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println(F("[WiFi] Ket noi THANH CONG!"));
    Serial.print(F("[WiFi] IP ESP32-S3: "));
    Serial.println(WiFi.localIP());
  } else {
    Serial.println(F("\n[WiFi] Khong ket noi duoc Wi-Fi, se thu lai sau..."));
  }
}

// ========================================================================================================
// 6. CHỤP ẢNH & GỬI HTTP POST LÊN FASTAPI (/api/camera/diagnose)
// ========================================================================================================
bool captureAndUploadImage(const char* captureId, const char* triggerType) {
  if (!cameraReady) {
    Serial.println(F("[CAMERA] Bo qua lenh chup vi camera chua san sang."));
    return false;
  }

  Serial.println(F("\n[CHUP ANH] >>> Bat dau chup anh theo lenh tu Web... <<<"));

  // Bo 1 frame dem cu (fb_count = 2) de dam bao lay anh moi nhat
  camera_fb_t* staleFb = esp_camera_fb_get();
  if (staleFb) {
    esp_camera_fb_return(staleFb);
  }

  camera_fb_t* fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println(F("[LOI] Khong lay duoc frame anh tu camera!"));
    return false;
  }
  size_t imageLen = fb->len;
  Serial.printf("[CHUP ANH] Da chup xong! Kich thuoc: %u bytes\n", (unsigned int)imageLen);

  WiFiClient uploadClient;
  Serial.printf("[HTTP] Ket noi toi Web Server %s:%d ...\n", SERVER_IP, SERVER_PORT);
  if (!uploadClient.connect(SERVER_IP, SERVER_PORT)) {
    Serial.println(F("[LOI] Khong ket noi duoc Web Server!"));
    esp_camera_fb_return(fb);
    return false;
  }

  String boundary = "----ESP32CamBoundarySmartGarden";

  String head = "--" + boundary + "\r\n";
  head += "Content-Disposition: form-data; name=\"file\"; filename=\"leaf_scan.jpg\"\r\n";
  head += "Content-Type: image/jpeg\r\n\r\n";

  const char* safeTrigger = (triggerType != nullptr && triggerType[0] != '\0') ? triggerType : "MANUAL";

  String tail = "\r\n--" + boundary + "\r\n";
  tail += "Content-Disposition: form-data; name=\"device_id\"\r\n\r\n";
  tail += String(CAMERA_DEVICE_ID) + "\r\n";
  if (captureId != nullptr && captureId[0] != '\0') {
    tail += "--" + boundary + "\r\n";
    tail += "Content-Disposition: form-data; name=\"capture_id\"\r\n\r\n";
    tail += String(captureId) + "\r\n";
  }
  tail += "--" + boundary + "\r\n";
  tail += "Content-Disposition: form-data; name=\"trigger_type\"\r\n\r\n";
  tail += String(safeTrigger) + "\r\n";
  tail += "--" + boundary + "--\r\n";

  size_t totalLen = head.length() + imageLen + tail.length();

  uploadClient.print(String("POST /api/camera/diagnose HTTP/1.1\r\n") +
                     "Host: " + SERVER_IP + ":" + SERVER_PORT + "\r\n" +
                     "User-Agent: ESP32-S3-CameraOnly\r\n" +
                     "X-Device-Token: " + DEVICE_TOKEN + "\r\n" +
                     "Content-Type: multipart/form-data; boundary=" + boundary + "\r\n" +
                     "Content-Length: " + totalLen + "\r\n" +
                     "Connection: close\r\n\r\n");

  size_t headWritten = uploadClient.print(head);
  if (headWritten != head.length()) {
    Serial.println(F("[LOI] Khong gui du phan header multipart!"));
    esp_camera_fb_return(fb);
    uploadClient.stop();
    return false;
  }

  size_t sentBytes = 0;
  while (sentBytes < imageLen) {
    size_t remaining = imageLen - sentBytes;
    size_t toSend = remaining < UPLOAD_CHUNK_BYTES ? remaining : UPLOAD_CHUNK_BYTES;
    size_t written = uploadClient.write(fb->buf + sentBytes, toSend);
    if (written == 0) {
      Serial.printf("[LOI] Mat ket noi TCP khi gui anh (%u/%u bytes)!\n",
                    (unsigned int)sentBytes, (unsigned int)imageLen);
      break;
    }
    sentBytes += written;
  }

  esp_camera_fb_return(fb);

  if (sentBytes != imageLen) {
    uploadClient.stop();
    return false;
  }

  size_t tailWritten = uploadClient.print(tail);
  if (tailWritten != tail.length()) {
    Serial.println(F("[LOI] Khong gui du phan cuoi multipart!"));
    uploadClient.stop();
    return false;
  }

  Serial.println(F("[HTTP] Dang cho phan hoi tu AI..."));
  bool ok = false;
  bool gotStatus = false;
  String statusLine = "";
  unsigned long timeout = millis();
  while ((uploadClient.connected() || uploadClient.available()) && millis() - timeout < HTTP_RESPONSE_TIMEOUT_MS) {
    if (uploadClient.available()) {
      statusLine = uploadClient.readStringUntil('\n');
      statusLine.trim();
      gotStatus = true;
      Serial.print(F("[HTTP] Status: "));
      Serial.println(statusLine);
      ok = statusLine.startsWith("HTTP/1.1 200") ||
           statusLine.startsWith("HTTP/1.1 201") ||
           statusLine.startsWith("HTTP/1.0 200") ||
           statusLine.startsWith("HTTP/1.0 201");
      break;
    }
    delay(10);
  }

  if (!gotStatus) {
    Serial.println(F("[LOI] Qua thoi gian cho phan hoi HTTP (30s)!"));
  } else if (ok) {
    Serial.println(F("[HTTP] >>> GUI ANH & CHAN DOAN AI THANH CONG! <<<"));
  } else {
    // Bo qua response headers de in body loi ngan
    unsigned long errTimeout = millis();
    while ((uploadClient.connected() || uploadClient.available()) && millis() - errTimeout < 2000) {
      if (uploadClient.available()) {
        String line = uploadClient.readStringUntil('\n');
        if (line == "\r" || line.length() == 0) break;
      } else {
        delay(5);
      }
    }
    String errBody = "";
    unsigned long bodyTimeout = millis();
    while ((uploadClient.connected() || uploadClient.available()) && errBody.length() < 256 && millis() - bodyTimeout < 2000) {
      if (uploadClient.available()) {
        errBody += (char)uploadClient.read();
      } else {
        delay(5);
      }
    }
    errBody.trim();
    if (errBody.length() > 0) {
      Serial.print(F("[HTTP] Loi tu server: "));
      Serial.println(errBody);
    }
  }

  uploadClient.stop();
  return ok;
}

// ========================================================================================================
// 8. XỬ LÝ LỆNH CAMERA NHẬN TỪ MQTT
// ========================================================================================================
void onMqttMessage(char* topic, byte* payload, unsigned int length) {
  char message[1024];
  if (length >= sizeof(message)) {
    Serial.printf("[MQTT] Payload qua dai (%u bytes), bo qua!\n", length);
    return;
  }
  memcpy(message, payload, length);
  message[length] = '\0';

  StaticJsonDocument<1024> doc;
  DeserializationError err = deserializeJson(doc, message);
  if (err) {
    Serial.printf("[MQTT] Loi deserializeJson: %s\n", err.c_str());
    return;
  }

  if (strcmp(topic, TOPIC_CAMERA_CMD) == 0) {
    const char* action = doc["command"] | doc["action"];
    const char* targetDevice = doc["device_id"];
    if (action && (strcmp(action, "CAPTURE") == 0 || strcmp(action, "TRIGGER") == 0)) {
      if (!targetDevice || strlen(targetDevice) == 0 || strcmp(targetDevice, CAMERA_DEVICE_ID) == 0) {
        const char* capId = doc["capture_id"] | "";
        const char* trig  = doc["trigger_type"] | "MANUAL";
        snprintf(pendingCaptureId, sizeof(pendingCaptureId), "%s", capId);
        snprintf(pendingTriggerType, sizeof(pendingTriggerType), "%s", (trig[0] != '\0') ? trig : "MANUAL");
        pendingCapture = true;
        Serial.printf("[MQTT] Da xep hang chup anh (capture_id=%s, trigger_type=%s)\n",
                      pendingCaptureId[0] != '\0' ? pendingCaptureId : "(none)",
                      pendingTriggerType);
      }
    }
  }
}

void reconnectMQTT() {
  if (mqttClient.connected() || WiFi.status() != WL_CONNECTED) return;

  unsigned long now = millis();
  if (lastMqttRetryTime != 0 && (now - lastMqttRetryTime < MQTT_RETRY_INTERVAL_MS)) return;
  lastMqttRetryTime = now;

  Serial.print(F("[MQTT] Dang ket noi toi Broker... "));
  String clientId = "ESP32S3-Cam-" + String((uint32_t)ESP.getEfuseMac(), HEX);
  if (mqttClient.connect(clientId.c_str())) {
    Serial.println(F("THANH CONG!"));
    mqttClient.subscribe(TOPIC_CAMERA_CMD);
  } else {
    Serial.printf("That bai (rc=%d) -> Thu lai sau %lus...\n",
                  mqttClient.state(), MQTT_RETRY_INTERVAL_MS / 1000UL);
  }
}

// ========================================================================================================
// 9. SETUP & LOOP
// ========================================================================================================
void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println(F("\n=========================================================="));
  Serial.println(F("        ESP32-S3 CAMERA ONLY: MQTT + AI DIAGNOSE"));
  Serial.println(F("=========================================================="));

  cameraReady = initCamera();

  setupWiFi();

  mqttClient.setBufferSize(1024);
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  mqttClient.setCallback(onMqttMessage);
}

void loop() {
  unsigned long now = millis();
  if (WiFi.status() != WL_CONNECTED) {
    if (lastWifiRetryTime == 0 || (now - lastWifiRetryTime >= WIFI_RETRY_INTERVAL_MS)) {
      lastWifiRetryTime = now;
      setupWiFi();
    }
  }

  if (!mqttClient.connected()) {
    reconnectMQTT();
  } else {
    mqttClient.loop();
  }

  if (pendingCapture) {
    char localCapId[64];
    char localTrigType[24];
    snprintf(localCapId, sizeof(localCapId), "%s", pendingCaptureId);
    snprintf(localTrigType, sizeof(localTrigType), "%s", pendingTriggerType);
    pendingCapture = false;
    captureAndUploadImage(localCapId, localTrigType);
  }
}
