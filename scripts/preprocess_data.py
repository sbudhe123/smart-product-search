"""
Preprocess raw retail CSVs into a single enriched products dataframe.

Usage:
    python scripts/preprocess_data.py
"""

import pandas as pd
from config import config
from utils.logger import get_logger

logger = get_logger(__name__)


def load_and_merge() -> pd.DataFrame:
    logger.info("Loading CSVs...")

    products = pd.read_csv(config.products_file)
    aisles = pd.read_csv(config.aisles_file)
    departments = pd.read_csv(config.departments_file)
    orders = pd.read_csv(config.orders_file)

    logger.info("Products: %d rows", len(products))
    logger.info("Orders: %d rows", len(orders))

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

    products_full["embed_text"] = (
        products_full["product_name"].astype(str)
        + " | aisle: " + products_full["aisle"].astype(str)
        + " | department: " + products_full["department"].astype(str)
    )

    return products_full


def main():
    df = load_and_merge()

    out_path = "data/products_enriched.csv"
    df.to_csv(out_path, index=False)

    logger.info("Saved enriched dataset to %s (%d rows)", out_path, len(df))

    logger.info("\nTop 10 most ordered products:")
    top = df.nlargest(10, "order_count")[["product_name", "department", "order_count"]]
    print(top.to_string(index=False))


if __name__ == "__main__":
    main()
