"""Hardware lifecycle tests with isolated DB and mocked network clients."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from tests import support
from fastapi.testclient import TestClient
from app.main import app
from app.services.hardware_runtime import HardwareRuntime
from app.services import mqtt_service


class HardwareTests(unittest.TestCase):
    def test_only_one_worker_and_lock_released_after_stop(self):
        with tempfile.TemporaryDirectory(dir=support._temp_root) as folder, \
                patch('app.services.hardware_runtime.start_mqtt', return_value=Mock()) as start:
            first = HardwareRuntime(Path(folder)/'worker.lock')
            second = HardwareRuntime(Path(folder)/'worker.lock')
            try:
                first.start()
                first.start()
                self.assertTrue(first.status()['running'])
                self.assertEqual(start.call_count, 1)
                with self.assertRaisesRegex(RuntimeError, 'already runs'):
                    second.start()
                first.stop()
                second.start()
                self.assertEqual(start.call_count, 2)
            finally:
                first.stop()
                second.stop()

    def test_failed_start_does_not_leave_lock(self):
        with tempfile.TemporaryDirectory(dir=support._temp_root) as folder:
            runtime = HardwareRuntime(Path(folder)/'worker.lock')
            with patch('app.services.hardware_runtime.start_mqtt', side_effect=OSError('offline')):
                with self.assertRaises(OSError):
                    runtime.start()
            with patch('app.services.hardware_runtime.start_mqtt', return_value=Mock()):
                try:
                    runtime.start()
                    self.assertTrue(runtime.status()['running'])
                finally:
                    runtime.stop()

    def test_web_lifecycle_starts_and_stops_once_and_reports_status(self):
        with patch.dict(os.environ, {'ENABLE_MQTT_WORKER':'true'}), patch('app.main.HardwareRuntime') as factory:
            runtime = factory.return_value
            runtime.status.return_value = {'running':True, 'mqtt_connected':False}
            with TestClient(app) as client:
                runtime.start.assert_called_once()
                self.assertEqual(client.get('/health?check_hardware=true').json()['hardware'], runtime.status.return_value)
                self.assertEqual(client.get('/health').json(), {'status':'ok'})
            runtime.stop.assert_called_once()

    def test_worker_disabled_in_tests(self):
        with patch('app.main.HardwareRuntime') as factory:
            with TestClient(app):
                factory.return_value.start.assert_not_called()

    def test_offline_broker_reconnects_without_blocking_web_startup(self):
        with patch.object(mqtt_service, 'create_mqtt_client'):
            client = mqtt_service.start_mqtt()
            client.connect.assert_not_called()
            client.connect_async.assert_called_once()
            client.loop_start.assert_called_once()
            client.reconnect_delay_set.assert_called_once_with(min_delay=1, max_delay=30)
            mqtt_service.on_connect(client, None, {}, 5)
            client.subscribe.assert_not_called()
            mqtt_service.on_connect(client, None, {}, 0)
            self.assertEqual(client.subscribe.call_count, 2)


if __name__ == '__main__':
    unittest.main()
