import pytest

from arc_engine.semantic_cache.exact_cache import ExactCache
from arc_engine.semantic_cache.cache_service import CacheService
from arc_engine.semantic_cache.seed_cache import seed_cache


@pytest.fixture
def service(tmp_path):

    cache = ExactCache(tmp_path / "integration.db")

    seed_cache(cache)

    return CacheService(cache)


def test_approved_cache_hit(service):

    result = service.retrieve("What is RAM?")

    assert result is not None
    assert result["path"] == "exact_cache"


def test_unknown_question(service):

    assert service.retrieve("What is GPU?") is None


def test_paraphrase_rejected(service):

    assert service.retrieve("Define RAM") is None


def test_language_change_rejected(service):

    assert service.retrieve(
        "What is RAM? Explain in Hindi."
    ) is None


def test_session_hit_counter(service):

    service.retrieve("What is RAM?")
    service.retrieve("What is RAM?")

    assert service.stats()["session_hits"] == 2


def test_no_persistent_counter_write(service):

    before = service.cache.stats()["active_entry_hits"]

    service.retrieve("What is RAM?")

    after = service.cache.stats()["active_entry_hits"]

    assert before == after


def test_seed_idempotency(service):

    assert seed_cache(service.cache) == 0


def test_modified_answer_rejected(service):

    service.cache.store(
        "What is RAM?",
        "Incorrect answer",
        "manual_verified",
        approved=True
    )

    assert service.retrieve("What is RAM?") is None


def test_unapproved_source_rejected(service):

    service.cache.store(
        "What is RAM?",
        "Random Access Memory",
        "unknown_model",
        approved=True
    )

    assert service.retrieve("What is RAM?") is None


def test_missing_approved_entry(service):

    service.cache.clear()

    assert service.retrieve("What is RAM?") is None
    assert service.stats()["session_misses"] == 1

