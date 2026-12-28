"""Firebase Realtime Database (RTDB) background sync service for ESP32-S3 sensor_pump."""

from datetime import datetime, timedelta, timezone
import logging
import os
import threading
import time
import uuid

import httpx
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
from .firebase_publisher import build_firebase_url, firebase_settings


logger = logging.getLogger(__name__)

_sync_lock = threading.Lock()
_sync_exec_lock = threading.Lock()
_stop_event = threading.Event()
_sync_thread: threading.Thread | None = None
_sync_state: dict = {"last_sensors_updated": None, "last_sync_monotonic": 0.0}


def _sync_config() -> dict:
    return {
        "interval_sec": max(1.0, float(os.getenv("FIREBASE_SYNC_INTERVAL_SEC", "2"))),
        "greenhouse_id": os.getenv("FIREBASE_GREENHOUSE_ID", "garden-outdoor-01").strip(),
        "device_id": os.getenv("FIREBASE_SENSOR_DEVICE_ID", "NODEMCU-LETTUCE-01").strip(),
        "stale_seconds": 90.0,
        "sensor_min_interval_sec": 2.0,
        "user_grace_seconds": 4.0,
    }


def _float_close(a: float | None, b: float | None, tol: float = 0.01) -> bool:
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= tol


def _metrics_differ(
    row: SensorLog,
    temperature: float | None,
    humidity: float | None,
    soil_moisture: float | None,
    light_level: float | None,
) -> bool:
    return not (
        _float_close(row.temperature, temperature)
        and _float_close(row.humidity, humidity)
        and _float_close(row.soil_moisture, soil_moisture)
        and _float_close(row.light_level, light_level, tol=0.5)
    )


def _optional_float(data: dict, keys: tuple[str, ...], minimum: float, maximum: float) -> float | None:
    for key in keys:
        if key in data and data[key] is not None:
            val = data[key]
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                continue
            fval = float(val)
            if minimum <= fval <= maximum:
                return fval
    return None


def _parse_epoch_ms(value, fallback: datetime | None = None) -> datetime:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        ts = float(value)
        if ts > 1e12:
            ts /= 1000.0
        if ts >= 1700000000:
            return datetime.fromtimestamp(ts, tz=timezone.utc)
    return fallback or datetime.now(timezone.utc)


def _as_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _check_abnormal_environment(
    db: Session,
    device: Device,
    greenhouse: Greenhouse | None,
    area: GreenhouseArea | None,
    sensor_log: SensorLog,
    thresholds: dict,
) -> dict:
    """Detect abnormal DHT22/light conditions and create ENV_ALERT without auto-capturing."""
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
        return {"alert_created": False, "reasons": []}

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

    return {"alert_created": alert_created, "reasons": reasons}


