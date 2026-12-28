"""Idempotent seed for the Outdoor Lettuce Garden (Cây xà lách) 11-table schema.

Populates:
- Demo farmer account (demo@smartgreenhouse.local / Demo@12345678, preserved if existing)
- Standard outdoor crop presets for Cây xà lách (SEEDLING, VEGETATIVE, HARVEST)
- 1 outdoor lettuce garden with 1 planting area (Luống Cây xà lách)
- ESP32-S3 Sensor/Pump node, ESP32-CAM Lettuce node, and Pump actuator devices
- 48 hours of DHT22 + soil moisture sensor logs
- Pump actuator_states + actuator_logs
- Sample multimodal lettuce camera_logs, recommendations, and notifications
"""

from datetime import datetime, timedelta, timezone
import math
from pathlib import Path
from urllib.parse import quote

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.core.database import engine
from app.models import (
    ActuatorLog,
    ActuatorState,
    CameraLog,
    Crop,
    Device,
    Greenhouse,
    GreenhouseArea,
    Notification,
    Recommendation,
    SensorLog,
    User,
)


ROOT = Path(__file__).resolve().parents[1]

DEMO_USER_ID = "demo-farmer-0001"
DEMO_USER_EMAIL = "demo@smartgreenhouse.local"
DEMO_PASSWORD_HASH = (
    "pbkdf2_sha256$600000$Xatb6i_fd2ZIRiTevi0WFw$"
    "B_RaPZ2VHdeEnvJIAeSdtYdZXRu_puJeQ9EDBh90f2E"
)


def _find_sample_image(subfolder: str) -> str:
    base = ROOT / "data" / "lettuce_plant_disease" / subfolder
    candidates = sorted(base.glob("*.jpg"))
    if candidates:
        return quote(candidates[0].relative_to(ROOT).as_posix(), safe="/")
    return "data/lettuce_plant_disease/Healthy/sample.jpg"


