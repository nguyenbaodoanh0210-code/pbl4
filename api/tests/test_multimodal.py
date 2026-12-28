"""Unit & integration checks for Multimodal AI fusion and ESP32-CAM diagnosis pipeline."""

from pathlib import Path
import unittest
from tests import support  # Configure isolated DB and disabled MQTT before app imports.

from fastapi import HTTPException

from app.core.database import SessionLocal
from app.models import CameraLog, Device, Greenhouse, GreenhouseArea, Notification, Recommendation, User
from app.services.camera_service import (
    UPLOAD_DIR,
    resolve_stored_image_path,
    resolve_uploaded_filename,
    run_camera_diagnosis,
)
from app.services.multimodal_service import fuse_multimodal_diagnosis


API_ROOT = Path(__file__).resolve().parents[1]


class TestMultimodalFusion(unittest.TestCase):
    def test_fungal_disease_corroborated_by_high_humidity_and_low_light(self):
        cnn = {"class_name": "leaf spot", "scores": {"leaf spot": 0.80, "healthy": 0.20}}
        env_snapshot = {"temperature": 25.5, "humidity": 89.5, "light_level": 3500.0}
        env_history = [
            {"temperature": 25.2, "humidity": 87.0, "light_level": 4100.0},
            {"temperature": 25.4, "humidity": 88.5, "light_level": 3800.0},
            env_snapshot,
        ]
        crop = {
            "crop_name": "Cây ớt",
            "max_temp": 33.0,
            "min_humidity": 55.0,
            "max_humidity": 80.0,
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 8000.0,
            "fungal_duration_minutes": 60,
        }
        result = fuse_multimodal_diagnosis(cnn, env_snapshot, env_history, crop)
        self.assertEqual(result["final_diagnosis"], "Nấm đốm lá (Leaf Spot)")
        self.assertFalse(result["is_healthy"])
        self.assertGreater(result["multimodal_confidence"], result["cnn_confidence"])
        self.assertAlmostEqual(result["multimodal_confidence"], 0.92, places=2)
        self.assertIn("89.5%", result["multimodal_reason"])
        self.assertIn("Cây ớt", result["multimodal_reason"])
        self.assertIn("lá ớt", result["recommended_action"])

    def test_fungal_disease_dampened_when_outdoor_environment_is_dry_and_bright(self):
        cnn = {"class_name": "leaf spot", "scores": {"leaf spot": 0.72, "healthy": 0.28}}
        env_snapshot = {"temperature": 29.0, "humidity": 58.0, "light_level": 32000.0}
        crop = {
            "crop_name": "Cây ớt",
            "max_humidity": 80.0,
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 8000.0,
        }
        result = fuse_multimodal_diagnosis(cnn, env_snapshot, [env_snapshot], crop)
        self.assertLess(result["multimodal_confidence"], result["cnn_confidence"])
        self.assertIn("khô thoáng", result["multimodal_reason"])

    def test_healthy_leaf_with_high_fungal_risk_emits_preventive_warning(self):
        cnn = {"class_name": "healthy", "scores": {"healthy": 0.91, "leaf spot": 0.09}}
        env_snapshot = {"temperature": 24.0, "humidity": 90.0, "light_level": 4000.0}
        env_history = [
            {"temperature": 24.0, "humidity": 88.0, "light_level": 4200.0},
            env_snapshot,
        ]
        crop = {
            "crop_name": "Cây xà lách",
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 6000.0,
        }
        result = fuse_multimodal_diagnosis(cnn, env_snapshot, env_history, crop)
        self.assertTrue(result["is_healthy"])
        self.assertEqual(result["final_diagnosis"], "Khỏe mạnh")
        self.assertIn("cảnh báo sớm", result["multimodal_reason"])
        self.assertIn("bơm tưới", result["recommended_action"])

    def test_no_leaf_prediction_skips_weather_boost_and_marks_has_leaf_false(self):
        cnn = {"class_name": "no_leaf", "scores": {"no_leaf": 0.94, "healthy": 0.04, "leaf spot": 0.02}}
        env_snapshot = {"temperature": 24.0, "humidity": 92.0, "light_level": 2000.0}
        result = fuse_multimodal_diagnosis(cnn, env_snapshot, [env_snapshot], {"crop_name": "Cây ớt"})
        self.assertFalse(result["is_healthy"])
        self.assertFalse(result["has_leaf"])
        self.assertEqual(result["final_diagnosis"], "Không phát hiện lá cây trong ảnh")
        self.assertEqual(result["confidence_delta"], 0.0)
        self.assertIn("không phát hiện lá cây", result["multimodal_reason"].lower())

    def test_lettuce_multicrop_classes_fuse_with_lettuce_guidance(self):
        cnn_bad = {"class_name": "lettuce_unhealthy", "scores": {"lettuce_unhealthy": 0.80, "lettuce_healthy": 0.20}}
        env_snapshot = {"temperature": 22.0, "humidity": 90.0, "light_level": 3000.0}
        crop = {
            "crop_name": "Cây xà lách",
            "fungal_humidity_threshold": 85.0,
            "fungal_light_threshold": 8000.0,
        }
        res_bad = fuse_multimodal_diagnosis(cnn_bad, env_snapshot, [env_snapshot, env_snapshot], crop)
        self.assertFalse(res_bad["is_healthy"])
        self.assertTrue(res_bad["has_leaf"])
        self.assertIn("xà lách", res_bad["final_diagnosis"].lower())
        self.assertAlmostEqual(res_bad["multimodal_confidence"], 0.92, places=2)
        self.assertIn("xà lách", res_bad["recommended_action"].lower())

        cnn_ok = {"class_name": "lettuce_healthy", "scores": {"lettuce_healthy": 0.93, "lettuce_unhealthy": 0.07}}
        res_ok = fuse_multimodal_diagnosis(cnn_ok, {"temperature": 21.0, "humidity": 65.0, "light_level": 18000.0}, [], crop)
        self.assertTrue(res_ok["is_healthy"])
        self.assertIn("xà lách", res_ok["final_diagnosis"].lower())

        cnn_dm = {"class_name": "lettuce_downy_mildew", "scores": {"lettuce_downy_mildew": 0.80, "lettuce_healthy": 0.20}}
        res_dm = fuse_multimodal_diagnosis(cnn_dm, env_snapshot, [env_snapshot, env_snapshot], crop)
        self.assertIn("sương mai", res_dm["final_diagnosis"].lower())
        self.assertAlmostEqual(res_dm["multimodal_confidence"], 0.92, places=2)

        cnn_viral = {"class_name": "lettuce_viral", "scores": {"lettuce_viral": 0.78, "lettuce_healthy": 0.22}}
        res_viral = fuse_multimodal_diagnosis(cnn_viral, {"temperature": 35.0, "humidity": 48.0, "light_level": 30000.0}, [], {"crop_name": "Cây xà lách", "max_temp": 26.0, "min_humidity": 55.0})
        self.assertIn("virus", res_viral["final_diagnosis"].lower())
        self.assertAlmostEqual(res_viral["multimodal_confidence"], 0.87, places=2)

        for cls_key, kw in [
            ("lettuce_bacterial", "vi khuẩn"),
            ("lettuce_powdery_mildew", "phấn trắng"),
            ("lettuce_septoria_blight", "septoria"),
            ("lettuce_wilt_blight", "cháy mép"),
        ]:
            res = fuse_multimodal_diagnosis({"class_name": cls_key, "scores": {cls_key: 0.81}}, env_snapshot, [env_snapshot], crop)
            self.assertIn(kw, res["final_diagnosis"].lower())
            self.assertFalse(res["is_healthy"])
            self.assertTrue(res["has_leaf"])

    def test_path_traversal_is_blocked(self):
        with self.assertRaises(HTTPException) as ctx:
            resolve_uploaded_filename("../.env")
        self.assertEqual(ctx.exception.status_code, 400)


