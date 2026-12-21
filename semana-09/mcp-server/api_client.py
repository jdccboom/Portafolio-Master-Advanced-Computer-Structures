"""Read-only WeatherPulse HTTP adapter."""
import os
from datetime import date
from urllib.parse import urlsplit
import httpx


class WeatherAPI:
    def __init__(self, base_url=None, transport=None, max_records=None):
        url = (base_url or os.environ["WEATHER_API_URL"]).rstrip("/")
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("Invalid WEATHER_API_URL")
        self.limit = int(max_records if max_records is not None else os.getenv("MAX_MCP_READINGS", "10000"))
        if self.limit < 1:
            raise ValueError("Invalid MAX_MCP_READINGS")
        self.client = httpx.Client(base_url=url, timeout=20, transport=transport, follow_redirects=False)

    def close(self):
        self.client.close()

    def get(self, path, params):
        try:
            response = self.client.get(path, params={k: v for k, v in params.items() if v is not None})
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise ValueError(f"Weather API HTTP {exc.response.status_code}") from None
        except (httpx.RequestError, ValueError):
            raise ValueError("Weather API unavailable or invalid response") from None

    @staticmethod
    def filters(sensor_id, start=None, end=None):
        if not sensor_id.strip():
            raise ValueError("Sensor required")
        if start and end and date.fromisoformat(start) > date.fromisoformat(end):
            raise ValueError("Start must not exceed end")
        for value in (start, end):
            if value:
                date.fromisoformat(value)
        return dict(sensor_id=sensor_id, fecha_inicial=start, fecha_final=end)

    def latest(self, sensor_id):
        return self.get("/api/lecturas/ultima", self.filters(sensor_id))

    def page(self, sensor_id, start=None, end=None, page=1, page_size=100, snapshot_id=None):
        if page < 1 or not 1 <= page_size <= 100 or (snapshot_id is not None and snapshot_id < 0):
            raise ValueError("Invalid pagination")
        return self.get("/api/lecturas", dict(self.filters(sensor_id, start, end),
                        page=page, page_size=page_size, snapshot_id=snapshot_id))

    def all(self, sensor_id, start=None, end=None):
        rows, seen = [], set()
        total = snapshot = None
        page = 1
        while True:
            data = self.page(sensor_id, start, end, page, 100, snapshot)
            if total is None:
                total, snapshot = data["total"], data["snapshot_id"]
                if type(total) is not int or not 0 <= total <= self.limit:
                    raise ValueError("Period exceeds limit or invalid total; narrow dates")
                if type(snapshot) is not int or snapshot < 0:
                    raise ValueError("Invalid snapshot")
            items = data["items"]
            if (data["total"] != total or data["snapshot_id"] != snapshot
                    or data["page"] != page or data["page_size"] != 100
                    or data["pages"] != max(1, (total + 99) // 100)
                    or len(items) != min(100, total - len(rows))):
                raise ValueError("Inconsistent pagination")
            for row in items:
                rid = row["id"]
                if type(rid) is not int or not 1 <= rid <= snapshot or rid in seen:
                    raise ValueError("Invalid or duplicate reading")
                seen.add(rid)
                rows.append(row)
            if len(rows) == total:
                return rows, snapshot
            page += 1
