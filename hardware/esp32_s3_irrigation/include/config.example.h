#pragma once
// Copy this file to include/config.h (ignored by Git) and fill real credentials.
// Verified hardware pinout from VDK (ESP32-S3-DevKitC-1).

// 1. Wi-Fi & MQTT Broker (must match api/.env or Cloud env vars)
const char* WIFI_SSID     = "YOUR_WIFI";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

const char* MQTT_BROKER   = "test.mosquitto.org";
const int   MQTT_PORT     = 1883; // Use 8883 when MQTT_USE_TLS is 1
const char* MQTT_USERNAME = "";
const char* MQTT_PASSWORD = "";
#define MQTT_USE_TLS 0 // Set to 1 for HiveMQ Cloud / TLS broker on port 8883

// 2. PBL4 Garden & Device Identity (must exist & be ACTIVE in Neon PostgreSQL)
const char* GREENHOUSE_ID = "YOUR_GARDEN_ID";
const char* DEVICE_ID     = "YOUR_SENSOR_AND_RELAY_ID";
const char* DEVICE_TOKEN  = "YOUR_DEVICE_INGEST_TOKEN";
const char* SENSOR_TOPIC  = "smart_greenhouse/24T_Nhat1/sensors";

// 3. Verified ESP32-S3-DevKitC-1 Pinout (from VDK real hardware)
#define RELAY_PIN        4       // Pump Relay (jumper H -> Active HIGH on 3.3V ESP32-S3)
#define RELAY_ACTIVE_LOW false   // Set true only if relay module is verified Active-LOW at 3.3V
#define DHT_PIN          5       // DHT22 1-Wire
#define DHTTYPE          DHT22
#define SOIL_PIN         6       // Capacitive Soil Moisture v2.0.0 on ADC1 (Wi-Fi safe), 3.3V
#define LIGHT_PIN        -1      // Optional calibrated light sensor pin (-1 = not installed)

// 4. Soil Moisture Calibration (12-bit ADC 0..4095, verified in VDK)
#define SOIL_DRY_RAW     3200    // Air dry reading -> 0%
#define SOIL_WET_RAW     1350    // Submerged reading -> 100%

// 5. Hardware Safety Guardrails
// Keep false until relay cutoff, power isolation, and pump flow are physically verified.
const bool HARDWARE_VERIFIED = false;
#define MAX_PUMP_SECONDS       120    // Hard lease ceiling per command (seconds)
#define DRY_RUN_CHECK_MS       15000  // Check soil moisture gain after 15s pumping
#define DRY_RUN_MIN_GAIN_PCT   3.0f   // Stop pump early if soil gain < 3% after 15s (set 0 to disable)
#define TELEMETRY_INTERVAL_MS  15000  // Telemetry publish period (ms)
