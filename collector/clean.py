import json
import os
from datetime import datetime

INPUT_FILE = "data/system_metrics.json"
OUTPUT_FILE = "data/system_metrics_clean.json"

def safe_get(d, key, default=None):
    return d.get(key) if d.get(key) is not None else default

def process_metrics(data):
    # ---------------------------
    # Add default GPU
    # ---------------------------
    if data.get("gpu") is None:
        data["gpu"] = {"name": None, "usage_percent": 0, "memory_GB": 0}

    # ---------------------------
    # Add energy_meter default
    # ---------------------------
    if data.get("energy_meter") is None:
        data["energy_meter"] = {"timestamp": None, "power_watts": 0, "energy_Wh_per_min": 0.0}
    else:
        # Ensure numeric values
        if not isinstance(data["energy_meter"].get("power_watts"), (int, float)):
            data["energy_meter"]["power_watts"] = 0
        if not isinstance(data["energy_meter"].get("energy_Wh_per_min"), (int, float)):
            data["energy_meter"]["energy_Wh_per_min"] = 0.0

    # ---------------------------
    # Add units
    # ---------------------------
    data["cpu"]["units"] = {"usage_percent": "%", "freq_mhz": "MHz"}
    data["ram"]["units"] = {"used_GB": "GB", "total_GB": "GB"}
    data["network"]["units"] = {"bytes_sent_MB": "MB", "bytes_recv_MB": "MB"}
    data["screen"]["units"] = {"brightness_percent": "%"}
    for proc in data.get("heavy_processes", []):
        proc["units"] = {"cpu_percent": "%", "memory_percent": "%"}
    if "battery" in data:
        data["battery"]["units"] = {"percent": "%", "secs_left": "s"}

    # ---------------------------
    # Add timestamp_epoch
    # ---------------------------
    try:
        dt = datetime.strptime(data["timestamp"], "%Y-%m-%d %H:%M:%S")
        data["timestamp_epoch"] = dt.timestamp()
    except:
        data["timestamp_epoch"] = None

    # ---------------------------
    # Add summary
    # ---------------------------
    ram_usage_percent = round((safe_get(data["ram"], "used_GB", 0) / safe_get(data["ram"], "total_GB", 1)) * 100, 2)
    battery_percent = safe_get(safe_get(data, "battery", {}), "current", {}).get("percent", 0)
    network_MB = safe_get(data.get("network", {}), "bytes_sent_MB", 0) + safe_get(data.get("network", {}), "bytes_recv_MB", 0)

    data["summary"] = {
        "cpu_load_percent": safe_get(data["cpu"], "usage_percent", 0),
        "ram_usage_percent": ram_usage_percent,
        "battery_percent": battery_percent,
        "network_MB": network_MB
    }

    return data

def main():
    os.makedirs("data", exist_ok=True)
    
    # Load existing metrics
    with open(INPUT_FILE, "r") as f:
        metrics = json.load(f)
    
    # Process & clean
    metrics_clean = process_metrics(metrics)

    # Save cleaned JSON
    with open(OUTPUT_FILE, "w") as f:
        json.dump(metrics_clean, f, indent=2)

    print(f"Cleaned system metrics saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
