
import json
import os
import csv
import argparse
import time
from datetime import datetime
from html import escape

from checks import (
    DiskSpaceCheck,
    FolderSizeCheck,
    LargeFileCheck,
    WebsiteCheck
)
from config import load_config


HISTORY_FILE = "history.json"
UPTIME_FILE = "uptime.csv"
ALERTS_FILE = "alerts.log"
STATUS_FILE = "status.html"
MAX_RUNS = 50

COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m",
    "RESET": "\033[0m"
}


def build_checks(config):
    checks = [
        DiskSpaceCheck(
            config["disk"]["path"],
            config["disk"]["min_free_percent"]
        ),
        FolderSizeCheck(
            config["folder"]["folders"],
            config["folder"]["max_folder_mb"]
        ),
        LargeFileCheck(
            config["large_file"]["folders"],
            config["large_file"]["max_file_mb"]
        )
    ]

    for url in config.get("sites", []):
        checks.append(WebsiteCheck(url))

    return checks


def save_history(results):
    history = []

    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                history = json.load(file)
            if not isinstance(history, list):
                history = []
        except (json.JSONDecodeError, OSError):
            history = []

    history.append({
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "results": results
    })

    history = history[-MAX_RUNS:]

    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)


def save_uptime(results):
    file_exists = (
        os.path.exists(UPTIME_FILE)
        and os.path.getsize(UPTIME_FILE) > 0
    )

    with open(UPTIME_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "timestamp", "url", "status_code",
                "response_ms", "status"
            ])

        timestamp = datetime.now().isoformat(timespec="seconds")

        for result in results:
            if result.get("name") != "Website Check":
                continue

            writer.writerow([
                timestamp,
                result.get("url", ""),
                result.get("status_code", ""),
                result.get("response_ms", ""),
                result.get("status", "FAIL")
            ])


