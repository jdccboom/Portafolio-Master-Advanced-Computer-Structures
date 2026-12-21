from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from json import loads
from os import getenv
from math import isfinite
from re import fullmatch
from typing import Annotated, Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.auth import router as auth_router
from app.domain.sensor_reading import MAX_READING_ID, MAX_SENSOR_ID
from app.interfaces.http.sensor_routes import router as sensor_router


app = FastAPI(title="WeatherPulse API", version="1.0.0")
app.include_router(auth_router)
app.include_router(sensor_router)
configured_origins = getenv("FRONTEND_ORIGINS", getenv("FRONTEND_ORIGIN", "http://localhost:5173"))
allowed_origins = [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"]
)


class Reading(BaseModel):
    id: int
    sensor_id: str
    measured_at: datetime
    temperature: float
    humidity: float
    presion: float | None = None


class Page(BaseModel):
    items: list[Reading]
    total: int
    page: int
    page_size: int
    pages: int
    snapshot_id: int


class DailyAverage(BaseModel):
    date: date
    temperature: float
    humidity: float


SUPABASE_URL = getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = getenv("SUPABASE_KEY", "")
SUPABASE_TABLE = getenv("SUPABASE_TABLE", "datos_sensor")
USE_DEMO_DATA = getenv("USE_DEMO_DATA", "false").lower() == "true"


def sensor_labels() -> dict[str, str]:
    raw = getenv("SUPABASE_SENSOR_LABELS", "1=ESP32-DHT22-01,2=ESP32-DHT22-02")
    return {
        sensor_id.strip(): label.strip()
        for item in raw.split(",")
        if "=" in item
        for sensor_id, label in [item.split("=", 1)]
        if sensor_id.strip() and label.strip()
    }


def resolve_sensor_id(sensor_id: str) -> str:
    labels = sensor_labels()
    if sensor_id in labels:
        return sensor_id
    for numeric_id, label in labels.items():
        if sensor_id == label:
            return numeric_id
    if fullmatch(r"[0-9]{1,5}", sensor_id) and 1 <= int(sensor_id) <= MAX_SENSOR_ID:
        return str(int(sensor_id))
    raise HTTPException(status_code=400, detail="Sensor no configurado o inválido")


def supabase_request(params: list[tuple[str, str]], *, count: bool = False) -> tuple[list[dict[str, Any]], str | None]:
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=503, detail="SUPABASE_URL y SUPABASE_KEY no están configuradas")

    query = urlencode(params)
    request = Request(
        f"{SUPABASE_URL}/rest/v1/{SUPABASE_TABLE}?{query}",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Accept": "application/json",
            "Prefer": "count=exact" if count else "return=representation",
        },
        method="GET",
    )
    try:
        with urlopen(request, timeout=15) as response:
            rows = loads(response.read().decode("utf-8"))
            content_range = response.headers.get("Content-Range")
    except HTTPError as exc:
        # PostgREST may return 416 for an offset beyond the exact total.
        try:
            if exc.code == 416 and count:
                total = content_range_total(exc.headers.get("Content-Range") if exc.headers else None)
                offset = int(dict(params).get("offset", "0"))
                if offset >= total:
                    return [], f"*/{total}"
            raise HTTPException(status_code=502, detail="Error consultando el proveedor de datos") from None
        finally:
            exc.close()
    except (URLError, TimeoutError, OSError):
        raise HTTPException(status_code=503, detail="Proveedor de datos no disponible") from None
    except (ValueError, UnicodeError):
        raise HTTPException(status_code=502, detail="Respuesta inválida del proveedor de datos") from None
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise HTTPException(status_code=502, detail="Respuesta inválida del proveedor de datos")
    return rows, content_range


def date_range(fecha_inicial: date | None, fecha_final: date | None) -> tuple[datetime | None, datetime | None]:
    if fecha_inicial and fecha_final and fecha_inicial > fecha_final:
        raise HTTPException(status_code=422, detail="La fecha inicial no puede ser posterior a la final")
    return (
        datetime.combine(fecha_inicial, time.min, timezone.utc) if fecha_inicial else None,
        datetime.combine(fecha_final, time.max, timezone.utc) if fecha_final else None,
    )


def supabase_filters(
    sensor_id: str, start: datetime | None, end: datetime | None,
    snapshot_id: int | None = None,
) -> list[tuple[str, str]]:
    filters = [
        ("select", "id,created_at,temp,presion,humedad,id_sensor"),
        ("id_sensor", f"eq.{resolve_sensor_id(sensor_id)}"),
        # Counts and pages must refer to the same complete measurements.
        ("temp", "not.is.null"),
        ("humedad", "not.is.null"),
        ("created_at", "not.is.null"),
    ]
    if start:
        filters.append(("created_at", f"gte.{start.isoformat()}"))
    if end:
        filters.append(("created_at", f"lte.{end.isoformat()}"))
    if snapshot_id is not None:
        filters.append(("id", f"lte.{snapshot_id}"))
    return filters


