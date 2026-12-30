import time
import sqlite3

from arc_engine.semantic_cache.exact_cache import ExactCache
from arc_engine.semantic_cache.seed_cache import APPROVED_ANSWERS


class CacheService:

    def __init__(self, cache=None):

        self.cache = (
            cache if cache is not None else ExactCache()
        )

        self.hits = 0
        self.misses = 0
        self.skipped = 0
        self.errors = 0


    def retrieve(self, question):

        start = time.perf_counter()

        question = question.strip()

        # Only approved standalone questions are eligible.

        if question not in APPROVED_ANSWERS:

            self.skipped += 1

            return None

        try:

            result = self.cache.lookup(
                question,
                track_hit=False
            )

        except sqlite3.Error:

            self.errors += 1

            return None

        if result is None:

            self.misses += 1

            return None

        # Verify against the curated answer and source.

        if (
            result["model"] != "manual_verified"
            or result["answer"] != APPROVED_ANSWERS[question]
        ):

            self.skipped += 1

            return None

        self.hits += 1

        result["latency_seconds"] = (
            time.perf_counter() - start
        )

        result["path"] = "exact_cache"

        return result


    def stats(self):

        total = self.hits + self.misses

        return {
            "session_hits": self.hits,
            "session_misses": self.misses,
            "session_skipped": self.skipped,
            "session_errors": self.errors,
            "hit_rate": (
                self.hits / total * 100
                if total else 0
            )
        }
