import requests
import json
import time


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

MODEL = "qwen3:1.7b"


def stream_response(question, model=MODEL):

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": True,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "temperature": 0.2,
            "num_ctx": 2048,
            "num_predict": 512
        }
    }

    start_time = time.perf_counter()

    first_token_time = None

    full_answer = ""

    final_data = {}

    print("\nARC: ", end="", flush=True)

    with requests.post(
        OLLAMA_URL,
        json=payload,
        stream=True,
        timeout=(10, 300)
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines():

            if not line:
                continue

            data = json.loads(line)

            if data.get("error"):
                raise RuntimeError(data["error"])

            token = data.get(
                "message", {}
            ).get("content", "")

            if token:

                if first_token_time is None:

                    first_token_time = (
                        time.perf_counter()
                        - start_time
                    )

                print(
                    token,
                    end="",
                    flush=True
                )

                full_answer += token

            if data.get("done", False):

                final_data = data

                break

    if not final_data:
        raise RuntimeError(
            "Response ended before completion."
        )

    wall_time = time.perf_counter() - start_time

    generation_time = (
        final_data.get("eval_duration", 0)
        / 1e9
    )

    generated_tokens = final_data.get(
        "eval_count", 0
    )

    speed = (
        generated_tokens / generation_time
        if generation_time > 0
        else 0
    )

    print("\n\n--- ARC Performance Report ---")

    print(f"Model: {model}")

    if first_token_time is not None:
        print(f"TTFT: {first_token_time:.4f} s")
    else:
        print("TTFT: No answer token received")

    print(f"Wall time: {wall_time:.4f} s")

    print(
        "Model load time:",
        round(
            final_data.get("load_duration", 0)
            / 1e9, 4
        ),
        "s"
    )

    print(
        "Prefill time:",
        round(
            final_data.get(
                "prompt_eval_duration", 0
            ) / 1e9, 4
        ),
        "s"
    )

    print(f"Generated tokens: {generated_tokens}")

    print(f"Generation speed: {speed:.2f} tokens/sec")

    print(
        "Done reason:",
        final_data.get("done_reason", "unknown")
    )

    return full_answer


def main():

    print("=" * 45)
    print("ARC - Adaptive Resource-aware Companion")
    print("Intelligence. Anywhere.")
    print("Streaming Engine v0.1")
    print("Type exit to quit.")
    print("=" * 45)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("ARC: Goodbye!")
            break

        if not question:
            continue

        try:

            stream_response(question)

        except (
            requests.RequestException,
            RuntimeError,
            ValueError
        ) as error:

            print(f"\nARC Error: {error}")


if __name__ == "__main__":

    main()
