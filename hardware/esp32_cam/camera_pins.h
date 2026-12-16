#pragma once
// ESP32-S3 wiring supplied in PBL4.zip. This is a specific OV2640 pin map,
// not a claim that every S3 camera board uses these pins.
#if defined(CONFIG_IDF_TARGET_ESP32S3)
#define CAMERA_BOARD_NAME "ESP32-S3 (team OV2640 wiring)"
#define PWDN_GPIO_NUM  -1
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  15
#define SIOD_GPIO_NUM  4
#define SIOC_GPIO_NUM  5
#define Y9_GPIO_NUM    16
#define Y8_GPIO_NUM    17
#define Y7_GPIO_NUM    18
#define Y6_GPIO_NUM    12
#define Y5_GPIO_NUM    10
#define Y4_GPIO_NUM    8
#define Y3_GPIO_NUM    9
#define Y2_GPIO_NUM    11
#define VSYNC_GPIO_NUM 6
#define HREF_GPIO_NUM  7
#define PCLK_GPIO_NUM  13
#define FLASH_LED_PIN  2
#elif defined(CONFIG_IDF_TARGET_ESP32)
#define CAMERA_BOARD_NAME "ESP32-CAM AI-Thinker"
#define PWDN_GPIO_NUM  32
#define RESET_GPIO_NUM -1
#define XCLK_GPIO_NUM  0
#define SIOD_GPIO_NUM  26
#define SIOC_GPIO_NUM  27
#define Y9_GPIO_NUM    35
#define Y8_GPIO_NUM    34
#define Y7_GPIO_NUM    39
#define Y6_GPIO_NUM    36
#define Y5_GPIO_NUM    21
#define Y4_GPIO_NUM    19
#define Y3_GPIO_NUM    18
#define Y2_GPIO_NUM    5
#define VSYNC_GPIO_NUM 25
#define HREF_GPIO_NUM  23
#define PCLK_GPIO_NUM  22
#define FLASH_LED_PIN  4
#else
#error Unsupported camera board: select ESP32-S3 or ESP32-CAM AI-Thinker
#endif
