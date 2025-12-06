# battery.py
import os
import subprocess
import json
from bs4 import BeautifulSoup
from datetime import datetime
import matplotlib.pyplot as plt
import psutil

REPORT_PATH = os.path.expanduser("~/battery_report.html")


def generate_battery_report(duration_hours=1):
    """
    Generate Windows battery report HTML for the last duration_hours.
    """
    try:
        subprocess.run(
            f'powercfg /batteryreport /output "{REPORT_PATH}" /duration {duration_hours}',
            shell=True,
            check=True
        )
        print(f"Battery report generated at {REPORT_PATH}")
    except subprocess.CalledProcessError as e:
        print("Error generating battery report:", e)
        return False
    return os.path.exists(REPORT_PATH)


def parse_table(table) -> list[dict]:
    """
    Parse a single HTML table into a list of dictionaries.
    Timestamps are converted to ISO strings for JSON compatibility.
    """
    history = []
    for row in table.find_all("tr")[1:]:  # skip header
        cols = row.find_all("td")
        if len(cols) < 4:
            continue

        timestamp_str = cols[0].text.strip()
        state = cols[1].text.strip()
        source = cols[2].text.strip()
        percent_str = cols[3].text.strip().replace("%", "")

        try:
            timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
            percent = int(percent_str)
        except ValueError:
            continue

        history.append({
            "timestamp": timestamp.isoformat(),
            "state": state,
            "source": source,
            "percent": percent
        })
    return history


def parse_battery_usage():
    """
    Parse the battery report HTML and return usage history from
    'Recent usage' and 'Battery usage' tables.
    """
    if not os.path.exists(REPORT_PATH):
        print("Battery report not found.")
        return []

    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f, "html.parser")

    tables_to_parse = []

    # Look for table by class first
    recent_table = soup.find("table", {"class": "recentusage"})
    if recent_table:
        tables_to_parse.append(recent_table)

    # Look for table by header text
    headers = soup.find_all("h2")
    for h in headers:
        if "Recent usage" in h.text or "Battery usage" in h.text:
            table = h.find_next("table")
            if table not in tables_to_parse:
                tables_to_parse.append(table)

    if not tables_to_parse:
        print("No usage tables found.")
        return []

    history = []
    for table in tables_to_parse:
        history.extend(parse_table(table))

    return history


def save_history_to_json(history, filepath="battery_history.json"):
    """
    Save battery history to JSON file.
    """
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)
    print(f"History saved to {filepath}")


def plot_battery_history(history):
    """
    Plot battery percent over time.
    """
    if not history:
        print("No battery history to plot.")
        return

    times = [datetime.fromisoformat(h["timestamp"]) for h in history]
    percents = [h["percent"] for h in history]

    plt.figure(figsize=(12, 5))
    plt.plot(times, percents, marker='o', linestyle='-', color='blue')
    plt.xlabel("Time")
    plt.ylabel("Battery %")
    plt.title("Battery Curve - Last 24h")
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def get_current_battery_status():
    """
    Get current battery percentage and charging status using psutil.
    """
    batt = psutil.sensors_battery()
    if not batt:
        return None
    return {
        "percent": batt.percent,
        "charging": batt.power_plugged,
        "secs_left": batt.secsleft
    }


if __name__ == "__main__":
    if generate_battery_report():
        history = parse_battery_usage()
        if history:
            save_history_to_json(history)
            plot_battery_history(history)
        current = get_current_battery_status()
        print("Current battery:", current)
