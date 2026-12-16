# Seven days to explaining Scout

Spend the last ten minutes of each session away from the editor. Explain the algorithm aloud, then write the core loop from memory. Compare with the tests only after making your own prediction.

## Day 1 · Architecture · 75 minutes

Read README, backend/main.py (lifespan), database.py (database, catalogue) and frontend/src/api.js (useApi). Spend 25 minutes starting both processes, 25 tracing GET /products and 25 adding a product via JSON and restarting. Why is restart needed? SQLite has the edit but the read snapshot was built at startup.

## Day 2 · Tokens and postings · 90 minutes

Study tokenizer.py, linear.py and inverted_index.py for 25 minutes. Spend 40 building a fresh dictionary of sets for the three sample documents. Add a new family to a disposable copy of catalogue.py and seed a fresh database in the last 25. Why does a repeated term change frequency but leave DF unchanged? A Counter records repeats while each set holds one ID.

## Day 3 · Prefix navigation · 75 minutes

Read Trie.insert, find and autocomplete and SearchBar in main.jsx for 20 minutes. Build your own character tree from camera, cable and camera bag in 35 minutes. Change the request limit to four and test arrow keys for 20 minutes. Why cache eight? It bounds output work at the cost of references per prefix.

## Day 4 · Dynamic programming · 90 minutes

Read matrix, trace and SpellChecker.candidates for 20 minutes. Draw the matrix for wirless → wireless in 20, implement it independently in 35 and test empty strings and mixed IDs in 15. Why does the diagonal sometimes add zero? Matching letters require no edit.

## Day 5 · Ranking · 90 minutes

Read Ranker.score, explain and Related.find for 25 minutes. Spend 25 calculating the three-document example, 20 changing a field weight and rebuilding, and 20 comparing two results in Lab. Why might a lower-rated product win? A larger weighted sum precedes the rating tie-break. Why divide by norms? Cosine compares direction despite a difference in magnitude.

## Day 6 · Heap and requests · 95 minutes

Read top_k.py, filters.py, search_engine.py and analytics.py for 25 minutes. Change page size from 20 to 10 and verify page two in 20. Add a review-count filter to Options, accepts and Results.jsx in 35. Inspect event counts for 15. How many winners are needed for page three at size ten? Retain 30 then slice from index 20.

## Day 7 · Verification · 100 minutes

Read tests and scripts/benchmark.py for 20 minutes. Run Pytest in 15, add a rare query to QUERIES and run the benchmark in 30, then spend 35 rehearsing INTERVIEW_PREPARATION.md. What must a fair retrieval comparison hold constant? Both implementations need the same normalized terms, Boolean mode and equal candidate sets, with ranking excluded on both sides.

Finish by rebuilding the index after restoring your changes. On a blank page implement intersection, prefix traversal and edit distance without an assistant. Use the tests to diagnose one mistake at a time.
