import requests
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)


def call_llm(prompt: str) -> str:

    if not config.openrouter_api_key:
        logger.warning("OPENROUTER_API_KEY not set")
        return "LLM Error: API key not set"

    headers = {
        "Authorization": f"Bearer {config.openrouter_api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Smart Product Search"
    }

    payload = {
        "model": config.llm_model,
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
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=config.llm_timeout
        )
        logger.info("LLM response status: %s", response.status_code)
        data = response.json()
        return data["choices"][0]["message"]["content"]

    except Exception as e:
        logger.error("LLM call failed: %s", e)
        return f"LLM Exception: {str(e)}"
