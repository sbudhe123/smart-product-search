import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

# Mock agent before importing main to avoid loading full ML models in tests
with patch("agents.retail_agent.RetailAgent"):
    from main import app

client = TestClient(app)


def test_home_returns_html():
    response = client.get("/")
    assert response.status_code == 200


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "ok"
    assert "agent_loaded" in data


def test_greeting_response():
    response = client.get("/query?q=hello")
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "assistant" in data["answer"].lower() or "hi" in data["answer"].lower()


def test_thanks_response():
    response = client.get("/query?q=thank+you")
    assert response.status_code == 200
    data = response.json()
    assert "welcome" in data["answer"].lower()


def test_empty_query_still_responds():
    response = client.get("/query?q=")
    assert response.status_code == 200


def test_query_response_has_answer_field():
    with patch("main.agent") as mock_agent:
        mock_agent.run.return_value = {"answer": "Here are some snacks!", "source": "retail_data"}
        response = client.get("/query?q=snacks")
        assert response.status_code == 200
        assert "answer" in response.json()
