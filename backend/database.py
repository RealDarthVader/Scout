import json
import os

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    create_engine,
    func,
    select,
)
from sqlalchemy.dialects.sqlite import insert

from .data.catalogue import Product, generate

metadata = MetaData()


def timestamp():
    return Column("created_at", DateTime, server_default=func.current_timestamp())


products = Table(
    "products",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String),
    Column("brand", String, index=True),
    Column("category", String, index=True),
    Column("subcategory", String),
    Column("description", String),
    Column("price", Integer, index=True),
    Column("original_price", Integer),
    Column("rating", Float, index=True),
    Column("review_count", Integer),
    Column("tags", JSON),
    Column("image_url", String),
    Column("in_stock", Boolean),
    timestamp(),
)
events = Table(
    "search_events",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("query", String),
    Column("normalized_query", String),
    Column("corrected_query", String),
    Column("category", String),
    Column("result_count", Integer),
    Column("execution_time_ms", Float),
    timestamp(),
)


def save(db, rows):
    """Validate the complete batch before a transactional upsert."""
    batch = [Product.model_validate(row).model_dump(mode="json") for row in rows]
    if not batch or len({p["id"] for p in batch}) != len(batch):
        raise ValueError("Expected products with unique IDs")
    with db.begin() as conn:
        categories = {
            s: c
            for s, c in conn.execute(
                select(products.c.subcategory, products.c.category).distinct()
            )
        }
        for row in batch:
            if (
                categories.setdefault(row["subcategory"], row["category"])
                != row["category"]
            ):
                raise ValueError("Inconsistent category")
        stmt = insert(products)
        conn.execute(
            stmt.on_conflict_do_update(
                index_elements=["id"],
                set_={key: stmt.excluded[key] for key in batch[0] if key != "id"},
            ),
            batch,
        )


def database(path=None, size=10000):
    db = create_engine("sqlite:///" + str(path or os.getenv("SCOUT_DB", "scout.db")))
    metadata.create_all(db)
    with db.connect() as conn:
        empty = conn.scalar(select(func.count()).select_from(products)) == 0
    if empty and size:
        save(db, generate(size))
    return db


def catalogue(db):
    with db.connect() as conn:
        return [
            dict(row)
            for row in conn.execute(select(products).order_by(products.c.id)).mappings()
        ]


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["seed", "import", "clear-history"])
    parser.add_argument("--file", type=Path)
    parser.add_argument(
        "--size", choices=[1000, 5000, 10000, 25000, 50000], type=int, default=10000
    )
    args = parser.parse_args()
    db = database(size=args.size if args.action == "seed" else 0)
    if args.action == "import":
        save(db, json.loads(args.file.read_text(encoding="utf-8-sig")))
    if args.action == "clear-history":
        with db.begin() as conn:
            conn.execute(events.delete())
    print(len(catalogue(db)), "products")
