"""Authentication against Supabase Auth; no locally issued or decoded user JWTs."""

from base64 import urlsafe_b64decode
from json import JSONDecodeError, dumps, loads
from os import getenv
from typing import Annotated, Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from fastapi import APIRouter, Depends, HTTPException, Request as FastAPIRequest, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, SecretStr, StringConstraints, ValidationError, field_validator


class SafeLoginRoute(APIRoute):
    """Never echo a request body or its validation inputs (including passwords)."""

    def get_route_handler(self):
        original = super().get_route_handler()

        async def handler(request: FastAPIRequest) -> Response:
            try:
                return await original(request)
            except RequestValidationError:
                return JSONResponse(
                    status_code=422,
                    content={"detail": "Se requieren correo y contraseña válidos"},
                    headers={"Cache-Control": "no-store"},
                )

        return handler


router = APIRouter(route_class=SafeLoginRoute, tags=["autenticación"])
bearer = HTTPBearer(auto_error=False)


class LoginRequest(BaseModel):
    email: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=254)]
    password: SecretStr = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        local, separator, domain = value.partition("@")
        if not separator or not local or not domain or "@" in domain or any(c.isspace() for c in value):
            raise ValueError("Correo inválido")
        return value


class LoginResponse(BaseModel):
    access_token: str = Field(min_length=1)
    token_type: str
    expires_in: int = Field(gt=0)


class AuthenticatedUser(BaseModel):
    user_id: str = Field(min_length=1)
    access_token: SecretStr = Field(exclude=True)


def _is_public_api_key(key: str) -> bool:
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


def _auth_config() -> tuple[str, str]:
    url = getenv("SUPABASE_URL", "").strip().rstrip("/")
    key = (getenv("SUPABASE_AUTH_KEY") or getenv("SUPABASE_KEY", "")).strip()
    try:
        parsed = urlsplit(url)
    except ValueError:
        raise HTTPException(503, "Configuración de autenticación no disponible") from None
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path
        or parsed.query
        or parsed.fragment
        or not _is_public_api_key(key)
    ):
        raise HTTPException(503, "Configuración de autenticación no disponible")
    return url, key


class _NoRedirects(HTTPRedirectHandler):
    """Do not forward credentials or a Bearer token to redirect targets."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _open(request: Request):
    return build_opener(_NoRedirects()).open(request, timeout=15)


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Credenciales o token inválidos",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _auth_request(path: str, *, body: dict[str, str] | None = None, token: str | None = None) -> dict[str, Any]:
    url, key = _auth_config()
    headers = {"apikey": key, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    if token is not None:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(
        f"{url}/auth/v1/{path}",
        data=dumps(body).encode("utf-8") if body is not None else None,
        headers=headers,
        method="POST" if body is not None else "GET",
    )
    try:
        with _open(request) as response:
            payload = loads(response.read().decode("utf-8"))
    except HTTPError as error:
        status = error.code
        error.close()
        if status in (400, 401, 403, 422):
            raise _unauthorized() from None
        if status == 429:
            raise HTTPException(429, "Límite de solicitudes de autenticación alcanzado") from None
        if status in (503, 504):
            raise HTTPException(503, "Servicio de autenticación no disponible") from None
        raise HTTPException(502, "Error del proveedor de autenticación") from None
    except (URLError, TimeoutError, OSError):
        raise HTTPException(503, "Servicio de autenticación no disponible") from None
    except (JSONDecodeError, UnicodeError):
        raise HTTPException(502, "Respuesta inválida del proveedor de autenticación") from None
    if not isinstance(payload, dict):
        raise HTTPException(502, "Respuesta inválida del proveedor de autenticación")
    return payload


@router.post("/api/login", response_model=LoginResponse)
def login(credentials: LoginRequest, response: Response) -> LoginResponse:
    session = _auth_request(
        "token?grant_type=password",
        body={"email": credentials.email, "password": credentials.password.get_secret_value()},
    )
    try:
        result = LoginResponse.model_validate(session)
    except ValidationError:
        raise HTTPException(502, "Respuesta inválida del proveedor de autenticación") from None
    if result.token_type.lower() != "bearer" or not result.access_token.strip():
        raise HTTPException(502, "Respuesta inválida del proveedor de autenticación")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return result


def require_authenticated_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> AuthenticatedUser:
    """Reusable dependency for the protected CRUD in SDD-002."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()
    token = credentials.credentials.strip()
    if not token or not token.isascii() or any(not c.isprintable() or c.isspace() for c in token):
        raise _unauthorized()
    user = _auth_request("user", token=token)
    user_id = user.get("id")
    if not isinstance(user_id, str) or not user_id.strip():
        raise HTTPException(502, "Respuesta inválida del proveedor de autenticación")
    return AuthenticatedUser(user_id=user_id, access_token=SecretStr(token))
