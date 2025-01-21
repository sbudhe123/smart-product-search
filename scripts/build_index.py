"""
Build and persist the FAISS vector index from the enriched product dataset.

Usage:
    python scripts/build_index.py
"""

import os
import pickle
import numpy as np
import pandas as pd
import faiss
from sentence_transformers import SentenceTransformer

from config import config
from utils.logger import get_logger

logger = get_logger(__name__)

INDEX_PATH = "data/products.index"
DF_PATH = "data/products_enriched.pkl"


def build():
    enriched_path = "data/products_enriched.csv"

    if not os.path.exists(enriched_path):
        raise FileNotFoundError(
            f"{enriched_path} not found. Run scripts/preprocess_data.py first."
        )

    df = pd.read_csv(enriched_path)
    logger.info("Loaded %d products", len(df))

    logger.info("Loading embedding model: %s", config.embedding_model)
    model = SentenceTransformer(config.embedding_model)

    logger.info("Encoding product texts...")
    embeddings = model.encode(
        df["embed_text"].tolist(),
        show_progress_bar=True,
        batch_size=256
    )

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings.astype(np.float32))

    logger.info("Index built — %d vectors, dim=%d", index.ntotal, dim)

    faiss.write_index(index, INDEX_PATH)
    df.to_pickle(DF_PATH)

    logger.info("Saved index to %s", INDEX_PATH)
    logger.info("Saved dataframe to %s", DF_PATH)


if __name__ == "__main__":
    build()
