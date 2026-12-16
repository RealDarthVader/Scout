from collections import Counter, defaultdict
from time import perf_counter_ns

from .tokenizer import field_tokens


class InvertedIndex:
    """Keep a forward map for ranking and deletion, plus sets for retrieval."""

    def __init__(self, products=()):
        self.build_index(products)

    def build_index(self, products):
        start = perf_counter_ns()
        self.postings = defaultdict(set)
        self.frequencies = {}
        for product in products:
            self.add_document(product)
        self.build_ms = (perf_counter_ns() - start) / 1e6

    def add_document(self, product: dict):
        i = product["id"]
        self.remove_document(i)
        fields = {k: Counter(words) for k, words in field_tokens(product).items()}
        self.frequencies[i] = fields
        for counts in fields.values():
            for word in counts:
                self.postings[word].add(i)

    update_document = add_document

    def remove_document(self, i: int):
        for counts in self.frequencies.pop(i, {}).values():
            for word in counts:
                if word in self.postings:
                    self.postings[word].discard(i)
                    if not self.postings[word]:
                        del self.postings[word]

    def get_postings(self, term):
        return self.postings.get(term, set())

    def get_document_frequency(self, term):
        return len(self.get_postings(term))

    def get_vocabulary_size(self):
        return len(self.postings)

    def search_and(self, terms) -> set[int]:
        groups = sorted((self.get_postings(t) for t in set(terms)), key=len)
        if not groups:
            return set()
        result = groups[0].copy()
        for group in groups[1:]:
            if not result:
                break
            result.intersection_update(group)
        return result

    def search_or(self, terms) -> set[int]:
        return set().union(*(self.get_postings(t) for t in set(terms)))

    def get_index_statistics(self):
        return dict(
            product_count=len(self.frequencies),
            vocabulary_size=len(self.postings),
            total_postings=sum(map(len, self.postings.values())),
            index_build_ms=self.build_ms,
        )
