"""Standalone hardware worker. Alternative to ENABLE_MQTT_WORKER in the web process."""
from .services.hardware_runtime import HardwareRuntime


def main():
    runtime = HardwareRuntime()
    runtime.start()
    try:
        while not runtime.stop_event.wait(1):
            pass
    except KeyboardInterrupt:
        pass
    finally:
        runtime.stop()


if __name__ == "__main__":
    main()
