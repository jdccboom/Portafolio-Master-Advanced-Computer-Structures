import unittest
import httpx
from api_client import WeatherAPI


class ClientTests(unittest.TestCase):
    def api(self, handler, limit=1000):
        api = WeatherAPI("http://test", transport=httpx.MockTransport(handler), max_records=limit)
        self.addCleanup(api.close)
        return api

    def test_latest_empty(self):
        def handler(req):
            self.assertEqual(req.method, "GET")
            self.assertEqual(req.url.path, "/api/lecturas/ultima")
            return httpx.Response(200, json=None, content=b"null")
        self.assertIsNone(self.api(handler).latest("1"))

    def pages(self, req, duplicate=False, changed=False):
        p = int(req.url.params["page"])
        if p == 2:
            self.assertEqual(req.url.params["snapshot_id"], "101")
        ids = list(range(101, 1, -1)) if p == 1 else [101 if duplicate else 1]
        return httpx.Response(200, json=dict(items=[{"id": i} for i in ids],
            total=102 if changed and p == 2 else 101, snapshot_id=101,
            page=p, page_size=100, pages=2))

    def test_complete(self):
        rows, snapshot = self.api(self.pages).all("1")
        self.assertEqual((len(rows), snapshot), (101, 101))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.api(lambda r: self.pages(r, duplicate=True)).all("1")

    def test_changed_total(self):
        with self.assertRaises(ValueError):
            self.api(lambda r: self.pages(r, changed=True)).all("1")

    def test_limit(self):
        with self.assertRaises(ValueError):
            self.api(self.pages, 100).all("1")

    def test_empty(self):
        api = self.api(lambda r: httpx.Response(200, json=dict(items=[], total=0,
            snapshot_id=0, page=1, page_size=100, pages=1)))
        self.assertEqual(api.all("1"), ([], 0))

    def test_inverted_dates(self):
        with self.assertRaises(ValueError):
            self.api(self.pages).all("1", "2026-12-20", "2026-12-19")

    def test_http_error(self):
        with self.assertRaisesRegex(ValueError, "503"):
            self.api(lambda r: httpx.Response(503)).latest("1")

    def test_timeout(self):
        def handler(req):
            raise httpx.ReadTimeout("timeout", request=req)
        with self.assertRaises(ValueError):
            self.api(handler).latest("1")

    def test_incomplete(self):
        def handler(req):
            return httpx.Response(200, json=dict(items=[], total=1,
                snapshot_id=1, page=1, page_size=100, pages=1))
        with self.assertRaises(ValueError):
            self.api(handler).all("1")


if __name__ == "__main__":
    unittest.main()
