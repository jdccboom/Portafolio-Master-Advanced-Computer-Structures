import unittest
from unittest.mock import patch
from fastmcp import Client
from server import mcp

class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_tools(self):
        row = {"id": 1, "sensor_id": "1", "measured_at": "2026-12-20T12:00:00Z",
               "temperature": 25, "humidity": 50, "presion": None}
        period = {"sensor_id": "1", "start": "2026-12-20", "end": "2026-12-20"}
        calls = {
            "get_latest_reading": {"sensor_id": "1"},
            "get_readings": period,
            "get_statistics": period,
            "get_daily_summary": period,
            "compare_periods": {"sensor_id": "1", "start_a": period["start"], "end_a": period["end"],
                                "start_b": period["start"], "end_b": period["end"]},
            "detect_anomalies": dict(period, temperature_min=0, temperature_max=40, humidity_min=0, humidity_max=100),
            "generate_report": period,
            "get_chart_data": period,
        }
        with patch("server.WeatherAPI") as api:
            api.return_value.latest.return_value = row
            api.return_value.page.return_value = dict(items=[row], total=1, page=1, page_size=100, pages=1, snapshot_id=1)
            api.return_value.all.return_value = ([row], 1)
            async with Client(mcp) as client:
                self.assertEqual({t.name for t in await client.list_tools()}, set(calls))
                for name, args in calls.items():
                    with self.subTest(tool=name):
                        result = await client.call_tool(name, args)
                        self.assertFalse(result.is_error)
                        self.assertTrue(result.content)
