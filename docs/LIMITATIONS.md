# Boundaries and next experiments

- One process holds products, Counters, postings, cached prefixes, vectors and norms in RAM. The 50k Trie estimate alone exceeded 420 MiB. Measure compressed edges and selective caching before increasing the catalogue.
- Every start reads SQLite and rebuilds the index. Imports become visible on restart. Consider versioned persistent snapshots and a single writer for larger deployments. SQLite serializes writes. Analytics currently loads all events for exact medians.
- No distributed search, authentication or personalization. Bind to loopback. Search events and browser history can contain private queries. Public exposure would require access controls, rate limits and retention rules.
- A small English stop list, exact tokens and length-based spelling can miss inflections, short typos or ambiguous intent. There is no general synonym expansion. A few alternatives occur in generated tags. Model codes are preserved. TF-IDF has no semantic understanding, word order or learned boosts. Cosine excludes very common and purely numeric terms for candidate selection.
- Branches and posting lists in Search Lab are bounded samples. Explanations show one page. Deep pages increase the heap size. Brand choices span the full catalogue.
- Synthetic ratings, prices and labels are teaching examples. Family labels are coarse. Benchmarks cover warm local calls on one machine. They exclude network load, database writes and browser time. Re-evaluate with independent human judgements, cold starts and concurrent traffic.
- The standard frontend and shared-module fallback use different routing and chart libraries. Check the progress log for what ran locally.
