import time
import statistics

from arc_engine.device_monitor import (
    get_system_resources,
    get_loaded_models,
    get_device_status
)


def benchmark(name, function, trials=10):

    durations = []

    for _ in range(trials):

        start = time.perf_counter()

        function()

        durations.append(
            time.perf_counter() - start
        )

    print(f"\n{name}")
    print(f"Average: {statistics.mean(durations):.6f} s")
    print(f"Median: {statistics.median(durations):.6f} s")
    print(f"Minimum: {min(durations):.6f} s")
    print(f"Maximum: {max(durations):.6f} s")


def main():

    print("=" * 50)
    print("ARC OPTIMIZED MONITOR BENCHMARK")
    print("=" * 50)

    benchmark(
        "Fresh resource snapshot",
        lambda: get_system_resources(force_refresh=True)
    )

    benchmark(
        "Cached resource snapshot",
        get_system_resources
    )

    benchmark(
        "Model residency check",
        get_loaded_models
    )

    benchmark(
        "Complete device status",
        get_device_status
    )


if __name__ == "__main__":
    main()
