from pydantic import BaseModel
from typing import List, Optional


class QueryResponse(BaseModel):
    answer: str


class ProductResult(BaseModel):
    product_name: str
    aisle: str
    department: str
    order_count: float


class SearchResult(BaseModel):
    query: str
    products: List[ProductResult]
    answer: str
    source: str  # "retail_data" or "web_search"


class HealthResponse(BaseModel):
    status: str
    agent_loaded: bool
    model: Optional[str] = None
