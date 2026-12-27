"""Exercise the real estimator and SQL tables without contacting external services."""

import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.database import query
from app.services import weather_service as weather, gee_service as gee
from app.services.alert_service import evaluate


class DemoTests(unittest.TestCase):
    def test_flow(self):
        with TemporaryDirectory() as folder, patch.dict(
            settings,
            DATABASE_URL="sqlite:///" + folder + "/test.db",
            ALERT_RISK_THRESHOLD="0.6",
        ), patch.object(gee, "enabled", False), patch.object(
            weather, "fetch", side_effect=OSError("offline")
        ), TestClient(
            app
        ) as client:
            self.assertTrue(client.get("/health").json()["model_loaded"])
            self.assertEqual(len(client.get("/fields").json()), 1)
            for path in [
                "/",
                "/ndvi/current",
                "/ndvi/timeseries",
                "/ndvi/heatmap",
                "/weather/current",
                "/weather/forecast",
                "/weather/climate-summary",
                "/weather/seasonal-summary",
            ]:
                self.assertEqual(client.get(path).status_code, 200, path)
            field = client.post(
                "/fields", json=dict(name="Test", latitude=15, longitude=74)
            )
            self.assertEqual(field.status_code, 201)
            self.assertEqual(client.get("/predict/latest/2").status_code, 404)
            self.assertEqual(client.get("/predict/history/2?limit=1").json(), [])
            self.assertEqual(client.post("/predict", json={}).status_code, 422)
            self.assertEqual(
                client.post("/predict", json={"field_id": 3}).status_code, 404
            )
            auto = client.post("/predict", json={"field_id": 2}).json()
            self.assertEqual(auto["soil_moisture"], 84.2)
            manual = client.post(
                "/predict",
                json=dict(
                    field_id=2,
                    rainfall=800,
                    temperature=25.7,
                    humidity=76,
                    soil_moisture=78,
                ),
            ).json()
            self.assertEqual(manual["risk_level"], "High")
            recent = client.get("/predict/history/2?limit=1").json()
            self.assertEqual([row["id"] for row in recent], [manual["id"]])
            self.assertEqual(
                client.get("/predict/latest/2").json()["predicted_yield"],
                manual["predicted_yield"],
            )
            self.assertEqual(
                [r["id"] for r in client.get("/predict/history/2").json()],
                [auto["id"], manual["id"]],
            )
            alert = client.get("/alerts/2").json()[0]["id"]
            self.assertEqual(
                client.post(f"/alerts/{alert}/acknowledge").json()["acknowledged"], 1
            )
            self.assertNotIn(
                alert,
                [
                    a["id"]
                    for a in client.get("/alerts/2?unacknowledged_only=true").json()
                ],
            )
            self.assertEqual(client.delete("/fields/2").status_code, 204)
            self.assertFalse(query("SELECT * FROM risk_predictions"))
            self.assertFalse(query("SELECT * FROM alerts"))

    def test_boundaries(self):
        self.assertEqual([weather.scale(n) for n in [0, 1]], [78, 91.4])
        with patch.dict(settings, ALERT_RISK_THRESHOLD="0.6"):
            rain = [{"rainfall": 40}] * 5 + [{"rainfall": 41}]
            self.assertIsNone(evaluate(1, "Medium", 0.5, rain))
            self.assertEqual(
                evaluate(1, "Medium", 0.5, rain[::-1])["severity"], "medium"
            )
            self.assertEqual(evaluate(1, "High", 0.85, rain)["severity"], "high")
