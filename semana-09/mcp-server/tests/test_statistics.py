import unittest
from server import stats, daily


class StatisticsTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"id": 1, "temperature": 20, "humidity": 40, "measured_at": "2026-12-19T23:30:00-05:00"},
            {"id": 2, "temperature": 30, "humidity": 60, "measured_at": "2026-12-20T12:00:00Z"},
        ]

    def test_statistics(self):
        result = stats(self.rows)
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["temperature"], {"unit": "°C", "min": 20, "max": 30, "mean": 25})
        self.assertEqual(result["humidity"]["mean"], 50)

    def test_empty(self):
        self.assertIsNone(stats([])["temperature"]["mean"])
        self.assertEqual(daily([]), [])

    def test_utc_grouping(self):
        result = daily(self.rows)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["date"], "2026-12-20")
        self.assertEqual(result[0]["count"], 2)

    def test_nonfinite(self):
        self.rows[0]["temperature"] = float("nan")
        with self.assertRaises(ValueError):
            stats(self.rows)

    def test_missing_timezone(self):
        self.rows[0]["measured_at"] = "2026-12-20T12:00:00"
        with self.assertRaises(ValueError):
            daily(self.rows)
