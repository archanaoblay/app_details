import io
import json
import unittest

from app_details import ios_metadata, lookup, parse_identifier, store_url


class AppDetailsTests(unittest.TestCase):
    def test_apple_url(self):
        self.assertEqual(parse_identifier("https://apps.apple.com/in/app/sample/id123"), ("ios", "123"))

    def test_numeric_id(self):
        self.assertEqual(parse_identifier("id123"), ("ios", "123"))

    def test_android_url(self):
        self.assertEqual(parse_identifier("https://play.google.com/store/apps/details?id=com.example.app&gl=IN"),
                         ("android", "com.example.app"))

    def test_android_not_verified(self):
        result = lookup("com.example.app", "IN")
        self.assertEqual(result["status"], "listing_link_only")
        self.assertIn("gl=IN", result["store_url"])

    def test_unknown_host(self):
        with self.assertRaises(ValueError):
            parse_identifier("https://example.com/app/id123")

    def test_invalid_country(self):
        with self.assertRaises(ValueError):
            store_url("ios", "123", "IND")

    def test_exact_metadata_and_nulls(self):
        def fetch(request, timeout):
            self.assertIn("id=123", request.full_url)
            self.assertIn("country=IN", request.full_url)
            self.assertEqual(timeout, 15)
            return io.BytesIO(json.dumps({"results": [
                {"trackId": 321, "kind": "software", "trackName": "Other"},
                {"trackId": 123, "kind": "software", "trackName": "Sample"}
            ]}).encode())
        result = ios_metadata("123", "IN", fetch=fetch)
        self.assertEqual(result["name"], "Sample")
        self.assertEqual(result["status"], "found")
        self.assertIsNone(result["rating"])

    def test_no_exact_match(self):
        result = ios_metadata("123", "US", fetch=lambda *_a, **_kw: io.BytesIO(
            b'{"results":[{"trackId":321,"kind":"software"}]}'))
        self.assertEqual(result["status"], "not_found")


if __name__ == "__main__":
    unittest.main()
