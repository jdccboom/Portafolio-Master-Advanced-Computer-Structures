from collections import defaultdict
from datetime import date, datetime, time, timedelta
from os import getenv
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="WeatherPulse API", version="1.0.0")
configured_origins = getenv("FRONTEND_ORIGINS", getenv("FRONTEND_ORIGIN", "http://localhost:5173"))
allowed_origins = [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

class Reading(BaseModel):
    id: int
    sensor_id: str
    measured_at: datetime
    temperature: float
    humidity: float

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

# Datos locales de demostración para revisar el dashboard sin depender todavía de MySQL.
# El contrato evita exponer credenciales, hashes o columnas internas del dispositivo.
def build_demo_readings() -> list[Reading]:
    readings: list[Reading] = []
    reading_id = 1
    base = datetime(2026, 12, 11, 8, 0)
    profiles = {
        "ESP32-DHT22-01": (22.0, 58.0),
        "ESP32-DHT22-02": (19.5, 64.0),
    }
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


@app.get("/health", tags=["operación"])
def health() -> dict[str, str]:
    return {"status": "ok"}


def filtered_readings(sensor_id: str, start: datetime | None, end: datetime | None) -> list[Reading]:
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
    rows = filtered_readings(sensor_id, start, end)
    return rows[offset:offset + limit]

def date_range(fecha_inicial: date | None, fecha_final: date | None) -> tuple[datetime | None, datetime | None]:
    return (datetime.combine(fecha_inicial, time.min) if fecha_inicial else None, datetime.combine(fecha_final, time.max) if fecha_final else None)

@app.get("/api/lecturas/ultima", response_model=Reading | None, tags=["lecturas públicas"])
def latest(sensor_id: Annotated[str, Query(min_length=1)]) -> Reading | None:
    rows = reading_query(sensor_id, None, None, 0, 1)
    return rows[0] if rows else None

@app.get("/api/lecturas", response_model=Page, tags=["lecturas públicas"])
def readings(sensor_id: Annotated[str, Query(min_length=1)], fecha_inicial: date | None = None, fecha_final: date | None = None, page: Annotated[int, Query(ge=1)] = 1, page_size: Annotated[int, Query(ge=1, le=100)] = 10) -> Page:
    start, end = date_range(fecha_inicial, fecha_final)
    rows = reading_query(sensor_id, start, end, (page - 1) * page_size, page_size)
    total = len(filtered_readings(sensor_id, start, end))
    return Page(items=rows, total=total, page=page, page_size=page_size, pages=max(1, (total + page_size - 1) // page_size))

@app.get("/api/lecturas/promedios", response_model=list[DailyAverage], tags=["lecturas públicas"])
def averages(sensor_id: Annotated[str, Query(min_length=1)], fecha_inicial: date | None = None, fecha_final: date | None = None) -> list[DailyAverage]:
    start, end = date_range(fecha_inicial, fecha_final)
    grouped: dict[date, list[Reading]] = defaultdict(list)
    for reading in filtered_readings(sensor_id, start, end):
        grouped[reading.measured_at.date()].append(reading)
    return [
        DailyAverage(
            date=day,
            temperature=round(sum(item.temperature for item in items) / len(items), 1),
            humidity=round(sum(item.humidity for item in items) / len(items), 1),
        )
        for day, items in sorted(grouped.items())
    ]
