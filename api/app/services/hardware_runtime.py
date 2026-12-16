"""One MQTT receiver + irrigation watchdog per project, shared by web and CLI."""
from __future__ import annotations
import logging
import os
from pathlib import Path
import threading

from ..core.database import SessionLocal
from .actuator_service import enforce_timeouts
from .mqtt_service import start_mqtt

logger = logging.getLogger(__name__)
LOCK_PATH = Path(__file__).resolve().parents[2] / ".runtime" / "hardware.lock"


class HardwareRuntime:
    def __init__(self, lock_path=LOCK_PATH):
        self.lock_path = Path(lock_path)
        self._lock = None
        self.client = None
        self.thread = None
        self.stop_event = threading.Event()

    def _acquire(self):
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = self.lock_path.open("a+b")
        if self._lock.seek(0, 2) == 0:
            self._lock.write(b"0")
            self._lock.flush()
        self._lock.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self._lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._lock.close()
            self._lock = None
            raise RuntimeError("Hardware worker already runs for this project") from None

    def _release(self):
        if self._lock:
            self._lock.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self._lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self._lock, fcntl.LOCK_UN)
            self._lock.close()
            self._lock = None

    def _watchdog(self):
        while not self.stop_event.wait(2):
            try:
                with SessionLocal() as db:
                    enforce_timeouts(db)
            except Exception as exc:
                logger.error("Irrigation watchdog failed: %s", type(exc).__name__)

    def start(self):
        if self.client is not None:
            return
        self._acquire()
        try:
            self.stop_event.clear()
            self.client = start_mqtt()
            self.thread = threading.Thread(target=self._watchdog, name="irrigation-watchdog", daemon=True)
            self.thread.start()
        except Exception:
            self.stop()
            raise

    def stop(self):
        self.stop_event.set()
        if self.thread and self.thread.ident is not None:
            self.thread.join(timeout=10)
            if self.thread.is_alive():
                # Do not allow a second worker to overlap a still-running DB call.
                logger.error("Hardware watchdog is still stopping")
                raise RuntimeError("Hardware watchdog is still stopping")
            self.thread = None
        if self.client:
            try:
                self.client.disconnect()
            finally:
                try:
                    self.client.loop_stop()
                finally:
                    self.client = None
                    self._release()
        else:
            self._release()

    def status(self):
        return {"running": bool(self.thread and self.thread.is_alive()),
                "mqtt_connected": bool(self.client and self.client.is_connected())}