def supabase_to_reading(row: dict[str, Any]) -> Reading:
    try:
        measured_at = datetime.fromisoformat(str(row["created_at"]).replace("Z", "+00:00"))
        temperature = float(row["temp"])
        humidity = float(row["humedad"])
        pressure = float(row["presion"]) if row.get("presion") is not None else None
        reading_id = int(row["id"])
        numeric_sensor_id = str(row["id_sensor"])
        if (measured_at.utcoffset() is None or not 1 <= reading_id <= MAX_READING_ID
                or not isfinite(temperature) or not isfinite(humidity) or not 0 <= humidity <= 100
                or (pressure is not None and not isfinite(pressure))):
            raise ValueError("invalid reading")
        return Reading(
            id=reading_id,
            sensor_id=sensor_labels().get(numeric_sensor_id, numeric_sensor_id),
            measured_at=measured_at.astimezone(timezone.utc),
            temperature=temperature,
            humidity=humidity,
            presion=pressure,
        )
    except (KeyError, ValueError, TypeError, OverflowError):
        # Do not silently discard malformed rows from a statistical result.
        raise HTTPException(status_code=502, detail="Medición inválida en el proveedor de datos") from None


def content_range_total(content_range: str | None) -> int:
    match = fullmatch(r"(?:\d+-\d+|\*)/(\d+)", content_range or "")
    if match:
        return int(match.group(1))
    raise HTTPException(status_code=502, detail="El proveedor no retornó el conteo exacto")


# Datos sintéticos opcionales para desarrollo local. Render debe usar USE_DEMO_DATA=false.
def build_demo_readings() -> list[Reading]:
    readings: list[Reading] = []
    reading_id = 1
    base = datetime(2026, 12, 11, 8, 0, tzinfo=timezone.utc)
    labels = sensor_labels()
    profiles = {labels.get("1", "1"): (22.0, 58.0), labels.get("2", "2"): (19.5, 64.0)}
    for sensor_id, (temperature, humidity) in profiles.items():
        for day in range(8):
            for slot, hour in enumerate((8, 12, 16)):
                measured_at = base - timedelta(days=day, hours=8 - hour)
                readings.append(Reading(
                    id=reading_id,
                    sensor_id=sensor_id,
                    measured_at=measured_at,
                    temperature=round(temperature + day * 0.35 + slot * 1.4, 1),
                    humidity=round(humidity - day * 0.8 - slot * 2.2, 1),
                ))
                reading_id += 1
    return readings


DEMO_READINGS = build_demo_readings()


def filtered_demo_readings(
    sensor_id: str, start: datetime | None, end: datetime | None, snapshot_id: int | None = None,
) -> list[Reading]:
    numeric_id = resolve_sensor_id(sensor_id)
    return sorted(
        [
            reading for reading in DEMO_READINGS
            if resolve_sensor_id(reading.sensor_id) == numeric_id
            and (start is None or reading.measured_at >= start)
            and (end is None or reading.measured_at <= end)
            and (snapshot_id is None or reading.id <= snapshot_id)
        ],
        key=lambda reading: (reading.measured_at, reading.id),
        reverse=True,
    )


def capture_snapshot(sensor_id: str, start: datetime | None, end: datetime | None) -> int:
    """High-water mark for append-only ingestion, not a database transaction snapshot."""
    if USE_DEMO_DATA:
        return max((r.id for r in filtered_demo_readings(sensor_id, start, end)), default=0)
    filters = supabase_filters(sensor_id, start, end)
    filters[0] = ("select", "id")
    rows, _ = supabase_request(filters + [("order", "id.desc"), ("limit", "1")])
    if not rows:
        return 0
    try:
        item_id = int(rows[0]["id"])
        if len(rows) != 1 or not 1 <= item_id <= MAX_READING_ID:
            raise ValueError("invalid id")
        return item_id
    except (KeyError, TypeError, ValueError, OverflowError):
        raise HTTPException(status_code=502, detail="Identificador de lectura inválido") from None


