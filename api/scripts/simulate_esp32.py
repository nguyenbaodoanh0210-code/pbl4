"""Preview demo telemetry; --publish requires a separately registered simulation device."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import random
import time
from dotenv import load_dotenv


def build_payload(device_id, token):
    return {"device_id": device_id, "device_token": token,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "temperature": round(random.uniform(25, 32), 1),
            "humidity": round(random.uniform(60, 80), 1),
            "light_level": round(random.uniform(15000, 35000)),
            "soil_moisture": round(random.uniform(45, 65), 1)}


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device-id", help="Dedicated SENSOR_NODE with no pump binding")
    parser.add_argument("--publish", action="store_true", help="Send demo readings every 30 seconds")
    args = parser.parse_args()
    if not args.publish:
        print(json.dumps(build_payload(args.device_id or "SIMULATOR-01", "REDACTED"), indent=2))
        print("Preview only. No MQTT message sent.")
        return
    token = os.getenv("DEVICE_INGEST_TOKEN", "")
    if not args.device_id or not token:
        parser.error("--publish requires --device-id and DEVICE_INGEST_TOKEN in api/.env")
    from app.services.mqtt_publisher import create_mqtt_client, mqtt_settings
    cfg = mqtt_settings()
    if not cfg["enabled"]:
        parser.error("MQTT publishing is disabled")
    client = create_mqtt_client()
    if cfg["username"] or cfg["password"]:
        client.username_pw_set(cfg["username"], cfg["password"])
    if cfg["tls"]:
        client.tls_set()
    try:
        client.connect(cfg["broker"], cfg["port"], 60)
        client.loop_start()
        while True:
            info = client.publish(os.getenv("MQTT_TOPIC", "smart_greenhouse/24T_Nhat1/sensors"),
                                  json.dumps(build_payload(args.device_id, token)), qos=1)
            info.wait_for_publish(timeout=cfg["timeout"])
            print("Demo reading published" if info.is_published() else "Publish unconfirmed")
            time.sleep(30)
    except KeyboardInterrupt:
        pass
    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
