#pragma once
// Copy to config.h (ignored). API and camera must use the same private broker.
const char* WIFI_SSID = "YOUR_WIFI";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* SERVER_IP = "192.168.1.8"; // LAN IP (or Cloud HTTPS domain, e.g. pbl4-greenhouse-api.onrender.com)
const int SERVER_PORT = 8000;          // 8000 for local LAN HTTP, 443 for Cloud HTTPS
#define SERVER_USE_TLS 0               // Set to 1 when uploading directly to Cloud HTTPS (port 443)
const char* GREENHOUSE_ID = "YOUR_GARDEN_ID";
const char* DEVICE_ID = "YOUR_CAMERA_ID";
const char* DEVICE_TOKEN = "YOUR_DEVICE_INGEST_TOKEN";
const char* MQTT_BROKER = "192.168.1.10";
const int MQTT_PORT = 1883;
const char* MQTT_USERNAME = "YOUR_BROKER_USER";
const char* MQTT_PASSWORD = "YOUR_BROKER_PASSWORD";
