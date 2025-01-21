"""
Evaluate retrieval quality against a set of benchmark queries.

Usage:
    python scripts/evaluate.py
"""

from agents.retail_agent import RetailAgent
from utils.logger import get_logger

logger = get_logger(__name__)

BENCHMARK = [
    {"query": "healthy breakfast options",    "expect_dept": "breakfast"},
    {"query": "gluten free pasta",            "expect_dept": "dry goods pasta"},
    {"query": "organic fruits",               "expect_dept": "produce"},
    {"query": "protein bars",                 "expect_dept": "snacks"},
    {"query": "frozen dinner for one",        "expect_dept": "frozen"},
    {"query": "dairy free milk alternatives", "expect_dept": "beverages"},
    {"query": "dog treats",                   "expect_dept": "pets"},
    {"query": "sparkling water",              "expect_dept": "beverages"},
    {"query": "baby food puree",              "expect_dept": "babies"},
    {"query": "coffee beans",                 "expect_dept": "beverages"},
]


def evaluate():
    logger.info("Loading agent...")
    agent = RetailAgent()

    hits = 0

    for item in BENCHMARK:
        q_vec = agent.model.encode([item["query"]])
        D, I = agent.index.search(q_vec, 5)

        results = agent.df.iloc[I[0]][["product_name", "department"]]
        departments = results["department"].str.lower().tolist()

        hit = any(item["expect_dept"] in d for d in departments)
        status = "✓" if hit else "✗"
        if hit:
            hits += 1

        print(f"{status}  [{item['query']}]  → top dept: {departments[0]}")

    accuracy = hits / len(BENCHMARK) * 100
    print(f"\nRetrieval accuracy: {hits}/{len(BENCHMARK)} ({accuracy:.0f}%)")


if __name__ == "__main__":
    evaluate()
