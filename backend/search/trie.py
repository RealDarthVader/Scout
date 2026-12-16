from collections import Counter

from .tokenizer import normalize_text, tokenize


def vocabulary(products) -> Counter:
    counts = Counter()
    for p in products:
        phrases = [p["name"], p["brand"], p["category"], p["subcategory"], *p["tags"]]
        words = set(tokenize(" ".join(phrases)))
        counts.update(
            {normalize_text(x) for x in phrases}
            | {w for w in words if len(w) > 2 and w.isalpha()}
        )
    return counts


class TrieNode:
    __slots__ = ("children", "frequency", "top")

    def __init__(self):
        self.children = {}
        self.frequency = 0
        self.top = []


class Trie:
    """Cache the best eight completions per prefix. Inserts only raise counts."""

    def __init__(self, counts=None):
        self.root = TrieNode()
        self.counts = Counter()
        for word, n in (counts or {}).items():
            self.insert(word, n)

    def order(self, word):
        return (-self.counts[word], word)

    def insert(self, word: str, n=1):
        if not word:
            return
        self.counts[word] += n
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
            if word not in node.top:
                node.top.append(word)
            node.top.sort(key=self.order)
            del node.top[8:]
        node.frequency += n

    def find(self, prefix):
        node = self.root
        for c in prefix:
            node = node.children.get(c)
            if node is None:
                break
        return node

    def contains(self, word):
        node = self.find(word)
        return bool(node and node.frequency)

    def starts_with(self, prefix):
        return self.find(prefix) is not None

    def autocomplete(self, prefix, limit=8):
        node = self.find(prefix)
        return node.top[: max(0, limit)] if node else []

    get_suggestions = autocomplete
