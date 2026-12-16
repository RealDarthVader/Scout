# Interview preparation

Use the answers as rehearsal notes. Insert your own experience and run the experiment before presenting a first-person claim.

## 30 seconds

Scout searches 10,000 synthetic products. It uses a Trie for suggestions, an inverted index for candidates and weighted TF-IDF for ranking. I can show how correcting a typo changes the postings and how much time lookup takes compared with a scan.

## 60 seconds

Start with the introduction. For wireless headphones, intersect two sets, filter and keep only the requested prefix in a heap. At 10k the scan returned 314 IDs in 1.6279 ms at the median. The index found the same IDs in 0.0508 ms. Building postings and counts took 674.12 ms, so repeated queries matter. Ranking and network overhead are separate.

## Two minutes

Continue with wireles headphons. Show the inserted letters and reject the change. Explain how IDF rewards rarity and why the title gets triple weight. Draw a heap of size two and insert scores 4, 1 and 5. Explain which survives and why page two needs more entries. Open a product, demonstrate cosine and end with the cost of caching full names.

## Five-minute whiteboard

Draw the diagram. Spend minute one on startup and the two stores. In minute two use three documents from ALGORITHMS.md to derive postings. In minute three trace ca → cat and branch the Trie. In minute four calculate one IDF and show the heap. In minute five defend the benchmark and propose a more compact prefix structure.

```text
SQLite → snapshot → postings ─┐
                 → Trie       │
query → normalize → repair → IDs → filters → score → heap → page
                                             ↓
                                      cosine neighbours
```

### 1. What is Scout?

Scout is a local catalogue with a Python search engine and an interactive view of its decisions.

### 2. Why did you build this project?

My motivation was [insert your own reason]. Scout lets me measure lookup speed and explain ranking choices.

### 3. What problem does it solve?

It converts noisy shopping queries into an ordered, filterable list of products.

### 4. How is Scout different from a normal e-commerce website?

The project focuses on search, visualizations and performance experiments. It has no checkout.

### 5. How does the complete search process work?

React sends a query. FastAPI validates it. Python normalizes, corrects, retrieves, filters, ranks and returns a page.

### 6. Why did you choose Python?

Dictionaries, sets, Counter and heapq make the algorithms explicit in a small codebase.

### 7. Why did you choose FastAPI?

FastAPI provides parameter validation and Swagger from type annotations.

### 8. Why did you choose SQLite?

SQLite supports transactions and repeatable demos in one local file.

### 9. What was the most technically challenging part?

Describe a real failure you encountered, your fix and a regression test. Study tied scores on page boundaries as an example.

### 10. What are the main limitations?

RAM, startup rebuilding and word-based matching limit scale and intent handling.

### 11. What is a hash map?

It associates keys with values using a hash to locate entries.

### 12. How does a Python dictionary work conceptually?

Python hashes a key, probes a table and checks equality for collisions. Average lookup is constant with ordinary hashing.

### 13. What is an inverted index?

It maps terms to document IDs so a query can start from its words.

### 14. What is a posting list?

It is the collection of IDs containing one term. Scout stores it as a set.

### 15. Why did you use sets?

Sets deduplicate IDs and support intersection, union and membership checks.

### 16. How does set intersection work?

It keeps IDs present on both sides. Starting small limits temporary work.

### 17. What is a Trie?

A character tree shares paths for common prefixes and marks complete words.

### 18. Why use a Trie for autocomplete?

I can follow the typed characters and read up to eight cached suggestions.

### 19. What is the memory disadvantage of a Trie?

Each node may hold a dictionary and cached references. The Trie estimate at 10k was 84.86 MiB.

### 20. What is the difference between a Trie and a hash map?

A hash map looks up whole keys. A Trie can reach a prefix family directly.

### 21. Why is linear search inefficient for large catalogues?

The baseline visits every document even when a term is absent.

### 22. How does your search engine process multiple keywords?

Distinct tokens use intersection by default. OR mode uses union.

### 23. What happens when a query contains an unknown term?

Correction may repair it. An unresolved term empties AND while OR can still retrieve other words.

### 24. How do you handle misspelled words?

I compare nearby-length vocabulary words by distance and break ties with document frequency then spelling.

### 25. Explain Levenshtein distance.

It counts the minimum single-character insertions, deletions and substitutions required to transform a string.

### 26. Why is edit distance a dynamic programming problem?

Longer prefixes reuse solutions for overlapping shorter prefixes.

### 27. What is the complexity of edit distance?

A full matrix costs O(mn) time and space for nonempty words. Several candidates add their individual costs.

### 28. How do you reduce spelling correction costs?

Skip known words and codes, then consider only plausible length buckets.

### 29. How do you prevent incorrect spell corrections?

Use a threshold of one edit for 4–7 letters and two for 8–32. Let the user reject suggestions.

### 30. How do you handle product model numbers?

Tokens containing digits bypass correction. Hyphens still split terms.

### 31. What is TF-IDF?

It combines occurrence within a document with rarity across documents.

### 32. What is term frequency?

