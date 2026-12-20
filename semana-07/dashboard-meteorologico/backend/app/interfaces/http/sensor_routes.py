"""Inbound HTTP adapter; FastAPI is not imported by domain/application."""
from datetime import date, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictInt

from app.application.ports import ReadingNotFound, RepositoryError, RepositoryFailure
from app.application.sensor_service import SensorService
from app.auth import AuthenticatedUser, require_authenticated_user
from app.domain.sensor_reading import (
    DomainValidationError, MAX_READING_ID, MAX_SENSOR_ID, Measurement,
    ReadingFilter, ReadingPage, SensorReading,
)
from app.infrastructure.supabase_sensor_repository import SupabaseSensorRepository


class SensorValidationRoute(APIRoute):
    """Return a stable 422 even for non-JSON-serializable validation inputs (NaN/Inf)."""

    def get_route_handler(self):
        original = super().get_route_handler()

        async def handler(request: Request) -> Response:
            try:
                return await original(request)
            except RequestValidationError:
                return JSONResponse(
                    status_code=422,
                    content={"detail": "Datos o parámetros de medición inválidos"},
                )

        return handler


router = APIRouter(
    prefix="/api/datos_sensor", tags=["mediciones privadas"], route_class=SensorValidationRoute,
)
ReadingId = Annotated[int, Path(ge=1, le=MAX_READING_ID)]
SensorId = Annotated[StrictInt, Field(ge=1, le=MAX_SENSOR_ID)]
Temperature = Annotated[StrictFloat, Field(allow_inf_nan=False)]
Humidity = Annotated[StrictFloat, Field(ge=0, le=100, allow_inf_nan=False)]
Pressure = Annotated[StrictFloat, Field(gt=0, allow_inf_nan=False)]


class MeasurementInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    temp: Temperature
    humedad: Humidity
    id_sensor: SensorId
    presion: Pressure | None

    def measurement(self) -> Measurement:
        return Measurement(
            temp=self.temp, humedad=self.humedad, id_sensor=self.id_sensor,
            presion=self.presion,
        )


class CreateReading(MeasurementInput):
    presion: Pressure | None = None


class UpdateReading(MeasurementInput):
    # PUT is a full replacement of mutable fields; null must be explicit if unknown.
    presion: Pressure | None


class ReadingResponse(BaseModel):
    id: int
    created_at: datetime
    temp: float
    presion: float | None
    humedad: float
    id_sensor: int

    @classmethod
    def from_domain(cls, reading: SensorReading):
        return cls(
            id=reading.id, created_at=reading.created_at, temp=reading.measurement.temp,
            presion=reading.measurement.presion, humedad=reading.measurement.humedad,
            id_sensor=reading.measurement.id_sensor,
        )


class PageResponse(BaseModel):
    items: list[ReadingResponse]
    total: int
    page: int
    page_size: int
    pages: int

    @classmethod
    def from_domain(cls, page: ReadingPage):
        return cls(
            items=[ReadingResponse.from_domain(item) for item in page.items],
            total=page.total, page=page.page, page_size=page.page_size, pages=page.pages,
        )


def get_sensor_service(
    user: Annotated[AuthenticatedUser, Depends(require_authenticated_user)],
) -> SensorService:
    # Request-scoped composition; never use the privileged legacy service key for CRUD.
    repository = SupabaseSensorRepository(user.access_token.get_secret_value())
    return SensorService(repository)


Service = Annotated[SensorService, Depends(get_sensor_service)]
_ERROR_RESPONSES = {
    RepositoryFailure.UNAUTHORIZED: (401, "Token inválido o expirado"),
    RepositoryFailure.FORBIDDEN: (403, "Operación no autorizada"),
    RepositoryFailure.INVALID_DATA: (422, "La medición no cumple las restricciones de almacenamiento"),
    RepositoryFailure.CONFLICT: (409, "Conflicto con los datos existentes"),
    RepositoryFailure.RATE_LIMIT: (429, "Límite de solicitudes alcanzado"),
    RepositoryFailure.UNAVAILABLE: (503, "Servicio de almacenamiento no disponible"),
    RepositoryFailure.UPSTREAM: (502, "Respuesta inesperada del servicio de almacenamiento"),
}


def _http_error(error: Exception) -> HTTPException:
    if isinstance(error, ReadingNotFound):
        return HTTPException(404, "Medición no encontrada")
    if isinstance(error, DomainValidationError):
        return HTTPException(422, str(error))
    if isinstance(error, RepositoryError):
        code, detail = _ERROR_RESPONSES[error.failure]
        headers = {"WWW-Authenticate": "Bearer"} if code == 401 else None
        return HTTPException(code, detail, headers=headers)
    raise error


_DOMAIN_ERRORS = (ReadingNotFound, DomainValidationError, RepositoryError)


@router.post("", status_code=201, response_model=ReadingResponse)
def create_reading(body: CreateReading, service: Service) -> ReadingResponse:
    try:
        return ReadingResponse.from_domain(service.create(body.measurement()))
    except _DOMAIN_ERRORS as error:
        raise _http_error(error) from None


@router.get("", response_model=PageResponse)
def list_readings(
    service: Service,
    id_sensor: Annotated[int | None, Query(ge=1, le=MAX_SENSOR_ID)] = None,
    fecha_inicial: date | None = None,
    fecha_final: date | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 10,
) -> PageResponse:
    try:
        filters = ReadingFilter(id_sensor, fecha_inicial, fecha_final, page, page_size)
        return PageResponse.from_domain(service.list_readings(filters))
    except _DOMAIN_ERRORS as error:
        raise _http_error(error) from None


@router.get("/{id}", response_model=ReadingResponse)
def get_reading(id: ReadingId, service: Service) -> ReadingResponse:
    try:
        return ReadingResponse.from_domain(service.get(id))
    except _DOMAIN_ERRORS as error:
        raise _http_error(error) from None


@router.put("/{id}", response_model=ReadingResponse)
def update_reading(id: ReadingId, body: UpdateReading, service: Service) -> ReadingResponse:
    try:
        return ReadingResponse.from_domain(service.update(id, body.measurement()))
    except _DOMAIN_ERRORS as error:
        raise _http_error(error) from None


@router.delete("/{id}", status_code=204, response_class=Response)
def delete_reading(id: ReadingId, service: Service) -> Response:
    try:
        service.delete(id)
        return Response(status_code=204)
    except _DOMAIN_ERRORS as error:
        raise _http_error(error) from None
