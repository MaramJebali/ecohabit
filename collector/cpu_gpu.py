# cpu_gpu.py
import psutil
import GPUtil
import wmi

def get_cpu_info():
    cpu = {
        "usage_percent": psutil.cpu_percent(interval=1),
        "count": psutil.cpu_count(logical=True),
        "freq_mhz": psutil.cpu_freq().current if psutil.cpu_freq() else None
    }
    return cpu

def get_ram_info():
    mem = psutil.virtual_memory()
    return {
        "used_GB": round(mem.used / 1024**3, 2),
        "total_GB": round(mem.total / 1024**3, 2)
    }

def get_gpu_info():
    gpus = GPUtil.getGPUs()
    if not gpus:
        return None
    gpu = gpus[0]  # take first GPU
    return {
        "name": gpu.name,
        "load_percent": gpu.load * 100,
        "vram_used_GB": round(gpu.memoryUsed / 1024, 2),
        "vram_total_GB": round(gpu.memoryTotal / 1024, 2),
        "power_draw_W": gpu.powerDraw
    }
