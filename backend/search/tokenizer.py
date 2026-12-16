import re
import unicodedata

FIELDS = ("name", "brand", "category", "subcategory", "tags", "description")


def tokenize(text: str) -> list[str]:
    """Keep decimals and contiguous model codes. Hyphens separate terms."""
    return re.findall(
        r"\d+\.\d+|[^\W_]+", unicodedata.normalize("NFKC", text).casefold()
    )


def normalize_text(text: str) -> str:
    return " ".join(tokenize(text))


def remove_stopwords(tokens: list[str]) -> list[str]:
    return [t for t in tokens if t not in {"the", "a", "an", "for", "with", "and"}]


def normalize_query(query: str) -> list[str]:
    return list(dict.fromkeys(remove_stopwords(tokenize(query))))


def field_tokens(product: dict) -> dict:
    return {
        f: tokenize(
            " ".join(product.get(f, [])) if f == "tags" else product.get(f) or ""
        )
        for f in FIELDS
    }
