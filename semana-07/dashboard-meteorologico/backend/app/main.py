from collections import defaultdict
from datetime import date, datetime, time, timedelta
from json import loads
from os import getenv
from re import match
from typing import Annotated, Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.auth import router as auth_router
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
    if match(r"^\d+$", sensor_id):
        return sensor_id
    raise HTTPException(status_code=400, detail=f"Sensor no configurado: {sensor_id}")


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
            return loads(response.read().decode("utf-8")), response.headers.get("Content-Range")
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")
        raise HTTPException(status_code=502, detail=f"Supabase respondió {exc.code}: {detail[:300]}") from exc
    except URLError as exc:
        raise HTTPException(status_code=502, detail=f"No fue posible conectar con Supabase: {exc.reason}") from exc


def date_range(fecha_inicial: date | None, fecha_final: date | None) -> tuple[datetime | None, datetime | None]:
    return (
        datetime.combine(fecha_inicial, time.min) if fecha_inicial else None,
        datetime.combine(fecha_final, time.max) if fecha_final else None,
    )


def supabase_filters(sensor_id: str, start: datetime | None, end: datetime | None) -> list[tuple[str, str]]:
    filters: list[tuple[str, str]] = [
        ("select", "id,created_at,temp,presion,humedad,id_sensor"),
        ("id_sensor", f"eq.{resolve_sensor_id(sensor_id)}"),
    ]
    if start:
        filters.append(("created_at", f"gte.{start.isoformat()}"))
    if end:
        filters.append(("created_at", f"lte.{end.isoformat()}"))
    return filters


def supabase_to_reading(row: dict[str, Any]) -> Reading | None:
    if row.get("temp") is None or row.get("humedad") is None or row.get("created_at") is None:
        return None
    measured_at = datetime.fromisoformat(str(row["created_at"]).replace("Z", "+00:00"))
    numeric_sensor_id = str(row.get("id_sensor", ""))
    return Reading(
        id=int(row["id"]),
        sensor_id=sensor_labels().get(numeric_sensor_id, numeric_sensor_id),
        measured_at=measured_at,
        temperature=float(row["temp"]),
        humidity=float(row["humedad"]),
        presion=float(row["presion"]) if row.get("presion") is not None else None,
    )


def content_range_total(content_range: str | None, fallback: int) -> int:
    if content_range and "/" in content_range:
        total = content_range.rsplit("/", 1)[1]
        if total.isdigit():
            return int(total)
    return fallback


# Datos sintéticos opcionales para desarrollo local. Render debe usar USE_DEMO_DATA=false.
def build_demo_readings() -> list[Reading]:
    readings: list[Reading] = []
    reading_id = 1
    base = datetime(2026, 12, 11, 8, 0)
    profiles = {"ESP32-DHT22-01": (22.0, 58.0), "ESP32-DHT22-02": (19.5, 64.0)}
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


def filtered_demo_readings(sensor_id: str, start: datetime | None, end: datetime | None) -> list[Reading]:
    return sorted(
        [
            reading for reading in DEMO_READINGS
            if reading.sensor_id == sensor_id
            and (start is None or reading.measured_at >= start)
            and (end is None or reading.measured_at <= end)
        ],
        key=lambda reading: reading.measured_at,
        reverse=True,
    )


def reading_query(sensor_id: str, start: datetime | None, end: datetime | None, offset: int = 0, limit: int = 10) -> list[Reading]:
    if USE_DEMO_DATA:
        return filtered_demo_readings(sensor_id, start, end)[offset:offset + limit]
    rows, _ = supabase_request(
        supabase_filters(sensor_id, start, end) + [("order", "created_at.desc"), ("offset", str(offset)), ("limit", str(limit))],
        count=True,
    )
    return [reading for row in rows if (reading := supabase_to_reading(row)) is not None]


def reading_count(sensor_id: str, start: datetime | None, end: datetime | None) -> int:
    if USE_DEMO_DATA:
        return len(filtered_demo_readings(sensor_id, start, end))
    rows, content_range = supabase_request(supabase_filters(sensor_id, start, end) + [("limit", "1")], count=True)
    return content_range_total(content_range, len(rows))


def all_readings(sensor_id: str, start: datetime | None, end: datetime | None) -> list[Reading]:
    if USE_DEMO_DATA:
        return filtered_demo_readings(sensor_id, start, end)
    rows, _ = supabase_request(
        supabase_filters(sensor_id, start, end) + [("order", "created_at.asc"), ("limit", "10000")],
    )
    return [reading for row in rows if (reading := supabase_to_reading(row)) is not None]


@app.get("/health", tags=["operación"])
def health() -> dict[str, str]:
    return {"status": "ok", "provider": "demo" if USE_DEMO_DATA else "supabase"}


@app.get("/api/lecturas/ultima", response_model=Reading | None, tags=["lecturas públicas"])
def latest(sensor_id: Annotated[str, Query(min_length=1)]) -> Reading | None:
    rows = reading_query(sensor_id, None, None, 0, 1)
    return rows[0] if rows else None


@app.get("/api/lecturas", response_model=Page, tags=["lecturas públicas"])
def readings(sensor_id: Annotated[str, Query(min_length=1)], fecha_inicial: date | None = None, fecha_final: date | None = None, page: Annotated[int, Query(ge=1)] = 1, page_size: Annotated[int, Query(ge=1, le=100)] = 10) -> Page:
    start, end = date_range(fecha_inicial, fecha_final)
    rows = reading_query(sensor_id, start, end, (page - 1) * page_size, page_size)
    total = reading_count(sensor_id, start, end)
    return Page(items=rows, total=total, page=page, page_size=page_size, pages=max(1, (total + page_size - 1) // page_size))


@app.get("/api/lecturas/promedios", response_model=list[DailyAverage], tags=["lecturas públicas"])
def averages(sensor_id: Annotated[str, Query(min_length=1)], fecha_inicial: date | None = None, fecha_final: date | None = None) -> list[DailyAverage]:
    start, end = date_range(fecha_inicial, fecha_final)
    grouped: dict[date, list[Reading]] = defaultdict(list)
    for reading in all_readings(sensor_id, start, end):
        grouped[reading.measured_at.date()].append(reading)
    return [
        DailyAverage(
            date=day,
            temperature=round(sum(item.temperature for item in items) / len(items), 1),
            humidity=round(sum(item.humidity for item in items) / len(items), 1),
        )
        for day, items in sorted(grouped.items())
    ]
