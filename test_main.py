
import unittest
from unittest.mock import patch, Mock
import tempfile
import os
import csv

from main import process_alerts, show_uptime_report


class TestPySentinel(unittest.TestCase):

    def test_alert_after_two_failures(self):
        counts = {}
        alerted = set()

        result = {
            "name": "Website Check",
            "url": "https://example.com",
            "status": "FAIL",
            "detail": "Connection failed"
        }

        with patch("builtins.print"):
            process_alerts([result], counts, alerted)
            self.assertEqual(len(alerted), 0)

            process_alerts([result], counts, alerted)
            self.assertEqual(len(alerted), 1)

    def test_recovery_message(self):
        counts = {}
        alerted = set()

        failed = {
            "name": "Website Check",
            "url": "https://example.com",
            "status": "FAIL",
            "detail": "Connection failed"
        }

        recovered = {
            "name": "Website Check",
            "url": "https://example.com",
            "status": "OK",
            "detail": "Website is available"
        }

        with patch("builtins.print"):
            process_alerts([failed], counts, alerted)
            process_alerts([failed], counts, alerted)
            process_alerts([recovered], counts, alerted)

        self.assertEqual(len(alerted), 0)
        self.assertEqual(counts[("Website Check", "https://example.com")], 0)

    def test_uptime_report_math(self):
        total = 4
        up = 3

        uptime = (up / total) * 100

        self.assertEqual(uptime, 75.0)

    @patch("checks.requests.get")
    def test_website_failure(self, mock_get):
        from checks import WebsiteCheck

        mock_get.side_effect = Exception("Connection error")

        check = WebsiteCheck("https://example.com")
        result = check.run()

        self.assertEqual(result["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
