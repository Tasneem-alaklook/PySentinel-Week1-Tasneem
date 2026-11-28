
import json
import os
import argparse
from datetime import datetime

from checks import (
    DiskSpaceCheck,
    FolderSizeCheck,
    LargeFileCheck
)
from config import load_config


HISTORY_FILE = "history.json"
MAX_RUNS = 50

COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m",
    "RESET": "\033[0m"
}


def build_checks(config):
    return [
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
        description="PySentinel System Monitor"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show failure summary"
    )

    args = parser.parse_args()

    if args.summary:
        show_summary()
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

    save_history(results)

    print("=========================================")
    print("Monitoring completed successfully.")


if __name__ == "__main__":
    main()
