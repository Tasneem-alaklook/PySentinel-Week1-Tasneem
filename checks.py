
import os
import shutil
import time
import requests


class Check:
    def __init__(self, name):
        self.name = name

    def run(self):
        raise NotImplementedError

    def result(self, status, detail, **extra):
        return {
            "name": self.name,
            "status": status,
            "detail": detail,
            **extra
        }


class DiskSpaceCheck(Check):
    def __init__(self, path, min_free_percent):
        super().__init__("Disk Space")
        self.path = path
        self.min_free_percent = min_free_percent

    def run(self):
        if not 0 <= self.min_free_percent <= 100:
            return self.result("FAIL", "Invalid threshold")

        try:
            usage = shutil.disk_usage(self.path)
            free = (usage.free / usage.total) * 100

            if free < self.min_free_percent:
                return self.result("WARN", f"Free space: {free:.2f}%")

            return self.result("OK", f"Free space: {free:.2f}%")

        except OSError as error:
            return self.result("FAIL", str(error))


class FolderSizeCheck(Check):
    def __init__(self, folders, max_folder_mb):
        super().__init__("Folder Size")
        self.folders = folders
        self.max_folder_mb = max_folder_mb

    def run(self):
        if self.max_folder_mb < 0:
            return self.result("FAIL", "Invalid threshold")

        details = []

        for folder in self.folders:
            if not os.path.isdir(folder):
                return self.result("FAIL", f"Folder not found: {folder}")

            total = 0

            for root, dirs, files in os.walk(folder):
                dirs[:] = [
                    d for d in dirs
                    if d not in [".git", "__pycache__"]
                ]

                for filename in files:
                    path = os.path.join(root, filename)

                    try:
                        total += os.path.getsize(path)
                    except OSError:
                        continue

            size = total / (1024 * 1024)
            details.append(f"{folder}: {size:.2f} MB")

            if size > self.max_folder_mb:
                return self.result("WARN", "; ".join(details))

        return self.result("OK", "; ".join(details))


class LargeFileCheck(Check):
    def __init__(self, folders, max_file_mb):
        super().__init__("Large Files")
        self.folders = folders
        self.max_file_mb = max_file_mb

    def run(self):
        if self.max_file_mb < 0:
            return self.result("FAIL", "Invalid threshold")

        large_files = []

        for folder in self.folders:
            if not os.path.isdir(folder):
                return self.result("FAIL", f"Folder not found: {folder}")

            for root, dirs, files in os.walk(folder):
                dirs[:] = [
                    d for d in dirs
                    if d not in [".git", "__pycache__"]
                ]

                for filename in files:
                    path = os.path.join(root, filename)

                    try:
                        size = os.path.getsize(path) / (1024 * 1024)

                        if size > self.max_file_mb:
                            large_files.append(
                                f"{path} ({size:.2f} MB)"
                            )

                    except OSError:
                        continue

        if large_files:
            return self.result("WARN", "; ".join(large_files[:5]))

        return self.result("OK", "No large files found")


class WebsiteCheck(Check):
    def __init__(self, url, timeout=5, slow_threshold_ms=2000):
        super().__init__("Website Check")
        self.url = url
        self.timeout = timeout
        self.slow_threshold_ms = slow_threshold_ms

    def run(self):
        start_time = time.perf_counter()

        try:
            response = requests.get(
                self.url,
                timeout=self.timeout
            )

            response_ms = (time.perf_counter() - start_time) * 1000
            status_code = response.status_code

            detail = (
                f"URL: {self.url}, "
                f"Status Code: {status_code}, "
                f"Response Time: {response_ms:.2f} ms"
            )

            if not 200 <= status_code < 300:
                return self.result(
                    "FAIL",
                    f"{detail}, Bad HTTP status",
                    url=self.url,
                    status_code=status_code,
                    response_ms=round(response_ms, 2)
                )

            if response_ms > self.slow_threshold_ms:
                return self.result(
                    "WARN",
                    f"{detail}, Slow response",
                    url=self.url,
                    status_code=status_code,
                    response_ms=round(response_ms, 2)
                )

            return self.result(
                "OK",
                detail,
                url=self.url,
                status_code=status_code,
                response_ms=round(response_ms, 2)
            )

        except requests.exceptions.Timeout:
            return self.result(
                "FAIL",
                f"Timeout: {self.url} did not respond in time",
                url=self.url,
                status_code="",
                response_ms=""
            )

        except requests.exceptions.ConnectionError:
            return self.result(
                "FAIL",
                f"Connection error: Could not connect to {self.url}",
                url=self.url,
                status_code="",
                response_ms=""
            )

        except requests.exceptions.RequestException as error:
            return self.result(
                "FAIL",
                f"Request error: {error}",
                url=self.url,
                status_code="",
                response_ms=""
            )

        except Exception as error:
            return self.result(
                "FAIL",
                f"Unexpected error: {error}",
                url=self.url,
                status_code="",
                response_ms=""
            )
