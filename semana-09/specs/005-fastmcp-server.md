# SDD-005 — FastMCP WeatherPulse

Estado: alcance aprobado; implementación incremental. SDD-004 aprobado por el estudiante tras QA exitoso (confirmación del estudiante, sin evidencia independiente adjunta).
Base: a062eec024703d03957bf1d015092d619911dd50.

## Contrato verificado
Backend: semana-07/dashboard-meteorologico/backend/app/main.py.
GET /api/lecturas/ultima? sensor_id (sin espacio en URL): lectura o null.
GET /api/lecturas: sensor_id, fecha_inicial, fecha_final, page, page_size (1–100), snapshot_id opcional. Respuesta items,total,page,page_size,pages,snapshot_id.
GET /api/lecturas/promedios: sensor_id, fechas y snapshot_id; medias diarias UTC.
Lectura: id,sensor_id,measured_at,temperature,humidity,presion nullable.
Las rutas públicas no requieren JWT. No acceder al CRUD privado ni directamente a Supabase.

## Requisitos
- RF01: get_latest_reading y get_readings (paginado explícito).
- RF02: get_statistics, get_daily_summary y compare_periods, con conteos y unidades.
- RF03: detect_anomalies con umbrales explícitos, sin diagnóstico ni predicción.
- RF04: generate_report y get_chart_data, datos estructurados, sin inventar mediciones.
- RF05: agregaciones recorren todas las páginas con el mismo snapshot_id; rechazan duplicados, cambios de total y páginas incompletas. Límite configurable con error explícito, nunca truncamiento silencioso.
- RF06: URL de backend configurada por entorno; timeout, errores HTTP controlados, sin credenciales en repositorio. Solo GET.
- RF07: fechas inclusivas UTC; periodos vacíos diferenciados de fallos. Snapshot es marca de agua, no transacción.
- RF08: servidor FastMCP ejecutable localmente y preparado para transporte HTTP; publicación Horizon corresponde a SDD-006.

## QA
Pruebas con transporte HTTP simulado: última lectura nula, paginación, corte estable, duplicados, cambios de total, límites, fechas invertidas, errores HTTP, timeout, estadísticas y periodos vacíos. Verificar descubrimiento e invocación de las ocho herramientas con cliente MCP. Documentar instalación y ejecución. No merge ni despliegue en esta fase.
