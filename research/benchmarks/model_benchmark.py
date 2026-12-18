import requests
import pandas as pd
import time

from pathlib import Path
from datetime import datetime


# ==============================
# 1. Benchmark Configuration
# ==============================

OLLAMA_URL = "http://localhost:11434/api/chat"

MODELS = [
    "qwen3:0.6b",
    "qwen3:1.7b",
    "qwen3:4b"
]

QUESTIONS = [
    "Explain machine learning in 100 words.",
    "What is 25 multiplied by 89?",
    "Write a Python function to check if a number is prime.",
    "Explain the difference between RAM and ROM.",
    "Artificial Intelligence kya hai? Hindi mein samjhao."
]

TRIALS = 3

results = []


# ==============================
# 2. Unload Model
# ==============================

def unload_model(model):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "messages": [],
            "keep_alive": 0,
            "stream": False
        },
        timeout=120
    )

    response.raise_for_status()


# ==============================
# 3. Benchmark Function
# ==============================

def benchmark_model(model, question, trial):

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": question
            }
        ],
        "stream": False,
        "think": False,
        "keep_alive": "10m",
        "options": {
            "temperature": 0.2,
            "seed": 42,
            "num_ctx": 2048,
            "num_predict": 256
        }
    }

    start_time = time.perf_counter()

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=300
    )

    response.raise_for_status()

    end_time = time.perf_counter()

    data = response.json()

    total_time = data.get("total_duration", 0) / 1e9

    load_time = data.get("load_duration", 0) / 1e9

    prefill_time = data.get("prompt_eval_duration", 0) / 1e9

    generation_time = data.get("eval_duration", 0) / 1e9

    generated_tokens = data.get("eval_count", 0)

    tokens_per_second = (
        generated_tokens / generation_time
        if generation_time > 0
        else 0
    )

    return {
        "timestamp": datetime.now().isoformat(),
        "model": model,
        "question": question,
        "trial": trial,
        "start_type": "cold" if trial == 1 else "warm",
        "wall_time_seconds": round(end_time - start_time, 4),
        "total_time_seconds": round(total_time, 4),
        "load_time_seconds": round(load_time, 4),
        "prefill_time_seconds": round(prefill_time, 4),
        "prompt_tokens": data.get("prompt_eval_count", 0),
        "generated_tokens": generated_tokens,
        "generation_time_seconds": round(generation_time, 4),
        "tokens_per_second": round(tokens_per_second, 4),
        "done_reason": data.get("done_reason", ""),
        "answer": data["message"]["content"],
        "thinking": data["message"].get("thinking", ""),
        "status": "success"
    }


# ==============================
# 4. Save Results
# ==============================

def save_results(output_file):

    pd.DataFrame(results).to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )


# ==============================
# 5. Main Benchmark Engine
# ==============================

def main():

    print("=" * 55)
    print("ARC BENCHMARK ENGINE v0.1")
    print("=" * 55)

    output_dir = Path(__file__).resolve().parents[1] / "results"

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_file = output_dir / f"benchmark_{timestamp}.csv"

    total_tests = len(MODELS) * len(QUESTIONS) * TRIALS

    completed = 0

    for model in MODELS:

        print(f"\nTesting model: {model}")

        for question in QUESTIONS:

            for trial in range(1, TRIALS + 1):

                completed += 1

                start_type = "cold" if trial == 1 else "warm"

                print("\n" + "-" * 55)

                print(f"Progress: {completed}/{total_tests}")
                print(f"Model: {model}")
                print(f"Question: {question}")
                print(f"Trial: {trial}/{TRIALS}")
                print(f"Start type: {start_type}")

                try:

                    if trial == 1:
                        unload_model(model)

                    result = benchmark_model(
                        model,
                        question,
                        trial
                    )

                    results.append(result)

                    print(
                        f"Total time: "
                        f"{result['total_time_seconds']} s"
                    )

                    print(
                        f"Load time: "
                        f"{result['load_time_seconds']} s"
                    )

                    print(
                        f"Generation speed: "
                        f"{result['tokens_per_second']} tokens/sec"
                    )

                except requests.RequestException as error:

                    print(f"Error: {error}")

                    results.append({
                        "model": model,
                        "question": question,
                        "trial": trial,
                        "start_type": start_type,
                        "status": "failed",
                        "error": str(error)
                    })

                save_results(output_file)

        unload_model(model)

    print("\n" + "=" * 55)
    print("BENCHMARK COMPLETED")
    print("=" * 55)

    print(f"Results saved to: {output_file}")


if __name__ == "__main__":
    main()