def seed_outdoor_garden() -> dict[str, int]:
    now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    anchor = now.replace(minute=(now.minute // 30) * 30)

    crops_data = [
        {
            "crop_stage_id": "crop-lettuce-seedling",
            "crop_name": "Cây xà lách",
            "growth_stage": "SEEDLING",
            "environment_type": "OUTDOOR",
            "min_temp": 16.0,
            "max_temp": 25.0,
            "min_humidity": 60.0,
            "max_humidity": 80.0,
            "min_light": 8000.0,
            "max_light": 25000.0,
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 6000.0,
            "fungal_duration_minutes": 45,
        },
        {
            "crop_stage_id": "crop-lettuce-vegetative",
            "crop_name": "Cây xà lách",
            "growth_stage": "VEGETATIVE",
            "environment_type": "OUTDOOR",
            "min_temp": 15.0,
            "max_temp": 26.0,
            "min_humidity": 55.0,
            "max_humidity": 80.0,
            "min_light": 10000.0,
            "max_light": 32000.0,
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 6000.0,
            "fungal_duration_minutes": 45,
        },
        {
            "crop_stage_id": "crop-lettuce-harvest",
            "crop_name": "Cây xà lách",
            "growth_stage": "HARVEST",
            "environment_type": "OUTDOOR",
            "min_temp": 15.0,
            "max_temp": 24.0,
            "min_humidity": 55.0,
            "max_humidity": 78.0,
            "min_light": 10000.0,
            "max_light": 30000.0,
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 6000.0,
            "fungal_duration_minutes": 45,
        },
    ]

    garden_id = "garden-outdoor-01"
    lettuce_area_id = "area-lettuce-01"

    devices_data = [
        {
            "device_id": "ESP32S3-GARDEN-01",
            "greenhouse_id": garden_id,
            "area_id": lettuce_area_id,
            "device_type": "SENSOR_NODE",
            "hardware_model": "ESP32-S3-DevKitC-1 (DHT22 + Ẩm đất V2.0.0 + Relay)",
            "is_online": True,
            "battery_level": 100,
            "send_interval": 15,
            "last_updated": anchor,
            "status": "ACTIVE",
        },
        {
            "device_id": "ESP32CAM-LETTUCE-01",
            "greenhouse_id": garden_id,
            "area_id": lettuce_area_id,
            "device_type": "CAMERA_NODE",
            "hardware_model": "ESP32-CAM OV2640",
            "is_online": True,
            "battery_level": 90,
            "send_interval": 1800,
            "last_updated": anchor - timedelta(minutes=15),
            "status": "ACTIVE",
        },
        {
            "device_id": "ACTUATOR-PUMP-01",
            "greenhouse_id": garden_id,
            "area_id": lettuce_area_id,
            "device_type": "ACTUATOR",
            "hardware_model": "Relay Bơm nước tưới ngoài trời",
            "is_online": True,
            "battery_level": 100,
            "send_interval": 60,
            "last_updated": anchor,
            "status": "ACTIVE",
        },
    ]

    sensor_rows = []
    for idx in range(96):
        ts = anchor - timedelta(minutes=30 * (95 - idx))
        local_hour = (ts.hour + 7) % 24
        daylight = max(0.0, math.sin((local_hour - 6) * math.pi / 12)) if 6 <= local_hour <= 18 else 0.0
        lettuce_temp = round(21.5 + 3.8 * daylight + 0.4 * math.cos(idx / 6), 1)
        lettuce_hum = round(70.0 - 10.0 * daylight + 1.5 * math.sin(idx / 5), 1)
        lettuce_light = round(1000.0 + 24000.0 * daylight, 1)
        sensor_rows.append({
            "log_id": f"seed-lettuce-log-{idx:03d}",
            "device_id": "ESP32S3-GARDEN-01",
            "timestamp": ts,
            "temperature": lettuce_temp,
            "humidity": lettuce_hum,
            "soil_moisture": 58.0,
            "light_level": lettuce_light,
        })

    healthy_image = _find_sample_image("Healthy")
    camera_rows = [
        {
            "log_id": "seed-cam-lettuce-01",
            "device_id": "ESP32CAM-LETTUCE-01",
            "greenhouse_id": garden_id,
            "area_id": lettuce_area_id,
            "sensor_log_id": "seed-lettuce-log-095",
            "image_url": healthy_image,
            "timestamp": anchor - timedelta(minutes=25),
            "trigger_type": "SCHEDULED",
            "cnn_diagnosis": "lettuce_healthy",
            "cnn_confidence": 0.94,
            "cnn_scores": {
                "lettuce_healthy": 0.94,
                "lettuce_downy_mildew": 0.03,
                "lettuce_powdery_mildew": 0.02,
                "no_leaf": 0.01,
            },
            "ai_diagnosis": "Khỏe mạnh (Lá xà lách)",
            "confidence_score": 0.96,
            "multimodal_reason": (
                "Ảnh ESP32-CAM cho thấy lá xà lách xanh đều (CNN 94%). Thông số DHT22 tại "
                "luống Cây xà lách đang nằm trong ngưỡng tối ưu ngoài trời."
            ),
            "recommended_action": "Tiếp tục duy trì tưới ẩm vừa phải và theo dõi định kỳ luống Cây xà lách.",
            "temperature_at_capture": 23.2,
            "humidity_at_capture": 65.4,
            "light_at_capture": 18500.0,
            "env_window_summary": {
                "window_minutes": 60,
                "avg_humidity": 66.1,
                "avg_light": 17800.0,
                "high_humidity_minutes": 0,
                "low_light_detected": False,
            },
            "model_version": "lettuce_mobilenetv2_v2+multimodal_v1",
            "status": "REVIEWED",
        },
    ]

    actuator_states_data = [
        {
            "actuator_id": "act-garden01-pump",
            "greenhouse_id": garden_id,
            "area_id": lettuce_area_id,
            "device_id": "ACTUATOR-PUMP-01",
            "actuator_type": "PUMP",
            "control_mode": "MANUAL",
            "is_on": False,
            "auto_rules": {
                "version": 2,
                "hardware_verified": False,
                "start_below_pct": 35.0,
                "stop_at_pct": 60.0,
                "base_run_seconds": 30,
                "max_run_seconds": 120,
                "cooldown_seconds": 600,
                "max_daily_seconds": 900,
            },
            "last_changed_by": "SYSTEM",
            "updated_at": anchor - timedelta(minutes=15),
        },
    ]

    with engine.begin() as conn:
        conn.execute(
            insert(User.__table__).values(
                user_id=DEMO_USER_ID,
                full_name="Demo Farmer",
                email=DEMO_USER_EMAIL,
                password_hash=DEMO_PASSWORD_HASH,
                phone_number="0905000111",
                role="FARMER",
                is_active=True,
            ).on_conflict_do_nothing()
        )
        actual_user_id = conn.execute(
            select(User.user_id).where(func.lower(func.btrim(User.email)) == DEMO_USER_EMAIL)
        ).scalar_one()

        conn.execute(insert(Crop.__table__).values(crops_data).on_conflict_do_nothing())

        conn.execute(
            insert(Greenhouse.__table__).values(
                greenhouse_id=garden_id,
                user_id=actual_user_id,
                crop_stage_id="crop-lettuce-vegetative",
                name="Vườn SmartGarden Xà lách Ngoài Trời",
                area_sqm=20.0,
                location="Đà Nẵng (16.0738, 108.1499)",
                environment_type="OUTDOOR",
                created_at=anchor - timedelta(days=14),
                updated_at=anchor,
            ).on_conflict_do_nothing()
        )

        conn.execute(
            insert(GreenhouseArea.__table__).values([
                {
                    "area_id": lettuce_area_id,
                    "greenhouse_id": garden_id,
                    "crop_stage_id": "crop-lettuce-vegetative",
                    "name": "Luống Cây xà lách ngoài trời",
                    "area_sqm": 20.0,
                    "created_at": anchor - timedelta(days=14),
                    "updated_at": anchor,
                },
            ]).on_conflict_do_nothing()
        )

        conn.execute(insert(Device.__table__).values(devices_data).on_conflict_do_nothing())
        conn.execute(insert(SensorLog.__table__).values(sensor_rows).on_conflict_do_nothing())
        conn.execute(insert(CameraLog.__table__).values(camera_rows).on_conflict_do_nothing())
        conn.execute(insert(ActuatorState.__table__).values(actuator_states_data).on_conflict_do_nothing())

        tables = (
            User,
            Crop,
            Greenhouse,
            GreenhouseArea,
            Device,
            SensorLog,
            CameraLog,
            ActuatorState,
            ActuatorLog,
            Recommendation,
            Notification,
        )
        counts = {
            model.__tablename__: conn.execute(select(func.count()).select_from(model.__table__)).scalar_one()
            for model in tables
        }
    return counts


if __name__ == "__main__":
    summary = seed_outdoor_garden()
    print("Seed hoàn tất! Tổng số dòng theo từng bảng:")
    for table_name, total in summary.items():
        print(f"  - {table_name}: {total}")
