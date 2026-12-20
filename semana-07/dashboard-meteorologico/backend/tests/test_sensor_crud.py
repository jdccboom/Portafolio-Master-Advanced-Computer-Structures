import io
import json
import os
import unittest
from datetime import date, datetime, timezone
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

from fastapi.testclient import TestClient

from app.application.ports import ReadingNotFound, SensorRepository
from app.application.sensor_service import SensorService
from app.domain.sensor_reading import DomainValidationError, Measurement, ReadingFilter, SensorReading
from app.main import app


BASE = "/api/datos_sensor"
TOKEN = "fixture.user.jwt"
HEADERS = {"Authorization": f"Bearer {TOKEN}"}
MEASUREMENT = {"temp": 25.5, "humedad": 65.2, "id_sensor": 1, "presion": 1013.25}
ROW = {"id": 125, "created_at": "2026-12-20T15:30:00+00:00", **MEASUREMENT}


class ProviderResponse(io.BytesIO):
    def __init__(self, data, headers=None):
        super().__init__(json.dumps(data).encode("utf-8"))
        self.headers = headers or {}


def provider_error(status, code="provider-code", headers=None):
    return HTTPError(
        "https://example.supabase.co/rest/v1/datos_sensor",
        status, "private detail", headers or {},
        io.BytesIO(json.dumps({"code": code, "message": "PRIVATE_PROVIDER_DETAIL"}).encode()),
    )


class SensorCrudTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "sb_secret_fixture",  # legacy reads could use a privileged key
            "SUPABASE_AUTH_KEY": "sb_publishable_fixture",
            "SUPABASE_TABLE": "datos_sensor",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        auth_patch = patch("app.auth._open")
        self.auth = auth_patch.start()
        self.addCleanup(auth_patch.stop)
        self.auth.side_effect = lambda request: ProviderResponse({"id": "fixture-user"})
        upstream_patch = patch("app.infrastructure.supabase_sensor_repository.open_request")
        self.upstream = upstream_patch.start()
        self.addCleanup(upstream_patch.stop)
        self.upstream.side_effect = lambda request: ProviderResponse([ROW])
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def request(self, method, path=BASE, **kwargs):
        return self.client.request(method, path, headers=HEADERS, **kwargs)

    def outgoing(self, method):
        req = self.upstream.call_args.args[0]
        self.assertEqual(req.get_method(), method)
        self.assertEqual(urlsplit(req.full_url).path, "/rest/v1/datos_sensor")
        self.assertEqual(req.get_header("Authorization"), f"Bearer {TOKEN}")
        self.assertEqual(req.get_header("Apikey"), "sb_publishable_fixture")
        self.assertNotIn("sb_secret_fixture", str(req.headers))
        return req, parse_qs(urlsplit(req.full_url).query)

    def test_create_from_wokwi_without_pressure(self):
        self.upstream.side_effect = lambda request: ProviderResponse([dict(ROW, presion=None)])
        response = self.request("POST", json={k: v for k, v in MEASUREMENT.items() if k != "presion"})
        self.assertEqual(response.status_code, 201)
        self.assertIsNone(response.json()["presion"])
        req, query = self.outgoing("POST")
        self.assertEqual(json.loads(req.data), dict(MEASUREMENT, presion=None))
        self.assertNotIn("id", json.loads(req.data))
        self.assertNotIn("created_at", json.loads(req.data))
        self.assertEqual(req.get_header("Prefer"), "return=representation,missing=default")
        self.assertEqual(query["select"], ["id,created_at,temp,presion,humedad,id_sensor"])
        self.assertEqual(self.auth.call_args.args[0].get_header("Authorization"), f"Bearer {TOKEN}")

    def test_create_with_pressure_and_only_meteorological_fields(self):
        self.upstream.side_effect = lambda request: ProviderResponse([dict(ROW, internal="not-public")])
        response = self.request("POST", json=MEASUREMENT)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["presion"], MEASUREMENT["presion"])
        self.assertNotIn("internal", response.json())
        req, _ = self.outgoing("POST")
        self.assertEqual(json.loads(req.data), MEASUREMENT)

    def test_list_by_sensor_and_utc_date_range_and_exact_count(self):
        self.upstream.side_effect = lambda request: ProviderResponse([ROW], {"Content-Range": "10-10/21"})
        response = self.request(
            "GET", f"{BASE}?id_sensor=1&fecha_inicial=2026-12-20&fecha_final=2026-12-20&page=2&page_size=10"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 21)
        self.assertEqual(response.json()["pages"], 3)
        self.assertEqual(response.json()["page"], 2)
        req, query = self.outgoing("GET")
        self.assertEqual(req.get_header("Prefer"), "count=exact")
        self.assertEqual(query["id_sensor"], ["eq.1"])
        self.assertEqual(query["created_at"], [
            "gte.2026-12-20T00:00:00+00:00", "lte.2026-12-20T23:59:59.999999+00:00",
        ])
        self.assertEqual(query["offset"], ["10"])
        self.assertEqual(query["limit"], ["10"])
        self.assertEqual(query["order"], ["created_at.desc,id.desc"])

    def test_list_empty_and_out_of_range_page(self):
        self.upstream.side_effect = lambda request: ProviderResponse([], {"Content-Range": "*/0"})
        self.assertEqual(self.request("GET").json(), {
            "items": [], "total": 0, "page": 1, "page_size": 10, "pages": 1,
        })
        self.upstream.side_effect = provider_error(416, headers={"Content-Range": "*/11"})
        response = self.request("GET", f"{BASE}?page=3&page_size=10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["items"], [])
        self.assertEqual(response.json()["total"], 11)

    def test_get_by_id(self):
        response = self.request("GET", f"{BASE}/125")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], 125)
        _, query = self.outgoing("GET")
        self.assertEqual(query["id"], ["eq.125"])
        self.assertEqual(query["limit"], ["1"])

    def test_put_replaces_only_mutable_fields_with_filtered_patch(self):
        changed = dict(MEASUREMENT, temp=26.0, presion=None)
        self.upstream.side_effect = lambda request: ProviderResponse([dict(ROW, **changed)])
        response = self.request("PUT", f"{BASE}/125", json=changed)
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()["presion"])
        req, query = self.outgoing("PATCH")
        self.assertEqual(query["id"], ["eq.125"])
        self.assertEqual(json.loads(req.data), changed)
        self.assertEqual(req.get_header("Prefer"), "return=representation")

    def test_delete_requires_id_filter_and_returns_no_content(self):
        self.upstream.side_effect = lambda request: ProviderResponse([{"id": 125}])
        response = self.request("DELETE", f"{BASE}/125")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        req, query = self.outgoing("DELETE")
        self.assertEqual(query["id"], ["eq.125"])
        self.assertEqual(query["select"], ["id"])
        self.assertIsNone(req.data)

    def test_nonexistent_or_invisible_record(self):
        self.upstream.side_effect = lambda request: ProviderResponse([])
        for method in ("GET", "PUT", "DELETE"):
            with self.subTest(method=method):
                kwargs = {"json": MEASUREMENT} if method == "PUT" else {}
                self.assertEqual(self.request(method, f"{BASE}/125", **kwargs).status_code, 404)

    def test_all_crud_operations_require_bearer(self):
        for method, path in [("POST", BASE), ("GET", BASE), ("GET", f"{BASE}/125"),
                             ("PUT", f"{BASE}/125"), ("DELETE", f"{BASE}/125")]:
            kwargs = {"json": MEASUREMENT} if method in ("POST", "PUT") else {}
            with self.subTest(method=method, path=path):
                response = self.client.request(method, path, **kwargs)
                self.assertEqual(response.status_code, 401)
        self.auth.assert_not_called()
        self.upstream.assert_not_called()

    def test_rejected_token_prevents_any_repository_access(self):
        self.auth.side_effect = provider_error(401)
        response = self.request("POST", json=MEASUREMENT)
        self.assertEqual(response.status_code, 401)
        self.upstream.assert_not_called()

    def test_invalid_measurements_and_read_only_fields(self):
        for changes in [
            {"humedad": -1}, {"humedad": 100.1}, {"id_sensor": 0}, {"id_sensor": 32768},
            {"id_sensor": True}, {"temp": "1"}, {"presion": 0}, {"presion": -1},
            {"id": 125}, {"created_at": "2026-12-20T15:30:00Z"},
        ]:
            with self.subTest(changes=changes):
                self.assertEqual(self.request("POST", json=dict(MEASUREMENT, **changes)).status_code, 422)
        self.assertEqual(self.request("POST", json={"id_sensor": 1}).status_code, 422)
        self.assertEqual(self.request("PUT", f"{BASE}/125", json={
            k: v for k, v in MEASUREMENT.items() if k != "presion"
        }).status_code, 422)
        for bad_value in ("NaN", "Infinity", "-Infinity", "1e999"):
            response = self.request(
                "POST", content='{"temp":'+bad_value+',"humedad":30,"id_sensor":1}',
            )
            # No content-type is also parsed as JSON by FastAPI.
            self.assertEqual(response.status_code, 422)
        self.upstream.assert_not_called()

    def test_invalid_filters_and_ids(self):
        for params in [
            "?fecha_inicial=2026-12-21&fecha_final=2026-12-20",
            "?page=0", "?page_size=101", "?id_sensor=32768", "?fecha_inicial=bad",
        ]:
            with self.subTest(params=params):
                self.assertEqual(self.request("GET", BASE+params).status_code, 422)
        for identifier in ("0", "-1", "9223372036854775808", "not-a-number"):
            self.assertEqual(self.request("GET", f"{BASE}/{identifier}").status_code, 422)
        self.upstream.assert_not_called()

    def test_authorization_and_provider_failures_are_sanitized(self):
        for status, code, expected in [
            (401, "invalid-token", 401), (403, "42501", 403), (409, "23505", 409),
            (400, "23502", 422), (400, "23514", 422), (400, "unknown", 502),
            (404, "table-missing", 502), (429, "rate-limit", 429),
            (500, "provider-error", 502), (503, "unavailable", 503),
        ]:
            with self.subTest(status=status, code=code):
                self.upstream.side_effect = provider_error(status, code)
                response = self.request("POST", json=MEASUREMENT)
                self.assertEqual(response.status_code, expected)
                self.assertNotIn("PRIVATE_PROVIDER_DETAIL", response.text)
                self.assertNotIn(TOKEN, response.text)

    def test_network_and_malformed_responses_fail_closed(self):
        self.upstream.side_effect = URLError("internal network detail")
        self.assertEqual(self.request("GET", f"{BASE}/125").status_code, 503)
        for malformed in ({}, [dict(ROW, temp=None)], [dict(ROW, id=126)], [ROW, ROW]):
            with self.subTest(malformed=malformed):
                self.upstream.side_effect = lambda request: ProviderResponse(malformed)
                self.assertEqual(self.request("GET", f"{BASE}/125").status_code, 502)
        self.upstream.side_effect = lambda request: ProviderResponse([ROW])
        self.assertEqual(self.request("GET").status_code, 502)  # exact count absent
        self.upstream.side_effect = lambda request: ProviderResponse([])
        self.assertEqual(self.request("POST", json=MEASUREMENT).status_code, 502)  # no confirmed insert
        self.upstream.side_effect = lambda request: ProviderResponse([{"id": 126}])
        self.assertEqual(self.request("DELETE", f"{BASE}/125").status_code, 502)

    def test_secret_key_never_used_as_fallback(self):
        with patch.dict(os.environ, {"SUPABASE_AUTH_KEY": ""}):
            self.assertEqual(self.request("POST", json=MEASUREMENT).status_code, 503)
        self.upstream.assert_not_called()

    def test_openapi_documents_all_five_methods_and_security(self):
        paths = self.client.get("/openapi.json").json()["paths"]
        self.assertEqual(set(paths[BASE]), {"post", "get"})
        self.assertEqual(set(paths[f"{BASE}/{{id}}"]), {"get", "put", "delete"})
        for path in (BASE, f"{BASE}/{{id}}"):
            for operation in paths[path].values():
                self.assertTrue(operation.get("security"))
        self.assertIn("201", paths[BASE]["post"]["responses"])
        self.assertIn("204", paths[f"{BASE}/{{id}}"]["delete"]["responses"])
        self.assertFalse(paths["/api/login"]["post"].get("security"))


