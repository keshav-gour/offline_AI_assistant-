import sqlite3
import statistics
import tempfile
import time

from pathlib import Path
from contextlib import closing

from arc_engine.semantic_cache.exact_cache import ExactCache


TRIALS = 30


def measure(function):

    durations = []

    for _ in range(TRIALS):

        start = time.perf_counter()

        function()

        durations.append(
            (time.perf_counter() - start) * 1000
        )

    return durations


def report(name, durations):

    print(f"\n{name}")
    print(f"Average: {statistics.mean(durations):.6f} ms")
    print(f"Median: {statistics.median(durations):.6f} ms")
    print(f"Minimum: {min(durations):.6f} ms")
    print(f"Maximum: {max(durations):.6f} ms")


def main():

    print("=" * 50)
    print("ARC SQLITE CACHE PROFILER")
    print("=" * 50)

    with tempfile.TemporaryDirectory() as directory:

        path = Path(directory) / "benchmark.db"

        cache = ExactCache(path)

        question = "What is RAM?"

        cache.store(
            question,
            "Random Access Memory",
            "manual_verified",
            approved=True
        )

        key = cache.fingerprint(question)

        report(
            "Complete cache hit",
            measure(lambda: cache.lookup(question))
        )

        report(
            "Complete cache miss",
            measure(lambda: cache.lookup("Unknown"))
        )

        with closing(sqlite3.connect(path)) as conn:

            def read_only():

                conn.execute(
                    "SELECT answer FROM answer_cache "
                    "WHERE cache_key = ?",
                    (key,)
                ).fetchone()


            def update_and_commit():

                conn.execute(
                    "UPDATE answer_cache "
                    "SET hit_count = hit_count + 1 "
                    "WHERE cache_key = ?",
                    (key,)
                )

                conn.commit()


            report(
                "Read only - persistent connection",
                measure(read_only)
            )

            report(
                "Update and commit",
                measure(update_and_commit)
            )


if __name__ == "__main__":
    main()
