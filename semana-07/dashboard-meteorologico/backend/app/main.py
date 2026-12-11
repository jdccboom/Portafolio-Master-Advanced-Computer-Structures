from datetime import date, datetime, time
from os import getenv
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="WeatherPulse API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[getenv("FRONTEND_ORIGIN", "http://localhost:5173")], allow_credentials=False, allow_methods=["GET"], allow_headers=["*"])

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

# Reemplazar estas funciones por consultas SQLAlchemy contra el esquema MySQL existente.
# El contrato evita exponer credenciales, hashes o columnas internas del dispositivo.
def reading_query(sensor_id: str, start: datetime | None, end: datetime | None, offset: int = 0, limit: int = 10) -> list[Reading]:
    return []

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
    return Page(items=rows, total=len(rows), page=page, page_size=page_size, pages=max(1, (len(rows) + page_size - 1) // page_size))

@app.get("/api/lecturas/promedios", response_model=list[DailyAverage], tags=["lecturas públicas"])
def averages(sensor_id: Annotated[str, Query(min_length=1)], fecha_inicial: date | None = None, fecha_final: date | None = None) -> list[DailyAverage]:
    return []
