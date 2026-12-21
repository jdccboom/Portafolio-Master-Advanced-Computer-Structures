# SDD-004 — Consolidación técnica previo a FastMCP

**Estado:** implementación para revisión; QA final por Codex pendiente.
**Base:** rama feature/deploy-backend, commit d2c599a6fda27a72d23c2a01f72088f867515494.
**Rama de trabajo:** feature/sdd-004-consolidacion.
**Alcance aprobado:** consolidar el backend FastAPI, el frontend React, la documentación y el firmware reproducible. No desplegar ni crear PR. El estudiante es responsable de SDD-006 (CI/CD y Horizon). No modificar la base remota.

## Requisitos y criterios de aceptación

| ID | Requisito | Criterio verificable |
|---|---|---|
| RF-004-01 | Consultas públicas | GET última, historial y promedios sin JWT; la escritura sigue protegida. |
| RF-004-02 | Fechas claras | UTC inclusivo, fecha inicial posterior a final devuelve 422, valores se muestran en Colombia con etiqueta; el promedio se agrupa UTC. |
| RF-004-03 | Páginas estables | Orden por fecha e ID, conteo exacto de filas completas, snapshot_id reutilizable. Nueva inserción con ID mayor no desplaza páginas del mismo corte. |
| RF-004-04 | Agregaciones completas | Recuperar todas las páginas hasta el total exacto; sin truncar silenciosamente a 10000; error explícito al superar el límite operativo o detectar inconsistencia. |
| RF-004-05 | Visualización | Ejes separados °C y %, tooltip identifica la variable; evolución de la página visible claramente rotulada; promedios reflejan el periodo completo. |
| RF-004-06 | Firmware reproducible | Wokwi: publicación sintética, cada ~10 s, renovación 3599 s o antes según expires_in, un reintento 401, 403 no renueva, credenciales fuera del repo. |
| RF-004-07 | Documentación | Supabase/PostgreSQL y Render descritos correctamente; variables de ejemplo y procedimiento de pruebas; no prometer equivalencia AWS/MySQL. |

## Decisiones y límites

- Se añade **snapshot_id** opcional sin retirar ningún endpoint ni campo anterior. Es el ID máximo para el sensor y rango al iniciar la consulta. Se utiliza como marca de agua de un flujo de ingesta ascendente, no como snapshot transaccional. Actualizaciones, eliminaciones o commits concurrentes con IDs previos pueden modificar datos; consumidores deben rechazar cambios de conteo o duplicados detectados.
- La consulta usa conteos exactos del proveedor y excluye nulos meteorológicos antes de calcular. Se distingue error HTTP de cero mediciones. Cuando se supera `MAX_AGGREGATE_READINGS` (100000 configurable), devolver 422 y solicitar reducir el rango. El coste y la latencia del método paginado se deben medir en producción; no sustituye una agregación optimizada en SQL.
- Las gráficas de evolución del dashboard siguen referidas a la página actual; la herramienta MCP de series temporales completa se implementará en SDD-005. Los promedios se calculan sobre el periodo y corte completos.
- Se conserva el login y CRUD de SDD-001/002; no se altera la política RLS ni los recursos de producción.
- El firmware de semana 9 se reconstruye a partir del código y capturas del estudiante, no se certifica como copia exacta del sketch publicado. TLS sin validación solo se permite para Wokwi con cuenta de pruebas. No usar esa opción en un dispositivo físico.

## Plan de QA para Codex

1. Revisar el diff frente a feature/deploy-backend y `git diff --check`.
2. En el backend, instalar las dependencias fijadas en requirements-dev.txt y ejecutar `python -m unittest discover -s tests -v`. Regresión de login/CRUD y pruebas de lectura.
3. En el frontend: `npm ci`, `npm run build`. Con API local y datos sintéticos: inspeccionar ejes, tooltips, zona horaria, filtros, periodo sin datos, tamaños móvil/escritorio. Navegar a página 2, comprobar que conserva corte y que no se mezclan respuestas de filtros anteriores.
4. Validar el firmware con ArduinoJson 7, DHTesp y ESP32 en Wokwi. Usar una cuenta de pruebas autorizada. Comprobar login, HTTP 201, IDs y renovación; no exponer token. Si se prueba expiración, no esperar a una evidencia no observada: instrumentar el intervalo en un entorno de simulación y restaurar antes de entregar.
5. Registrar resultados PASS/FAIL con SHA, comandos y capturas. No hacer merge, deploy ni modificaciones a datos de producción. Un POST válido solo con permiso explícito y un registro identificable de prueba.

## Evidencia técnica disponible

Se ejecutó localmente la suite Python con proveedor simulado: 47/47 pruebas superadas, incluidas 14 pruebas específicas de lectura. El entorno disponible tenía FastAPI 0.141.1 y httpx 0.28.1, no la versión FastAPI 0.115.8 fijada en el repositorio. No hay validación del build React ni compilación/ejecución del firmware nuevo en este entorno. No se realizaron solicitudes de escritura a servicios remotos. El estudiante debe aprobar el QA en Codex para dar por cerrada SDD-004.
