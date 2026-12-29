import time
import requests

from arc_engine.offline_tools.calculator import calculate

from arc_engine.router import select_model

from arc_engine.streaming_client import stream_response


def process_question(question):

    start = time.perf_counter()

    # Step 1: Check deterministic tools

    calculation = calculate(question)

    if calculation is not None:

        elapsed = time.perf_counter() - start

        print("\nARC:", calculation["answer"])

        print("\n--- ARC Execution Report ---")
        print("Execution path: Offline Calculator")
        print("LLM used: No")
        print(f"Response time: {elapsed:.6f} s")

        return

    # Step 2: Adaptive model selection

    decision = select_model(question)

    routing_time = time.perf_counter() - start

    print("\n--- ARC Routing Decision ---")

    print("Intent:", decision["intent"])
    print("Selected model:", decision["model"])
    print("Reason:", decision["reason"])
    print(f"Routing time: {routing_time:.4f} s")

    if decision["model"] is None:

        print("\nARC:", decision["reason"])

        return

    # Step 3: Stream the selected model

    stream_response(
        question,
        model=decision["model"]
    )

    total_time = time.perf_counter() - start

    print(
        f"End-to-end time: {total_time:.4f} s"
    )


def main():

    print("=" * 50)
    print("ARC - Adaptive Resource-aware Companion")
    print("Adaptive Intelligence Engine v0.1")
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