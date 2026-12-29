import time
import subprocess
import psutil
import requests

OLLAMA_PS_URL = "http://127.0.0.1:11434/api/ps"

CACHE_TTL = 5

_resource_cache = None
_cache_timestamp = 0

session = requests.Session()
session.trust_env = False

psutil.cpu_percent(interval=None)


def get_gpu_resources():

    try:
        command = [
            "nvidia-smi",
            "--query-gpu=name,memory.total,memory.used,"
            "memory.free,temperature.gpu,utilization.gpu",
            "--format=csv,noheader,nounits"
        ]

        output = subprocess.check_output(
            command,
            text=True,
            timeout=2
        ).strip()

        values = output.splitlines()[0].split(",")

        return {
            "name": values[0].strip(),
            "total_vram_mb": int(values[1]),
            "used_vram_mb": int(values[2]),
            "free_vram_mb": int(values[3]),
            "temperature_c": int(values[4]),
            "gpu_utilization": int(values[5])
        }

    except (
        OSError,
        subprocess.SubprocessError,
        ValueError,
        IndexError
    ):
        return None


def get_system_resources(force_refresh=False):

    global _resource_cache
    global _cache_timestamp

    now = time.monotonic()

    if (
        not force_refresh
        and _resource_cache is not None
        and now - _cache_timestamp < CACHE_TTL
    ):
        return _resource_cache.copy()

    memory = psutil.virtual_memory()
    battery = psutil.sensors_battery()

    _resource_cache = {
        "cpu_percent": psutil.cpu_percent(interval=None),
        "total_ram_gb": round(memory.total / (1024 ** 3), 2),
        "available_ram_gb": round(memory.available / (1024 ** 3), 2),
        "ram_percent": memory.percent,
        "battery_percent": battery.percent if battery else None,
        "plugged_in": battery.power_plugged if battery else None,
        "gpu": get_gpu_resources()
    }

    _cache_timestamp = time.monotonic()

    return _resource_cache.copy()


def get_loaded_models():

    try:
        response = session.get(
            OLLAMA_PS_URL,
            timeout=3
        )

        response.raise_for_status()

        return [
            model.get("name") or model.get("model")
            for model in response.json().get("models", [])
        ]

    except (requests.RequestException, ValueError):
        return None


def get_device_status():

    return {
        "resources": get_system_resources(),
        "loaded_models": get_loaded_models()
    }


if __name__ == "__main__":

    import json

    print(json.dumps(get_device_status(), indent=4))
