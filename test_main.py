
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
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

        with patch("main.write_alert"):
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

        with patch("main.write_alert"):
            with patch("builtins.print"):
                process_alerts([failed], counts, alerted)
                process_alerts([failed], counts, alerted)
                process_alerts([recovered], counts, alerted)

        self.assertEqual(len(alerted), 0)
        self.assertEqual(
            counts[("Website Check", "https://example.com")],
            0
        )

    def test_uptime_report_math(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            csv_path = os.path.join(temp_dir, "uptime.csv")

            with open(csv_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "timestamp", "url", "status_code",
                    "response_ms", "status"
                ])

                writer.writerow([
                    "2026-12-06", "https://example.com",
                    200, 100, "OK"
                ])
                writer.writerow([
                    "2026-12-06", "https://example.com",
                    200, 200, "OK"
                ])
                writer.writerow([
                    "2026-12-06", "https://example.com",
                    500, 300, "FAIL"
                ])

            output = StringIO()

            with patch("main.UPTIME_FILE", csv_path):
                with redirect_stdout(output):
                    show_uptime_report()

            report = output.getvalue()

            self.assertIn("66.67%", report)
            self.assertIn("200.00 ms", report)
            self.assertIn("https://example.com", report)

    @patch("checks.requests.get")
    def test_website_failure(self, mock_get):
        from checks import WebsiteCheck

        mock_get.side_effect = Exception("Connection error")

        check = WebsiteCheck("https://example.com")
        result = check.run()

        self.assertEqual(result["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