def sync_firebase_sensors(
    sensors_data: dict | None,
    db: Session,
    greenhouse_id: str,
    device_id: str,
    state_cache: dict | None = None,
    now: datetime | None = None,
) -> dict:
    """Sync `<BASE>/sensors` from Firebase RTDB into Device & SensorLog (no auto-pump triggers)."""
    if not isinstance(sensors_data, dict):
        return {"status": "empty"}

    cache = state_cache if state_cache is not None else _sync_state
    now = now or datetime.now(timezone.utc)
    raw_last_updated = sensors_data.get("lastUpdated")
    has_numeric_ts = isinstance(raw_last_updated, (int, float)) and not isinstance(raw_last_updated, bool)
    measured_at = _parse_epoch_ms(raw_last_updated, fallback=now) if has_numeric_ts else now

    device = (
        db.query(Device)
        .filter(Device.device_id == device_id, Device.deleted_at.is_(None))
        .first()
    )
    if device is None or device.status != "ACTIVE":
        return {"status": "device_inactive"}

    is_online_now = has_numeric_ts and (now - measured_at).total_seconds() <= 90.0
    device_changed = (
        bool(device.is_online) != is_online_now
        or _as_utc(device.last_updated) != measured_at
    )
    device.is_online = is_online_now
    device.last_updated = measured_at

    latest_db = (
        db.query(SensorLog)
        .filter(SensorLog.device_id == device_id)
        .order_by(SensorLog.timestamp.desc())
        .first()
    )
    latest_ts = _as_utc(latest_db.timestamp) if latest_db is not None else None

    # Always read values stored on Firebase RTDB (even if dhtValid is False or reading is old),
    # and fall back to latest_db only when a field is missing from RTDB.
    temperature = _optional_float(sensors_data, ("temperature", "temp"), -40.0, 85.0)
    humidity = _optional_float(sensors_data, ("airHumidity", "humidity", "hum"), 0.0, 100.0)
    soil_moisture = _optional_float(sensors_data, ("soilMoisture", "soil_moisture"), 0.0, 100.0)
    light_level = _optional_float(sensors_data, ("lightLux", "lightLevel", "light_level"), 0.0, 200000.0)

    if latest_db is not None:
        if temperature is None:
            temperature = latest_db.temperature
        if humidity is None:
            humidity = latest_db.humidity
        if soil_moisture is None:
            soil_moisture = latest_db.soil_moisture
        if light_level is None:
            light_level = latest_db.light_level

    has_any_metric = any(v is not None for v in (temperature, humidity, soil_moisture, light_level))
    if not has_any_metric:
        if device_changed:
            db.commit()
        return {"status": "skipped_unchanged", "is_online": is_online_now}

    min_interval_sec = _sync_config()["sensor_min_interval_sec"]
    metrics_changed = latest_db is None or _metrics_differ(
        latest_db, temperature, humidity, soil_moisture, light_level
    )
    ts_is_newer = has_numeric_ts and (
        latest_ts is None or (measured_at - latest_ts).total_seconds() >= min_interval_sec
    )

    if not metrics_changed and not ts_is_newer:
        if has_numeric_ts:
            cache["last_sensors_updated"] = raw_last_updated
        if device_changed:
            db.commit()
        return {"status": "skipped_unchanged", "is_online": is_online_now}

    if metrics_changed and latest_ts is not None and measured_at <= latest_ts:
        log_ts = max(now, latest_ts + timedelta(milliseconds=1))
    else:
        log_ts = measured_at

    new_log = SensorLog(
        log_id=str(uuid.uuid4()),
        device_id=device_id,
        timestamp=log_ts,
        temperature=temperature,
        humidity=humidity,
        light_level=light_level,
        soil_moisture=soil_moisture,
    )
    db.add(new_log)
    db.flush()

    greenhouse = (
        db.query(Greenhouse)
        .filter(Greenhouse.greenhouse_id == (device.greenhouse_id or greenhouse_id))
        .first()
    )
    area = (
        db.query(GreenhouseArea)
        .filter(GreenhouseArea.area_id == device.area_id)
        .first()
        if device.area_id
        else None
    )
    thresholds = resolve_effective_thresholds(db, area=area, greenhouse=greenhouse)
    # ESP32-S3 là bộ não AUTO duy nhất: tuyệt đối không gọi evaluate_auto_actuators().
    alert_info = _check_abnormal_environment(db, device, greenhouse, area, new_log, thresholds)

    db.commit()
    if has_numeric_ts:
        cache["last_sensors_updated"] = raw_last_updated
    return {
        "status": "saved",
        "log_id": new_log.log_id,
        "is_online": is_online_now,
        "alert": alert_info,
    }


