"""Meteorological domain: no framework, provider or transport dependencies."""
from dataclasses import dataclass
from datetime import date, datetime
from math import isfinite

MAX_SENSOR_ID = 32767
MAX_READING_ID = 9223372036854775807


class DomainValidationError(ValueError):
    pass


def _finite(value: float) -> bool:
    try:
        return not isinstance(value, bool) and isinstance(value, (int, float)) and isfinite(value)
    except OverflowError:
        return False


def validate_sensor_id(value: int) -> None:
    if type(value) is not int or not 1 <= value <= MAX_SENSOR_ID:
        raise DomainValidationError("id_sensor fuera del rango permitido")


def validate_reading_id(value: int) -> None:
    if type(value) is not int or not 1 <= value <= MAX_READING_ID:
        raise DomainValidationError("id fuera del rango permitido")


@dataclass(frozen=True)
class Measurement:
    temp: float
    humedad: float
    id_sensor: int
    presion: float | None = None

    def __post_init__(self):
        validate_sensor_id(self.id_sensor)
        if not _finite(self.temp):
            raise DomainValidationError("Temperatura inválida")
        if not _finite(self.humedad) or not 0 <= self.humedad <= 100:
            raise DomainValidationError("Humedad fuera del intervalo 0–100")
        if self.presion is not None and (not _finite(self.presion) or self.presion <= 0):
            raise DomainValidationError("Presión inválida")


@dataclass(frozen=True)
class SensorReading:
    id: int
    created_at: datetime
    measurement: Measurement

    def __post_init__(self):
        validate_reading_id(self.id)
        if not isinstance(self.created_at, datetime) or self.created_at.utcoffset() is None:
            raise DomainValidationError("Fecha de creación inválida")


@dataclass(frozen=True)
class ReadingFilter:
    id_sensor: int | None = None
    fecha_inicial: date | None = None
    fecha_final: date | None = None
    page: int = 1
    page_size: int = 10

    def __post_init__(self):
        if self.id_sensor is not None:
            validate_sensor_id(self.id_sensor)
        if self.fecha_inicial and self.fecha_final and self.fecha_inicial > self.fecha_final:
            raise DomainValidationError("La fecha inicial no puede ser posterior a la final")
        if type(self.page) is not int or self.page < 1:
            raise DomainValidationError("Página inválida")
        if type(self.page_size) is not int or not 1 <= self.page_size <= 100:
            raise DomainValidationError("Tamaño de página inválido")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


@dataclass(frozen=True)
class ReadingPage:
    items: tuple[SensorReading, ...]
    total: int
    page: int
    page_size: int

    @property
    def pages(self) -> int:
        return max(1, (self.total + self.page_size - 1) // self.page_size)
