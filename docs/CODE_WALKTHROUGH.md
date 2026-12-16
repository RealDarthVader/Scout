# Follow “wireless gaming mouse”

Open the repository root in an editor. Start at frontend/src/main.jsx, then follow a request through backend/main.py. Each step describes what the named file contributes and the dependency you would lose by removing it.

1. **main.jsx** renders App, the home shelves and SearchBar. The controlled input stores a string. Typing wire starts the suggestion path. Enter submits a suggestion or raw query, updates recent strings and changes the hash. Without this entry point there is no mounted React tree.
2. **api.js** converts a relative path into a fetch. useApi waits 240 ms for suggestions, aborts stale requests, returns loading/data/error and hides responses for previous paths. **vite.config.js** proxies /api. **platform.jsx** supplies HashRouter, useLocation and charts. **offline.jsx** implements the same three exports with browser events and SVG for existing shared modules. One implementation is selected at build time.
3. **Results.jsx** reads URLSearchParams, appends repeated brand keys and calls search?q=wireless+gaming+mouse. It deletes page on filter changes. **backend/main.py** receives Options, calls the engine, records the completed search and returns JSON. Removing these handlers disconnects the browser from the algorithms.
4. **tokenizer.py** maps text to lists. Try `normalize_query("Wireless gaming mouse!")`. The result is ['wireless', 'gaming', 'mouse']. **trie.py** is separate from full search. It consumes frequency counts from vocabulary and returns up to eight completions for a prefix. Without shared token rules equivalent punctuation could produce different keys.
5. **spell_checker.py** checks each word against postings. All three already exist. A misspelling is compared to length-compatible words using matrix. trace returns the path used by Lab. Skipping correction makes the original unknown term fail strict retrieval.
6. **inverted_index.py** converts dictionaries into postings sets and per-field Counters. search_and takes three keys and intersects the shortest set first. The seed returns 150 IDs before filtering. **linear.py** is a reference scan over pre-tokenized sets. Removing it leaves live search intact but removes the independent benchmark comparison.
7. **filters.py** validates query limits and price order. Options.accepts takes one cached product and returns a Boolean. Try brand Logitech and min_rating 4. Multiple brands are alternatives. Filtering after the heap would miss valid lower-ranked products.
8. **ranking.py** converts a document's counts to a sparse vector once. Ranker.score adds its three coordinates. Ranker.explain recomputes individual field contributions from the same counts. Without the precomputed map, each candidate would require repeated field work.
9. **search_engine.py** orchestrates the stages and timestamps them. Its generator yields comparable keys. **top_k.py** takes an iterable and K, returning the best ordered tuples. The normal key is (score, rating, review_count, -id). A page of 20 uses a heap of 20 on the first page. For other sorts, Options.order prepends another key.
10. **database.py** reads SQLite through SQLAlchemy at startup. The result IDs look up the already loaded products dictionary. No second SELECT per result is required. **data/catalogue.py** defines validation and the seeded iterator. **scripts/generate_dataset.py** prints the equivalent JSON for import. Without SQLite, restarts would lose edits and events.
11. **analytics.py** receives the engine response and stores a small event. summary turns rows into counts and latency metrics. FastAPI serializes products, timings, original and corrected query fields. **Analytics.jsx** renders those aggregates. A search without events would still match products but could not show popularity.
12. **shop.jsx** builds the grid, highlights safe text nodes and formats rupees. **art.js** supplies local SVG URLs when image_url is empty. **index.css** handles cards, grids and mobile filters. **Detail.jsx** reads the encoded origin, requests a product and related rows and renders Score for an explained result. **similarity.py** maps the ID to six or fewer weighted neighbours using cached norms. Without it the detail page loses related products.

## Experiments

**Lab.jsx** maps five tabs to server computations. Compare a spelling path with raw AND retrieval and notice that Lab disables correction for the posting sample. **scripts/benchmark.py** calls algorithms directly, writes CSV files and creates summary.json. **Benchmarks.jsx** reads that saved file through the API. Removing the report leaves the dashboard's empty state. **tests/test_search.py** checks invariants and **tests/test_api.py** exercises real temporary databases.

```python
from backend.data.catalogue import generate
from backend.search.search_engine import SearchEngine

engine = SearchEngine(generate(1000))
page = engine.search("wireless gaming mouse")
first = page["results"][0]
print(engine.ranker.explain(first["id"], page["matched_terms"]))
```

Predict how many terms should match before running. Change the query to “wireles gaming mouse”, then pass enable_spellcheck=False and inspect candidate_count before attempting to read the first row.
