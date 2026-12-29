import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"

MODEL = "qwen3:1.7b"

question = input("You: ")

payload = {
    "model": MODEL,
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
        "num_ctx": 2048,
        "num_predict": 256
    }
}

response = requests.post(
    OLLAMA_URL,
    json=payload,
    timeout=180
)

response.raise_for_status()

result = response.json()

answer = result["message"]["content"]

print("\nARC:", answer)

print("\n--- ARC Performance Report ---")

total_time = result.get("total_duration", 0) / 1e9

load_time = result.get("load_duration", 0) / 1e9

prompt_tokens = result.get("prompt_eval_count", 0)

generated_tokens = result.get("eval_count", 0)

generation_time = result.get("eval_duration", 0) / 1e9

tokens_per_second = (
    generated_tokens / generation_time
    if generation_time > 0
    else 0
)

print(f"Model: {MODEL}")
print(f"Total time: {total_time:.2f} seconds")
print(f"Model load time: {load_time:.2f} seconds")
print(f"Input tokens: {prompt_tokens}")
print(f"Generated tokens: {generated_tokens}")
print(f"Generation time: {generation_time:.2f} seconds")
print(f"Generation speed: {tokens_per_second:.2f} tokens/sec")
