import pytest
import numpy as np
import pandas as pd
from unittest.mock import patch, MagicMock


def make_mock_agent():
    """Build a lightweight RetailAgent with mocked ML components."""
    with patch("agents.retail_agent.pd.read_csv") as mock_csv, \
         patch("agents.retail_agent.SentenceTransformer") as mock_st, \
         patch("agents.retail_agent.faiss") as mock_faiss:

        # Minimal product dataframe
        df = pd.DataFrame({
            "product_id": [1, 2, 3],
            "product_name": ["Organic Banana", "Greek Yogurt", "Almond Milk"],
            "aisle_id": [24, 120, 91],
            "aisle": ["fresh fruits", "yogurt", "soy lactosefree"],
            "department_id": [4, 16, 7],
            "department": ["produce", "dairy eggs", "beverages"],
            "order_count": [500, 300, 200],
            "embed_text": ["Organic Banana | aisle: fresh fruits | department: produce",
                           "Greek Yogurt | aisle: yogurt | department: dairy eggs",
                           "Almond Milk | aisle: soy lactosefree | department: beverages"]
        })
        mock_csv.return_value = df

        mock_model = MagicMock()
        mock_model.encode.return_value = np.random.rand(3, 384).astype(np.float32)
        mock_st.return_value = mock_model

        mock_index = MagicMock()
        mock_index.search.return_value = (
            np.array([[0.1, 0.2, 0.3]]),
            np.array([[0, 1, 2]])
        )
        mock_faiss.IndexFlatL2.return_value = mock_index

        from agents.retail_agent import RetailAgent
        agent = RetailAgent()
        agent.df = df
        agent.index = mock_index
        return agent


def test_agent_run_returns_dict():
    agent = make_mock_agent()
    with patch("agents.retail_agent.call_llm", return_value="Try these products!"):
        result = agent.run("healthy snacks")
    assert isinstance(result, dict)
    assert "answer" in result


def test_agent_run_with_llm_failure_falls_back():
    agent = make_mock_agent()
    with patch("agents.retail_agent.call_llm", return_value=None):
        result = agent.run("breakfast ideas")
    assert "answer" in result
    assert len(result["answer"]) > 0


def test_agent_returns_source_field():
    agent = make_mock_agent()
    with patch("agents.retail_agent.call_llm", return_value="Here are some options"):
        result = agent.run("snacks")
    assert "source" in result
