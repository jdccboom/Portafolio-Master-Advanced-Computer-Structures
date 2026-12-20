"""Outbound adapter: PostgREST calls execute with the authenticated user's JWT."""
from datetime import datetime, time, timezone
from json import dumps, loads
from os import getenv
from re import fullmatch
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request

from app.application.ports import RepositoryError, RepositoryFailure
from app.domain.sensor_reading import (
    DomainValidationError, Measurement, ReadingFilter, ReadingPage, SensorReading,
    validate_reading_id,
)
from app.infrastructure.supabase_connection import (
    SupabaseConfigurationError, open_request, public_config,
)

_FIELDS = "id,created_at,temp,presion,humedad,id_sensor"


def _upstream() -> RepositoryError:
    return RepositoryError(RepositoryFailure.UPSTREAM)


def _total_from_range(content_range: str | None) -> int:
    # PostgREST's Prefer: count=exact should return a numeric total.
    if content_range:
        match = fullmatch(r"(?:\d+-\d+|\*)/(\d+)", content_range)
        if match:
            return int(match.group(1))
    raise _upstream()


def _parse_reading(row: dict[str, Any]) -> SensorReading:
    try:
        return SensorReading(
            id=row["id"],
            created_at=datetime.fromisoformat(row["created_at"].replace("Z", "+00:00")),
            measurement=Measurement(
                temp=row["temp"], humedad=row["humedad"],
                id_sensor=row["id_sensor"], presion=row["presion"],
            ),
        )
    except (KeyError, TypeError, ValueError, AttributeError, DomainValidationError):
        raise _upstream() from None


def _one_reading(rows: list[dict[str, Any]], reading_id: int | None = None) -> SensorReading | None:
    if not rows:
        return None
    if len(rows) != 1:
        raise _upstream()
    item = _parse_reading(rows[0])
    if reading_id is not None and item.id != reading_id:
        raise _upstream()
    return item


def _measurement_json(measurement: Measurement) -> dict[str, Any]:
    return {
        "temp": measurement.temp,
        "presion": measurement.presion,
        "humedad": measurement.humedad,
        "id_sensor": measurement.id_sensor,
    }


def _map_provider_error(error: HTTPError) -> RepositoryError:
    status = error.code
    mapping = {
        401: RepositoryFailure.UNAUTHORIZED,
        403: RepositoryFailure.FORBIDDEN,
        409: RepositoryFailure.CONFLICT,
        429: RepositoryFailure.RATE_LIMIT,
        503: RepositoryFailure.UNAVAILABLE,
        504: RepositoryFailure.UNAVAILABLE,
    }
    if status in mapping:
        return RepositoryError(mapping[status])
    if status in (400, 422):
        try:
            details = loads(error.read(4096))
            code = details.get("code") if isinstance(details, dict) else None
        except (ValueError, UnicodeError, OSError):
            code = None
        # Only known schema/data constraint failures are attributed to the caller.
        if code in ("23502", "23514", "22003", "22P02"):
            return RepositoryError(RepositoryFailure.INVALID_DATA)
        if code in ("23503", "23505"):
            return RepositoryError(RepositoryFailure.CONFLICT)
    return _upstream()


class SupabaseSensorRepository:
    def __init__(self, access_token: str):
        self._access_token = access_token

    def _request(
        self,
        method: str,
        params: list[tuple[str, str]],
        *,
        payload: dict[str, Any] | None = None,
        prefer: str | None = None,
        offset: int | None = None,
    ) -> tuple[list[dict[str, Any]], str | None]:
        try:
            url, api_key = public_config()
        except SupabaseConfigurationError:
            raise RepositoryError(RepositoryFailure.UNAVAILABLE) from None
        table = getenv("SUPABASE_TABLE", "datos_sensor")
        if not fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table):
            raise RepositoryError(RepositoryFailure.UNAVAILABLE)
        headers = {
            "apikey": api_key,
            "Authorization": f"Bearer {self._access_token}",
            "Accept": "application/json",
        }
        if payload is not None:
            headers["Content-Type"] = "application/json"
        if prefer is not None:
            headers["Prefer"] = prefer
        request = Request(
            f"{url}/rest/v1/{table}?{urlencode(params)}",
            data=dumps(payload, allow_nan=False).encode("utf-8") if payload is not None else None,
            headers=headers,
            method=method,
        )
        try:
            with open_request(request) as response:
                rows = loads(response.read().decode("utf-8"))
                content_range = response.headers.get("Content-Range")
        except HTTPError as error:
            try:
                # An out-of-range offset is an empty page only when the exact total is known.
                if error.code == 416 and offset is not None:
                    content_range = error.headers.get("Content-Range") if error.headers else None
                    if offset >= _total_from_range(content_range):
                        return [], content_range
                raise _map_provider_error(error) from None
            finally:
                error.close()
        except (URLError, TimeoutError, OSError):
            raise RepositoryError(RepositoryFailure.UNAVAILABLE) from None
        except (ValueError, UnicodeError):
            raise _upstream() from None
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise _upstream()
        return rows, content_range

    @staticmethod
    def _id_filter(reading_id: int, fields: str = _FIELDS) -> list[tuple[str, str]]:
        validate_reading_id(reading_id)
        return [("select", fields), ("id", f"eq.{reading_id}")]

    def create(self, measurement: Measurement) -> SensorReading:
        rows, _ = self._request(
            "POST", [("select", _FIELDS)],
            payload=_measurement_json(measurement),
            prefer="return=representation,missing=default",
        )
        result = _one_reading(rows)
        if result is None:
            raise _upstream()
        return result

    def list_readings(self, filters: ReadingFilter) -> ReadingPage:
        params = [("select", _FIELDS), ("order", "created_at.desc,id.desc")]
        if filters.id_sensor is not None:
            params.append(("id_sensor", f"eq.{filters.id_sensor}"))
        if filters.fecha_inicial is not None:
            start = datetime.combine(filters.fecha_inicial, time.min, timezone.utc)
            params.append(("created_at", f"gte.{start.isoformat()}"))
        if filters.fecha_final is not None:
            end = datetime.combine(filters.fecha_final, time.max, timezone.utc)
            params.append(("created_at", f"lte.{end.isoformat()}"))
        params.extend([("offset", str(filters.offset)), ("limit", str(filters.page_size))])
        rows, content_range = self._request(
            "GET", params, prefer="count=exact", offset=filters.offset,
        )
        total = _total_from_range(content_range)
        if len(rows) > filters.page_size or (rows and filters.offset + len(rows) > total):
            raise _upstream()
        return ReadingPage(
            items=tuple(_parse_reading(row) for row in rows), total=total,
            page=filters.page, page_size=filters.page_size,
        )

    def get(self, reading_id: int) -> SensorReading | None:
        rows, _ = self._request("GET", self._id_filter(reading_id) + [("limit", "1")])
        return _one_reading(rows, reading_id)

    def update(self, reading_id: int, measurement: Measurement) -> SensorReading | None:
        # Public PUT replaces the mutable fields; PATCH is the PostgREST update verb.
        rows, _ = self._request(
            "PATCH", self._id_filter(reading_id), payload=_measurement_json(measurement),
            prefer="return=representation",
        )
        return _one_reading(rows, reading_id)

    def delete(self, reading_id: int) -> bool:
        rows, _ = self._request(
            "DELETE", self._id_filter(reading_id, "id"), prefer="return=representation",
        )
        if not rows:
            return False
        if len(rows) != 1 or type(rows[0].get("id")) is not int or rows[0].get("id") != reading_id:
            raise _upstream()
        return True
