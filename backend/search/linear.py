from time import perf_counter_ns

from .tokenizer import field_tokens, normalize_query


def forward(products):
    """Pre-tokenize both sides of the retrieval comparison."""
    return {
        p["id"]: {word for words in field_tokens(p).values() for word in words}
        for p in products
    }


def scan(documents: dict, terms: set, mode="and") -> set[int]:
    if not terms:
        return set()
    if mode == "and":
        return {i for i, words in documents.items() if terms <= words}
    return {i for i, words in documents.items() if not terms.isdisjoint(words)}


def linear_search(products, query, mode="and"):
    start = perf_counter_ns()
    docs = forward(products)
    ids = scan(docs, set(normalize_query(query)), mode)
    return ids, len(docs), (perf_counter_ns() - start) / 1e6