class DomainAndUseCaseTests(unittest.TestCase):
    def test_domain_rejects_invalid_data_without_http_or_supabase(self):
        for args in [(float("nan"), 30, 1), (10, -1, 1), (10, 30, 32768), (10, 30, 1, 0)]:
            with self.subTest(args=args):
                with self.assertRaises(DomainValidationError):
                    Measurement(*args)
        with self.assertRaises(DomainValidationError):
            ReadingFilter(fecha_inicial=date(2026, 12, 21), fecha_final=date(2026, 12, 20))

    def test_use_case_depends_only_on_repository_port(self):
        repo = Mock(spec=SensorRepository)
        service = SensorService(repo)
        measurement = Measurement(25.5, 60.0, 1, 1013.0)
        persisted = SensorReading(125, datetime(2026, 12, 20, tzinfo=timezone.utc), measurement)
        repo.create.return_value = persisted
        self.assertEqual(service.create(measurement), persisted)
        repo.create.assert_called_once_with(measurement)
        repo.get.return_value = None
        repo.update.return_value = None
        repo.delete.return_value = False
        with self.assertRaises(ReadingNotFound):
            service.get(125)
        with self.assertRaises(ReadingNotFound):
            service.update(125, measurement)
        with self.assertRaises(ReadingNotFound):
            service.delete(125)
        with self.assertRaises(DomainValidationError):
            service.delete(-1)
        repo.delete.assert_called_once_with(125)


if __name__ == "__main__":
    unittest.main()
