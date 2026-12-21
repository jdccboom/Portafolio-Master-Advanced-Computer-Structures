# WeatherPulse — dashboard meteorológico React

Estación ESP32–DHT22 con dashboard responsive, API FastAPI y base Supabase (PostgreSQL). La interfaz pública no dispone de formulario de login. La escritura conserva JWT y el CRUD de SDD-001/002.

La práctica menciona MySQL y AWS Elastic Beanstalk. La implementación actual usa Supabase y Render; esta diferencia debe acordarse con el docente y no se presenta como una implementación de MySQL/AWS.

## Arquitectura

```text
Wokwi / ESP32 ── POST, JWT ──> FastAPI ──> Supabase Auth + PostgreSQL (datos_sensor)
React         ── GET sin JWT ─> FastAPI ──> Supabase/PostgreSQL
```

El CRUD protegido está organizado mediante arquitectura hexagonal incremental. Las consultas públicas conservan su contrato REST. No exponen credenciales ni datos de autenticación.

## Ejecución local

### Backend

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Configurar el .env local sin publicarlo.
uvicorn app.main:app --env-file .env --port 8000
```

Documentación: http://localhost:8000/docs. Para ejecutar pruebas locales:

```powershell
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Configurar `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_AUTH_KEY` si se requiere una clave pública separada, `SUPABASE_TABLE`, `SUPABASE_SENSOR_LABELS`, `FRONTEND_ORIGINS` y `USE_DEMO_DATA=false`. El modo `true` se limita a demostraciones locales explícitas con datos sintéticos en memoria.

### Frontend

```powershell
cd frontend
Copy-Item .env.example .env
npm ci
npm run dev
# Otra terminal, o tras detener el servidor local:
npm run build
```

Configurar `VITE_API_URL` (base con `/api`), `VITE_DEFAULT_SENSOR_ID` y `VITE_REFRESH_INTERVAL_MS` (por defecto 60000). Las lecturas HTTP no requieren Authorization.

## Contrato de consulta y consistencia (SDD-004)

| Ruta | Parámetros |
|---|---|
| GET /api/lecturas/ultima | sensor_id obligatorio |
| GET /api/lecturas | sensor_id obligatorio; fecha_inicial, fecha_final, page (desde 1), page_size (1–100), snapshot_id opcionales |
| GET /api/lecturas/promedios | sensor_id obligatorio; fecha_inicial, fecha_final y snapshot_id opcionales |

El rango es inclusivo, con formato YYYY-MM-DD y límites en **UTC**. Si las fechas están invertidas, la respuesta es 422. Las mediciones se serializan en UTC; React presenta el instante en hora Colombia y lo distingue de los filtros y promedios UTC.

- Una lectura contiene `id`, `sensor_id`, `measured_at`, `temperature` (°C), `humidity` (%) y `presion` (opcional). No se utiliza presión para cálculos MCP de temperatura/humedad.
- La página incluye `items`, `total`, `page`, `page_size`, `pages` y `snapshot_id`. El orden es `created_at DESC, id DESC`.
- En la primera página omitir `snapshot_id`. Reutilizar el valor de respuesta para las páginas siguientes y los promedios del mismo sensor y periodo.
- El corte excluye nuevas mediciones con IDs mayores al corte; no es una instantánea transaccional. Las ediciones, eliminaciones o transacciones concurrentes que inserten IDs anteriores pueden alterar un conjunto. Los consumidores deben comprobar conteos, IDs duplicados, errores y reiniciar la consulta si detectan inconsistencias.
- Las filas sin temperatura, humedad o timestamp se excluyen antes del conteo. Una fila con campo numérico no válido produce un error, no una estadística parcial.
- Los promedios recuperan páginas hasta completar el conteo exacto, sin el antiguo límite silencioso de 10.000. El máximo operativo `MAX_AGGREGATE_READINGS` (100000 por defecto) devuelve 422 explícito si se supera; acotar el periodo. El promedio diario usa todas las lecturas válidas de ese día, no un promedio de promedios.
- Un periodo vacío devuelve página vacía y promedios `[]`; última lectura ausente devuelve `null`. Una falla de proveedor produce error HTTP, no una ausencia simulada.
- El dashboard conserva las gráficas de evolución de la página histórica visible (lo indica en sus títulos). Los promedios diarios abarcan el periodo completo. El gráfico combinado utiliza dos ejes (°C y %). La actualización manual reinicia el corte; las páginas posteriores reutilizan el corte hasta reiniciar.

## Despliegue vigente

- Dashboard: https://biuestacionmetrodologicafrontend.onrender.com/
- Backend / OpenAPI: https://biuestacionmetrodologicabackend.onrender.com/docs
- Render backend: `rootDir=semana-07/dashboard-meteorologico/backend`, `pip install -r requirements.txt`, `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. El `render.yaml` existente conserva la configuración original.
- Frontend: carpeta `frontend`, `npm ci && npm run build`, salida `dist`. Configurar el origen real en CORS del backend.
- El nuevo firmware reproducible está en [semana-09/wokwi](../../semana-09/wokwi/).

Los enlaces identifican los servicios reportados en semana 7; SDD-004 no modifica su configuración ni realiza un despliegue. Verificar el backend antes de actualizar el frontend. No configurar secretos en el repositorio.

## Validación

1. Consultar las tres rutas públicas desde Postman y DevTools sin Authorization.
2. Registrar una medición desde Wokwi usando el JWT y comparar el ID con Supabase y React.
3. Capturar página 1, insertar solo una nueva medición de prueba autorizada, consultar página 2 reutilizando snapshot_id y verificar la ausencia de duplicados.
4. Verificar 422 para fechas invertidas y límite de agregación, una consulta vacía y caídas de conectividad.
5. Confirmar que POST, PUT y DELETE continúan rechazando JWT ausente o inválido.
6. Revisar los dos ejes y tooltips del promedio diario en escritorio y móvil.

## Atribución

La composición visual se basa en el patrón Dashboard de [Material UI](https://mui.com/material-ui/getting-started/templates/dashboard/), licencia MIT. React, Material UI y Recharts se utilizan como dependencias open source.
