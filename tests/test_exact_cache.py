from unittest.mock import patch

import pytest

from arc_engine.semantic_cache.exact_cache import ExactCache


@pytest.fixture
def cache(tmp_path):
    return ExactCache(tmp_path / "test_cache.db")


def test_fingerprint_consistency():
    assert ExactCache.fingerprint("What is RAM?") == (
        ExactCache.fingerprint("What is RAM?")
    )


def test_fingerprint_difference():
    assert ExactCache.fingerprint("What is RAM?") != (
        ExactCache.fingerprint("What is ROM?")
    )


def test_fingerprint_length():
    assert len(ExactCache.fingerprint("Hello")) == 64


def test_approved_storage(cache):
    assert cache.store(
        "What is RAM?",
        "Random Access Memory",
        "manual_verified",
        approved=True
    ) is True


def test_unapproved_storage(cache):
    assert cache.store(
        "Question",
        "Answer",
        "test_model"
    ) is False

    assert cache.lookup("Question") is None


def test_cache_hit(cache):
    cache.store(
        "What is RAM?",
        "Random Access Memory",
        "manual_verified",
        approved=True
    )

    result = cache.lookup("What is RAM?")

    assert result["answer"] == "Random Access Memory"
    assert result["model"] == "manual_verified"


def test_cache_miss(cache):
    assert cache.lookup("Unknown question") is None


def test_paraphrase_miss(cache):
    cache.store(
        "What is RAM?",
        "Random Access Memory",
        "manual_verified",
        approved=True
    )

    assert cache.lookup("Define RAM") is None


def test_hit_counter(cache):
    cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    assert cache.lookup("Question")["hit_count"] == 1
    assert cache.lookup("Question")["hit_count"] == 2


def test_persistence(tmp_path):
    path = tmp_path / "persistent.db"

    first = ExactCache(path)

    first.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    second = ExactCache(path)

    assert second.lookup("Question")["answer"] == "Answer"


def test_expiration(cache):
    with patch(
        "arc_engine.semantic_cache.exact_cache.time.time",
        return_value=1000
    ):
        cache.store(
            "Question",
            "Answer",
            "test_model",
            approved=True,
            ttl=10
        )

    with patch(
        "arc_engine.semantic_cache.exact_cache.time.time",
        return_value=1011
    ):
        assert cache.lookup("Question") is None


def test_invalid_ttl(cache):
    assert cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True,
        ttl=0
    ) is False


def test_empty_question(cache):
    assert cache.store(
        "",
        "Answer",
        "test_model",
        approved=True
    ) is False


def test_empty_answer(cache):
    assert cache.store(
        "Question",
        "",
        "test_model",
        approved=True
    ) is False


def test_clear_cache(cache):
    cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    cache.clear()

    assert cache.lookup("Question") is None
    assert cache.stats()["active_entries"] == 0


def test_cache_statistics(cache):
    cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    cache.lookup("Question")

    stats = cache.stats()

    assert stats["active_entries"] == 1
    assert stats["active_entry_hits"] == 1


def test_untracked_lookup(cache):

    cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    result = cache.lookup(
        "Question",
        track_hit=False
    )

    assert result["answer"] == "Answer"
    assert result["hit_tracked"] is False
    assert result["hit_count"] == 0
    assert cache.stats()["active_entry_hits"] == 0


def test_tracked_lookup(cache):

    cache.store(
        "Question",
        "Answer",
        "test_model",
        approved=True
    )

    result = cache.lookup(
        "Question",
        track_hit=True
    )

    assert result["hit_tracked"] is True
    assert result["hit_count"] == 1


def test_untracked_expired_entry(cache):

    with patch(
        "arc_engine.semantic_cache.exact_cache.time.time",
        return_value=1000
    ):

        cache.store(
            "Question",
            "Answer",
            "test_model",
            approved=True,
            ttl=10
        )

    with patch(
        "arc_engine.semantic_cache.exact_cache.time.time",
        return_value=1011
    ):

        assert cache.lookup(
            "Question",
            track_hit=False
        ) is None

