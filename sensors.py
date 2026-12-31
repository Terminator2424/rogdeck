"""Lecturas de hardware desde /sys y /proc. Si algo no existe devuelve None."""
import glob, subprocess, sys, time
from pathlib import Path

def read(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None

def hwmon(name):
    return next((Path(d) for d in glob.glob("/sys/class/hwmon/hwmon*")
                 if read(f"{d}/name") == name), None)

_last = (0, 0)
def cpu():
    global _last
    v = [int(x) for x in read("/proc/stat").split("\n")[0].split()[1:9]]
    total, idle = sum(v), v[3] + v[4]
    dt, di = total - _last[0], idle - _last[1]
    _last = (total, idle)
    h = hwmon("coretemp")
    t = read(h / "temp1_input") if h else None
    return {"use": round(100 * (dt - di) / dt) if dt else 0,
            "temp": int(t) // 1000 if t else None}

def ram():
    m = {l.split(":")[0]: int(l.split()[1]) for l in read("/proc/meminfo").split("\n")}
    used = m["MemTotal"] - m["MemAvailable"]
    return {"used": round(used / 1048576, 1), "total": round(m["MemTotal"] / 1048576, 1),
            "use": round(100 * used / m["MemTotal"])}

def on_ac():
    return any(read(f"{p}/type") == "Mains" and read(f"{p}/online") == "1"
               for p in glob.glob("/sys/class/power_supply/*"))

def graphics(vendor):
    return next((d for d in glob.glob("/sys/bus/pci/devices/*")
                 if read(f"{d}/vendor") == vendor
                 and (read(f"{d}/class") or "").startswith("0x03")), None)

_nvidia = (0, None)
def nvidia(dev):
    global _nvidia
    ac = on_ac()
    if not ac and read(f"{dev}/power/runtime_status") == "suspended":
        return {"sleep": True}
    if time.time() - _nvidia[0] > (3 if ac else 15):
        try:
            out = subprocess.run(
                ["nvidia-smi", "--query-gpu=temperature.gpu,utilization.gpu",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=8, check=True).stdout
            t, u = (round(float(x)) for x in out.split("\n")[0].split(","))
            _nvidia = (time.time(), {"temp": t, "use": u})
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            print("nvidia-smi:", e, file=sys.stderr, flush=True)
            _nvidia = (time.time(), None)
    return _nvidia[1]

def gpu():
    """La más potente primero: NVIDIA, luego AMD; si no, la integrada de Intel."""
    if dev := graphics("0x10de"):
        return nvidia(dev)
    if dev := graphics("0x1002"):
        t = next(iter(glob.glob(f"{dev}/hwmon/hwmon*/temp1_input")), None)
        u = read(f"{dev}/gpu_busy_percent")
        return {"temp": int(read(t)) // 1000 if t else None,
                "use": int(u) if u else None}
    return {"temp": cpu_temp(), "use": None}

def cpu_temp():
    h = hwmon("coretemp")
    t = read(h / "temp1_input") if h else None
    return int(t) // 1000 if t else None

def fans():
    h = hwmon("asus")
    if not h:
        return []
    return [int(read(f)) for f in sorted(glob.glob(f"{h}/fan*_input")) if read(f)]
