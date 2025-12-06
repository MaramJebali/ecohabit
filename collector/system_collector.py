# system_collector.py
from cpu_gpu import get_cpu_info, get_ram_info, get_gpu_info
from battery import generate_battery_report, parse_battery_usage, plot_battery_history, get_current_battery_status
from processes import get_top_processes  # only top processes; no all_apps
from network import get_network_usage
from screen import get_screen_info
from hardware import get_temp_fan_info
from datetime import datetime
import os
import json

OUTPUT_FILE = "data/system_metrics.json"

def safe_call(func, *args, **kwargs):
    """
    Call a function safely. If it fails, return None and print a warning.
    """
    try:
        return func(*args, **kwargs)
    except Exception as e:
        print(f"Warning: {func.__name__} failed: {e}")
        return None

def collect_all_metrics(plot_battery=False, cpu_threshold=10.0, ram_threshold=5.0):
    os.makedirs("data", exist_ok=True)

    # Battery info
    safe_call(generate_battery_report, duration_hours=1)
    battery_history = safe_call(parse_battery_usage)
    battery_current = safe_call(get_current_battery_status)

    # Optional: plot battery curve
    if plot_battery and battery_history:
        plot_battery_history(battery_history)

    # Collect top processes exceeding thresholds
    top_procs = safe_call(get_top_processes, limit=10) or []
    heavy_procs = [
        p for p in top_procs 
        if (p.get('cpu_percent', 0) >= cpu_threshold or p.get('memory_percent', 0) >= ram_threshold)
    ]

    # Collect all metrics safely
    data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu": safe_call(get_cpu_info),
        "ram": safe_call(get_ram_info),
        "gpu": safe_call(get_gpu_info),
        "battery": {
            "current": battery_current,
            "history_24h": battery_history
        },
        "screen": safe_call(get_screen_info),
        "heavy_processes": heavy_procs,  # only high-impact processes
        "network": safe_call(get_network_usage),
        "temp_fan": safe_call(get_temp_fan_info)
    }

    # Save to JSON
    with open(OUTPUT_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)  # default=str handles datetime serialization

    return data

