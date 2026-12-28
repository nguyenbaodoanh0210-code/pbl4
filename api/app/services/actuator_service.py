"""Business logic for outdoor Pump actuator controls (Manual & ESP32 Single-Source-of-Truth Auto)."""

from datetime import datetime, timezone
import os
import uuid

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified

from ..models import ActuatorLog, ActuatorState, Device, Greenhouse, SensorLog, User
from ..schemas import ActuatorUpdateInput
from .firebase_publisher import patch_pump_control


VALID_ACTUATOR_TYPES = {"PUMP"}
VALID_CONTROL_MODES = {"MANUAL", "AUTO"}

DEFAULT_AUTO_RULES = {
    "PUMP": {
        "soil_critical_pct": 15.0,
        "soil_dry_max_pct": 40.0,
        "soil_target_pct": 70.0,
        "temp_hot_c": 35.0,
        "temp_cold_c": 15.0,
        "air_hum_high_pct": 85.0,
        "standard_pump_sec": 5,
        "rescue_pump_sec": 5,
        "cooldown_sec": 10,
        "max_manual_pump_sec": 300,
    },
}

INTERNAL_DEVICE_STATUS_KEY = "device_status"
INTERNAL_PENDING_CMD_KEY = "_pending_cmd"


def extract_clean_rules(raw_rules: dict | None) -> tuple[dict, dict | None, dict | None]:
    """Split user-facing auto_rules from internal ESP32 device_status & pending_cmd metadata."""
    data = dict(raw_rules) if isinstance(raw_rules, dict) else {}
    device_status = data.pop(INTERNAL_DEVICE_STATUS_KEY, None)
    pending_cmd = data.pop(INTERNAL_PENDING_CMD_KEY, None)
    if not data:
        data = dict(DEFAULT_AUTO_RULES["PUMP"])
    return data, device_status, pending_cmd


def serialize_actuator(item: ActuatorState) -> dict:
    clean_rules, device_status, _ = extract_clean_rules(item.auto_rules)
    return {
        "actuator_id": item.actuator_id,
        "greenhouse_id": item.greenhouse_id,
        "area_id": item.area_id,
        "device_id": item.device_id,
        "actuator_type": item.actuator_type,
        "control_mode": item.control_mode,
        "is_on": bool(item.is_on),
        "auto_rules": clean_rules,
        "device_status": device_status,
        "last_changed_by": item.last_changed_by,
        "updated_at": item.updated_at.isoformat() if item.updated_at else None,
    }


def serialize_actuator_log(item: ActuatorLog) -> dict:
    return {
        "log_id": item.log_id,
        "actuator_id": item.actuator_id,
        "user_id": item.user_id,
        "action": item.action,
        "trigger_source": item.trigger_source,
        "reason": item.reason,
        "ack_status": item.ack_status,
        "created_at": item.created_at.isoformat() if item.created_at else None,
    }


def ensure_default_actuators(db: Session, greenhouse_id: str) -> list[ActuatorState]:
    existing = (
        db.query(ActuatorState)
        .filter(
            ActuatorState.greenhouse_id == greenhouse_id,
            ActuatorState.area_id.is_(None),
            ActuatorState.actuator_type == "PUMP",
        )
        .first()
    )
    if existing is None:
        now = datetime.now(timezone.utc)
        existing = ActuatorState(
            actuator_id=f"act-{uuid.uuid4().hex[:12]}",
            greenhouse_id=greenhouse_id,
            area_id=None,
            actuator_type="PUMP",
            control_mode="AUTO",
            is_on=False,
            auto_rules=dict(DEFAULT_AUTO_RULES["PUMP"]),
            last_changed_by="AUTO_RULE",
            updated_at=now,
        )
        db.add(existing)
        db.commit()
        db.refresh(existing)
    return [existing]


def get_garden_actuators_payload(
    db: Session, greenhouse_id: str, log_limit: int = 10
) -> dict:
    actuators = ensure_default_actuators(db, greenhouse_id)
    actuator_ids = [item.actuator_id for item in actuators]
    logs = (
        db.query(ActuatorLog)
        .filter(ActuatorLog.actuator_id.in_(actuator_ids))
        .order_by(ActuatorLog.created_at.desc())
        .limit(log_limit)
        .all()
        if actuator_ids
        else []
    )
    return {
        "greenhouse_id": greenhouse_id,
        "actuators": [serialize_actuator(item) for item in actuators],
        "recent_logs": [serialize_actuator_log(item) for item in logs],
    }


