"""WeatherPulse read-only MCP tools."""
from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean
from math import isfinite
from fastmcp import FastMCP
from api_client import WeatherAPI

mcp = FastMCP("WeatherPulse")


def fetch(sensor_id, start=None, end=None):
    api = WeatherAPI()
    try:
        return api.all(sensor_id, start, end)
    finally:
        api.close()


def stats(rows):
    result = {"count": len(rows)}
    for field, unit in (("temperature", "°C"), ("humidity", "%")):
        values = [r[field] for r in rows]
        if any(type(v) not in (int, float) or not isfinite(v) for v in values):
            raise ValueError("Invalid measurement")
        result[field] = {"unit": unit, "min": min(values) if values else None,
                         "max": max(values) if values else None,
                         "mean": mean(values) if values else None}
    return result


@mcp.tool
def get_latest_reading(sensor_id: str) -> dict | None:
    """Return latest measurement, or null when no data exists."""
    api = WeatherAPI()
    try:
        return api.latest(sensor_id)
    finally:
        api.close()


@mcp.tool
def get_readings(sensor_id: str, start: str | None = None, end: str | None = None,
                 page: int = 1, page_size: int = 100, snapshot_id: int | None = None) -> dict:
    """Read one history page. Reuse snapshot_id for subsequent pages. Dates are inclusive UTC."""
    api = WeatherAPI()
    try:
        return api.page(sensor_id, start, end, page, page_size, snapshot_id)
    finally:
        api.close()


@mcp.tool
def get_statistics(sensor_id: str, start: str | None = None, end: str | None = None) -> dict:
    """Compute complete-period temperature and humidity statistics."""
    rows, snapshot = fetch(sensor_id, start, end)
    return {"sensor_id": sensor_id, "start": start, "end": end, "snapshot_id": snapshot, **stats(rows)}


def daily(rows):
    groups = defaultdict(list)
    for row in rows:
        dt = datetime.fromisoformat(row["measured_at"].replace("Z", "+00:00"))
        if dt.utcoffset() is None:
            raise ValueError("Missing timezone")
        groups[dt.astimezone(timezone.utc).date().isoformat()].append(row)
    return [{"date": day, **stats(items)} for day, items in sorted(groups.items())]


@mcp.tool
def get_daily_summary(sensor_id: str, start: str | None = None, end: str | None = None) -> dict:
    """Summarize each UTC day with actual measurement counts."""
    rows, snapshot = fetch(sensor_id, start, end)
    return {"sensor_id": sensor_id, "snapshot_id": snapshot, "days": daily(rows)}


@mcp.tool
def compare_periods(sensor_id: str, start_a: str, end_a: str, start_b: str, end_b: str) -> dict:
    """Compare two inclusive UTC periods; differences are B minus A."""
    a, sa = fetch(sensor_id, start_a, end_a)
    b, sb = fetch(sensor_id, start_b, end_b)
    aa, bb = stats(a), stats(b)
    delta = {}
    for field in ("temperature", "humidity"):
        x, y = aa[field]["mean"], bb[field]["mean"]
        delta[field] = y - x if x is not None and y is not None else None
    return {"sensor_id": sensor_id, "a": {"start": start_a, "end": end_a, "snapshot_id": sa, **aa},
            "b": {"start": start_b, "end": end_b, "snapshot_id": sb, **bb}, "mean_difference_b_minus_a": delta}


@mcp.tool
def detect_anomalies(sensor_id: str, start: str, end: str, temperature_min: float,
                     temperature_max: float, humidity_min: float, humidity_max: float) -> dict:
    """Flag readings outside user-supplied inclusive thresholds; not a forecast."""
    if not all(isfinite(v) for v in (temperature_min, temperature_max, humidity_min, humidity_max)):
        raise ValueError("Thresholds must be finite")
    if temperature_min > temperature_max or not 0 <= humidity_min <= humidity_max <= 100:
        raise ValueError("Invalid thresholds")
    rows, snapshot = fetch(sensor_id, start, end)
    stats(rows)
    flagged = []
    for row in rows:
        reasons = []
        if not temperature_min <= row["temperature"] <= temperature_max:
            reasons.append("temperature")
        if not humidity_min <= row["humidity"] <= humidity_max:
            reasons.append("humidity")
        if reasons:
            flagged.append({"reading": row, "outside_thresholds": reasons})
    return {"snapshot_id": snapshot, "count": len(rows), "flagged_count": len(flagged), "items": flagged}


@mcp.tool
def generate_report(sensor_id: str, start: str, end: str) -> dict:
    """Generate a structured factual report with statistics and daily summaries."""
    rows, snapshot = fetch(sensor_id, start, end)
    return {"sensor_id": sensor_id, "start": start, "end": end, "timezone": "UTC",
            "snapshot_id": snapshot, "statistics": stats(rows), "daily": daily(rows)}


@mcp.tool
def get_chart_data(sensor_id: str, start: str, end: str) -> dict:
    """Return full chronological series for separate temperature and humidity axes."""
    rows, snapshot = fetch(sensor_id, start, end)
    stats(rows)
    ordered = sorted(rows, key=lambda r: (datetime.fromisoformat(r["measured_at"].replace("Z", "+00:00")), r["id"]))
    return {"sensor_id": sensor_id, "snapshot_id": snapshot, "count": len(rows),
            "units": {"temperature": "°C", "humidity": "%"},
            "points": [{k: r[k] for k in ("id", "measured_at", "temperature", "humidity")} for r in ordered]}


if __name__ == "__main__":
    mcp.run()