class TestCameraPipelineIntegration(unittest.TestCase):
    def test_end_to_end_camera_diagnosis_persists_and_alerts(self):
        sample_images = sorted(
            (API_ROOT / "data" / "chili_plant_disease" / "test" / "unhealthy" / "leaf spot").glob("*.jpg")
        )
        self.assertTrue(sample_images, "Expected at least one sample chili image in test dataset")
        image_bytes = sample_images[0].read_bytes()

        def fake_cnn(raw_bytes: bytes, content_type: str | None = None) -> dict:
            return {
                "class_name": "leaf spot",
                "scores": {"leaf spot": 0.82, "yellowish": 0.10, "healthy": 0.08},
                "model_version": "unit_test_cnn+multimodal_v1",
            }

        db = SessionLocal()
        created_log_id = None
        saved_filename = None
        try:
            garden = db.query(Greenhouse).filter(Greenhouse.greenhouse_id == "garden-outdoor-01").first()
            area = db.query(GreenhouseArea).filter(GreenhouseArea.area_id == "area-chili-01").first()
            device = db.query(Device).filter(Device.device_id == "ESP32CAM-CHILI-01").first()
            self.assertIsNotNone(garden)
            self.assertIsNotNone(area)

            res = run_camera_diagnosis(
                db=db,
                greenhouse=garden,
                image_bytes=image_bytes,
                expected_content_type="image/jpeg",
                area=area,
                device=device,
                trigger_type="ENV_ALERT",
                predictor=fake_cnn,
            )
            cam_log = res["camera_log"]
            created_log_id = cam_log["log_id"]
            saved_filename = cam_log["image_url"].split("/")[-1]

            self.assertEqual(cam_log["trigger_type"], "ENV_ALERT")
            self.assertEqual(cam_log["ai_diagnosis"], "Nấm đốm lá (Leaf Spot)")
            self.assertGreater(cam_log["confidence_score"], cam_log["cnn_confidence"])
            self.assertIsNotNone(cam_log["temperature_at_capture"])
            self.assertIsNotNone(cam_log["humidity_at_capture"])
            self.assertIsNotNone(cam_log["light_at_capture"])
            self.assertTrue(res["notification_created"])
            self.assertIsNotNone(res["recommendation_id"])

            # Verify stored image resolves safely
            path, media_type = resolve_stored_image_path(cam_log["image_url"])
            self.assertTrue(path.is_file())
            self.assertEqual(media_type, "image/jpeg")
        finally:
            if created_log_id:
                db.query(Notification).filter(Notification.camera_log_id == created_log_id).delete(synchronize_session=False)
                db.query(Recommendation).filter(Recommendation.camera_log_id == created_log_id).delete(synchronize_session=False)
                db.query(CameraLog).filter(CameraLog.log_id == created_log_id).delete(synchronize_session=False)
                db.commit()
            if saved_filename:
                (UPLOAD_DIR / saved_filename).unlink(missing_ok=True)
            db.close()


if __name__ == "__main__":
    unittest.main()
