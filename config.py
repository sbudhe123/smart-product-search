import os
from dataclasses import dataclass, field


@dataclass
class Config:
    # LLM
    openrouter_api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    llm_model: str = "openai/gpt-oss-120b:free"
    llm_timeout: int = 60

    # Web search
    serp_api_key: str = field(default_factory=lambda: os.getenv("SERP_API_KEY", ""))
    serp_results: int = 5

    # Embeddings & retrieval
    embedding_model: str = "all-MiniLM-L6-v2"
    top_k: int = 5

    # Data paths
    products_file: str = "data/products.csv"
    aisles_file: str = "data/aisles.csv"
    departments_file: str = "data/departments.csv"
    orders_file: str = "data/order_products__prior.csv"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list = field(default_factory=lambda: ["*"])


config = Config()
