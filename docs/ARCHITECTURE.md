# A query through Scout

Vite serves React. Hash routes keep catalogue filters and page numbers in browser history. Fetch requests share a relative /api base. A proxy handles development and CORS allows the two local 5173 origins. The server is a single FastAPI process.

1. Lifespan opens SQLite via SQLAlchemy Core. An empty catalogue triggers the deterministic generator. A SELECT reads complete products once, including JSON tags.
2. SearchEngine builds a product dictionary, field Counters and term → ID sets. Vocabulary phrases count each product once. The Trie stores up to eight frequent completions per prefix. The spell checker groups alphabetic vocabulary by length. Ranking precomputes sparse vectors and Related caches norms.
3. Type **wireles headphons**. A 240 ms timer requests prefix suggestions. Changing text cancels obsolete work. Enter commits a hash URL. The results page calls GET /api/search. FastAPI validates lengths, filters and ranges.
4. Normalization gives two unknown words. Inserting s into wireles and e into headphons yields wireless and headphones. Each costs one edit. A strict set intersection returns 314 IDs on the default seed. Rejecting the correction repeats the original query with enable_spellcheck=false and returns zero.
5. Predicates run before scoring. Text score sums weighted coordinates for the two terms. A min heap retains the required prefix, resolves ties and sorts only the retained entries. Page one normally contains 20 products.
6. The server records the completed engine call locally, then serializes result dictionaries as JSON. React marks matched words with text nodes, shows the correction control and links each card to its detail page. The explanation uses the same weights and the originating URL.
7. A product click reads a cached row. Related computes cosine only over shared informative postings. Analytics reads SQLite events. Lab and benchmark paths never add events.

The safe development rebuild command is the normal Uvicorn start command after stopping the previous process. The rebuild function constructs all dependent structures before assigning app.state.engine. If construction fails, no partially built replacement is published. This avoids serialized index versioning at the cost of startup latency. A multi-worker deployment would need a shared version and refresh protocol.
