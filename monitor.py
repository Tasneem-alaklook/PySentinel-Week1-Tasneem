
import os
import shutil
from datetime import datetime


def human_size(num_bytes):
    """Convert bytes into a readable size."""
    size = float(num_bytes)

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}"
        size /= 1024


def disk_usage(path):
    """Return total, used and free disk space in GB."""
    usage = shutil.disk_usage(path)

    total = usage.total / (1024 ** 3)
    used = usage.used / (1024 ** 3)
    free = usage.free / (1024 ** 3)

    return total, used, free


def folder_size(path):
    """Calculate the total size of all files in a folder."""
    total_size = 0

    for root, dirs, files in os.walk(path):
        for name in files:
            file_path = os.path.join(root, name)

            try:
                total_size += os.path.getsize(file_path)
            except (PermissionError, OSError):
                continue

    return total_size


def largest_files(path, n=5):
    """Return the n largest files."""
    files_list = []

    for root, dirs, files in os.walk(path):
        for name in files:
            file_path = os.path.join(root, name)

            try:
                size = os.path.getsize(file_path)
                files_list.append((size, file_path))
            except (PermissionError, OSError):
                continue

    files_list.sort(reverse=True)
    return files_list[:n]


def main():
    print("=" * 50)
    print("       PySentinel - System Health Monitor")
    print("=" * 50)

    selected_path = input(
        "Enter folder path to scan (Press Enter for current folder): "
    ).strip()

    if not selected_path:
        selected_path = os.getcwd()

    if not os.path.isdir(selected_path):
        print("Error: The folder does not exist. Please try again.")
        return

    selected_path = os.path.abspath(selected_path)

    try:
        total, used, free = disk_usage(selected_path)
    except OSError:
        print("Error: Unable to check disk usage.")
        return

    folder_bytes = folder_size(selected_path)
    biggest = largest_files(selected_path, 5)

    now = datetime.now()
    free_percent = (free / total * 100) if total else 0

    print("\nSYSTEM HEALTH REPORT")
    print("-" * 50)
    print("Date and Time:", now.strftime("%Y-%m-%d %H:%M:%S"))
    print("Scanned Folder:", selected_path)

    print("\nDISK USAGE")
    print("Total Space:", f"{total:.2f} GB")
    print("Used Space:", f"{used:.2f} GB")
    print("Free Space:", f"{free:.2f} GB")
    print("Free Percentage:", f"{free_percent:.1f}%")

    print("\nFOLDER SIZE")
    print("Total Folder Size:", human_size(folder_bytes))

    print("\nTOP 5 LARGEST FILES")

    if biggest:
        for size, filepath in biggest:
            print(f"{human_size(size)} - {filepath}")
    else:
        print("No files found.")

    log_entry = (
        f"{now.strftime('%Y-%m-%d %H:%M:%S')} | "
        f"Free Disk: {free_percent:.1f}% | "
        f"Folder Size: {human_size(folder_bytes)}\n"
    )

    with open("health_log.txt", "a", encoding="utf-8") as log_file:
        log_file.write(log_entry)

    print("\nHealth log updated successfully!")
    print("=" * 50)


if __name__ == "__main__":
    main()