def update_actuator_control(
    db: Session,
    greenhouse: Greenhouse,
    actuator_type: str,
    body: ActuatorUpdateInput,
    current_user: User,
) -> dict:
    kind = actuator_type.strip().upper()
    if kind not in VALID_ACTUATOR_TYPES:
        raise HTTPException(
            status_code=422,
            detail="Hệ thống khu vườn ngoài trời chỉ hỗ trợ điều khiển Bơm nước (PUMP)",
        )

    actuators = ensure_default_actuators(db, greenhouse.greenhouse_id)
    target = actuators[0]

    reset_error = bool(body.reset_error)
    now = datetime.now(timezone.utc)
    command_id = str(uuid.uuid4())
    log_id = str(uuid.uuid4())

    if reset_error:
        target.control_mode = "AUTO"
        target.is_on = False
        rules_dict = (
            dict(target.auto_rules)
            if isinstance(target.auto_rules, dict)
            else dict(DEFAULT_AUTO_RULES["PUMP"])
        )
        rules_dict[INTERNAL_PENDING_CMD_KEY] = {
            "command_id": command_id,
            "log_id": log_id,
            "sent_at": now.isoformat(),
            "desired_mode": "AUTO",
            "desired_is_on": False,
            "reset_error": True,
        }
        target.auto_rules = rules_dict
        flag_modified(target, "auto_rules")
        target.last_changed_by = "USER"
        target.updated_at = now

        fb_result = patch_pump_control({"resetError": True})
        log = ActuatorLog(
            log_id=log_id,
            actuator_id=target.actuator_id,
            user_id=current_user.user_id,
            action="RESET_ERROR",
            trigger_source="MANUAL",
            reason=(
                body.reason.strip()
                if body.reason
                else "Người dùng gửi lệnh mở khóa & reset lỗi máy bơm lên Firebase RTDB"
            ),
            ack_status="PENDING",
            created_at=now,
        )
        db.add(log)
        db.commit()
        db.refresh(target)
        db.refresh(log)
        return {
            "actuator": serialize_actuator(target),
            "log": serialize_actuator_log(log),
            "mqtt": fb_result,
            "firebase": fb_result,
        }

    new_mode = target.control_mode
    if body.control_mode is not None:
        candidate_mode = body.control_mode.strip().upper()
        if candidate_mode not in VALID_CONTROL_MODES:
            raise HTTPException(
                status_code=422, detail="control_mode phải là MANUAL hoặc AUTO"
            )
        new_mode = candidate_mode

    if body.is_on is not None and new_mode != "MANUAL":
        raise HTTPException(
            status_code=409,
            detail="Bơm nước đang ở chế độ Tự động (AUTO). Hãy chuyển sang Thủ công (MANUAL) trước khi bật/tắt.",
        )

    mode_changed = new_mode != target.control_mode
    # Safe handoff: switching to MANUAL or AUTO without explicit is_on defaults manualPump OFF
    desired_is_on = body.is_on
    if mode_changed and desired_is_on is None:
        desired_is_on = False
    state_changed = desired_is_on is not None and bool(desired_is_on) != bool(target.is_on)

    if not mode_changed and not state_changed and body.auto_rules is None:
        return {
            "actuator": serialize_actuator(target),
            "log": None,
            "mqtt": {"published": False, "skipped": True, "error": None},
            "firebase": {"published": False, "skipped": True, "error": None},
        }

    target.control_mode = new_mode
    if desired_is_on is not None:
        target.is_on = bool(desired_is_on)

    rules_dict = dict(target.auto_rules) if isinstance(target.auto_rules, dict) else dict(DEFAULT_AUTO_RULES["PUMP"])
    if body.auto_rules is not None:
        for k, v in body.auto_rules.items():
            if k not in (INTERNAL_DEVICE_STATUS_KEY, INTERNAL_PENDING_CMD_KEY):
                rules_dict[k] = v

    rules_dict[INTERNAL_PENDING_CMD_KEY] = {
        "command_id": command_id,
        "log_id": log_id,
        "sent_at": now.isoformat(),
        "desired_mode": target.control_mode,
        "desired_is_on": bool(target.is_on),
        "reset_error": False,
    }
    target.auto_rules = rules_dict
    flag_modified(target, "auto_rules")

    target.last_changed_by = "USER"
    target.updated_at = now

    if state_changed and not mode_changed:
        action = "TURN_ON" if target.is_on else "TURN_OFF"
    elif mode_changed and body.is_on is None:
        action = "MODE_CHANGE"
    elif state_changed:
        action = "TURN_ON" if target.is_on else "TURN_OFF"
    else:
        action = "MODE_CHANGE"

    firebase_payload = {
        "mode": target.control_mode,
        "manualPump": bool(target.is_on) if target.control_mode == "MANUAL" else False,
    }
    fb_result = patch_pump_control(firebase_payload)

    if mode_changed and body.is_on is None:
        default_reason = f"Người dùng chuyển Bơm nước sang chế độ {target.control_mode}"
    else:
        default_reason = f"Người dùng {'bật' if target.is_on else 'tắt'} Bơm nước ở chế độ {target.control_mode}"

    log = ActuatorLog(
        log_id=log_id,
        actuator_id=target.actuator_id,
        user_id=current_user.user_id,
        action=action,
        trigger_source="MANUAL",
        reason=(body.reason.strip() if body.reason else default_reason),
        ack_status="PENDING",
        created_at=now,
    )
    db.add(log)
    db.commit()
    db.refresh(target)
    db.refresh(log)

    return {
        "actuator": serialize_actuator(target),
        "log": serialize_actuator_log(log),
        "mqtt": fb_result,
        "firebase": fb_result,
    }


def evaluate_auto_actuators(
    db: Session,
    device: Device,
    sensor_log: SensorLog,
    thresholds: dict,
) -> list[dict]:
    """Deprecated: ESP32-S3 is the Single Source of Truth for 4-tier AUTO watering."""
    return []
