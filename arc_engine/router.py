import re

from arc_engine.device_monitor import get_device_status

NANO = "qwen3:0.6b"
CORE = "qwen3:1.7b"


def detect_intent(question):

    text = question.lower()

    coding_keywords = [
        "python", "javascript", "programming",
        "function", "algorithm", "debug",
        "write code", "source code"
    ]

    if (
        re.search(r"[\u0900-\u097f]", question)
        or any(word in text for word in [
            "hindi", "hinglish", "samjhao"
        ])
    ):
        return "multilingual"

    if any(word in text for word in coding_keywords):
        return "coding"

    if len(question.split()) > 25:
        return "complex"

    return "general"


def select_model(question):

    intent = detect_intent(question)

    if intent == "multilingual":
        return {
            "model": None,
            "intent": intent,
            "reason": "Reliable multilingual model not yet validated."
        }

    status = get_device_status()

    resources = status["resources"]
    loaded = status["loaded_models"]
    available_ram = resources["available_ram_gb"]

    if loaded is None:
        return {
            "model": None,
            "intent": intent,
            "reason": "Cannot retrieve Ollama status."
        }

    if intent in ["coding", "complex"]:
        model = CORE
        reason = "Higher capability candidate."

    elif CORE in loaded:
        model = CORE
        reason = "Core is already loaded. Avoid model switching."

    elif NANO in loaded:
        model = NANO
        reason = "Nano is already loaded."

    elif available_ram < 3:
        model = NANO
        reason = "Low available system RAM."

    else:
        model = NANO
        reason = "Lightweight general question."

    return {
        "model": model,
        "intent": intent,
        "reason": reason
    }


if __name__ == "__main__":
    question = input("You: ")
    print(select_model(question))
