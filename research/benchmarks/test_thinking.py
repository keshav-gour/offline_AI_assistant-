import requests
import json

URL = "http://localhost:11434/api/chat"

payload = {
    "model": "qwen3:4b",
    "messages": [
        {
            "role": "user",
            "content": "What is 25 multiplied by 89? Give only the answer."
        }
    ],
    "think": False,
    "stream": False,
    "keep_alive": "10m",
    "options": {
        "temperature": 0,
        "num_ctx": 2048,
        "num_predict": 512
    }
}

response = requests.post(
    URL,
    json=payload,
    timeout=300
)

response.raise_for_status()

data = response.json()

print(json.dumps(data, indent=4, ensure_ascii=False))