"""SDD-004: deterministic read-only tests; no deployed services or credentials."""
import io
import unittest
from datetime import date
from unittest.mock import patch
from urllib.error import HTTPError

from fastapi.testclient import TestClient

from app import main


SENSOR = "ESP32-DHT22-01"
API = "/api/lecturas"


def row(n, temp=20.0, humidity=55.0, measured="2026-12-20T23:59:59+00:00"):
    return {"id": n, "created_at": measured, "temp": temp, "humedad": humidity,
            "presion": None, "id_sensor": 1}


class FakeProvider:
    """Imitates exact count, filtering, offset and a provider-side result cap."""
    def __init__(self, rows, cap=1000):
        self.rows = rows
        self.cap = cap
        self.calls = []

    def __call__(self, params, *, count=False):
        self.calls.append((params, count))
        p = dict(params)
        items = [r for r in self.rows if r["id_sensor"] == int(p["id_sensor"].split(".")[1])]
        if p.get("id", "").startswith("lte."):
            items = [r for r in items if r["id"] <= int(p["id"][4:])]
        for name, value in params:
            if value == "not.is.null":
                items = [r for r in items if r[name] is not None]
        if p.get("order") == "id.desc":
            items.sort(key=lambda r: r["id"], reverse=True)
        else:
            items.sort(key=lambda r: (r["created_at"], r["id"]), reverse=True)
        total = len(items)
        offset = int(p.get("offset", "0"))
        size = min(int(p.get("limit", "1000")), self.cap)
        items = items[offset:offset + size]
        if p["select"] == "id":
            items = [{"id": r["id"]} for r in items]
        return items, f"*/{total}" if count else None


class PublicReadingsTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)
        self.addCleanup(self.client.close)
        self.addCleanup(patch.stopall)
        patch.object(main, "USE_DEMO_DATA", False).start()

    def provider(self, rows, cap=1000):
        fake = FakeProvider(rows, cap)
        patch.object(main, "supabase_request", side_effect=fake).start()
        return fake

    def get(self, path=API, **params):
        return self.client.get(path, params={"sensor_id": SENSOR, **params})

    def test_latest_without_jwt_and_only_public_fields(self):
        self.provider([row(1), dict(row(2), secret="not exposed")])
        r = self.get(API + "/ultima")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["id"], 2)
        self.assertEqual(set(r.json()), {"id", "sensor_id", "measured_at", "temperature", "humidity", "presion"})

    def test_empty_and_snapshot_zero(self):
        self.provider([])
        payload = self.get().json()
        self.assertEqual(payload["snapshot_id"], 0)
        self.assertEqual(payload["total"], 0)
        self.assertEqual(payload["items"], [])
        self.assertIsNone(self.get(API + "/ultima").json())
        self.assertEqual(self.get(API + "/promedios").json(), [])

    def test_inverted_dates_rejected_before_provider(self):
        with patch.object(main, "supabase_request") as provider:
            for path in [API, API + "/promedios"]:
                r = self.get(path, fecha_inicial="2026-12-21", fecha_final="2026-12-20")
                self.assertEqual(r.status_code, 422)
            provider.assert_not_called()

    def test_utc_filters_exact_count_and_stable_sort(self):
        p = self.provider([row(1), dict(row(2), temp=None), row(3)])
        r = self.get(fecha_inicial="2026-12-20", fecha_final="2026-12-20")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 2)
        self.assertEqual([item["id"] for item in r.json()["items"]], [3, 1])
        params, count = p.calls[-1]
        self.assertTrue(count)
        self.assertIn(("created_at", "gte.2026-12-20T00:00:00+00:00"), params)
        self.assertIn(("created_at", "lte.2026-12-20T23:59:59.999999+00:00"), params)
        self.assertIn(("order", "created_at.desc,id.desc"), params)

    def test_snapshot_excludes_appended_rows_on_next_page(self):
        p = self.provider([row(i) for i in range(1, 13)])
        page1 = self.get(page_size=5).json()
        p.rows.append(row(13))
        page2 = self.get(page=2, page_size=5, snapshot_id=page1["snapshot_id"]).json()
        self.assertEqual(page1["total"], 12)
        self.assertEqual(page2["total"], 12)
        self.assertEqual(page2["snapshot_id"], 12)
        self.assertEqual([r["id"] for r in page2["items"]], [7, 6, 5, 4, 3])
        self.assertEqual(self.get().json()["snapshot_id"], 13)

    def test_out_of_range_page(self):
        self.provider([row(1)])
        r = self.get(page=2)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["total"], 1)
        self.assertEqual(r.json()["items"], [])

    def test_averages_complete_beyond_old_limit_and_provider_cap(self):
        rows = [row(i, temp=20.0 if i <= 10000 else 30.0, humidity=50 + (i % 3))
                for i in range(1, 11006)]
        p = self.provider(rows, cap=777)
        r = self.get(API + "/promedios")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), [{"date": "2026-12-20",
                          "temperature": round(sum(i["temp"] for i in rows) / len(rows), 1),
                          "humidity": round(sum(i["humedad"] for i in rows) / len(rows), 1)}])
        self.assertGreater(len(p.calls), 10)

    def test_daily_grouping_normalizes_timezone(self):
        self.provider([row(1, measured="2026-12-20T20:00:00-05:00")])
        self.assertEqual(self.get(API + "/promedios").json()[0]["date"], "2026-12-21")

    def test_missing_exact_count_is_upstream_error(self):
        with patch.object(main, "supabase_request", return_value=([row(1)], None)):
            self.assertEqual(self.get(snapshot_id=1).status_code, 502)

    def test_aggregate_limit_is_explicit(self):
        self.provider([row(1), row(2)])
        with patch.dict("os.environ", {"MAX_AGGREGATE_READINGS": "1"}):
            self.assertEqual(self.get(API + "/promedios").status_code, 422)

    def test_duplicate_page_during_aggregate_fails_not_partial(self):
        def duplicate(params, count=False):
            return [row(1)], "*/2"
        with patch.object(main, "supabase_request", side_effect=duplicate):
            r = self.get(API + "/promedios", snapshot_id=2)
        self.assertEqual(r.status_code, 409)

    def test_invalid_measurement_fails_not_silently_dropped(self):
        self.provider([row(1, humidity=200.0)])
        self.assertEqual(self.get(API + "/promedios").status_code, 502)

    def test_upstream_private_error_details_not_returned(self):
        err = HTTPError("https://example.invalid/rest/v1/datos_sensor", 403,
                        "private detail", {}, io.BytesIO(b"PRIVATE_PROVIDER_DETAIL"))
        with patch.object(main, "SUPABASE_URL", "https://example.invalid"), \
             patch.object(main, "SUPABASE_KEY", "fixture"), \
             patch.object(main, "urlopen", side_effect=err):
            r = self.get(API + "/ultima")
        self.assertEqual(r.status_code, 502)
        self.assertNotIn("PRIVATE_PROVIDER_DETAIL", r.text)

    def test_demo_accepts_utc_dates(self):
        with patch.object(main, "USE_DEMO_DATA", True):
            r = self.get(fecha_inicial="2026-12-01", fecha_final="2026-12-20")
            self.assertEqual(r.status_code, 200)
            self.assertGreater(r.json()["total"], 0)


if __name__ == "__main__":
    unittest.main()
