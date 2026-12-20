"""Shared Supabase public-key configuration and redirect-safe HTTPS transport."""
from base64 import urlsafe_b64decode
from json import loads
from os import getenv
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class SupabaseConfigurationError(Exception):
    pass


def is_public_api_key(key: str) -> bool:
    """Classify the configured project key; never use this to authenticate a user."""
    if key.startswith("sb_publishable_"):
        return True
    # Legacy anon keys are JWTs. Inspect the role only to avoid using a
    # privileged key for Auth; Supabase remains responsible for key validity.
    try:
        parts = key.split(".")
        if len(parts) != 3:
            return False
        payload = parts[1] + "=" * (-len(parts[1]) % 4)
        claims = loads(urlsafe_b64decode(payload))
        return isinstance(claims, dict) and claims.get("role") == "anon"
    except (ValueError, UnicodeError):
        return False


def public_config() -> tuple[str, str]:
    url = getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = (getenv("SUPABASE_AUTH_KEY") or getenv("SUPABASE_KEY", "")).strip()
    try:
        parsed = urlsplit(url)
    except ValueError:
        raise SupabaseConfigurationError() from None
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path
        or parsed.query
        or parsed.fragment
        or not is_public_api_key(key)
    ):
        raise SupabaseConfigurationError()
    return url, key


class _NoRedirects(HTTPRedirectHandler):
    """Do not forward credentials or a Bearer token to redirect targets."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_request(request: Request):
    return build_opener(_NoRedirects()).open(request, timeout=15)


