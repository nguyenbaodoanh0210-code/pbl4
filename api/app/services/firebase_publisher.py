"""Non-crashing Firebase Realtime Database (RTDB) REST publisher for pump control."""

import logging
import os

import httpx


logger = logging.getLogger(__name__)


def firebase_settings() -> dict:
    db_url = os.getenv("FIREBASE_DATABASE_URL", "").strip().rstrip("/")
    base_path = os.getenv("FIREBASE_DEVICE_BASE_PATH", "devices/garden-outdoor-01").strip().strip("/")
    auth_secret = os.getenv("FIREBASE_AUTH_SECRET", "").strip()
    timeout = float(os.getenv("FIREBASE_TIMEOUT_SEC", "3.0"))
    return {
        "database_url": db_url,
        "base_path": base_path or "devices/garden-outdoor-01",
        "auth_secret": auth_secret,
        "timeout": timeout,
    }


def build_firebase_url(
    subpath: str,
    base_path: str | None = None,
    extra_params: dict | None = None,
) -> tuple[str, str, dict]:
    """Build (full_url, logical_path, query_params) without leaking auth secret into logical_path."""
    cfg = firebase_settings()
    bp = (base_path or cfg["base_path"]).strip("/")
    clean_sub = subpath.strip("/")
    logical_path = f"{bp}/{clean_sub}.json" if clean_sub else f"{bp}.json"
    full_url = f"{cfg['database_url']}/{logical_path}" if cfg["database_url"] else ""
    params = dict(extra_params or {})
    if cfg["auth_secret"]:
        params["auth"] = cfg["auth_secret"]
    return full_url, logical_path, params


def patch_pump_control(payload: dict, base_path: str | None = None) -> dict:
    """PATCH `<BASE>/control.json` on Firebase RTDB; never raises on network failure."""
    cfg = firebase_settings()
    full_url, logical_path, params = build_firebase_url("control", base_path=base_path)

    if not cfg["database_url"]:
        return {
            "published": False,
            "path": logical_path,
            "error": "FIREBASE_DATABASE_URL chưa được cấu hình",
        }

    try:
        with httpx.Client(timeout=cfg["timeout"]) as client:
            resp = client.patch(full_url, params=params, json=payload)
            if 200 <= resp.status_code < 300:
                return {"published": True, "path": logical_path, "error": None}
            return {
                "published": False,
                "path": logical_path,
                "error": f"Firebase HTTP {resp.status_code}",
            }
    except Exception as exc:
        logger.warning("Firebase PATCH failed for %s (%s)", logical_path, type(exc).__name__)
        return {
            "published": False,
            "path": logical_path,
            "error": type(exc).__name__,
        }
