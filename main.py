
import json
import os
import csv
import argparse
from datetime import datetime

from checks import (
    DiskSpaceCheck,
    FolderSizeCheck,
    LargeFileCheck,
    WebsiteCheck
)

from config import load_config


HISTORY_FILE = "history.json"
UPTIME_FILE = "uptime.csv"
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
                "timestamp",
                "url",
                "status_code",
                "response_ms",
                "status"
            ])

        for result in results:
            if result["name"] != "Website Check":
                continue

            detail = result["detail"]

            url = detail.split(",")[0].replace("URL: ", "")
            status_code = ""
            response_ms = ""

            for part in detail.split(","):
                part = part.strip()

                if part.startswith("Status Code:"):
                    status_code = part.split(":", 1)[1].strip()

                elif part.startswith("Response Time:"):
                    response_ms = (
                        part.split(":", 1)[1]
                        .replace("ms", "")
                        .strip()
                    )

            writer.writerow([
                datetime.now().isoformat(timespec="seconds"),
                url,
                status_code,
                response_ms,
                result["status"]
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

    args = parser.parse_args()

    if args.summary:
        show_summary()
        return

    if args.report:
        show_uptime_report()
        return

    try:
        config = load_config()
        checks = build_checks(config)

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Configuration error: {error}")
        return

    print("\n========== PySentinel Monitor ==========")

    results = []

    for check in checks:
        result = check.run()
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

    print("=========================================")
    print("Monitoring completed successfully.")


if __name__ == "__main__":
    main()
