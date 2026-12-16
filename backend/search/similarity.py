import math

from .top_k import get_top_k


def magnitude(vector):
    return math.sqrt(sum(x * x for x in vector.values()))


def cosine_similarity(a, b, denominator=None):
    if denominator is None:
        denominator = magnitude(a) * magnitude(b)
    if not denominator:
        return 0
    return sum(v * b.get(t, 0) for t, v in a.items()) / denominator


class Related:
    def __init__(self, engine):
        self.engine = engine
        self.vectors = engine.ranker.vectors
        self.norms = {i: magnitude(v) for i, v in self.vectors.items()}

    def find(self, i: int):
        vector = self.vectors[i]
        index = self.engine.index
        useful = [
            t
            for t in vector
            if not t.isnumeric()
            and index.get_document_frequency(t) <= max(2, len(self.vectors) * 0.3)
        ]
        ids = index.search_or(useful) - {i}
        scores = (
            (
                cosine_similarity(
                    vector, self.vectors[j], self.norms[i] * self.norms[j]
                ),
                -j,
            )
            for j in ids
        )
        return [
            dict(**self.engine.products[-j], similarity=s)
            for s, j in get_top_k(scores, 6)
            if s > 0
        ]
