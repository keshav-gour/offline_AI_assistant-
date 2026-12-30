from arc_engine.semantic_cache.exact_cache import ExactCache


APPROVED_ANSWERS = {
    "What is RAM?": (
        "RAM stands for Random Access Memory. "
        "It temporarily stores data and instructions "
        "used by running programs."
    ),

    "What is ROM?": (
        "ROM stands for Read-Only Memory. "
        "It is non-volatile memory commonly used "
        "to store firmware and persistent instructions."
    ),

    "What is CPU?": (
        "CPU stands for Central Processing Unit. "
        "It executes instructions and performs "
        "arithmetic, logical and control operations."
    ),

    "What is machine learning?": (
        "Machine learning is a branch of artificial "
        "intelligence that enables systems to learn "
        "patterns from data and make predictions "
        "or decisions."
    ),

    "What is Python?": (
        "Python is a high-level, general-purpose "
        "programming language known for its readable "
        "syntax and extensive library ecosystem."
    )
}


def seed_cache(cache=None):

    if cache is None:
        cache = ExactCache()

    inserted = 0

    for question, answer in APPROVED_ANSWERS.items():

        existing = cache.lookup(
            question,
            track_hit=False
        )

        if existing is None:

            cache.store(
                question=question,
                answer=answer,
                model="manual_verified",
                approved=True,
                ttl=86400
            )

            inserted += 1

    return inserted


if __name__ == "__main__":

    count = seed_cache()

    print("ARC Approved Knowledge Seed")
    print(f"New entries inserted: {count}")
    print("Cache statistics:", ExactCache().stats())
