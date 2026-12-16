"""Run from the repository root. Never opens Scout's normal SQLite file."""

import argparse
import csv
import gc
import json
import math
import platform
import random
import sqlite3
import sys
from pathlib import Path
from statistics import mean, median
from time import perf_counter_ns

from backend.data.catalogue import SEED, generate
from backend.search.linear import forward, scan
from backend.search.search_engine import SearchEngine
from backend.search.similarity import Related
from backend.search.spell_checker import levenshtein_distance
from backend.search.tokenizer import normalize_query
from backend.search.top_k import get_top_k
from backend.search.trie import TrieNode

OUTPUT = Path("benchmarks/results")
QUERIES = [
    ("wireless", "and"),
    ("sennheiser", "and"),
    ("wireless headphones", "and"),
    ("wireless gaming mouse", "and"),
    ("xyzqnotfound", "and"),
    ("sony wireless headphones", "and"),
    ("laptop mouse", "or"),
]
LABELS = {
    "smartphone": "Smartphone",
    "mobile": "Smartphone",
    "gaming laptop": "Laptop",
    "wireless headphones": "Headphones",
    "earbuds": "Earphones",
    "headphons": "Headphones",
    "wireles mouse": "Mouse",
    "smartwatch": "Smartwatch",
    "gaming keyboard": "Keyboard",
    "wireless gaming mouse": "Mouse",
    "camera": "Camera",
    "fan": "Fan",
    "blender": "Blender",
    "python guide": "Guide",
    "running shoes": "Shoes",
    "cotton t-shirt": "T-Shirt",
    "backpack": "Backpack",
    "tennis racket": "Racket",
    "notebook": "Notebook",
    "laptop": "Laptop",
    "sony": "Headphones",
    "bluetooth": "Earphones",
}


def measure(fn, reps):
    fn()
    times = []
    for _ in range(reps):
        start = perf_counter_ns()
        fn()
        times.append((perf_counter_ns() - start) / 1e6)
    return dict(
        median=median(times),
        mean=mean(times),
        p95=sorted(times)[math.ceil(0.95 * reps) - 1],
    )


def deep_size(obj, seen):
    """Count reachable containers and payloads once within each component."""
    if id(obj) in seen:
        return 0
    seen.add(id(obj))
    n = sys.getsizeof(obj)
    if isinstance(obj, dict):
        return n + sum(deep_size(k, seen) + deep_size(v, seen) for k, v in obj.items())
    if isinstance(obj, (set, list, tuple)):
        return n + sum(deep_size(v, seen) for v in obj)
    if isinstance(obj, TrieNode):
        return (
            n
            + deep_size(obj.children, seen)
            + deep_size(obj.top, seen)
            + deep_size(obj.frequency, seen)
        )
    return n


def quality(engine):
    for q, label in LABELS.items():
        relevant = {i for i, p in engine.products.items() if p["subcategory"] == label}
        hits = [p["id"] in relevant for p in engine.search(q, page_size=10)["results"]]
        yield dict(
            query=q,
            label=label,
            p5=sum(hits[:5]) / 5,
            p10=sum(hits) / 10,
            recall10=sum(hits) / len(relevant),
            rr=next((1 / i for i, hit in enumerate(hits, 1) if hit), 0),
        )


def run_size(n, reps, out):
    print("Benchmarking", n, flush=True)
    products = list(generate(n))
    engine = SearchEngine(products)
    docs = forward(products)
    sql = sqlite3.connect(":memory:")
    sql.execute("CREATE TABLE docs(id INTEGER PRIMARY KEY, words TEXT)")
    sql.executemany(
        "INSERT INTO docs VALUES(?,?)",
        ((i, " " + " ".join(sorted(words)) + " ") for i, words in docs.items()),
    )
    sql.commit()
    for q, mode in QUERIES:
        terms = set(normalize_query(q))

        def linear():
            return scan(docs, terms, mode)

        def indexed():
            return (
                engine.index.search_and(terms)
                if mode == "and"
                else engine.index.search_or(terms)
            )

        statement = "SELECT id FROM docs WHERE " + (" " + mode + " ").join(
            "words LIKE ?" for _ in terms
        )
        params = ["% " + w + " %" for w in terms]

        def like():
            return {r[0] for r in sql.execute(statement, params)}

        assert linear() == indexed() == like()
        row = dict(
            size=n,
            query=q,
            mode=mode,
            candidates=len(indexed()),
            results=len(indexed()),
            build_ms=engine.index.build_ms,
        )
        for name, fn in [("linear", linear), ("index", indexed), ("sql", like)]:
            row.update({name + "_" + k: v for k, v in measure(fn, reps).items()})
        row["speedup"] = (
            row["linear_median"] / row["index_median"] if row["index_median"] else None
        )
        out["retrieval"].append(row)
    sql.close()
    docs.clear()
    trie = engine.trie
    for prefix in ("w", "wire", "wireless h", "xyzq"):

        def baseline():
            return sorted(
                (s for s in trie.counts if s.startswith(prefix)), key=trie.order
            )[:8]

        assert baseline() == trie.autocomplete(prefix)
        node = trie.find(prefix)
        out["autocomplete"].append(
            dict(
                size=n,
                prefix=prefix,
                length=len(prefix),
                vocabulary=len(trie.counts),
                scan=measure(baseline, reps)["median"],
                lookup=measure(lambda: trie.find(prefix), reps)["median"],
                collect=measure(lambda: node.top[:8] if node else [], reps)["median"],
                trie=measure(lambda: trie.autocomplete(prefix), reps)["median"],
            )
        )
    for word in ("wireless", "wirless", "headphns", "zzzzzzzz"):
        checker = engine.spell
        choices = checker.candidates(word)
        out["spellcheck"].append(
            dict(
                size=n,
                word=word,
                output=checker.correct(word),
                candidates=len(choices),
                filter=measure(lambda: checker.candidates(word), reps)["median"],
                dp=measure(
                    lambda: [levenshtein_distance(word, w) for w in choices], reps
                )["median"],
                total=measure(lambda: checker.correct(word), reps)["median"],
            )
        )
    out["memory"].append(
        dict(
            size=n,
            **{
                name: round(deep_size(obj, set()) / 2**20, 2)
                for name, obj in dict(
                    metadata=engine.products,
                    postings=engine.index.postings,
                    trie=(trie.root, trie.counts),
                    frequencies=engine.index.frequencies,
                    ranking=(
                        engine.ranker.vectors,
                        engine.ranker.lengths,
                        engine.ranker.idfs,
                        Related(engine).norms,
                    ),
                ).items()
            },
        )
    )
    if n == 10000:
        out["relevance"] = list(quality(engine))


