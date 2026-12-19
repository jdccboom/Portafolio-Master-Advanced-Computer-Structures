# Dashboard meteorológico React

Dashboard responsive para la estación ESP32–DHT22. Se adaptó el patrón visual de la plantilla Dashboard de [MUI](https://mui.com/material-ui/getting-started/templates/dashboard/) (licencia MIT), con navegación reducida al contexto de monitoreo y sin formulario de inicio de sesión.

## Qué entrega

- Selección de dispositivo y filtros `fecha_inicial`, `fecha_final`.
- Tarjetas de temperatura, humedad, última lectura y dispositivo.
- Gráficos Recharts de temperatura, humedad y promedios diarios.
- Tabla histórica con paginación, estados de carga, error y periodo sin datos.
- Actualización manual y automática cada 60 segundos (`VITE_REFRESH_INTERVAL_MS`).
- Cliente `fetch` sin encabezado `Authorization`; las operaciones protegidas del backend anterior no se modifican.

## Arquitectura

```text
ESP32 / Wokwi ── JWT ──> FastAPI ──> MySQL
                              ▲          │
                              └── GET público ── React + MUI + Recharts
```

La respuesta pública únicamente contiene `id`, `sensor_id`, `measured_at`, `temperature` y `humidity`. El adaptador de persistencia debe implementar `reading_query` y el agregado diario con SQLAlchemy usando la tabla existente.

## Ejecución

### Frontend

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Variables: `VITE_API_URL`, `VITE_DEFAULT_SENSOR_ID` y `VITE_REFRESH_INTERVAL_MS`.

### API

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

La documentación queda en `http://localhost:8000/docs`. Las fechas son ISO `YYYY-MM-DD`; el intervalo incluye ambos días. `page` inicia en 1 y `page_size` acepta de 1 a 100.

## Despliegue en Render

El repositorio incluye un `render.yaml` en la raíz para desplegar el backend como Web Service. Render debe usar `semana-07/dashboard-meteorologico/backend` como `rootDir`, ejecutar `pip install -r requirements.txt` y arrancar con `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.

Configura `FRONTEND_ORIGINS` con la URL pública del frontend, `SUPABASE_URL`, `SUPABASE_KEY` y, si aplica, `SUPABASE_SENSOR_LABELS`. El backend consulta la tabla `datos_sensor` usando exactamente los campos `id`, `created_at`, `temp`, `presion`, `humedad` e `id_sensor`; luego transforma esos datos al contrato público del dashboard. `USE_DEMO_DATA=true` queda disponible solo para una demostración local explícita; en Render debe permanecer en `false`.

## Validación

1. Confirmar que las tres solicitudes React no envían `Authorization` en DevTools.
2. Consultar los tres endpoints desde Postman con `sensor_id`.
3. Crear una lectura desde Wokwi con JWT y verificar que aparece al pulsar actualizar.
4. Probar un periodo vacío y detener la API para verificar mensajes de ausencia y conexión.
5. Confirmar que POST/PUT/DELETE siguen protegidos por JWT en el backend de la práctica anterior.

## Datos locales de demostración

El backend incluido carga lecturas sintéticas para `ESP32-DHT22-01` y `ESP32-DHT22-02`, suficientes para revisar tarjetas, gráficos, filtros y paginación sin depender de MySQL. Estos datos viven en memoria y se regeneran al reiniciar la API; para producción se debe reemplazar `DEMO_READINGS` y `filtered_readings` por consultas SQLAlchemy contra el esquema MySQL de la práctica anterior.

## Atribución

La composición visual parte del template Dashboard de Material UI, distribuido bajo MIT. Recharts y Material UI se usan como dependencias open source.
