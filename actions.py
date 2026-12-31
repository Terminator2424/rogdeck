"""Acciones permitidas. Lista cerrada: nunca se ejecuta texto que llegue del celular."""
import json, os, subprocess, time
from pathlib import Path

SINK = "@DEFAULT_AUDIO_SINK@"
# botón -> (modo de G-Helper, id en su configuración, perfil de respaldo)
MODES = {"eco": ("silent", 2, "power-saver"), "med": ("balanced", 0, "balanced"),
         "max": ("turbo", 1, "performance")}
ACTIONS = {
    "prev": ["playerctl", "previous"], "play": ["playerctl", "play-pause"],
    "next": ["playerctl", "next"],
    "voldown": ["wpctl", "set-volume", SINK, "5%-"],
    "volup": ["wpctl", "set-volume", "-l", "1.0", SINK, "5%+"],
    "mute": ["wpctl", "set-mute", SINK, "toggle"],
}

def run(cmd, timeout=3):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout.strip("\n ")
    except (OSError, subprocess.SubprocessError):
        return ""

def ghelper_running():
    return Path(os.environ.get("XDG_RUNTIME_DIR", "/tmp"), "ghelper.sock").exists()

def do(name):
    if name in MODES:
        mode, _, fallback = MODES[name]
        if ghelper_running():
            run(["/usr/local/bin/ghelper", "--mode", mode], 10)
        else:
            run(["powerprofilesctl", "set", fallback])
    elif name in ACTIONS:
        run(ACTIONS[name])
    else:
        return False
    return True

def profile():
    if ghelper_running():
        try:
            cfg = json.loads((Path.home() / ".config/ghelper/config.json").read_text())
            current = cfg.get("performance_mode", 0)
            return next((k for k, v in MODES.items() if v[1] == current), None)
        except (OSError, ValueError):
            pass
    try:
        current = Path("/sys/firmware/acpi/platform_profile").read_text().strip()
    except OSError:
        return None
    return {"low-power": "eco", "quiet": "eco", "balanced": "med", "performance": "max"}.get(current)

def number(text):
    return int(text) if text.isdigit() else 0

def volume():
    out = run(["wpctl", "get-volume", SINK]).split()
    try:
        return {"level": round(float(out[1]) * 100), "muted": "[MUTED]" in out}
    except (IndexError, ValueError):
        return None

_played = 0
def media():
    global _played
    fields = "status title artist position mpris:length".split()
    out = run(["playerctl", "metadata", "--format", "\t".join("{{%s}}" % f for f in fields)])
    parts = out.split("\t")
    if len(parts) != len(fields):
        return None
    status, title, artist, pos, length = parts
    if status == "Playing":
        _played = time.time()
    if status not in ("Playing", "Paused") or time.time() - _played > 120:
        return None
    return {"playing": status == "Playing", "title": title, "artist": artist,
            "pos": number(pos), "length": number(length), "volume": volume()}
