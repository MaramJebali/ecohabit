# network.py
import psutil

def get_network_usage():
    net = psutil.net_io_counters()
    return {
        "bytes_sent_MB": round(net.bytes_sent / 1024**2, 2),
        "bytes_recv_MB": round(net.bytes_recv / 1024**2, 2)
    }
