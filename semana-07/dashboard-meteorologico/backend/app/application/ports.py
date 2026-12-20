"""Outbound port for authorisation-scoped persistence."""
from enum import Enum
from typing import Protocol

from app.domain.sensor_reading import Measurement, ReadingFilter, ReadingPage, SensorReading


class RepositoryFailure(Enum):
    UNAUTHORIZED = "unauthorized"
    FORBIDDEN = "forbidden"
    INVALID_DATA = "invalid_data"
    CONFLICT = "conflict"
    RATE_LIMIT = "rate_limit"
    UNAVAILABLE = "unavailable"
    UPSTREAM = "upstream"


class RepositoryError(Exception):
    def __init__(self, failure: RepositoryFailure):
        super().__init__(failure.value)
        self.failure = failure


class ReadingNotFound(Exception):
    pass


class SensorRepository(Protocol):
    def create(self, measurement: Measurement) -> SensorReading: ...
    def list_readings(self, filters: ReadingFilter) -> ReadingPage: ...
    def get(self, reading_id: int) -> SensorReading | None: ...
    def update(self, reading_id: int, measurement: Measurement) -> SensorReading | None: ...
    def delete(self, reading_id: int) -> bool: ...
