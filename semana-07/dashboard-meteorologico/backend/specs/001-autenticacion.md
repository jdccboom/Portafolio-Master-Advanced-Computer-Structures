# SDD-001 — Autenticación con Supabase Auth

## Estado

Alcance aprobado por el responsable del proyecto. Implementación en `feature/deploy-backend`, sin PR ni despliegue manual.

## Objetivo y alcance

Autenticar usuarios existentes de Supabase mediante correo y contraseña en FastAPI y proporcionar una dependencia reutilizable para la futura protección del CRUD. Los GET públicos del dashboard conservan sus contratos y acceso sin token. No se crean usuarios, se generan JWT propios, se devuelven refresh tokens ni se modifican la base de datos y el frontend.

## Contrato

`POST /api/login`, Content-Type: application/json.

Solicitud de ejemplo (valores ficticios):

    {"email":"device@example.com","password":"<contraseña>"}

Respuesta HTTP 200 (valores ilustrativos; expiración real de Supabase):

    {"access_token":"<JWT de Supabase>","token_type":"bearer","expires_in":3600}

Wokwi solo necesita el campo access_token. La respuesta incluye Cache-Control: no-store. El proveedor es Supabase Auth (POST /auth/v1/token?grant_type=password). La dependencia `require_authenticated_user` comprueba el token con GET /auth/v1/user y conserva el token de usuario sin serializarlo para la futura integración RLS. No añade un endpoint protegido artificial al servicio de producción.

| Estado | Significado |
| --- | --- |
| 200 | Login válido |
| 401 | Credenciales o Bearer token rechazados |
| 422 | Solicitud inválida, sin eco del contenido |
| 429 | Límite de peticiones del proveedor |
| 502 | Respuesta anómala/error del proveedor |
| 503 | Configuración incompleta o proveedor no disponible |

HTTP 403 se reserva para una autorización denegada en SDD-002; el rechazo del token por el servidor de identidad se traduce en 401.

## Configuración

- SUPABASE_URL: URL HTTPS del proyecto, ya utilizada por el backend.
- SUPABASE_KEY: clave de acceso existente, no se modifica el comportamiento de las consultas públicas.
- SUPABASE_AUTH_KEY: opcional si SUPABASE_KEY es publishable/anon; obligatoria si SUPABASE_KEY es service_role/secret. La autenticación solo acepta claves públicas y no reenvía tokens o contraseñas a destinos de redirección.

No guardar credenciales, contraseñas ni tokens en el repositorio. No se modifican variables del servicio Render.

## Trazabilidad de criterios de aceptación

| Criterio | Prueba |
| --- | --- |
| CA-001, CA-007: respuesta compatible con Wokwi | test_login_forwards_credentials_and_returns_only_session_contract |
| CA-002: credenciales incorrectas | test_invalid_credentials_are_sanitized |
| CA-003: identidad verificada por Supabase | test_valid_bearer_checked_by_auth_server_and_not_serialized |
| CA-004: Bearer inválido/expirado | test_absent_or_wrong_scheme_token_rejected_locally, test_invalid_or_expired_token_rejected |
| CA-005: no eco de secretos | test_invalid_payload_never_echoes_password, test_invalid_credentials_are_sanitized, test_valid_bearer_checked_by_auth_server_and_not_serialized |
| CA-006: GET públicos | test_public_dashboard_routes_still_require_no_token |
| CA-008: pruebas automatizadas | suite tests/test_auth.py |

## Reproducción

Desde la carpeta backend, en un entorno virtual:

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -v

Para ejecutar localmente con la configuración del proyecto, copiar .env.example a .env y completar las variables fuera del control de versiones:

    uvicorn app.main:app --env-file .env --port 8000

No se requieren credenciales para ejecutar las pruebas; el transporte HTTP se sustituye por un mock. Estas pruebas comprueban contratos y errores locales, pero no certifican usuarios, políticas RLS, configuración real de Render o comunicación efectiva con Supabase. Verificar esos puntos con las credenciales propias antes de aceptar el despliegue.

## Fuentes técnicas

- https://github.com/supabase/auth/blob/master/README.md (token/password y user)
- https://supabase.com/docs/guides/auth/jwts (validación de JWT con el servidor Auth)
- https://supabase.com/docs/guides/getting-started/api-keys (clave publishable/anon frente a claves privilegiadas)

## Evidencia local de esta implementación

La suite pasó 15/15 pruebas con Python 3.12.16, FastAPI 0.141.1, Pydantic 2.13.4 y HTTPX 0.28.1 disponibles en el entorno de trabajo. También se comprobó la sintaxis con Python 3.13 y el contrato OpenAPI. No se ejecutó la suite con las dependencias exactas fijadas para Render; falta esa verificación reproducible y la prueba real de autenticación en el proyecto Supabase del usuario.
