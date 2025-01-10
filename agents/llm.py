import requests
import os

API_KEY = os.getenv("OPENROUTER_API_KEY")


def call_llm(prompt):

    if not API_KEY:
        return "LLM Error: API key not set"

    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Smart Product Search"
    }

    payload = {
        "model": "openai/gpt-oss-120b:free",
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a professional retail assistant.\n\n"
                    "Rules:\n"
                    "- Do NOT use markdown tables.\n"
                    "- Use short sections with emojis.\n"
                    "- Use bullet points.\n"
                    "- Keep answers concise.\n"
                    "- Always list products as bullets.\n"
                    "- Avoid long paragraphs.\n"
                    "- Be friendly but professional."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=60
        )

        print("LLM STATUS:", response.status_code)

        data = response.json()
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        return f"LLM Exception: {str(e)}"
