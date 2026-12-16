import pytest
from fastapi.testclient import TestClient

from backend.data.catalogue import generate
from backend.database import catalogue, database, save
from backend.main import app, rebuild


@pytest.fixture
def client(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("SCOUT_DB", str(path))
    database(path, 160).dispose()
    with TestClient(app) as c:
        yield c


def test_seed_and_update(client):
    assert client.get("/api/health").json()["product_count"] == 160
    p = next(generate())
    p["name"] = "Replacement"
    save(app.state.db, [p])
    assert client.get("/api/products/1").json()["name"] != "Replacement"
    rebuild(app)
    assert client.get("/api/products/1").json()["name"] == "Replacement"
    assert len(catalogue(app.state.db)) == 160
    with pytest.raises(ValueError):
        save(app.state.db, [p, p])


@pytest.mark.parametrize(
    "url,status",
    [
        ("products/9999", 404),
        ("products/no", 422),
        ("search?page=0", 422),
        ("search?page_size=1000", 422),
        ("search?q=" + "x" * 121, 422),
        ("search?sort_by=no", 422),
        ("search?min_price=50&max_price=10", 422),
        ("search-lab/edit-distance?a=12345678912345678&b=x", 422),
    ],
)
def test_invalid(client, url, status):
    assert client.get("/api/" + url).status_code == status


def test_visit(client):
    def get(path):
        response = client.get("/api/" + path)
        assert response.status_code == 200
        return response.json()

    assert "wireless headphones" in get("autocomplete?q=wire")
    assert get("spellcheck?q=headphons")["corrected_query"] == "headphones"
    assert get("search/explain?q=mouse")["results"][0]["explanation"]["rows"]
    assert get("analytics/summary")["searches"] == 0
    assert get("search?q=wireles+headphons")["corrected_query"] == "wireless headphones"
    assert get("search?q=xyzxyzxyz")["total_results"] == 0
    assert get("analytics/summary")["corrected"] == 1
    assert get("analytics/no-results")[0]["name"] == "xyzxyzxyz"
    assert get("analytics/popular-searches")[0]["count"] == 1
    for path in [
        "categories",
        "brands",
        "products/1/related",
        "index/stats",
        "search-lab/trie?q=wire",
        "search-lab/index?q=mouse",
        "search-lab/heap?q=mouse",
        "search-lab/edit-distance?a=cat&b=hat",
    ]:
        assert get(path)
    assert client.get("/api/benchmarks").status_code == 200


@pytest.mark.parametrize(
    "sort,field,reverse",
    [
        ("price_asc", "price", False),
        ("price_desc", "price", True),
        ("rating", "rating", True),
        ("reviews", "review_count", True),
        ("discount", "discount", True),
    ],
)
def test_sort(client, sort, field, reverse):
    rows = client.get("/api/products?brand=Sony&brand=JBL&sort_by=" + sort).json()[
        "results"
    ]
    assert {p["brand"] for p in rows} == {"Sony", "JBL"}
    values = [
        p[field]
        if field != "discount"
        else (p["original_price"] - p["price"]) / p["original_price"]
        for p in rows
    ]
    assert values == sorted(values, reverse=reverse)
