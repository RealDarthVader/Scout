from collections import defaultdict


def matrix(a: str, b: str) -> list[list[int]]:
    """Cell i,j transforms the first i source letters into j target letters."""
    dp = [list(range(len(b) + 1))]
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(
                min(dp[i - 1][j] + 1, row[j - 1] + 1, dp[i - 1][j - 1] + (x != y))
            )
        dp.append(row)
    return dp


def levenshtein_distance(a, b):
    return matrix(a, b)[-1][-1]


def trace(a, b):
    dp = matrix(a, b)
    i, j = len(a), len(b)
    path = []
    while i or j:
        if i and j and dp[i][j] == dp[i - 1][j - 1] + (a[i - 1] != b[j - 1]):
            op = "match" if a[i - 1] == b[j - 1] else "replace"
            di, dj = 1, 1
        elif i and dp[i][j] == dp[i - 1][j] + 1:
            op, di, dj = "delete", 1, 0
        else:
            op, di, dj = "insert", 0, 1
        path.append(
            dict(
                i=i,
                j=j,
                op=op,
                source=a[i - 1] if di else "",
                target=b[j - 1] if dj else "",
            )
        )
        i -= di
        j -= dj
    return dict(matrix=dp, path=path[::-1], distance=dp[-1][-1])


class SpellChecker:
    def __init__(self, index):
        self.index = index
        self.buckets = defaultdict(list)
        for word in index.postings:
            if word.isalpha():
                self.buckets[len(word)].append(word)

    def candidates(self, word):
        if (
            word in self.index.postings
            or not word.isalpha()
            or not 4 <= len(word) <= 32
        ):
            return []
        radius = 1 if len(word) < 8 else 2
        return [
            w
            for n in range(len(word) - radius, len(word) + radius + 1)
            for w in self.buckets.get(n, [])
        ]

    def correct(self, word):
        choices = self.candidates(word)
        if not choices:
            return word
        distance, _, best = min(
            (levenshtein_distance(word, w), -self.index.get_document_frequency(w), w)
            for w in choices
        )
        return best if distance <= (1 if len(word) < 8 else 2) else word
