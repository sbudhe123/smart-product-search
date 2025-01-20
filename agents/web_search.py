import requests
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)


def web_search(query: str) -> str:

    if not config.serp_api_key:
        logger.warning("SERP_API_KEY not set")
        return "No SERP API key configured."

    params = {
        "engine": "google",
        "q": query,
        "api_key": config.serp_api_key,
        "num": config.serp_results
    }

    try:
        r = requests.get("https://serpapi.com/search", params=params, timeout=30)
        data = r.json()

        snippets = [
            result.get("snippet", "")
            for result in data.get("organic_results", [])
        ]

        logger.info("Web search returned %d results", len(snippets))
        return "\n".join(snippets[:config.serp_results])

    except Exception as e:
        logger.error("Web search failed: %s", e)
        return f"Search error: {str(e)}"
