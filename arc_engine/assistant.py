import time
import requests

from arc_engine.offline_tools.calculator import calculate
from arc_engine.router import select_model
from arc_engine.streaming_client import stream_response
from arc_engine.semantic_cache.cache_service import CacheService
from arc_engine.semantic_cache.seed_cache import seed_cache


cache_service = CacheService()
seed_cache(cache_service.cache)


def process_question(question):

    start = time.perf_counter()

    # Stage 1: Deterministic offline tools

    calculation = calculate(question)

    if calculation is not None:

        elapsed = time.perf_counter() - start

        print("\nARC:", calculation["answer"])

        print("\n--- ARC Execution Report ---")
        print("Execution path: Offline Calculator")
        print("LLM used: No")
        print(f"Response time: {elapsed:.6f} s")

        return

    # Stage 2: Approved exact-match cache

    cached = cache_service.retrieve(question)

    if cached is not None:

        elapsed = time.perf_counter() - start

        print("\nARC:", cached["answer"])

        print("\n--- ARC Execution Report ---")
        print("Execution path: Exact Cache")
        print("Cache status: HIT")
        print("LLM used: No")
        print("Source:", cached["model"])

        print(
            f"Cache retrieval time: "
            f"{cached['latency_seconds']:.6f} s"
        )

        print(f"End-to-end time: {elapsed:.6f} s")

        print(
            "Session cache statistics:",
            cache_service.stats()
        )

        return

    # Stage 3: Adaptive model selection

    routing_start = time.perf_counter()

    decision = select_model(question)

    routing_time = time.perf_counter() - routing_start

    print("\n--- ARC Routing Decision ---")

    print("Intent:", decision["intent"])
    print("Selected model:", decision["model"])
    print("Reason:", decision["reason"])
    print(f"Routing time: {routing_time:.6f} s")

    if decision["model"] is None:

        print("\nARC:", decision["reason"])

        total_time = time.perf_counter() - start

        print(f"End-to-end time: {total_time:.6f} s")

        return

    # Stage 4: Stream the selected model

    stream_response(
        question,
        model=decision["model"]
    )

    total_time = time.perf_counter() - start

    print(f"End-to-end time: {total_time:.6f} s")


def main():

    print("=" * 50)
    print("ARC - Adaptive Resource-aware Companion")
    print("Adaptive Intelligence Engine v0.3")
    print("Intelligence. Anywhere.")
    print("Type exit to quit.")
    print("=" * 50)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("ARC: Goodbye!")
            break

        if not question:
            continue

        try:

            process_question(question)

        except (
            requests.RequestException,
            RuntimeError,
            ValueError
        ) as error:

            print("\nARC Error:", error)


if __name__ == "__main__":

    main()