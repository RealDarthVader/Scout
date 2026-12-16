# Local API

Base URL http://127.0.0.1:8017/api. All routes use GET with URL parameters and JSON responses. No body, credentials or public write endpoints are needed. Swagger at /docs includes the parameter schema.

|Path|Input|Response|
|---|---|---|
|/health|none|application, status, index_ready and product_count|
|/index/stats|none|product_count, vocabulary_size, total_postings, index_build_ms, startup_ms|
|/products|search options, q optional|paged products, browse all by default|
|/products/{id}|integer|one catalogue object|
|/products/{id}/related|integer|array of up to six objects with similarity|
|/categories, /brands|none|department/family pairs or brand strings|
|/search|search options|paged matches, records nonempty queries|
|/search/explain|same|matches with explanation including rows and score, no event|
|/autocomplete|q and limit 1–8|array of phrases|
|/spellcheck|q|corrected_query string|
|/search-lab/index|search options|postings with counts and samples plus raw result|
|/search-lab/trie|q|visited nodes, found flag and suggestions|
|/search-lab/edit-distance|a and b up to 16 characters each|matrix, minimum path and distance|
|/search-lab/heap|q|steps and best tuples, final component is negative ID|
|/analytics/summary|none|index statistics, search counts, latency, volume, categories and distributions|
|/analytics/popular-searches, /analytics/no-results|none|name/count arrays|
|/benchmarks|none|saved summary JSON or null|

## Search options

q allows up to 120 characters. Empty /search has zero hits. mode is and by default or or for union. enable_spellcheck defaults to true. Combine category and subcategory with repeated brand values, min_price/max_price (0–1000000000 INR), min_rating (0–5) and in_stock=true. Unknown filters yield no hits. page starts at 1, maximum 50000. page_size defaults to 20 and accepts 1–60. sort_by accepts relevance, price_asc, price_desc, rating, reviews or discount.

```http
GET /api/search?q=wireless+headphones&brand=Sony&brand=JBL&min_rating=4&page=1
GET /api/search/explain?q=wireles+headphons
GET /api/autocomplete?q=wire
GET /api/spellcheck?q=headphons
```

The last example returns `{"corrected_query":"headphones"}` with the seed. Search returns original_query, normalized_query, corrected_query (null when unchanged), matched_terms, mode, candidate_count before filters, total_results, page, page_size, total_pages, timings_ms, execution_time_ms and results. Each result adds score, matched_terms and matched_count to the [product fields](../backend/data/DATASET.md). Validation failures including inverted prices return 422 with detail entries. Missing products return 404 with detail "Product not found". An empty match set is a successful 200.
