import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss

from agents.llm import call_llm
from agents.web_search import web_search
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class RetailAgent:
    def __init__(self):
        logger.info("Loading retail data...")

        products = pd.read_csv(config.products_file)
        aisles = pd.read_csv(config.aisles_file)
        departments = pd.read_csv(config.departments_file)
        orders = pd.read_csv(config.orders_file)

        products_full = (
            products
            .merge(aisles, on="aisle_id")
            .merge(departments, on="department_id")
        )

        popularity = (
            orders
            .groupby("product_id")
            .size()
            .reset_index(name="order_count")
        )

        products_full = products_full.merge(popularity, on="product_id", how="left")
        products_full["order_count"] = products_full["order_count"].fillna(0)

        self.df = products_full

        self.df["embed_text"] = (
            self.df["product_name"].astype(str)
            + " | aisle: " + self.df["aisle"].astype(str)
            + " | department: " + self.df["department"].astype(str)
        )

        logger.info("Loading embedding model: %s", config.embedding_model)
        self.model = SentenceTransformer(config.embedding_model)

        embeddings = self.model.encode(
            self.df["embed_text"].tolist(),
            show_progress_bar=True
        )

        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(embeddings)

        logger.info("RetailAgent ready — %d products indexed", len(self.df))

    def run(self, query: str, k: int = None) -> dict:
        k = k or config.top_k
        logger.info("Query: %s", query)

        q_vec = self.model.encode([query])
        D, I = self.index.search(q_vec, k)

        results = self.df.iloc[I[0]][
            ["product_name", "aisle", "department", "order_count"]
        ].sort_values("order_count", ascending=False)

        records = results.to_dict(orient="records")
        logger.info("Vector search returned %d results", len(records))

        if len(records) == 0:
            logger.info("No local results — falling back to web search")
            web = web_search(query)
            prompt = f"Answer conversationally.\n\nQuestion:\n{query}\n\nInternet info:\n{web}"
            return {"answer": call_llm(prompt), "source": "web_search"}

        retail_text = "".join(
            f"• {r['product_name']} (aisle: {r['aisle']})\n" for r in records
        )

        prompt = (
            f"You are a friendly grocery assistant.\n\n"
            f"User asked:\n{query}\n\n"
            f"Available products:\n\n{retail_text}\n\n"
            f"Respond naturally and suggest meals or pairings where relevant."
        )

        answer = call_llm(prompt)

        if not answer or isinstance(answer, dict):
            return {"answer": "Here are matching products:\n\n" + retail_text, "source": "retail_data"}

        return {"answer": answer, "source": "retail_data"}
