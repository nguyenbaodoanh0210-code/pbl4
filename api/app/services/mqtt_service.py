"""MQTT telemetry ingestion service for ESP32 Sensor + Pump nodes (DHT22, Soil, LDR, Pump)."""

from datetime import datetime, timedelta, timezone
import hmac
import json
import logging
import os
import uuid

from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from ..core.database import SessionLocal
from ..models import (
    ActuatorLog,
    Device,
    Greenhouse,
    GreenhouseArea,
    Notification,
    SensorLog,
)
from .access_service import resolve_effective_thresholds
from .actuator_service import (
    DEFAULT_AUTO_RULES,
    INTERNAL_DEVICE_STATUS_KEY,
    INTERNAL_PENDING_CMD_KEY,
    ensure_default_actuators,
)
from .mqtt_publisher import (
    camera_cmd_topic,
    create_mqtt_client,
    publish_mqtt_json,
    register_mqtt_client,
)


logger = logging.getLogger(__name__)

MQTT_BROKER = os.getenv("MQTT_BROKER", "test.mosquitto.org")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smart_greenhouse/24T_Nhat1/sensors")
MQTT_PUMP_STATUS_TOPIC = os.getenv("MQTT_PUMP_STATUS_TOPIC", "smart_garden/+/status")
MQTT_PUMP_HISTORY_TOPIC = os.getenv("MQTT_PUMP_HISTORY_TOPIC", "smart_garden/+/history")
DEVICE_INGEST_TOKEN = os.getenv("DEVICE_INGEST_TOKEN", "")
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")
MQTT_TLS = os.getenv("MQTT_TLS", "false").lower() == "true"


def _verify_device_token(data: dict) -> None:
    ingest_token = os.getenv("DEVICE_INGEST_TOKEN", DEVICE_INGEST_TOKEN)
    if not ingest_token:
        raise PermissionError("DEVICE_INGEST_TOKEN chưa được cấu hình")
    supplied_token = data.pop("device_token", "")
    if not isinstance(supplied_token, str) or not hmac.compare_digest(supplied_token, ingest_token):
        raise PermissionError("Thiết bị không được xác thực")


def _extract_greenhouse_from_topic(topic: str | None) -> str | None:
    if not topic:
        return None
    parts = [p for p in topic.split("/") if p]
    # Expected format: smart_garden/<greenhouse_id>/status or /history
    if len(parts) >= 3 and parts[0] == "smart_garden":
        return parts[1]
    return None


def _resolve_device_and_greenhouse(
    db: Session,
    device_id: str | None,
    topic: str | None = None,
) -> tuple[Device | None, Greenhouse | None]:
    device = None
    if isinstance(device_id, str) and device_id.strip():
        device = (
            db.query(Device)
            .filter(Device.device_id == device_id.strip(), Device.deleted_at.is_(None))
            .first()
        )
    greenhouse_id = (device.greenhouse_id if device else None) or _extract_greenhouse_from_topic(topic)
    greenhouse = (
        db.query(Greenhouse)
        .filter(Greenhouse.greenhouse_id == greenhouse_id)
        .first()
        if greenhouse_id
        else None
    )
    return device, greenhouse


def _number(payload: dict, canonical: str, aliases: tuple[str, ...], minimum: float, maximum: float, required: bool = True) -> float | None:
    value = next((payload[key] for key in (canonical, *aliases) if key in payload and payload[key] is not None), None)
    if value is None:
        if required:
            raise ValueError(f"Thiếu trường {canonical}")
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"Trường {canonical} phải là số")
    value = float(value)
    if not minimum <= value <= maximum:
        raise ValueError(f"Trường {canonical} ngoài khoảng hợp lệ [{minimum}, {maximum}]")
    return value


def _parse_timestamp(value) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Thiếu timestamp ISO 8601 có múi giờ")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp phải có múi giờ")
    return parsed.astimezone(timezone.utc)


