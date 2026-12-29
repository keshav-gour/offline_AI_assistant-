import time
import psutil
import requests
import statistics


def measure(name, function, trials=5):
    durations = []

    for _ in range(trials):
        start = time.perf_counter()
        function()
        durations.append(time.perf_counter() - start)

    print(f"\n{name}")
    print(f"Average: {statistics.mean(durations):.6f} s")
    print(f"Minimum: {min(durations):.6f} s")
    print(f"Maximum: {max(durations):.6f} s")


def check_ollama(url):
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    return response.json()


def main():
    print("=" * 45)
    print("ARC ROUTING PROFILER v0.1")
    print("=" * 45)

    measure("RAM monitoring", psutil.virtual_memory)

    measure(
        "CPU monitoring",
        lambda: psutil.cpu_percent(interval=0.1)
    )

    measure("Battery monitoring", psutil.sensors_battery)

    measure(
        "Ollama using localhost",
        lambda: check_ollama(
            "http://localhost:11434/api/ps"
        )
    )

    measure(
        "Ollama using IPv4",
        lambda: check_ollama(
            "http://127.0.0.1:11434/api/ps"
        )
    )


if __name__ == "__main__":
    main()
