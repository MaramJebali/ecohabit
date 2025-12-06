# screen.py
import wmi

def get_brightness_windows():
    try:
        w = wmi.WMI(namespace='wmi')
        brightness = w.WmiMonitorBrightness()[0].CurrentBrightness
        return brightness
    except Exception:
        return None

def get_screen_info():
    return {
        "brightness_percent": get_brightness_windows()
    }
