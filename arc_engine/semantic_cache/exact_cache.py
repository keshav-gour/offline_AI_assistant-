import hashlib
import sqlite3
import time

from pathlib import Path
from contextlib import closing


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "arc_cache.db"

CACHE_VERSION = "v0.1"
DEFAULT_TTL = 86400


class ExactCache:

    def __init__(self, db_path=DB_PATH):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()


    def initialize(self):

        with closing(sqlite3.connect(self.db_path)) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS answer_cache (
                    cache_key TEXT PRIMARY KEY,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    model TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL NOT NULL,
                    hit_count INTEGER NOT NULL DEFAULT 0
                )
            """)

            conn.commit()


    @staticmethod
    def fingerprint(question):

        text = CACHE_VERSION + ":" + question.strip()

        return hashlib.sha256(
            text.encode("utf-8")
        ).hexdigest()


    def store(
        self,
        question,
        answer,
        model,
        approved=False,
        ttl=DEFAULT_TTL
    ):

        if not approved:
            return False

        if not question.strip() or not answer.strip():
            return False

        if ttl <= 0:
            return False

        key = self.fingerprint(question)
        now = time.time()

        with closing(sqlite3.connect(self.db_path)) as conn:

            conn.execute("""
                INSERT OR REPLACE INTO answer_cache
                (
                    cache_key,
                    question,
                    answer,
                    model,
                    created_at,
                    expires_at,
                    hit_count
                )
                VALUES (?, ?, ?, ?, ?, ?, 0)
            """, (
                key,
                question,
                answer,
                model,
                now,
                now + ttl
            ))

            conn.commit()

        return True


    def lookup(self, question, track_hit=True):

        key = self.fingerprint(question)

        with closing(sqlite3.connect(self.db_path)) as conn:

            row = conn.execute("""
                SELECT answer, model, expires_at, hit_count
                FROM answer_cache
                WHERE cache_key = ?
            """, (key,)).fetchone()

            if row is None:
                return None

            answer, model, expires_at, hits = row

            if time.time() >= expires_at:

                conn.execute("""
                    DELETE FROM answer_cache
                    WHERE cache_key = ?
                """, (key,))

                conn.commit()

                return None

            if track_hit:

                conn.execute("""
                    UPDATE answer_cache
                    SET hit_count = hit_count + 1
                    WHERE cache_key = ?
                """, (key,))

                conn.commit()

                hits += 1

            return {
                "answer": answer,
                "model": model,
                "hit_count": hits,
                "hit_tracked": track_hit
            }



    def stats(self):

        with closing(sqlite3.connect(self.db_path)) as conn:

            entries, hits = conn.execute("""
                SELECT COUNT(*),
                       COALESCE(SUM(hit_count), 0)
                FROM answer_cache
                WHERE expires_at > ?
            """, (time.time(),)).fetchone()

        return {
            "active_entries": entries,
            "active_entry_hits": hits
        }


    def clear(self):

        with closing(sqlite3.connect(self.db_path)) as conn:

            conn.execute("DELETE FROM answer_cache")
            conn.commit()
