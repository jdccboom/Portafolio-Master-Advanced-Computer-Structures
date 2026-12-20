# SDD-002 — CRUD de datos_sensor y transición hexagonal

## Alcance aprobado

Completar el CRUD protegido por JWT de usuarios existentes de Supabase. Conservar los GET públicos y el login, no modificar frontend, tablas, políticas RLS ni Render; sin PR. Implementación incremental de arquitectura hexagonal.

## Iteración arquitectónica

- Etapa actual: dominio de mediciones, casos de uso y puerto de persistencia sin dependencia de FastAPI/PostgREST; adaptador de salida Supabase y adaptador de entrada HTTP. Extraer configuración pública y transporte HTTPS compartidos por el nuevo CRUD y el login.
- El módulo anterior app/main.py conserva el código de consulta pública; solo se registra el nuevo router. app/auth.py conserva los contratos de SDD-001 y delega conexión a infraestructura.
- Etapa posterior (requiere aprobación): migrar las consultas públicas y los casos de uso de autenticación restantes a sus propios puertos/adaptadores si aporta valor y no cambia contratos. Evitar refactorización de todo el sistema en una sola entrega.

    interfaces/http/sensor_routes.py -> application/sensor_service.py
                                       -> application/ports.py -> domain/sensor_reading.py
    infrastructure/supabase_sensor_repository.py implementa SensorRepository
    infrastructure/supabase_connection.py encapsula configuración y transporte

La composición de dependencias es por solicitud autenticada. El dominio y la aplicación no importan infraestructura, FastAPI ni Pydantic.

## Contrato y validaciones

| Método | Ruta | Éxito |
| --- | --- | --- |
| POST | /api/datos_sensor | 201 + lectura persistida |
| GET | /api/datos_sensor | 200 + items, total, page, page_size, pages |
| GET | /api/datos_sensor/{id} | 200 + lectura |
| PUT | /api/datos_sensor/{id} | 200 + lectura actualizada |
| DELETE | /api/datos_sensor/{id} | 204 sin cuerpo |

El esquema de respuesta de medición utiliza los campos existentes: id, created_at, temp, presion, humedad, id_sensor. Para POST, temp, humedad e id_sensor son obligatorios y presion opcional (ausencia = null; no se inventa ninguna medida). En PUT se exige el conjunto completo de campos editables, con presión explícitamente numérica positiva o null. id y created_at son de solo lectura, se omiten al insertar y la base de datos debe generar sus valores. No se verificaron sus valores predeterminados ni la nulabilidad dejando intacto el esquema existente.

Se rechazan números no finitos, booleanos como valores numéricos, humedad fuera de 0–100, presión no positiva (si se informa), id_sensor fuera de 1–32767, id fuera de 1–9223372036854775807 y fechas invertidas. La unidad de presión debe confirmarse con el proyecto real.

GET colección acepta filtros opcionales id_sensor, fecha_inicial, fecha_final; fechas inclusivas en UTC, page >= 1 y page_size entre 1 y 100, valores predeterminados 1 y 10. Orden determinista por created_at desc e id desc; total exacto de PostgREST; una página fuera del rango está vacía si el proveedor devuelve un total exacto.

## Seguridad y almacenamiento

La dependencia require_authenticated_user de SDD-001 verifica el JWT. El adaptador reenvía ese JWT como Authorization Bearer y utiliza la clave publishable/anon validada (SUPABASE_AUTH_KEY o SUPABASE_KEY si esta última es pública). No utiliza service_role/secret para CRUD. Las políticas y los grants efectivos de Supabase determinan qué filas son visibles y qué operaciones están permitidas; no se añaden ni modifican políticas. Un registro inexistente o invisible devuelve 404. Un rechazo explícito de permisos devuelve 403. Ningún detalle interno de la respuesta del proveedor se expone.

El PUT de FastAPI se traduce a PATCH de PostgREST filtrando por id, el DELETE también filtra por id. Se solicita la representación de la fila para no informar éxito cuando no hay confirmación de la mutación. No se hacen reintentos automáticos de escrituras.

| Error | HTTP |
| --- | --- |
| Token ausente/rechazado | 401 |
| Permiso explícitamente denegado | 403 |
| Fila no visible/no encontrada | 404 |
| Conflicto del proveedor | 409 |
| Solicitud inválida o restricción de datos conocida | 422 |
| Rate limit | 429 |
| Respuesta inesperada del proveedor | 502 |
| No disponible/configuración inválida | 503 |

## Criterios de aceptación y evidencia

| Criterio | Evidencia automatizada (proveedor simulado) |
| --- | --- |
| Alta compatible con Wokwi, con/sin presión | test_create_from_wokwi_without_pressure, test_create_with_pressure_and_only_meteorological_fields |
| Listado paginado, filtro de sensor y fechas, página vacía | test_list_by_sensor_and_utc_date_range_and_exact_count, test_list_empty_and_out_of_range_page |
| Consulta individual | test_get_by_id |
| Actualización de campos mutables | test_put_replaces_only_mutable_fields_with_filtered_patch |
| Eliminación por id | test_delete_requires_id_filter_and_returns_no_content |
| Sin JWT/no válido | test_all_crud_operations_require_bearer, test_rejected_token_prevents_any_repository_access |
| Respeto de autorización: JWT + clave pública, errores 403/401 | test_authorization_and_provider_failures_are_sanitized, test_secret_key_never_used_as_fallback |
| Validaciones de dominio y API | test_invalid_measurements_and_read_only_fields, test_invalid_filters_and_ids, test_domain_rejects_invalid_data_without_http_or_supabase |
| Fila invisible/inexistente, fallos de proveedor | test_nonexistent_or_invisible_record, test_network_and_malformed_responses_fail_closed |
| Contratos HTTP y dirección de dependencias | test_openapi_documents_all_five_methods_and_security, test_use_case_depends_only_on_repository_port |
| Regresión SDD-001 y consultas públicas | tests/test_auth.py |

Desde backend, entorno virtual:

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -v

Resultado local: 33/33 pruebas (15 de SDD-001, 18 del nuevo CRUD/dominio). Python 3.12.16 y dependencias disponibles FastAPI 0.141.1, Pydantic 2.13.4, HTTPX 0.28.1. Se valida sintaxis adicionalmente con Python 3.13.5. Pendiente ejecutar con dependencias exactas de requirements.txt, comprobar las políticas/grants y la integración real con Supabase. No se ha ejecutado ninguna escritura ni borrado en la base real; esa validación y la colección Postman pertenecen al SDD-003.

## Referencias técnicas

- https://supabase.com/docs/guides/api
- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://docs.postgrest.org/en/stable/references/api/tables_views.html
- https://docs.postgrest.org/en/latest/references/api/pagination_count.html
