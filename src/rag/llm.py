
import requests

MODEL_NAME = "qwen2.5:3b"
OLLAMA_URL = "http://localhost:11434/api/chat"


def generate_answer(prompt):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must be a non-empty string.")

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "stream": False,
        "options": {"temperature": 0.1}
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    answer = response.json()["message"]["content"]

    return answer


if __name__ == "__main__":
    test_prompt = "Explain revenue in simple words in 2 sentences."
    answer = generate_answer(test_prompt)

    print("\nLLM Answer:")
    print(answer)