def sync_firebase_status(
    status_data: dict | None,
    db: Session,
    greenhouse_id: str,
    device_id: str | None = None,
    dht_valid_hint: bool | None = None,
    now: datetime | None = None,
) -> dict:
    """Sync `<BASE>/status` from Firebase RTDB into ActuatorState, ack logs & PUMP_ALERT."""
    if not isinstance(status_data, dict):
        return {"status": "empty"}

    greenhouse = db.query(Greenhouse).filter(Greenhouse.greenhouse_id == greenhouse_id).first()
    if greenhouse is None:
        return {"status": "no_greenhouse"}

    actuators = ensure_default_actuators(db, greenhouse_id)
    target = actuators[0]
    now = now or datetime.now(timezone.utc)

    pump_on = bool(status_data.get("pumpOn", False))
    esp_state = str(status_data.get("state") or "").strip().upper()
    message = str(status_data.get("message") or "").strip()
    reason_code = str(status_data.get("reasonCode") or "NORMAL").strip().upper()
    is_alert = bool(status_data.get("alert", False))
    locked_error = bool(status_data.get("lockedError", False))
    cooldown_sec = int(status_data.get("cooldownRemainingSec") or 0)
    last_updated_ms = status_data.get("lastUpdated")
    dht_valid = status_data.get("dhtValid")
    if dht_valid is None:
        dht_valid = dht_valid_hint

    reported_mode = (
        "MANUAL"
        if esp_state == "MANUAL"
        else (
            "AUTO"
            if esp_state in {"IDLE", "WATERING_STANDARD", "WATERING_RESCUE", "COOLDOWN", "LOCKED_ERROR"}
            else None
        )
    )

    rules_dict = dict(target.auto_rules) if isinstance(target.auto_rules, dict) else dict(DEFAULT_AUTO_RULES["PUMP"])
    prev_device_status = rules_dict.get(INTERNAL_DEVICE_STATUS_KEY) or {}
    pending = rules_dict.get(INTERNAL_PENDING_CMD_KEY)

    if dht_valid is None and isinstance(prev_device_status, dict):
        dht_valid = prev_device_status.get("dhtValid")

    rules_dict[INTERNAL_DEVICE_STATUS_KEY] = {
        "state": esp_state or "IDLE",
        "controlMode": reported_mode or target.control_mode,
        "pumpOn": pump_on,
        "reasonCode": reason_code,
        "message": message,
        "alert": is_alert,
        "lockedError": locked_error,
        "cooldownRemainingSec": max(0, cooldown_sec),
        "dhtValid": bool(dht_valid) if dht_valid is not None else None,
        "lastUpdated": last_updated_ms,
        "reportedAt": now.isoformat(),
    }

    # Check 4s race-condition window for recent USER commands & upgrade PENDING -> ACK
    grace_active = False
    user_updated_at = _as_utc(target.updated_at)
    in_user_grace = (
        target.last_changed_by == "USER"
        and user_updated_at is not None
        and (now - user_updated_at).total_seconds() < 4.0
    )

    pending_log = (
        db.query(ActuatorLog)
        .filter(
            ActuatorLog.actuator_id == target.actuator_id,
            ActuatorLog.trigger_source == "MANUAL",
            ActuatorLog.ack_status == "PENDING",
        )
        .order_by(ActuatorLog.created_at.desc())
        .first()
    )

    cmd_matched = False
    if pending_log is not None:
        if pending_log.action == "RESET_ERROR":
            cmd_matched = not locked_error
        elif pending_log.action == "MODE_CHANGE":
            cmd_matched = (reported_mode == target.control_mode) and (
                target.control_mode != "MANUAL" or pump_on == bool(target.is_on)
            )
        elif pending_log.action in {"TURN_ON", "TURN_OFF"}:
            cmd_matched = reported_mode == "MANUAL" and pump_on == (pending_log.action == "TURN_ON")

        if cmd_matched:
            pending_log.ack_status = "ACK"
            rules_dict.pop(INTERNAL_PENDING_CMD_KEY, None)
        elif in_user_grace:
            grace_active = True
    elif in_user_grace:
        desired_mode = pending.get("desired_mode") if isinstance(pending, dict) else target.control_mode
        desired_on = pending.get("desired_is_on") if isinstance(pending, dict) else bool(target.is_on)
        if reported_mode != desired_mode or pump_on != desired_on:
            grace_active = True

    target.auto_rules = rules_dict
    flag_modified(target, "auto_rules")

    prev_on = bool(target.is_on)
    prev_mode = target.control_mode
    target.reported_on = pump_on
    target.reported_at = now
    if not grace_active:
        target.is_on = pump_on
        if reported_mode is not None:
            target.control_mode = reported_mode
        if prev_on != pump_on or prev_mode != target.control_mode:
            target.last_changed_by = "ESP_DEVICE"
            target.updated_at = now
        if device_id and not target.device_id:
            target.device_id = device_id

    # Create PUMP_ALERT with 15-minute cooldown per reasonCode (CRITICAL bypasses WARNING cooldown)
    alert_created = False
    if is_alert or locked_error:
        cooldown_since = now - timedelta(minutes=15)
        severity = "CRITICAL" if locked_error else "WARNING"
        alert_title = f"Cảnh báo máy bơm ({reason_code})"
        alert_query = db.query(Notification).filter(
            Notification.greenhouse_id == greenhouse_id,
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
                    greenhouse_id=greenhouse_id,
                    device_id=device_id,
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
        "pump_on": bool(target.is_on),
        "control_mode": target.control_mode,
        "grace_active": grace_active,
        "alert_created": alert_created,
    }