Scout divides a field's count by the token count across all indexed fields.

### 33. What is inverse document frequency?

It is ln((N+1)/(DF+1))+1. Smoothing keeps the result defined and positive.

### 34. Why do rare terms get higher weights?

Smaller DF increases the logarithm. A rare model term often distinguishes products better than a common word.

### 35. Why are field weights useful?

A title match can indicate stronger intent than a description mention. The 3 versus 1 weight is a design hypothesis.

### 36. How do you decide which product ranks first?

Sum the document coordinates for unique query terms. With relevance sorting the largest sum wins.

### 37. What happens if products have equal scores?

Prefer higher rating, then more reviews, then smaller ID.

### 38. What is cosine similarity?

It divides the dot product by both vector lengths to measure direction.

### 39. How do you find related products?

Union useful postings, exclude the source, calculate cosine and retain up to six neighbours.

### 40. What are the limitations of TF-IDF?

It misses context and word order and can overweight incidental rare words.

### 41. What is a heap?

A binary heap is a complete tree stored in an array with a parent-child ordering invariant.

### 42. Why use a min heap for Top-K products?

The weakest retained result stays at the root, giving a quick replacement threshold.

### 43. Why not sort every matching product?

A shallow page needs only a prefix. Full sorting still won four of sixteen benchmarks.

### 44. What is the complexity of Top-K retrieval?

For h=min(n,k), selection costs O(n log(h+1)) plus O(h log(h+1)) to sort survivors. Heap space is O(h).

### 45. How does pagination work with Top-K retrieval?

For page p and size s retain p times s entries and slice from (p-1) times s.

### 46. How did you measure search performance?

I warmed each function, checked equal IDs and timed eleven repetitions with perf_counter_ns. Median paired retrieval speedup at 10k was 46.64×.

### 47. What is P95 latency?

Sort durations and take rank ceil(0.95 times the sample count). Eleven samples give a coarse estimate.

### 48. What is the memory cost of an inverted index?

The cost follows distinct term-document links plus hash table overhead. Postings alone measured about 8.24 MiB at 10k.

### 49. When could linear search be faster?

Building an index for just one small query may cost more than scanning.

### 50. How would you support one million products?

Measure memory first. Compress postings, limit cached prefixes, persist snapshots and partition when needed.

### 51. What is a REST API?

It exposes resources through HTTP methods and representations. Scout uses JSON for product reads.

### 52. How does FastAPI validate requests?

Annotations and Pydantic check types, lengths, allowed values and price order.

### 53. How do database indexes work?

A B-tree orders keys to narrow range and equality searches. A leading wildcard lacks a fixed starting key.

### 54. Why use both SQLite and an in-memory index?

SQLite preserves rows. In-memory postings and vectors simplify repeated retrieval and scoring.

### 55. What happens when a product is updated?

An import upserts by ID. Restart to refresh all dependent structures.

### 56. What happens when the backend restarts?

The server opens SQLite, seeds only an empty catalogue and constructs a new read snapshot.

### 57. How would you handle concurrent requests?

Share read-only data and isolate each transaction. Heavy Python scoring and serialized SQLite writes limit throughput.

### 58. How would you prevent stale index data?

Publish a fully constructed snapshot and track its catalogue version. Scout currently uses a controlled restart.

### 59. How did you test the application?

Pytest compares postings with scans, heap with sorting, score components with totals and API responses against temporary databases.

### 60. How would you scale the project?

Profile first. Separate indexing from serving, distribute versioned snapshots and move analytics to storage suited to write volume.

## Follow-ups and practice

|Interviewer follow-up|Coding exercise|
|---|---|
|What if one posting is empty?|Short circuit an intersection and test it.|
|Can you reduce matrix memory?|Write two-row distance.|
|How are ties resolved?|Reproduce equal scores with toy rows.|
|Can you detect stale data?|Add a version to health.|
|Can autocomplete use less RAM?|Cache short prefixes only and time collection.|
|Why is recall small?|Evaluate a fixture with ten relevant IDs.|
|What prevents duplicate hits?|Implement OR with sets.|
|What is API latency?|Time a TestClient call separately.|
|How would you support phrase matches?|Check adjacent title tokens.|
|Can a new item change existing scores?|Add a row and recompute IDF.|

## Five live changes

1. Set page_size to 10 and verify disjoint pages.
2. Change the name weight to 2 and compare explanation rows.
3. Request four autocomplete results.
4. Add min_reviews to Options and accepts.
5. Add a typo to LABELS and rerun quality.

## Mistakes and glossary

Avoid describing scores as probabilities, promising constant-time intersection, comparing lookup with HTTP latency, or claiming synthetic labels measure customer feedback.

A **token** is one normalized unit. A **posting** links a term to a document. **DF** counts matching documents. A **sparse vector** omits zeros. A **snapshot** is a consistent read view. **Precision** measures relevant returned slots. **Recall** measures coverage of relevant items. **MRR** averages reciprocal first-hit ranks. **MiB** means 1,048,576 bytes.
