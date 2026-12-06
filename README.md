
# PySentinel - Automated System and Website Monitoring Tool

**SkillMe Remote Python Internship - Weeks 2, 3, and 4**

## Project Overview

PySentinel is a Python-based monitoring tool that checks system resources and website availability.

It uses Object-Oriented Programming, JSON configuration, automated monitoring, alerting, and testing to provide reliable monitoring results.

## Features

### System Monitoring
- Disk space monitoring.
- Folder size monitoring.
- Large file detection.
- Configurable monitoring thresholds.
- Object-Oriented Programming.

### Website Monitoring
- Website availability checks.
- HTTP status code monitoring.
- Website response time measurement.
- Website uptime tracking.
- Average response time reports.

### History and Reports
- JSON monitoring history.
- Keeps the latest 50 monitoring runs.
- Failure summary using `--summary`.
- Website uptime report using `--report`.
- CSV uptime data storage.

### Scheduled Monitoring and Alerts
- Continuous monitoring with watch mode.
- Configurable monitoring intervals.
- Alerts after two consecutive failures.
- Recovery notifications using `RECOVERED`.
- Alert history saved in `alerts.log`.
- Automatic HTML status page generation.
- Color-coded monitoring statuses.
- Automatic status page refresh.

### Automated Testing
- Pytest integration.
- Unit tests for alert logic.
- Recovery notification tests.
- Uptime calculation tests.
- Website failure tests using mocked requests.
- GitHub Actions automated testing.

## Project Structure

```text
PySentinel/
├── .github/
│   └── workflows/
│       └── test.yml
├── checks.py
├── config.py
├── config.json
├── main.py
├── test_main.py
├── requirements.txt
├── history.json
├── uptime.csv
├── alerts.log
├── status.html
└── README.md
```

## Requirements

- Python 3.8 or newer.
- Requests.
- Pytest.

Install dependencies:

```bash
pip install -r requirements.txt
```

## How to Run

Run a single monitoring round:

```bash
python main.py
```

Show failure summary:

```bash
python main.py --summary
```

Show website uptime report:

```bash
python main.py --report
```

Start continuous monitoring every 60 seconds:

```bash
python main.py watch --every 60
```

Change the monitoring interval:

```bash
python main.py watch --every 30
```

Stop continuous monitoring using:

```text
Ctrl + C
```

## Alerts

PySentinel tracks consecutive failures for each check.

- The first failure is recorded.
- An alert is generated after two consecutive failures.
- Alerts are displayed in the terminal and saved in `alerts.log`.
- When a failed check becomes healthy again, PySentinel displays a `RECOVERED` message.

## HTML Status Dashboard

After every monitoring round, PySentinel generates:

```text
status.html
```

The dashboard displays:
- Check name.
- Website URL when applicable.
- Current status.
- Check details.
- Last checked time.

The page refreshes automatically according to the configured monitoring interval.

## Automated Tests

Run all tests:

```bash
pytest -v
```

The test suite covers:

1. Alert generation after consecutive failures.
2. Recovery notification.
3. Uptime calculation.
4. Website connection failure using mocked requests.

No real internet requests are required for the mocked website failure test.

## Configuration

Edit `config.json` to customize:

- Disk space thresholds.
- Folder size limits.
- Large file size limits.
- Websites to monitor.

## Learning Outcomes

- Python Object-Oriented Programming.
- Classes and inheritance.
- JSON and CSV file handling.
- Exception handling.
- HTTP requests and website monitoring.
- Automated scheduling.
- Alert management.
- HTML report generation.
- Unit testing with pytest.
- Mocking external requests.
- GitHub Actions and CI automation.

## Author

**Tasneem Alaklook**

Developed as part of the SkillMe Remote Python Internship.
