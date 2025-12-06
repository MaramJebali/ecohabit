# hardware.py
import wmi

def get_temp_fan_info():
    try:
        w = wmi.WMI(namespace="root/OpenHardwareMonitor")
        sensors = w.Sensor()
        temps = {}
        fans = []
        for s in sensors:
            if s.SensorType == "Temperature":
                temps[s.Name] = s.Value
            elif s.SensorType == "Fan":
                fans.append(s.Value)
        return {"temperatures": temps, "fan_rpm": fans}
    except Exception as e:
        return {"error": str(e)}
