import re


GREETINGS = {"hi", "hello", "hey", "howdy", "hiya"}
FAREWELLS = {"bye", "goodbye", "cya", "later"}


def normalize(text: str) -> str:
    """Lowercase and strip extra whitespace."""
    return re.sub(r"\s+", " ", text.strip().lower())


def is_greeting(text: str) -> bool:
    words = set(normalize(text).split())
    return bool(words & GREETINGS)


def is_farewell(text: str) -> bool:
    words = set(normalize(text).split())
    return bool(words & FAREWELLS)


def is_thanks(text: str) -> bool:
    return "thank" in normalize(text)


def truncate(text: str, max_chars: int = 2000) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "…"
