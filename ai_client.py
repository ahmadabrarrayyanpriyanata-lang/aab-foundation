
import os
import requests

# Konfigurasi AI Server
API_URL = os.getenv(
    "AAB_AI_API_URL",
    "http://127.0.0.1:8080/v1/chat/completions"
)

MODEL_NAME = os.getenv(
    "AAB_AI_MODEL",
    "ggml-org/Qwen3-1.7B-GGUF:Q4_K_M"
)


def ask_ai(prompt):
    payload = {
        "model": MODEL_NAME,

        # Nonaktifkan Thinking Mode Qwen3
        "chat_template_kwargs": {
            "enable_thinking": False
        },

        "messages": [
            {
                "role": "system",
                "content": (
                    "Kamu adalah AI Agent di AAB Foundation. "
                    "Jawab selalu dalam bahasa Indonesia. "
                    "Ikuti peran dan instruksi yang diberikan "
                    "dalam prompt. "
                    "Jangan tampilkan proses berpikir internal. "
                    "Jangan mengarang data atau fakta. "
                    "Jika informasi tidak tersedia, nyatakan "
                    "sebagai asumsi. "
                    "Berikan hasil akhir yang terstruktur, "
                    "jelas, dan lengkap."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        "temperature": 0.5,
        "max_tokens": 700
    }

    try:
        response = requests.post(
            API_URL,
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        data = response.json()
        message = data["choices"][0]["message"]

        answer = message.get("content") or ""

        if not answer.strip():
            return "AI Error: Model tidak menghasilkan jawaban akhir."

        return answer.strip()

    except requests.RequestException as error:
        return f"API Error: {error}"

    except (KeyError, IndexError, ValueError) as error:
        return f"Response Error: {error}"

