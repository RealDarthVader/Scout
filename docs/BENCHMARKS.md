# Scout benchmark report

{'os': 'Windows-11-10.0.26300-SP0', 'cpu': 'Intel64 Family 6 Model 170 Stepping 4, GenuineIntel', 'python': '3.13.2', 'seed': 42, 'repetitions': 11}

Each column reports the median of seven query medians in ms. Speedup is the median of paired scan/index ratios. Build is one postings + field-counter construction per size.

|Products|Scan|Index|SQLite LIKE|Speedup|Build ms|
|---:|---:|---:|---:|---:|---:|
| 1000 | 0.14060 | 0.00780 | 1.09670 | 22.20x | 63.00 |
| 5000 | 0.78640 | 0.02260 | 5.25510 | 35.98x | 346.37 |
| 10000 | 1.58850 | 0.04590 | 10.26900 | 46.64x | 674.12 |
| 25000 | 5.76820 | 0.12670 | 25.77140 | 70.69x | 1660.42 |
| 50000 | 14.69010 | 0.25710 | 49.39420 | 56.13x | 3456.82 |

The heap beat full sorting in 12 of 16 cases. Small inputs can favour Python's optimized sort. Prefix counts and cached suggestions trade build work and memory for fast reads.

Macro relevance metrics on 10,000 products: {'p5': 0.9181818181818182, 'p10': 0.9136363636363637, 'recall10': 0.014618181818181818, 'rr': 0.9242424242424242}

## Reproduction and interpretation

Run `python -m backend.scripts.benchmark` from the root. One untimed warm-up precedes repeated wall-clock samples using perf_counter_ns. CSV times are milliseconds. P95 uses the nearest rank. Background load, allocator behaviour and timer resolution can move short measurements. The CSV files retain slow cases and individual queries.

Both Python paths start with pre-tokenized documents. SQLite uses an in-memory table with space-delimited normalized tokens and parameterized LIKE patterns bounded by spaces. For these ASCII queries all three ID sets must agree. SQL includes materialization into Python sets. No tokenization, spell checking, filtering, scoring, event writes, HTTP or rendering is timed here. Candidate count equals result count. Building the full engine also creates the Trie and ranking vectors. A browser request includes network and rendering costs beyond backend execution.

Prefix scans sort by descending document occurrence then lexical order, as do the eight cached Trie entries. Lookup, copying completions and combined time are measured independently. Heap rows use deterministic score/ID pairs and check ordered equality. Spelling rows isolate bucket selection and matrix work. Total includes tie breaking. The memory table estimates reachable bytes via getsizeof in MiB. Shared objects count once per component and can overlap between columns. These are neither process RSS nor peak memory.

Each manually chosen query in LABELS has one target product family. Every member of that family counts as relevant, even for narrower searches. Broad queries such as Sony and Bluetooth have multiple plausible intents. Precision@k divides relevant hits by k. Recall@10 divides hits by all labelled products, which makes it small for large families. Reciprocal rank is 1 divided by the first relevant position, or zero outside ten. MRR averages it across queries. This checks synthetic category intent only and cannot measure shopper satisfaction.