def sync_firebase_history(
    history_data: dict | None,
    db: Session,
    greenhouse_id: str,
) -> dict:
    """Sync `<BASE>/history` entries from Firebase RTDB using `fb-<push_id>` deduplication."""
    if not isinstance(history_data, dict):
        return {"status": "empty", "saved_count": 0}

    greenhouse = db.query(Greenhouse).filter(Greenhouse.greenhouse_id == greenhouse_id).first()
    if greenhouse is None:
        return {"status": "no_greenhouse", "saved_count": 0}

    actuators = ensure_default_actuators(db, greenhouse_id)
    target = actuators[0]

    saved_count = 0
    for push_id, entry in history_data.items():
        if not isinstance(entry, dict):
            continue
        log_id = f"fb-{push_id}"[:50]
        exists = db.query(ActuatorLog.log_id).filter(ActuatorLog.log_id == log_id).first()
        if exists is not None:
            continue

        session_type = str(entry.get("type") or "AUTO_STANDARD").strip().upper()[:20]
        duration_sec = int(entry.get("durationSec") or 0)
        soil_before = float(entry.get("soilBefore") or 0.0)
        soil_after = float(entry.get("soilAfter") or 0.0)
        created_at = _parse_epoch_ms(entry.get("timestamp"))
        reason = (
            f"Hoàn tất phiên bơm ({session_type}): {duration_sec}s, "
            f"độ ẩm đất {soil_before:.1f}% → {soil_after:.1f}%"
        )

        db.add(
            ActuatorLog(
                log_id=log_id,
                actuator_id=target.actuator_id,
                user_id=None,
                action="WATERING_DONE",
                trigger_source=session_type,
                reason=reason,
                ack_status="ACK",
                created_at=created_at,
            )
        )
        saved_count += 1

    if saved_count > 0:
        db.commit()
    return {"status": "ok", "saved_count": saved_count}


