"""Sensor use cases depend only on the domain and the repository port."""
from app.application.ports import ReadingNotFound, SensorRepository
from app.domain.sensor_reading import (
    Measurement, ReadingFilter, ReadingPage, SensorReading, validate_reading_id,
)


class SensorService:
    def __init__(self, repository: SensorRepository):
        self.repository = repository

    def create(self, measurement: Measurement) -> SensorReading:
        return self.repository.create(measurement)

    def list_readings(self, filters: ReadingFilter) -> ReadingPage:
        return self.repository.list_readings(filters)

    def get(self, reading_id: int) -> SensorReading:
        validate_reading_id(reading_id)
        reading = self.repository.get(reading_id)
        if reading is None:
            raise ReadingNotFound()
        return reading

    def update(self, reading_id: int, measurement: Measurement) -> SensorReading:
        validate_reading_id(reading_id)
        reading = self.repository.update(reading_id, measurement)
        if reading is None:
            raise ReadingNotFound()
        return reading

    def delete(self, reading_id: int) -> None:
        validate_reading_id(reading_id)
        if not self.repository.delete(reading_id):
            raise ReadingNotFound()
