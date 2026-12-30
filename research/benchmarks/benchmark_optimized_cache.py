import time
import statistics
import tempfile
import random
import csv

from pathlib import Path
from datetime import datetime

from arc_engine.semantic_cache.exact_cache import ExactCache


TRIALS = 100

QUESTION = "What is RAM?"

ANSWER = "RAM stands for Random Access Memory."


def main():

    print("=" * 50)
    print("ARC OPTIMIZED CACHE BENCHMARK")
    print("=" * 50)

    results = []

    with tempfile.TemporaryDirectory() as directory:

        cache = ExactCache(
            Path(directory) / "benchmark.db"
        )

        cache.store(
            QUESTION,
            ANSWER,
            "manual_verified",
            approved=True
        )

        modes = {
            "tracked": True,
            "untracked": False
        }

        # Warm-up measurements

        for _ in range(5):

            for track in modes.values():

                cache.lookup(
                    QUESTION,
                    track_hit=track
                )

        rng = random.Random(42)

        # Interleave both methods to reduce order bias.

        for trial in range(1, TRIALS + 1):

            order = list(modes.items())
            rng.shuffle(order)

            for name, track in order:

                start = time.perf_counter()

                result = cache.lookup(
                    QUESTION,
                    track_hit=track
                )

                elapsed = (
                    time.perf_counter() - start
                ) * 1000

                assert result is not None
                assert result["answer"] == ANSWER

                results.append({
                    "mode": name,
                    "trial": trial,
                    "latency_ms": elapsed
                })

    averages = {}

    for name in modes:

        values = [
            row["latency_ms"]
            for row in results
            if row["mode"] == name
        ]

        averages[name] = statistics.mean(values)

        print(f"\nMode: {name}")
        print(f"Trials: {len(values)}")
        print(f"Average: {averages[name]:.6f} ms")
        print(f"Median: {statistics.median(values):.6f} ms")
        print(f"Minimum: {min(values):.6f} ms")
        print(f"Maximum: {max(values):.6f} ms")

    before = averages["tracked"]
    after = averages["untracked"]

    speedup = before / after

    reduction = (1 - after / before) * 100

    print("\n--- Optimization Report ---")
    print(f"Speedup: {speedup:.2f}x")
    print(f"Latency reduction: {reduction:.2f}%")

    output = Path("research/results")

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    path = output / (
        f"cache_benchmark_{timestamp}.csv"
    )

    with path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "mode",
                "trial",
                "latency_ms"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {path}")


if __name__ == "__main__":
    main()