def report(out):
    rows = []
    for m in out["memory"]:
        subset = [r for r in out["retrieval"] if r["size"] == m["size"]]
        values = [
            median(r[key] for r in subset)
            for key in ("linear_median", "index_median", "sql_median", "speedup")
        ]
        rows.append(
            dict(
                name=m["size"],
                linear=values[0],
                indexed=values[1],
                sql=values[2],
                speedup=values[3],
                build=subset[0]["build_ms"],
            )
        )
    out["overview"] = rows
    out["quality"] = (
        {
            k: mean(r[k] for r in out["relevance"])
            for k in ["p5", "p10", "recall10", "rr"]
        }
        if out["relevance"]
        else {}
    )
    lines = [
        "# Scout benchmark report",
        "",
        str(out["environment"]),
        "",
        "Each column reports the median of seven query medians in ms. Speedup is the median of paired scan/index ratios. Build is one postings + field-counter construction per size.",
        "",
        "|Products|Scan|Index|SQLite LIKE|Speedup|Build ms|",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(
            "| {name} | {linear:.5f} | {indexed:.5f} | {sql:.5f} | {speedup:.2f}x | {build:.2f} |".format(
                **r
            )
        )
    wins = sum(r["heap"] < r["sort"] for r in out["top_k"])
    lines += [
        "",
        f"The heap beat full sorting in {wins} of {len(out['top_k'])} cases. Small inputs can favour Python's optimized sort. Prefix counts and cached suggestions trade build work and memory for fast reads.",
        "",
        f"Macro relevance metrics on 10,000 products: {out['quality']}",
        "",
        REPORT,
    ]
    Path("docs/BENCHMARKS.md").write_text("\n".join(lines), encoding="utf8")
    (OUTPUT / "summary.json").write_text(json.dumps(out, indent=2), encoding="utf8")


REPORT = """## Reproduction and interpretation

Run `python -m backend.scripts.benchmark` from the root. One untimed warm-up precedes repeated wall-clock samples using perf_counter_ns. CSV times are milliseconds. P95 uses the nearest rank. Background load, allocator behaviour and timer resolution can move short measurements. The CSV files retain slow cases and individual queries.

Both Python paths start with pre-tokenized documents. SQLite uses an in-memory table with space-delimited normalized tokens and parameterized LIKE patterns bounded by spaces. For these ASCII queries all three ID sets must agree. SQL includes materialization into Python sets. No tokenization, spell checking, filtering, scoring, event writes, HTTP or rendering is timed here. Candidate count equals result count. Building the full engine also creates the Trie and ranking vectors. A browser request includes network and rendering costs beyond backend execution.

Prefix scans sort by descending document occurrence then lexical order, as do the eight cached Trie entries. Lookup, copying completions and combined time are measured independently. Heap rows use deterministic score/ID pairs and check ordered equality. Spelling rows isolate bucket selection and matrix work. Total includes tie breaking. The memory table estimates reachable bytes via getsizeof in MiB. Shared objects count once per component and can overlap between columns. These are neither process RSS nor peak memory.

Each manually chosen query in LABELS has one target product family. Every member of that family counts as relevant, even for narrower searches. Broad queries such as Sony and Bluetooth have multiple plausible intents. Precision@k divides relevant hits by k. Recall@10 divides hits by all labelled products, which makes it small for large families. Reciprocal rank is 1 divided by the first relevant position, or zero outside ten. MRR averages it across queries. This checks synthetic category intent only and cannot measure shopper satisfaction.
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=11)
    parser.add_argument(
        "--sizes", nargs="+", type=int, default=[1000, 5000, 10000, 25000, 50000]
    )
    args = parser.parse_args()
    out = {
        key: []
        for key in (
            "retrieval",
            "autocomplete",
            "top_k",
            "spellcheck",
            "memory",
            "relevance",
        )
    }
    rng = random.Random(SEED)
    for n in args.sizes:
        run_size(n, args.reps, out)
        gc.collect()
    for n in (100, 1000, 10000, 50000):
        values = [(rng.randrange(1000), -i) for i in range(n)]
        for k in (5, 10, 20, 50):

            def sort():
                return sorted(values, reverse=True)[:k]

            def heap():
                return get_top_k(values, k)

            assert sort() == heap()
            out["top_k"].append(
                dict(
                    size=n,
                    k=k,
                    sort=measure(sort, args.reps)["median"],
                    heap=measure(heap, args.reps)["median"],
                )
            )
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for key, rows in out.items():
        with (OUTPUT / (key + "_benchmark.csv")).open("w", newline="") as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
    out["environment"] = dict(
        os=platform.platform(),
        cpu=platform.processor(),
        python=platform.python_version(),
        seed=SEED,
        repetitions=args.reps,
    )
    report(out)


if __name__ == "__main__":
    main()
