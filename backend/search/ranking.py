import math
from collections import Counter

WEIGHTS = {
    "name": 3,
    "brand": 2,
    "category": 1.5,
    "subcategory": 1.5,
    "tags": 1.5,
    "description": 1,
}


def tf(count, total):
    return count / total if total else 0


def idf(n, df):
    return math.log((n + 1) / (df + 1)) + 1


class Ranker:
    """Normalize across the document, then weight each field's contribution."""

    def __init__(self, index):
        self.index = index
        self.idfs = {
            t: idf(len(index.frequencies), len(ids))
            for t, ids in index.postings.items()
        }
        self.vectors = {}
        self.lengths = {}
        for i, fields in index.frequencies.items():
            length = sum(c.total() for c in fields.values())
            self.lengths[i] = length
            vector = Counter()
            for field, counts in fields.items():
                for t, n in counts.items():
                    vector[t] += tf(n, length) * WEIGHTS[field] * self.idfs[t]
            self.vectors[i] = dict(vector)

    def score(self, i, terms):
        return sum(self.vectors[i].get(t, 0) for t in terms)

    def explain(self, i, terms):
        rows = []
        for t in terms:
            for field, counts in self.index.frequencies[i].items():
                if counts[t]:
                    frequency = tf(counts[t], self.lengths[i])
                    rows.append(
                        dict(
                            term=t,
                            field=field,
                            count=counts[t],
                            length=self.lengths[i],
                            tf=frequency,
                            df=self.index.get_document_frequency(t),
                            idf=self.idfs[t],
                            weight=WEIGHTS[field],
                            contribution=frequency * WEIGHTS[field] * self.idfs[t],
                        )
                    )
        return dict(rows=rows, score=self.score(i, terms), phrase_bonus=0)
