from math import ceil
from time import perf_counter_ns

from .inverted_index import InvertedIndex
from .ranking import Ranker
from .spell_checker import SpellChecker
from .tokenizer import normalize_query
from .top_k import get_top_k
from .trie import Trie, vocabulary


class SearchEngine:
    def __init__(self, products):
        start = perf_counter_ns()
        self.products = {p["id"]: p for p in products}
        self.index = InvertedIndex(self.products.values())
        self.trie = Trie(vocabulary(self.products.values()))
        self.spell = SpellChecker(self.index)
        self.ranker = Ranker(self.index)
        self.stats = self.index.get_index_statistics()
        self.stats["startup_ms"] = (perf_counter_ns() - start) / 1e6

    def search(
        self,
        query: str,
        page=1,
        page_size=20,
        enable_spellcheck=True,
        mode="and",
        predicate=None,
        order=None,
        browse=False,
    ):
        """Use unique query terms and keep a bounded prefix of the requested order."""
        if not 1 <= page <= 50000 or not 1 <= page_size <= 60 or len(query) > 120:
            raise ValueError("Invalid search parameters")
        start = last = perf_counter_ns()
        timings = {}

        def mark(stage):
            nonlocal last
            now = perf_counter_ns()
            timings[stage] = (now - last) / 1e6
            last = now

        raw = normalize_query(query)
        mark("normalize")
        terms = (
            list(dict.fromkeys(self.spell.correct(t) for t in raw))
            if enable_spellcheck
            else raw
        )
        mark("spell")
        retrieve = self.index.search_and if mode == "and" else self.index.search_or
        candidates = set(self.products) if browse and not query else retrieve(terms)
        mark("retrieve")
        ids = [
            i for i in candidates if predicate is None or predicate(self.products[i])
        ]
        mark("filter")

        def ranked():
            for i in ids:
                p = self.products[i]
                score = self.ranker.score(i, terms)
                key = (score, p["rating"], p["review_count"], -i)
                yield (order(p, key) if order else key, i)

        end = page * page_size
        selected = get_top_k(ranked(), end)[end - page_size :]
        mark("rank_and_heap")
        results = []
        for _, i in selected:
            matched = [t for t in terms if t in self.ranker.vectors[i]]
            results.append(
                dict(
                    **self.products[i],
                    score=self.ranker.score(i, terms),
                    matched_terms=matched,
                    matched_count=len(matched),
                )
            )
        mark("assemble")
        return dict(
            original_query=query,
            normalized_query=" ".join(raw),
            corrected_query=" ".join(terms) if raw != terms else None,
            matched_terms=terms,
            mode=mode,
            total_results=len(ids),
            candidate_count=len(candidates),
            page=page,
            page_size=page_size,
            total_pages=ceil(len(ids) / page_size),
            results=results,
            timings_ms=timings,
            execution_time_ms=(perf_counter_ns() - start) / 1e6,
        )
