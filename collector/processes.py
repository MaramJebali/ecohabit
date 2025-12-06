import psutil

def get_top_processes(limit=5, cpu_threshold=10.0, ram_threshold=5.0):
    """
    Return top processes sorted by CPU usage that exceed thresholds.
    """
    procs = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = proc.info
            cpu = info['cpu_percent'] or 0.0
            ram = info['memory_percent'] or 0.0
            # Only include processes exceeding thresholds
            if cpu >= cpu_threshold or ram >= ram_threshold:
                procs.append(info)
        except psutil.NoSuchProcess:
            continue

    # Sort by CPU usage descending
    procs = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)
    return procs[:limit]

def get_heavy_processes(cpu_threshold=50.0, ram_threshold=20.0):
    """
    Return all processes that exceed dangerous usage levels.
    """
    heavy = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = proc.info
            cpu = info['cpu_percent'] or 0.0
            ram = info['memory_percent'] or 0.0
            if cpu >= cpu_threshold or ram >= ram_threshold:
                heavy.append({
                    "pid": info['pid'],
                    "name": info['name'],
                    "cpu": cpu,
                    "ram": ram
                })
        except psutil.NoSuchProcess:
            continue
    return heavy

def get_all_running_apps(min_cpu=1.0, min_ram=1.0):
    """
    Return all apps exceeding minimum usage (ignore idle ones).
    """
    apps = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            info = proc.info
            cpu = info['cpu_percent'] or 0.0
            ram = info['memory_percent'] or 0.0
            if cpu >= min_cpu or ram >= min_ram:
                apps.append(info)
        except psutil.NoSuchProcess:
            continue
    return apps