def show_uptime_report():
    if not os.path.exists(UPTIME_FILE):
        print("No website uptime data available.")
        return

    sites = {}

    with open(UPTIME_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            url = row.get("url", "")
            if not url:
                continue

            if url not in sites:
                sites[url] = {
                    "total": 0,
                    "up": 0,
                    "response_times": []
                }

            sites[url]["total"] += 1

            if row.get("status") in ("OK", "WARN"):
                sites[url]["up"] += 1

            response = row.get("response_ms", "")
            if response:
                try:
                    sites[url]["response_times"].append(float(response))
                except ValueError:
                    pass

    print("\n========== WEBSITE UPTIME REPORT ==========")

    if not sites:
        print("No website records found.")
        return

    for url, data in sites.items():
        uptime = (data["up"] / data["total"]) * 100
        times = data["response_times"]
        average = sum(times) / len(times) if times else 0

        print(f"Website: {url}")
        print(f"Uptime: {uptime:.2f}%")
        print(f"Average Response: {average:.2f} ms")
        print("-------------------------------------------")


def show_summary():
    if not os.path.exists(HISTORY_FILE):
        print("No history available yet.")
        return

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            print("Invalid history format.")
            return

    except (json.JSONDecodeError, OSError):
        print("Could not read history.json")
        return

    failure_counts = {}

    for run in history:
        for result in run.get("results", []):
            name = result.get("name", "Unknown")
            if result.get("status") == "FAIL":
                failure_counts[name] = failure_counts.get(name, 0) + 1

    print("\n========== FAILURE SUMMARY ==========")

    if not failure_counts:
        print("No failures recorded.")
    else:
        for name, count in failure_counts.items():
            print(f"{name}: {count} failures")

    print(f"Total recorded runs: {len(history)}")
    print("=====================================")


def check_key(result):
    return (
        result.get("name", "Unknown"),
        result.get("url", "")
    )


def process_alerts(results, failure_counts, alerted):
    for result in results:
        key = check_key(result)
        status = result.get("status", "FAIL")
        name = result.get("name", "Unknown")
        detail = result.get("detail", "")

        if status == "FAIL":
            failure_counts[key] = failure_counts.get(key, 0) + 1

            if failure_counts[key] >= 2 and key not in alerted:
                message = (
                    f"ALERT: {name} has failed "
                    f"{failure_counts[key]} consecutive times. {detail}"
                )
                print(f"\033[91m{message}\033[0m")
                write_alert(message)
                alerted.add(key)

        else:
            failure_counts[key] = 0

            if key in alerted and status == "OK":
                message = f"RECOVERED: {name} is working again."
                print(f"\033[92m{message}\033[0m")
                write_alert(message)
                alerted.remove(key)


def write_alert(message):
    timestamp = datetime.now().isoformat(timespec="seconds")

    with open(ALERTS_FILE, "a", encoding="utf-8") as file:
        file.write(f"[{timestamp}] {message}\n")


def generate_status_page(results, refresh_seconds):
    checked_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    rows = []

    for result in results:
        status = result.get("status", "FAIL")
        color = {
            "OK": "#d4edda",
            "WARN": "#fff3cd",
            "FAIL": "#f8d7da"
        }.get(status, "#eeeeee")

        rows.append(
            "<tr>"
            f"<td>{escape(str(result.get('name', 'Unknown')))}</td>"
            f"<td>{escape(str(result.get('url', '-')))}</td>"
            f"<td style='background:{color}'>{escape(status)}</td>"
            f"<td>{escape(str(result.get('detail', '')))}</td>"
            f"<td>{checked_at}</td>"
            "</tr>"
        )

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="{refresh_seconds}">
<title>PySentinel Status</title>
<style>
body {{ font-family: Arial; margin: 25px; }}
table {{ border-collapse: collapse; width: 100%; }}
th, td {{ border: 1px solid #ccc; padding: 10px; text-align: left; }}
th {{ background: #333; color: white; }}
</style>
</head>
<body>
<h1>PySentinel Monitoring Status</h1>
<p>Last checked: {checked_at}</p>
<table>
<tr>
<th>Check</th><th>Website</th><th>Status</th>
<th>Details</th><th>Last checked</th>
</tr>
{''.join(rows)}
</table>
</body>
</html>
"""

    with open(STATUS_FILE, "w", encoding="utf-8") as file:
        file.write(html)


def run_checks(checks):
    results = []

    for check in checks:
        try:
            result = check.run()
        except Exception as error:
            result = check.result("FAIL", f"Unexpected error: {error}")

        results.append(result)

        color = COLORS.get(result["status"], "")
        reset = COLORS["RESET"]

        print(
            f"{color}[{result['status']}]{reset} "
            f"{result['name']}: {result['detail']}"
        )

    try:
        save_history(results)
        save_uptime(results)
    except OSError as error:
        print(f"Could not save monitoring data: {error}")

    return results


def watch_mode(interval):
    try:
        config = load_config()
        checks = build_checks(config)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Configuration error: {error}")
        return

    failure_counts = {}
    alerted = set()

    print("\n========== PySentinel Watch Mode ==========")
    print(f"Monitoring every {interval} seconds.")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            print("\n---------- New Monitoring Round ----------")

            results = run_checks(checks)
            process_alerts(results, failure_counts, alerted)

            try:
                generate_status_page(results, interval)
                print(f"Status page updated: {STATUS_FILE}")
            except OSError as error:
                print(f"Could not create status page: {error}")

            print(f"Next check in {interval} seconds...")
            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitoring stopped safely.")


def main():
    os.system("")

    parser = argparse.ArgumentParser(
        description="PySentinel System and Website Monitor"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show failure summary"
    )

    parser.add_argument(
        "--report",
        action="store_true",
        help="Show website uptime report"
    )

    parser.add_argument(
        "command",
        nargs="?",
        choices=["watch"],
        help="Run continuous monitoring"
    )

    parser.add_argument(
        "--every",
        type=int,
        default=60,
        help="Seconds between monitoring rounds"
    )

    args = parser.parse_args()

    if args.every < 1:
        parser.error("--every must be at least 1 second")

    if args.summary:
        show_summary()
        return

    if args.report:
        show_uptime_report()
        return

    if args.command == "watch":
        watch_mode(args.every)
        return

    try:
        config = load_config()
        checks = build_checks(config)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Configuration error: {error}")
        return

    print("\n========== PySentinel Monitor ==========")
    run_checks(checks)
    print("=========================================")
    print("Monitoring completed successfully.")


if __name__ == "__main__":
    main()
