
# PySentinel - Automated System Monitor

**SkillMe Remote Python Internship - Week 2**

## Project Overview

PySentinel is a Python system monitoring tool designed to check disk space, folder sizes, and large files.

This project uses Object-Oriented Programming and JSON configuration to make system monitoring flexible and easy to manage.

## Features

- Disk space monitoring.
- Folder size monitoring.
- Large file detection.
- Object-Oriented Programming.
- Base Check class and specialized subclasses.
- JSON configuration.
- OK, WARN, and FAIL status results.
- Colored terminal output.
- Execution history saved in JSON.
- Keeps only the last 50 runs.
- Failure summary using the --summary option.

## Project Structure

```text
PySentinel/
├── checks.py
├── config.py
├── config.json
├── history.json
├── main.py
├── monitor.py
├── health_log.txt
└── README.md
```

## Requirements

- Python 3
- No external packages required.

## How to Run

Run the monitoring tool:

```bash
python main.py
```

Display failure summary:

```bash
python main.py --summary
```

## Configuration

Edit config.json to change monitoring thresholds without modifying Python code.

## Learning Outcomes

- Python classes and inheritance.
- JSON file handling.
- Modular programming.
- Error handling.
- System monitoring.
- Execution history and reporting.

## Author

Tasneem Alaklook

## Internship

Developed as part of the SkillMe Remote Python Internship - Week 2.
