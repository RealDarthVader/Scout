import pytest

from backend.data.catalogue import generate
from backend.search.filters import Options, discount
from backend.search.inverted_index import InvertedIndex
from backend.search.linear import linear_search
from backend.search.ranking import Ranker, idf, tf
from backend.search.search_engine import SearchEngine
from backend.search.similarity import Related, cosine_similarity
from backend.search.spell_checker import levenshtein_distance, trace
from backend.search.tokenizer import normalize_query, tokenize
from backend.search.top_k import get_top_k
from backend.search.trie import Trie


@pytest.fixture(scope="module")
def engine():
    return SearchEngine(generate(320))


@pytest.mark.parametrize(
    "text,expected",
    [
        ("", ""),
        ("!?", ""),
        ("MiXeD", "mixed"),
        ("Wi-Fi USB-C", "wi fi usb c"),
        ("RTX 4060 8GB 5.3", "rtx 4060 8gb 5.3"),
        ("  a   b ", "a b"),
        ("foo foo", "foo foo"),
        ("Ｃafé", "café"),
    ],
)
def test_tokenize(text, expected):
    assert tokenize(text) == expected.split()


@pytest.mark.parametrize(
    "q,mode",
    [
        ("wireless", "and"),
        ("gaming mouse", "and"),
        ("wireless mouse", "or"),
        ("laptop xyz", "and"),
        ("laptop xyz", "or"),
        ("mouse mouse", "and"),
        ("", "and"),
    ],
)
def test_same_ids(q, mode):
    rows = list(generate(100))
    idx = InvertedIndex(rows)
    result = getattr(idx, "search_" + mode)(normalize_query(q))
    ids, n, t = linear_search(rows, q, mode)
    assert ids == result and n == 100 and t >= 0


def test_changes():
    p = {"id": 1, "name": "hello hello", "brand": "hello"}
    idx = InvertedIndex([p, p])
    assert idx.get_document_frequency("hello") == 1
    assert idx.frequencies[1]["name"]["hello"] == 2
    idx.update_document({"id": 1, "name": "other"})
    assert idx.get_vocabulary_size() == 1 and not idx.search_or(["hello"])
    idx.remove_document(1)
    idx.remove_document(1)
    assert idx.get_index_statistics()["total_postings"] == 0


@pytest.mark.parametrize(
    "prefix,limit,expected",
    [
        ("ca", 2, ["camera", "cable"]),
        ("z", 3, []),
        ("", 4, []),
        ("camera", 1, ["camera"]),
        ("camera ", 3, ["camera bag"]),
        ("ca", 0, []),
    ],
)
def test_prefix(prefix, limit, expected):
    tree = Trie()
    for w in ["cable", "camera", "camera bag", "camera"]:
        tree.insert(w)
    assert (
        tree.contains("camera") and not tree.contains("ca") and tree.starts_with("ca")
    )
    assert tree.autocomplete(prefix, limit) == expected


@pytest.mark.parametrize(
    "a,b,d",
    [
        ("ab", "ab", 0),
        ("cat", "cart", 1),
        ("cats", "cat", 1),
        ("hat", "cat", 1),
        ("kitten", "sitting", 3),
        ("", "abc", 3),
        ("xyz", "abc", 3),
    ],
)
def test_dp(a, b, d):
    assert levenshtein_distance(a, b) == d
    assert sum(x["op"] != "match" for x in trace(a, b)["path"]) == d


@pytest.mark.parametrize(
    "word,expected",
    [
        ("wireless", "wireless"),
        ("wireles", "wireless"),
        ("zireless", "wireless"),
        ("headphons", "headphones"),
        ("8gb", "8gb"),
        ("x", "x"),
        ("xyzxxxxx", "xyzxxxxx"),
    ],
)
def test_spell(engine, word, expected):
    assert engine.spell.correct(word) == expected


def test_weights():
    index = InvertedIndex(
        [
            {"id": 1, "name": "mouse", "description": "blue"},
            {"id": 2, "name": "blue", "description": "mouse"},
            {"id": 3},
        ]
    )
    ranker = Ranker(index)
    assert tf(1, 2) == 0.5 and tf(0, 0) == 0 and idf(3, 1) > idf(3, 2)
    assert ranker.score(1, ["mouse"]) == 3 * ranker.score(2, ["mouse"])
    assert ranker.score(3, ["xyz"]) == 0


def test_pipeline(engine):
    r = engine.search("wireles headphons")
    assert r["corrected_query"] == "wireless headphones"
    p = r["results"][0]
    assert p["matched_count"] == 2
    rows = engine.ranker.explain(p["id"], r["matched_terms"])["rows"]
    assert sum(x["contribution"] for x in rows) == pytest.approx(p["score"])
    assert (
        engine.search("wireles headphons", enable_spellcheck=False)["total_results"]
        == 0
    )


@pytest.mark.parametrize(
    "items,k",
    [
        ([], 1),
        ([3, 2], 0),
        ([3], -1),
        ([2, 4], 5),
        ([(1, 2), (1, 3), (1, 1)], 2),
        ([2, 7, 4, 3], 2),
    ],
)
def test_heap(items, k):
    assert get_top_k(items, k) == sorted(items, reverse=True)[: max(k, 0)]


def test_pages(engine):
    all_rows = engine.search("wireless", page_size=30)["results"]
    assert engine.search("wireless", page_size=10, page=2)["results"] == all_rows[10:20]


@pytest.mark.parametrize(
    "args",
    [
        dict(category="Audio"),
        dict(brand=["Sony", "JBL"]),
        dict(min_price=3000, max_price=10000),
        dict(min_rating=4),
        dict(in_stock=True),
        dict(category="Audio", brand=["Sony", "JBL"], min_rating=3, in_stock=True),
        dict(category="unknown"),
    ],
)
def test_filter(engine, args):
    rows = Options(**args, page_size=60).execute(engine, browse=True)
    if args.get("category") == "unknown":
        assert rows["total_results"] == 0
    else:
        assert rows["results"]
    for p in rows["results"]:
        assert p["price"] >= args.get("min_price", 0) and p["price"] <= args.get(
            "max_price", 10**9
        )
        assert p["rating"] >= args.get("min_rating", 0)
        assert p["brand"] in args.get("brand", [p["brand"]])
        assert p["category"] == args.get("category", p["category"])
        assert not args.get("in_stock") or p["in_stock"]


@pytest.mark.parametrize(
    "a,b,expected",
    [({"x": 2}, {"x": 2}, 1), ({"x": 1}, {"y": 1}, 0), ({}, {"x": 1}, 0)],
)
def test_cosine(a, b, expected):
    assert cosine_similarity(a, b) == expected


def test_neighbors(engine):
    ids = [p["id"] for p in Related(engine).find(3)]
    assert len(set(ids)) == len(ids) == 6 and 3 not in ids
    assert discount({"original_price": 0, "price": 1}) == 0