def sync_once(client: httpx.Client | None = None) -> dict | None:
    """Execute one full Firebase RTDB -> PostgreSQL sync cycle safely."""
    fb_cfg = firebase_settings()
    if not fb_cfg["database_url"]:
        return None

    sync_cfg = _sync_config()
    sensors_url, _, sensors_params = build_firebase_url("sensors")
    status_url, _, status_params = build_firebase_url("status")
    history_url, _, history_params = build_firebase_url(
        "history",
        extra_params={"orderBy": '"$key"', "limitToLast": 20},
    )

    own_client = client is None
    http = client or httpx.Client(timeout=fb_cfg["timeout"])
    try:
        sensors_resp = http.get(sensors_url, params=sensors_params)
        status_resp = http.get(status_url, params=status_params)
        history_resp = http.get(history_url, params=history_params)

        sensors_data = sensors_resp.json() if sensors_resp.status_code == 200 else None
        status_data = status_resp.json() if status_resp.status_code == 200 else None
        history_data = history_resp.json() if history_resp.status_code == 200 else None

        dht_hint = (
            sensors_data.get("dhtValid")
            if isinstance(sensors_data, dict) and "dhtValid" in sensors_data
            else None
        )

        db = SessionLocal()
        try:
            s_res = sync_firebase_sensors(
                sensors_data,
                db,
                greenhouse_id=sync_cfg["greenhouse_id"],
                device_id=sync_cfg["device_id"],
            )
            st_res = sync_firebase_status(
                status_data,
                db,
                greenhouse_id=sync_cfg["greenhouse_id"],
                device_id=sync_cfg["device_id"],
                dht_valid_hint=dht_hint,
            )
            h_res = sync_firebase_history(
                history_data,
                db,
                greenhouse_id=sync_cfg["greenhouse_id"],
            )
            _sync_state["last_sync_monotonic"] = time.monotonic()
            return {"sensors": s_res, "status": st_res, "history": h_res}
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
    finally:
        if own_client:
            http.close()


def ensure_recent_firebase_sync(max_age_sec: float = 1.5) -> bool:
    """Pull Firebase RTDB on demand if the last successful sync is older than max_age_sec."""
    if os.getenv("ENABLE_FIREBASE_SYNC", "true").lower() != "true":
        return False
    if not firebase_settings()["database_url"]:
        return False
    if time.monotonic() - float(_sync_state.get("last_sync_monotonic") or 0.0) < max_age_sec:
        return False
    if not _sync_exec_lock.acquire(blocking=False):
        return False
    try:
        if time.monotonic() - float(_sync_state.get("last_sync_monotonic") or 0.0) < max_age_sec:
            return False
        sync_once()
        return True
    except Exception as exc:
        logger.warning("Lỗi đồng bộ Firebase RTDB theo yêu cầu: %s", exc)
        return False
    finally:
        _sync_exec_lock.release()


def _sync_loop() -> None:
    cfg = _sync_config()
    fb_cfg = firebase_settings()
    if not fb_cfg["database_url"]:
        logger.warning("FIREBASE_DATABASE_URL chưa được cấu hình — tạm dừng Firebase RTDB Sync.")
        return

    logger.info(
        "Firebase RTDB Sync đã khởi động (%s/%s, chu kỳ %.1fs).",
        fb_cfg["database_url"],
        fb_cfg["base_path"],
        cfg["interval_sec"],
    )
    with httpx.Client(timeout=fb_cfg["timeout"]) as client:
        while not _stop_event.is_set():
            if _sync_exec_lock.acquire(blocking=False):
                try:
                    sync_once(client=client)
                except Exception as exc:
                    logger.warning("Lỗi đồng bộ Firebase RTDB: %s", exc)
                finally:
                    _sync_exec_lock.release()
            _stop_event.wait(cfg["interval_sec"])


def start_firebase_sync() -> threading.Thread | None:
    """Start the background Firebase RTDB polling thread (idempotent)."""
    global _sync_thread
    with _sync_lock:
        if _sync_thread is not None and _sync_thread.is_alive():
            return _sync_thread
        if not firebase_settings()["database_url"]:
            logger.info("Bỏ qua Firebase RTDB Sync vì FIREBASE_DATABASE_URL đang trống.")
            return None
        _stop_event.clear()
        _sync_thread = threading.Thread(
            target=_sync_loop,
            name="firebase-rtdb-sync",
            daemon=True,
        )
        _sync_thread.start()
        return _sync_thread


def stop_firebase_sync(timeout: float = 2.0) -> None:
    """Signal the Firebase RTDB background thread to stop cleanly."""
    global _sync_thread
    with _sync_lock:
        _stop_event.set()
        thread = _sync_thread
        _sync_thread = None
    if thread is not None and thread.is_alive():
        thread.join(timeout=timeout)
