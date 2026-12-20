import io
import json
import os
import unittest
from base64 import urlsafe_b64encode
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.auth import AuthenticatedUser, require_authenticated_user
from app import main

# This app exists only in the test suite. The actual protected CRUD is SDD-002.
protected_app = FastAPI()


@protected_app.get("/protected")
def protected(user: AuthenticatedUser = Depends(require_authenticated_user)):
    return user


class SupabaseResponse(io.BytesIO):
    def __init__(self, value):
        super().__init__(json.dumps(value).encode("utf-8"))


def provider_error(status):
    return HTTPError(
        "https://example.supabase.co/auth/v1/user",
        status,
        "internal provider error",
        {},
        io.BytesIO(b'{"detail":"PRIVATE_PROVIDER_DETAIL"}'),
    )


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "SUPABASE_URL": "https://example.supabase.co",
            "SUPABASE_KEY": "sb_publishable_test_value",
            "SUPABASE_AUTH_KEY": "",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.client = TestClient(main.app)
        self.protected = TestClient(protected_app)
        self.addCleanup(self.client.close)
        self.addCleanup(self.protected.close)

    def login(self, **kwargs):
        return self.client.post("/api/login", json={
            "email": "device@example.com",
            "password": "test-only-password",
            **kwargs,
        })

    @patch("app.auth._open")
    def test_login_forwards_credentials_and_returns_only_session_contract(self, upstream):
        upstream.return_value = SupabaseResponse({
            "access_token": "test.jwt.token",
            "token_type": "bearer",
            "expires_in": 1234,
            "refresh_token": "not-returned",
            "user": {"id": "test-user"},
        })
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {
            "access_token": "test.jwt.token",
            "token_type": "bearer",
            "expires_in": 1234,
        })
        self.assertEqual(response.headers["cache-control"], "no-store")
        request = upstream.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(request.full_url, "https://example.supabase.co/auth/v1/token?grant_type=password")
        self.assertEqual(request.get_header("Apikey"), "sb_publishable_test_value")
        self.assertEqual(json.loads(request.data), {
            "email": "device@example.com",
            "password": "test-only-password",
        })
        self.assertIsNone(request.get_header("Authorization"))

    @patch("app.auth._open")
    def test_invalid_credentials_are_sanitized(self, upstream):
        upstream.side_effect = provider_error(400)
        response = self.login()
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.assertNotIn("PRIVATE_PROVIDER_DETAIL", response.text)
        self.assertNotIn("test-only-password", response.text)

    @patch("app.auth._open")
    def test_invalid_payload_never_echoes_password(self, upstream):
        for payload in [
            {"email": "bad-email", "password": "do-not-echo"},
            {"email": "valid@example.com", "password": ["do-not-echo"]},
            {"email": "valid@example.com", "password": ""},
            {"email": "valid@example.com"},
        ]:
            with self.subTest(payload=payload):
                response = self.client.post("/api/login", json=payload)
                self.assertEqual(response.status_code, 422)
                self.assertNotIn("do-not-echo", response.text)
        malformed = self.client.post(
            "/api/login",
            content='{"password":"do-not-echo"',
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(malformed.status_code, 422)
        self.assertNotIn("do-not-echo", malformed.text)
        upstream.assert_not_called()

    @patch("app.auth._open")
    def test_missing_auth_config_does_not_contact_upstream(self, upstream):
        with patch.dict(os.environ, {"SUPABASE_KEY": "", "SUPABASE_AUTH_KEY": ""}):
            self.assertEqual(self.login().status_code, 503)
        upstream.assert_not_called()

    @patch("app.auth._open")
    def test_privileged_key_rejected_unless_public_auth_key_configured(self, upstream):
        with patch.dict(os.environ, {"SUPABASE_KEY": "sb_secret_test_value"}):
            self.assertEqual(self.login().status_code, 503)
            upstream.assert_not_called()
            with patch.dict(os.environ, {"SUPABASE_AUTH_KEY": "sb_publishable_separate"}):
                upstream.return_value = SupabaseResponse({
                    "access_token": "test.jwt.token", "expires_in": 1234, "token_type": "bearer",
                })
                self.assertEqual(self.login().status_code, 200)
                self.assertEqual(upstream.call_args.args[0].get_header("Apikey"), "sb_publishable_separate")

    @patch("app.auth._open")
    def test_legacy_anon_key_supported_but_service_role_rejected(self, upstream):
        for role, expected in [("anon", 200), ("service_role", 503)]:
            with self.subTest(role=role):
                segment = urlsafe_b64encode(json.dumps({"role": role}).encode()).decode().rstrip("=")
                key = f"fixture.{segment}.fixture"
                upstream.reset_mock()
                upstream.return_value = SupabaseResponse({
                    "access_token": "test.jwt.token", "expires_in": 1234, "token_type": "bearer",
                })
                with patch.dict(os.environ, {"SUPABASE_KEY": key}):
                    self.assertEqual(self.login().status_code, expected)
                if expected == 200:
                    self.assertEqual(upstream.call_args.args[0].get_header("Apikey"), key)
                else:
                    upstream.assert_not_called()

    @patch("app.auth._open")
    def test_provider_status_mapping(self, upstream):
        for upstream_code, expected in [(401, 401), (403, 401), (422, 401),
                                        (429, 429), (500, 502), (503, 503), (504, 503)]:
            with self.subTest(upstream_code=upstream_code):
                upstream.side_effect = provider_error(upstream_code)
                response = self.login()
                self.assertEqual(response.status_code, expected)
                self.assertNotIn("PRIVATE_PROVIDER_DETAIL", response.text)

    @patch("app.auth._open")
    def test_network_failures(self, upstream):
        for error in [URLError("private network detail"), TimeoutError("private timeout detail")]:
            with self.subTest(error=type(error).__name__):
                upstream.side_effect = error
                response = self.login()
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("private", response.text)

    @patch("app.auth._open")
    def test_malformed_session_rejected(self, upstream):
        for payload in [
            [], {}, {"access_token": "token", "token_type": "bearer"},
            {"access_token": " ", "token_type": "bearer", "expires_in": 100},
            {"access_token": "token", "token_type": "basic", "expires_in": 100},
        ]:
            with self.subTest(payload=payload):
                upstream.return_value = SupabaseResponse(payload)
                self.assertEqual(self.login().status_code, 502)
        upstream.return_value = io.BytesIO(b"invalid-json")
        self.assertEqual(self.login().status_code, 502)

    @patch("app.auth._open")
    def test_valid_bearer_checked_by_auth_server_and_not_serialized(self, upstream):
        upstream.return_value = SupabaseResponse({"id": "device-user-id", "email": "device@example.com"})
        response = self.protected.get("/protected", headers={"Authorization": "Bearer test.jwt.token"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"user_id": "device-user-id"})
        request = upstream.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.full_url, "https://example.supabase.co/auth/v1/user")
        self.assertEqual(request.get_header("Authorization"), "Bearer test.jwt.token")
        self.assertEqual(request.get_header("Apikey"), "sb_publishable_test_value")

    @patch("app.auth._open")
    def test_absent_or_wrong_scheme_token_rejected_locally(self, upstream):
        for headers in [{}, {"Authorization": "Basic test"}, {"Authorization": "Bearer "},
                        {"Authorization": "Bearer invalid token"}]:
            with self.subTest(headers=headers):
                self.assertEqual(self.protected.get("/protected", headers=headers).status_code, 401)
        upstream.assert_not_called()

    @patch("app.auth._open")
    def test_invalid_or_expired_token_rejected(self, upstream):
        for code in (401, 403):
            with self.subTest(code=code):
                upstream.side_effect = provider_error(code)
                response = self.protected.get("/protected", headers={"Authorization": "Bearer invalid.token"})
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.headers["www-authenticate"], "Bearer")

    @patch("app.auth._open")
    def test_missing_user_identity_fails_closed(self, upstream):
        upstream.return_value = SupabaseResponse({"id": ""})
        response = self.protected.get("/protected", headers={"Authorization": "Bearer test.jwt.token"})
        self.assertEqual(response.status_code, 502)

    @patch("app.auth._open")
    def test_non_https_auth_url_rejected(self, upstream):
        with patch.dict(os.environ, {"SUPABASE_URL": "http://example.supabase.co"}):
            self.assertEqual(self.login().status_code, 503)
        upstream.assert_not_called()

    @patch("app.auth._open")
    def test_public_dashboard_routes_still_require_no_token(self, upstream):
        with patch.object(main, "USE_DEMO_DATA", True):
            for endpoint in (
                "/health",
                "/api/lecturas/ultima?sensor_id=ESP32-DHT22-01",
                "/api/lecturas?sensor_id=ESP32-DHT22-01",
                "/api/lecturas/promedios?sensor_id=ESP32-DHT22-01",
            ):
                with self.subTest(endpoint=endpoint):
                    self.assertEqual(self.client.get(endpoint).status_code, 200)
        upstream.assert_not_called()


if __name__ == "__main__":
    unittest.main()