def reading_page(
    sensor_id: str, start: datetime | None, end: datetime | None,
    offset: int = 0, limit: int = 10, snapshot_id: int | None = None,
) -> tuple[list[Reading], int]:
    if USE_DEMO_DATA:
        readings = filtered_demo_readings(sensor_id, start, end, snapshot_id)
        return readings[offset:offset + limit], len(readings)
    rows, content_range = supabase_request(
        supabase_filters(sensor_id, start, end, snapshot_id)
        + [("order", "created_at.desc,id.desc"), ("offset", str(offset)), ("limit", str(limit))],
        count=True,
    )
    total = content_range_total(content_range)
    items = [supabase_to_reading(row) for row in rows]
    if (
        len(items) > limit or (items and offset + len(items) > total)
        or (not items and offset < total)
        or len({r.id for r in items}) != len(items)
        or (snapshot_id is not None and any(r.id > snapshot_id for r in items))
    ):
        raise HTTPException(status_code=502, detail="Página inconsistente del proveedor")
    return items, total


def aggregate_limit() -> int:
    try:
        limit = int(getenv("MAX_AGGREGATE_READINGS", "100000"))
        if limit < 1:
            raise ValueError("invalid limit")
        return limit
    except ValueError:
        raise HTTPException(status_code=503, detail="Límite de agregación mal configurado") from None


def all_readings(
    sensor_id: str, start: datetime | None, end: datetime | None, snapshot_id: int | None = None,
) -> list[Reading]:
    watermark = snapshot_id if snapshot_id is not None else capture_snapshot(sensor_id, start, end)
    max_records = aggregate_limit()
    result: list[Reading] = []
    seen: set[int] = set()
    expected_total: int | None = None
    while True:
        items, total = reading_page(sensor_id, start, end, len(result), 1000, watermark)
        if total > max_records:
            raise HTTPException(status_code=422, detail="Periodo demasiado amplio para agregar. Acote las fechas.")
        if expected_total is not None and total != expected_total:
            raise HTTPException(status_code=409, detail="Las mediciones cambiaron durante la consulta. Reintente.")
        expected_total = total
        if any(item.id in seen for item in items):
            raise HTTPException(status_code=409, detail="Las mediciones cambiaron durante la consulta. Reintente.")
        seen.update(item.id for item in items)
        result.extend(items)
        if len(result) == total:
            return result
        if not items:
            raise HTTPException(status_code=502, detail="Consulta de mediciones incompleta")


@app.get("/health", tags=["operación"])
def health() -> dict[str, str]:
    return {"status": "ok", "provider": "demo" if USE_DEMO_DATA else "supabase"}


@app.get("/api/lecturas/ultima", response_model=Reading | None, tags=["lecturas públicas"])
def latest(sensor_id: Annotated[str, Query(min_length=1)]) -> Reading | None:
    rows, _ = reading_page(sensor_id, None, None, 0, 1)
    return rows[0] if rows else None


@app.get("/api/lecturas", response_model=Page, tags=["lecturas públicas"])
def readings(
    sensor_id: Annotated[str, Query(min_length=1)],
    fecha_inicial: date | None = None,
    fecha_final: date | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
    snapshot_id: Annotated[int | None, Query(ge=0, le=MAX_READING_ID)] = None,
) -> Page:
    start, end = date_range(fecha_inicial, fecha_final)
    watermark = snapshot_id if snapshot_id is not None else capture_snapshot(sensor_id, start, end)
    offset = (page - 1) * page_size
    rows, total = reading_page(sensor_id, start, end, offset, page_size, watermark)
    if len(rows) != min(page_size, max(0, total - offset)):
        raise HTTPException(status_code=502, detail="El proveedor devolvió una página incompleta")
    return Page(items=rows, total=total, page=page, page_size=page_size,
                pages=max(1, (total + page_size - 1) // page_size), snapshot_id=watermark)


@app.get("/api/lecturas/promedios", response_model=list[DailyAverage], tags=["lecturas públicas"])
def averages(
    sensor_id: Annotated[str, Query(min_length=1)],
    fecha_inicial: date | None = None,
    fecha_final: date | None = None,
    snapshot_id: Annotated[int | None, Query(ge=0, le=MAX_READING_ID)] = None,
) -> list[DailyAverage]:
    start, end = date_range(fecha_inicial, fecha_final)
    grouped: dict[date, list[Reading]] = defaultdict(list)
    for reading in all_readings(sensor_id, start, end, snapshot_id):
        grouped[reading.measured_at.astimezone(timezone.utc).date()].append(reading)
    return [
        DailyAverage(
            date=day,
            temperature=round(sum(item.temperature for item in items) / len(items), 1),
            humidity=round(sum(item.humidity for item in items) / len(items), 1),
        )
        for day, items in sorted(grouped.items())
    ]
