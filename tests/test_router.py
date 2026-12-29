from unittest.mock import patch

from arc_engine.router import detect_intent, select_model


def test_coding_intent():
    assert detect_intent(
        "Write a Python function"
    ) == "coding"


def test_general_intent():
    assert detect_intent(
        "What is RAM?"
    ) == "general"


def test_hindi_intent():
    assert detect_intent(
        "Explain AI in Hindi"
    ) == "multilingual"


@patch("arc_engine.router.get_device_status")
def test_resident_core(mock_status):

    mock_status.return_value = {
        "resources": {"available_ram_gb": 5},
        "loaded_models": ["qwen3:1.7b"]
    }

    result = select_model("What is RAM?")

    assert result["model"] == "qwen3:1.7b"


@patch("arc_engine.router.get_device_status")
def test_nano_selection(mock_status):

    mock_status.return_value = {
        "resources": {"available_ram_gb": 5},
        "loaded_models": []
    }

    result = select_model("What is RAM?")

    assert result["model"] == "qwen3:0.6b"


@patch("arc_engine.router.get_device_status")
def test_coding_model(mock_status):

    mock_status.return_value = {
        "resources": {"available_ram_gb": 5},
        "loaded_models": []
    }

    result = select_model("Write a Python function")

    assert result["model"] == "qwen3:1.7b"


@patch("arc_engine.router.get_device_status")
def test_multilingual_early_return(mock_status):

    result = select_model("Explain AI in Hindi")

    assert result["model"] is None

    mock_status.assert_not_called()


@patch("arc_engine.router.get_device_status")
def test_ollama_unavailable(mock_status):

    mock_status.return_value = {
        "resources": {"available_ram_gb": 5},
        "loaded_models": None
    }

    result = select_model("What is RAM?")

    assert result["model"] is None
