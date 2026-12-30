import time

from arc_engine.semantic_cache.exact_cache import ExactCache


cache = ExactCache()

question = "What is RAM?"

answer = (
    "RAM stands for Random Access Memory. "
    "It temporarily stores data and instructions "
    "used by running programs."
)

if cache.stats()["active_entries"] == 0:

    cache.store(
        question=question,
        answer=answer,
        model="manual_verified",
        approved=True
    )

print("=" * 50)
print("ARC EXACT CACHE ENGINE v0.1")
print("Intelligence. Anywhere.")
print("=" * 50)

while True:

    question = input("\nYou: ").strip()

    if question.lower() == "exit":
        print("ARC: Goodbye!")
        break

    start = time.perf_counter()

    result = cache.lookup(question)

    elapsed = time.perf_counter() - start

    if result:

        print("\nARC:", result["answer"])

        print("\n--- ARC Cache Report ---")
        print("Status: CACHE HIT")
        print("LLM used: No")
        print("Source:", result["model"])
        print("Hit count:", result["hit_count"])

    else:

        print("\n--- ARC Cache Report ---")
        print("Status: CACHE MISS")

    print(f"Lookup latency: {elapsed:.6f} s")

    print("Cache statistics:", cache.stats())