def _parse_epoch_or_now(value) -> datetime:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        ts = float(value)
        if ts > 1e12:  # milliseconds
            ts /= 1000.0
        if ts >= 1700000000:
            return datetime.fromtimestamp(ts, tz=timezone.utc)
    elif isinstance(value, str) and value.strip():
        try:
            return _parse_timestamp(value.strip())
        except ValueError:
            pass
    return datetime.now(timezone.utc)


def _check_abnormal_environment(
    db: Session,
    device: Device,
    greenhouse: Greenhouse | None,
    area: GreenhouseArea | None,
    sensor_log: SensorLog,
    thresholds: dict,
) -> dict:
    """Detect abnormal DHT22/light conditions, create ENV_ALERT notification, and trigger ESP32-CAM."""
    reasons: list[str] = []
    severity = "WARNING"

    fungal_hum = float(thresholds["fungal_humidity_threshold"])
    fungal_light = float(thresholds["fungal_light_threshold"])
    duration_min = int(thresholds["fungal_duration_minutes"])

    window_start = sensor_log.timestamp - timedelta(minutes=duration_min)
    recent_logs = (
        db.query(SensorLog)
        .filter(
            SensorLog.device_id == device.device_id,
            SensorLog.timestamp >= window_start,
            SensorLog.timestamp <= sensor_log.timestamp,
        )
        .order_by(SensorLog.timestamp.asc())
        .all()
    )
    high_hum_samples = [
        row for row in recent_logs if row.humidity is not None and row.humidity >= fungal_hum
    ]
    sustained_high_hum = (
        sensor_log.humidity is not None
        and sensor_log.humidity >= fungal_hum
        and len(high_hum_samples) >= 2
    )
    low_light = sensor_log.light_level is not None and sensor_log.light_level <= fungal_light

    if sustained_high_hum and low_light:
        severity = "CRITICAL"
        reasons.append(
            f"Độ ẩm không khí cao ({sensor_log.humidity:.1f}% ≥ {fungal_hum:.0f}%) kèm ánh sáng yếu "
            f"({sensor_log.light_level:.0f} Lux ≤ {fungal_light:.0f} Lux) — nguy cơ nấm bệnh cao"
        )
    elif sustained_high_hum:
        reasons.append(
            f"Độ ẩm không khí vượt ngưỡng cảnh báo nấm bệnh ({sensor_log.humidity:.1f}% ≥ {fungal_hum:.0f}%)"
        )
    elif low_light:
        reasons.append(
            f"Cường độ ánh sáng thấp ({sensor_log.light_level:.0f} Lux ≤ {fungal_light:.0f} Lux)"
        )

    if sensor_log.temperature is not None:
        if sensor_log.temperature > thresholds["max_temp"]:
            reasons.append(
                f"Nhiệt độ cao ({sensor_log.temperature:.1f}°C > {thresholds['max_temp']:.1f}°C)"
            )
        elif sensor_log.temperature < thresholds["min_temp"]:
            reasons.append(
                f"Nhiệt độ thấp ({sensor_log.temperature:.1f}°C < {thresholds['min_temp']:.1f}°C)"
            )

    if not reasons:
        return {"alert_created": False, "camera_triggered": False, "reasons": []}

    cooldown_since = datetime.now(timezone.utc) - timedelta(minutes=30)
    recent_alert = (
        db.query(Notification)
        .filter(
            Notification.device_id == device.device_id,
            Notification.category == "ENV_ALERT",
            Notification.created_at >= cooldown_since,
        )
        .first()
    )
    alert_created = False
    if recent_alert is None and greenhouse is not None:
        zone_name = area.name if area else greenhouse.name
        db.add(
            Notification(
                notification_id=str(uuid.uuid4()),
                user_id=greenhouse.user_id,
                greenhouse_id=greenhouse.greenhouse_id,
                area_id=area.area_id if area else None,
                device_id=device.device_id,
                category="ENV_ALERT",
                severity=severity,
                title=f"Cảnh báo môi trường tại {zone_name}",
                message="; ".join(reasons),
                status="UNREAD",
                created_at=datetime.now(timezone.utc),
            )
        )
        alert_created = True

    camera_result = {"published": False}
    if False and greenhouse is not None:  # Đã tắt tự động chụp khi có cảnh báo môi trường
        camera_result = publish_mqtt_json(
            camera_cmd_topic(greenhouse.greenhouse_id),
            {
                "command": "CAPTURE",
                "trigger_type": "ENV_ALERT",
                "greenhouse_id": greenhouse.greenhouse_id,
                "area_id": area.area_id if area else None,
                "source_device_id": device.device_id,
                "reasons": reasons,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    return {
        "alert_created": alert_created,
        "camera_triggered": bool(camera_result.get("published")),
        "reasons": reasons,
    }


def process_sensor_payload(payload: dict, db: Session, verify_token: bool = True) -> dict:
    """Validate and persist one sensor MQTT payload, evaluate AUTO actuators & ENV alerts."""
    if not isinstance(payload, dict):
        raise ValueError("Payload phải là JSON object")

    data = dict(payload)
    if verify_token:
        _verify_device_token(data)

    device_id = data.get("device_id")
    if not isinstance(device_id, str) or not device_id.strip():
        raise ValueError("Thiếu device_id")
    device_id = device_id.strip()

    device = (
        db.query(Device)
        .filter(Device.device_id == device_id, Device.deleted_at.is_(None))
        .first()
    )
    if device is None or device.status != "ACTIVE":
        raise ValueError("Thiết bị không tồn tại hoặc không hoạt động")

    measured_at = _parse_timestamp(data.get("timestamp"))
    temperature = _number(data, "temperature", ("temp", "Temperature"), -40, 85, required=False)
    humidity = _number(data, "humidity", ("hum", "Humidity"), 0, 100, required=False)
    light_level = _number(
        data, "light_level", ("light", "lux", "ldr", "Light_Level"), 0, 200000, required=False
    )
    soil_moisture = _number(
        data, "soil_moisture", ("moisture", "Soil_Moisture"), 0, 100, required=False
    )
    if all(v is None for v in (temperature, humidity, light_level, soil_moisture)):
        raise ValueError("Gói tin không có dữ liệu cảm biến hợp lệ")
    soil_ph = _number(data, "pH", ("soil_pH", "soil_ph", "Soil_pH"), 0, 14, required=False)
    nitrogen = _number(data, "nitrogen", ("N", "Nitrogen"), 0, 5000, required=False)
    phosphorus = _number(data, "phosphorus", ("P", "Phosphorus"), 0, 5000, required=False)
    potassium = _number(data, "potassium", ("K", "Potassium"), 0, 5000, required=False)

    duplicate = (
        db.query(SensorLog)
        .filter(SensorLog.device_id == device_id, SensorLog.timestamp == measured_at)
        .first()
    )
    if duplicate:
        return {"status": "duplicate", "log_id": duplicate.log_id}

    new_log = SensorLog(
        log_id=str(uuid.uuid4()),
        device_id=device_id,
        timestamp=measured_at,
        temperature=temperature,
        humidity=humidity,
        light_level=light_level,
        soil_moisture=soil_moisture,
        soil_pH=soil_ph,
        N=nitrogen,
        P=phosphorus,
        K=potassium,
    )
    db.add(new_log)
    device.is_online = True
    device.last_updated = measured_at
    db.flush()

    greenhouse = (
        db.query(Greenhouse)
        .filter(Greenhouse.greenhouse_id == device.greenhouse_id)
        .first()
        if device.greenhouse_id
        else None
    )
    area = (
        db.query(GreenhouseArea)
        .filter(GreenhouseArea.area_id == device.area_id)
        .first()
        if device.area_id
        else None
    )
    thresholds = resolve_effective_thresholds(db, area=area, greenhouse=greenhouse)
    # ESP32-S3 là Single Source of Truth cho ma trận tưới 4 tầng AUTO; backend chỉ kiểm tra ENV_ALERT.
    alert_info = _check_abnormal_environment(
        db, device, greenhouse, area, new_log, thresholds
    )

    db.commit()
    return {
        "status": "saved",
        "log_id": new_log.log_id,
        "actuator_changes": [],
        "alert": alert_info,
    }


def process_pump_status_payload(
    payload: dict,
    db: Session,
    topic: str | None = None,
    verify_token: bool = True,
) -> dict:
    """Sync real-time pump status from ESP32 into ActuatorState and create alerts if needed."""
    if not isinstance(payload, dict):
        raise ValueError("Payload phải là JSON object")

    data = dict(payload)
    if verify_token:
        _verify_device_token(data)

    device, greenhouse = _resolve_device_and_greenhouse(db, data.get("device_id"), topic)
    if greenhouse is None:
        raise ValueError("Không xác định được khu vườn từ device_id hoặc topic status")

    actuators = ensure_default_actuators(db, greenhouse.greenhouse_id)
    target = actuators[0]

    now = datetime.now(timezone.utc)
    pump_on = bool(data.get("pumpOn", data.get("is_on", target.is_on)))
    esp_state = str(data.get("state") or "").strip().upper()
    raw_mode = str(data.get("controlMode") or data.get("control_mode") or "").strip().upper()
    message = str(data.get("message") or "").strip()
    reason_code = str(data.get("reasonCode") or "NORMAL").strip().upper()
    is_alert = bool(data.get("alert", False))
    locked_error = bool(data.get("lockedError", False))
    cooldown_sec = int(data.get("cooldownRemainingSec") or 0)
    dht_valid = data.get("dhtValid")
    soil_valid = data.get("soilValid")
    last_command_id = str(data.get("lastCommandId") or "").strip() or None

    reported_mode = None
    if raw_mode in {"MANUAL", "AUTO"}:
        reported_mode = raw_mode
    elif esp_state == "MANUAL":
        reported_mode = "MANUAL"
    elif esp_state in {"IDLE", "WATERING_STANDARD", "WATERING_RESCUE", "COOLDOWN", "LOCKED_ERROR"}:
        reported_mode = "AUTO"

    # Lưu telemetry chi tiết từ ESP32 vào auto_rules["device_status"]
    rules_dict = dict(target.auto_rules) if isinstance(target.auto_rules, dict) else dict(DEFAULT_AUTO_RULES["PUMP"])
    pending = rules_dict.get(INTERNAL_PENDING_CMD_KEY)

    rules_dict[INTERNAL_DEVICE_STATUS_KEY] = {
        "state": esp_state or ("MANUAL" if reported_mode == "MANUAL" else "IDLE"),
        "control_mode": reported_mode or target.control_mode,
        "pump_on": pump_on,
        "reason_code": reason_code,
        "message": message,
        "alert": is_alert,
        "locked_error": locked_error,
        "cooldown_remaining_sec": max(0, cooldown_sec),
        "dht_valid": bool(dht_valid) if dht_valid is not None else None,
        "soil_valid": bool(soil_valid) if soil_valid is not None else None,
        "last_command_id": last_command_id,
        "reported_at": now.isoformat(),
    }

    # Kiểm tra ACK lệnh mới nhất & cửa sổ grace period chống race condition
    grace_active = False
    if isinstance(pending, dict):
        cmd_id = pending.get("command_id")
        log_id = pending.get("log_id")
        sent_at_raw = pending.get("sent_at")
        desired_mode = pending.get("desired_mode")
        desired_is_on = pending.get("desired_is_on")
        is_reset_cmd = bool(pending.get("reset_error"))

        cmd_matched = bool(cmd_id and last_command_id == cmd_id)
        if not cmd_matched and not last_command_id:
            if is_reset_cmd and not locked_error:
                cmd_matched = True
            elif not is_reset_cmd and reported_mode == desired_mode and pump_on == desired_is_on:
                cmd_matched = True

        if cmd_matched:
            if log_id:
                pending_log = db.query(ActuatorLog).filter(ActuatorLog.log_id == log_id).first()
                if pending_log is not None and pending_log.ack_status != "ACK":
                    pending_log.ack_status = "ACK"
            rules_dict.pop(INTERNAL_PENDING_CMD_KEY, None)
        elif sent_at_raw and target.last_changed_by == "USER":
            try:
                sent_at = datetime.fromisoformat(str(sent_at_raw).replace("Z", "+00:00"))
                if (now - sent_at).total_seconds() < 5.0:
                    grace_active = True
                else:
                    rules_dict.pop(INTERNAL_PENDING_CMD_KEY, None)
            except ValueError:
                rules_dict.pop(INTERNAL_PENDING_CMD_KEY, None)

    target.auto_rules = rules_dict
    flag_modified(target, "auto_rules")

    prev_on = bool(target.is_on)
    if not grace_active:
        target.is_on = pump_on
        if reported_mode is not None:
            target.control_mode = reported_mode
        target.last_changed_by = "ESP_DEVICE"
        target.updated_at = now

    if device is not None:
        if not target.device_id:
            target.device_id = device.device_id
        device.is_online = True
        device.last_updated = now

    # Ghi log khi ESP tự đổi trạng thái bơm (tránh ghi trùng TURN_OFF với topic /history)
    if not grace_active and prev_on != pump_on:
        skip_off_log = False
        if not pump_on:
            if esp_state == "COOLDOWN":
                skip_off_log = True
            else:
                recent_history = (
                    db.query(ActuatorLog)
                    .filter(
                        ActuatorLog.actuator_id == target.actuator_id,
                        ActuatorLog.action == "WATERING_DONE",
                        ActuatorLog.created_at >= now - timedelta(seconds=5),
                    )
                    .first()
                )
                if recent_history is not None:
                    skip_off_log = True

        if not skip_off_log:
            db.add(
                ActuatorLog(
                    log_id=str(uuid.uuid4()),
                    actuator_id=target.actuator_id,
                    user_id=None,
                    action="TURN_ON" if pump_on else "TURN_OFF",
                    trigger_source=("MANUAL" if target.control_mode == "MANUAL" else "ESP_AUTO"),
                    reason=message or f"ESP cập nhật trạng thái bơm: {esp_state or ('ON' if pump_on else 'OFF')}",
                    ack_status="ACK",
                    created_at=now,
                )
            )

    # Tạo thông báo cảnh báo theo (greenhouse_id, reason_code); CRITICAL vượt cooldown của WARNING
    alert_created = False
    if is_alert or locked_error:
        cooldown_since = now - timedelta(minutes=15)
        severity = "CRITICAL" if locked_error else "WARNING"
        alert_title = f"Cảnh báo máy bơm ({reason_code})"
        alert_query = db.query(Notification).filter(
            Notification.greenhouse_id == greenhouse.greenhouse_id,
            Notification.category == "PUMP_ALERT",
            Notification.title == alert_title,
            Notification.created_at >= cooldown_since,
        )
        if severity == "CRITICAL":
            alert_query = alert_query.filter(Notification.severity == "CRITICAL")

        if alert_query.first() is None:
            db.add(
                Notification(
                    notification_id=str(uuid.uuid4()),
                    user_id=greenhouse.user_id,
                    greenhouse_id=greenhouse.greenhouse_id,
                    area_id=device.area_id if device else None,
                    device_id=device.device_id if device else None,
                    category="PUMP_ALERT",
                    severity=severity,
                    title=alert_title,
                    message=message or f"Máy bơm phát cảnh báo: {reason_code}",
                    status="UNREAD",
                    created_at=now,
                )
            )
            alert_created = True

    db.commit()
    return {
        "status": "updated",
        "greenhouse_id": greenhouse.greenhouse_id,
        "pump_on": target.is_on,
        "state": esp_state,
        "alert_created": alert_created,
    }


def process_pump_history_payload(
    payload: dict,
    db: Session,
    topic: str | None = None,
    verify_token: bool = True,
) -> dict:
    """Persist completed pump watering session from ESP32 into ActuatorLog (with deduplication)."""
    if not isinstance(payload, dict):
        raise ValueError("Payload phải là JSON object")

    data = dict(payload)
    if verify_token:
        _verify_device_token(data)

    device, greenhouse = _resolve_device_and_greenhouse(db, data.get("device_id"), topic)
    if greenhouse is None:
        raise ValueError("Không xác định được khu vườn từ device_id hoặc topic history")

    actuators = ensure_default_actuators(db, greenhouse.greenhouse_id)
    target = actuators[0]

    session_type = str(data.get("type") or "AUTO_STANDARD").strip().upper()[:20]
    duration_sec = int(data.get("durationSec") or 0)
    soil_before = data.get("soilBefore")
    soil_after = data.get("soilAfter")
    created_at = _parse_epoch_or_now(data.get("timestamp"))

    # Chống trùng lặp khi MQTT gửi lại QoS 1 hoặc trùng bản tin
    existing_dup = (
        db.query(ActuatorLog)
        .filter(
            ActuatorLog.actuator_id == target.actuator_id,
            ActuatorLog.action == "WATERING_DONE",
            ActuatorLog.trigger_source == session_type,
            ActuatorLog.created_at >= created_at - timedelta(seconds=2),
            ActuatorLog.created_at <= created_at + timedelta(seconds=2),
            ActuatorLog.reason.like(f"%: {duration_sec}s%"),
        )
        .first()
    )
    if existing_dup is not None:
        return {
            "status": "duplicate",
            "log_id": existing_dup.log_id,
            "greenhouse_id": greenhouse.greenhouse_id,
            "duration_sec": duration_sec,
        }

    # Xóa log TURN_OFF tự động sinh ra ngay trước đó nếu /status tới trước /history vài mili-giây
    now = datetime.now(timezone.utc)
    db.query(ActuatorLog).filter(
        ActuatorLog.actuator_id == target.actuator_id,
        ActuatorLog.action == "TURN_OFF",
        ActuatorLog.trigger_source == "ESP_AUTO",
        ActuatorLog.created_at >= now - timedelta(seconds=5),
    ).delete(synchronize_session=False)

    soil_note = ""
    if soil_before is not None and soil_after is not None:
        soil_note = f", độ ẩm đất {float(soil_before):.1f}% → {float(soil_after):.1f}%"

    reason = f"Hoàn tất phiên bơm ({session_type}): {duration_sec}s{soil_note}"

    log = ActuatorLog(
        log_id=str(uuid.uuid4()),
        actuator_id=target.actuator_id,
        user_id=None,
        action="WATERING_DONE",
        trigger_source=session_type,
        reason=reason,
        ack_status="ACK",
        created_at=created_at,
    )
    db.add(log)
    if device is not None:
        device.is_online = True
        device.last_updated = now
    db.commit()

    return {
        "status": "saved",
        "log_id": log.log_id,
        "greenhouse_id": greenhouse.greenhouse_id,
        "duration_sec": duration_sec,
    }


def on_connect(client, userdata, flags, rc):
    print(f"Đã kết nối MQTT Broker với mã: {rc}")
    client.subscribe(MQTT_TOPIC)
    client.subscribe(MQTT_PUMP_STATUS_TOPIC)
    client.subscribe(MQTT_PUMP_HISTORY_TOPIC)


def on_message(client, userdata, msg):
    db = SessionLocal()
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        topic = msg.topic or ""
        if topic.endswith("/status"):
            result = process_pump_status_payload(payload, db, topic=topic, verify_token=True)
            print(f"Xử lý MQTT status ({payload.get('device_id')}): {result['status']} | pump={result['pump_on']}")
        elif topic.endswith("/history"):
            result = process_pump_history_payload(payload, db, topic=topic, verify_token=True)
            print(f"Xử lý MQTT history ({payload.get('device_id')}): {result['status']} | {result['duration_sec']}s")
        else:
            result = process_sensor_payload(payload, db, verify_token=True)
            print(f"Xử lý bản tin MQTT ({payload.get('device_id')}): {result['status']}")
    except (ValueError, PermissionError, json.JSONDecodeError) as err:
        db.rollback()
        print(f"Từ chối bản tin MQTT ({msg.topic}): {err}")
    except Exception as err:
        db.rollback()
        print(f"Lỗi xử lý bản tin MQTT ({msg.topic}): {type(err).__name__}")
    finally:
        db.close()


def start_mqtt():
    client = create_mqtt_client()
    if MQTT_USERNAME or MQTT_PASSWORD:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    if MQTT_TLS:
        client.tls_set()
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    client.loop_start()
    register_mqtt_client(client)
    return client