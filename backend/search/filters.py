from typing import Literal

from pydantic import BaseModel, Field, model_validator


def discount(p):
    original = p["original_price"]
    return max(0, 100 * (original - p["price"]) / original) if original else 0


class Options(BaseModel):
    q: str = Field(default="", max_length=120)
    page: int = Field(default=1, ge=1, le=50000)
    page_size: int = Field(default=20, ge=1, le=60)
    mode: Literal["and", "or"] = "and"
    enable_spellcheck: bool = True
    category: str = Field(default="", max_length=100)
    subcategory: str = Field(default="", max_length=100)
    brand: list[str] = Field(default_factory=list, max_length=100)
    min_price: int = Field(default=0, ge=0, le=10**9)
    max_price: int = Field(default=10**9, ge=0, le=10**9)
    min_rating: float = Field(default=0, ge=0, le=5)
    in_stock: bool = False
    sort_by: Literal[
        "relevance", "price_asc", "price_desc", "rating", "reviews", "discount"
    ] = "relevance"

    @model_validator(mode="after")
    def valid(self):
        if self.min_price > self.max_price:
            raise ValueError("Minimum price exceeds maximum")
        return self

    def accepts(self, p):
        return (
            (not self.category or p["category"] == self.category)
            and (not self.subcategory or p["subcategory"] == self.subcategory)
            and (not self.brand or p["brand"] in self.brand)
            and self.min_price <= p["price"] <= self.max_price
            and p["rating"] >= self.min_rating
            and (not self.in_stock or p["in_stock"])
        )

    def order(self, p, key):
        if self.sort_by == "relevance":
            return key
        primary = {
            "price_asc": -p["price"],
            "price_desc": p["price"],
            "rating": p["rating"],
            "reviews": p["review_count"],
            "discount": discount(p),
        }[self.sort_by]
        return (primary, *key)

    def execute(self, engine, browse=False):
        return engine.search(
            self.q,
            self.page,
            self.page_size,
            self.enable_spellcheck,
            self.mode,
            self.accepts,
            self.order,
            browse,
        )
