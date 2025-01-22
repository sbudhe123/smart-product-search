import pytest
from utils.text import normalize, is_greeting, is_thanks, is_farewell, truncate


def test_normalize_strips_and_lowercases():
    assert normalize("  Hello World  ") == "hello world"
    assert normalize("MULTIPLE   SPACES") == "multiple spaces"


def test_is_greeting():
    assert is_greeting("hi") is True
    assert is_greeting("Hello there") is True
    assert is_greeting("hey how are you") is True
    assert is_greeting("what snacks do you have") is False


def test_is_thanks():
    assert is_thanks("thank you") is True
    assert is_thanks("thanks a lot") is True
    assert is_thanks("no thanks needed") is True
    assert is_thanks("show me pasta") is False


def test_is_farewell():
    assert is_farewell("bye") is True
    assert is_farewell("goodbye") is True
    assert is_farewell("hello") is False


def test_truncate():
    short = "hello"
    assert truncate(short, 100) == short

    long_text = "word " * 1000
    result = truncate(long_text, 50)
    assert len(result) <= 51  # +1 for ellipsis char
    assert result.endswith("…")
