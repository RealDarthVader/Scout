"""One read-only snapshot per local application process."""

import json
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .analytics import record, summary
from .database import catalogue, database
from .search.filters import Options
from .search.search_engine import SearchEngine
from .search.similarity import Related
from .search.spell_checker import trace
from .search.tokenizer import normalize_query, normalize_text
from .search.top_k import get_top_k


def rebuild(app):
    engine = SearchEngine(catalogue(app.state.db))
    engine.related = Related(engine)
    app.state.engine = engine


@asynccontextmanager
async def lifespan(app):
    app.state.db = database()
    rebuild(app)
    yield
    app.state.db.dispose()


app = FastAPI(title="Scout", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
)
Params = Annotated[Options, Query()]
Text = Annotated[str, Query(max_length=120)]
Word = Annotated[str, Query(max_length=16)]


def current() -> SearchEngine:
    return app.state.engine


@app.get("/api/health")
def health():
    return dict(
        application="Scout",
        status="ok",
        index_ready=hasattr(app.state, "engine"),
        product_count=len(current().products),
    )


@app.get("/api/index/stats")
def stats():
    return current().stats


@app.get("/api/products")
def products(options: Params):
    return options.execute(current(), browse=True)


@app.get("/api/products/{product_id}")
def product(product_id: int):
    p = current().products.get(product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    return p


@app.get("/api/products/{product_id}/related")
def related(product_id: int):
    product(product_id)
    return current().related.find(product_id)


@app.get("/api/categories")
def categories():
    return sorted(
        {(p["category"], p["subcategory"]) for p in current().products.values()}
    )


@app.get("/api/brands")
def brands():
    return sorted({p["brand"] for p in current().products.values()})


@app.get("/api/search")
def search(options: Params):
    result = options.execute(current())
    if result["normalized_query"]:
        record(app.state.db, result, options.category)
    return result


@app.get("/api/search/explain")
def explain(options: Params):
    e = current()
    result = options.execute(e)
    for p in result["results"]:
        p["explanation"] = e.ranker.explain(p["id"], result["matched_terms"])
    return result


@app.get("/api/autocomplete")
def autocomplete(q: Text, limit: int = Query(8, ge=1, le=8)):
    return current().trie.autocomplete(normalize_text(q), limit)


@app.get("/api/spellcheck")
def spellcheck(q: Text):
    return dict(
        corrected_query=" ".join(current().spell.correct(w) for w in normalize_query(q))
    )


@app.get("/api/search-lab/index")
def postings(options: Params):
    e = current()
    terms = normalize_query(options.q)
    return dict(
        postings=[
            dict(
                term=t,
                count=e.index.get_document_frequency(t),
                sample=sorted(e.index.get_postings(t))[:10],
            )
            for t in terms
        ],
        result=options.model_copy(update={"enable_spellcheck": False}).execute(e),
    )


@app.get("/api/search-lab/trie")
def trie(q: Text):
    tree = current().trie
    prefix = normalize_text(q)
    visited = []
    node = tree.root
    for c in prefix:
        node = node.children.get(c)
        if node is None:
            break
        visited.append(dict(letter=c, complete=bool(node.frequency)))
    return dict(
        visited=visited, found=node is not None, suggestions=tree.autocomplete(prefix)
    )


@app.get("/api/search-lab/edit-distance")
def distance(a: Word, b: Word):
    return trace(a, b)


@app.get("/api/search-lab/heap")
def heap(q: Text):
    rows = current().search(q, page_size=9)["results"]
    steps = []
    best = get_top_k(
        [
            (p["score"], p["rating"], p["review_count"], -p["id"])
            for p in rows[::2] + rows[1::2]
        ],
        3,
        steps,
    )
    return dict(steps=steps, best=best)


@app.get("/api/analytics/summary")
def analytics():
    return summary(app.state.db, current())


@app.get("/api/analytics/popular-searches")
def popular():
    return analytics()["popular"]


@app.get("/api/analytics/no-results")
def empty():
    return analytics()["empty"]


@app.get("/api/benchmarks")
def benchmarks():
    path = Path(__file__).resolve().parents[1] / "benchmarks/results/summary.json"
    return json.loads(path.read_text()) if path.exists() else None
