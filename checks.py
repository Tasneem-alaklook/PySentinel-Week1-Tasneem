
import os
import shutil


class Check:
    def __init__(self, name):
        self.name = name

    def run(self):
        raise NotImplementedError

    def result(self, status, detail):
        return {
            "name": self.name,
            "status": status,
            "detail": detail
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
                dirs[:] = [d for d in dirs if d not in [".git", "__pycache__"]]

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
                dirs[:] = [d for d in dirs if d not in [".git", "__pycache__"]]

                for filename in files:
                    path = os.path.join(root, filename)

                    try:
                        size = os.path.getsize(path) / (1024 * 1024)
                        if size > self.max_file_mb:
                            large_files.append(f"{path} ({size:.2f} MB)")
                    except OSError:
                        continue

        if large_files:
            return self.result("WARN", "; ".join(large_files[:5]))

        return self.result("OK", "No large files found")
