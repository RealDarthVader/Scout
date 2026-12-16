import React, { useState } from "react";
import { SlidersHorizontal, X } from "lucide-react";
import { Grid, Status } from "./shop";
import { go, useApi } from "./api";

const sorts = {
  relevance: "Relevance",
  price_asc: "Price · Low to high",
  price_desc: "Price · High to low",
  rating: "Customer rating",
  reviews: "Most reviewed",
  discount: "Discount",
};
export default function Results({ params }) {
  const [open, toggle] = useState(false);
  const get = (k) => params.get(k) || "";
  const q = get("q");
  const response = useApi((q ? "search?" : "products?") + params);
  const r = response.data;
  const brands = useApi("brands").data || [];
  const cats = useApi("categories").data || [];
  const selected = params.getAll("brand");
  function update(changes) {
    const next = new URLSearchParams(params);
    next.delete("page");
    for (const [k, value] of Object.entries(changes)) {
      next.delete(k);
      for (const v of [value].flat())
        if (v !== "" && v != null) next.append(k, v);
    }
    go("/search?" + next);
  }
  function clear() {
    const keep = new URLSearchParams();
    for (const k of ["q", "enable_spellcheck", "sort_by"])
      if (get(k)) keep.set(k, get(k));
    go("/search?" + keep);
  }
  function remove(k, v) {
    update(
      k === "brand"
        ? { brand: selected.filter((b) => b !== v) }
        : k === "category"
        ? { category: "", subcategory: "" }
        : { [k]: "" }
    );
  }
  function dropdown(key, items) {
    return (
      <select
        value={get(key)}
        onChange={(e) =>
          update(
            key === "category"
              ? { category: e.target.value, subcategory: "" }
              : { [key]: e.target.value }
          )
        }
      >
        <option value="">Any</option>
        {items.map((x) => (
          <option key={x}>{x}</option>
        ))}
      </select>
    );
  }
  const chips = [...params].filter(
    ([k]) => !["q", "page", "sort_by", "enable_spellcheck"].includes(k)
  );
  return (
    <>
      <button className="mobile" onClick={() => toggle(!open)}>
        <SlidersHorizontal size={16} /> Filters
      </button>
      <div className="layout">
        <aside className={"panel filters " + (open ? "open" : "")}>
          <div className="between">
            <b>Filters</b>
            <button className="plain good" onClick={clear}>
              Clear all
            </button>
          </div>
          <label>
            Category{dropdown("category", [...new Set(cats.map((c) => c[0]))])}
          </label>
          <label>
            Product type
            {dropdown(
              "subcategory",
              cats
                .filter((c) => !get("category") || c[0] === get("category"))
                .map((c) => c[1])
            )}
          </label>
          <b>Brands</b>
          <div className="brands">
            {brands.map((b) => (
              <label key={b}>
                <input
                  type="checkbox"
                  checked={selected.includes(b)}
                  onChange={(e) =>
                    e.target.checked
                      ? update({ brand: [...selected, b] })
                      : remove("brand", b)
                  }
                />{" "}
                {b}
              </label>
            ))}
          </div>
          <form
            key={get("min_price") + "-" + get("max_price")}
            onSubmit={(e) => {
              e.preventDefault();
              update(Object.fromEntries(new FormData(e.currentTarget)));
            }}
          >
            <label>
              Minimum ₹
              <input
                type="number"
                min="0"
                name="min_price"
                defaultValue={get("min_price")}
              />
            </label>
            <label>
              Maximum ₹
              <input
                type="number"
                min="0"
                name="max_price"
                defaultValue={get("max_price")}
              />
            </label>
            <button>Apply price</button>
          </form>
          <label>
            Minimum rating{dropdown("min_rating", [3, 3.5, 4, 4.5])}
          </label>
          <label>
            <input
              type="checkbox"
              checked={!!get("in_stock")}
              onChange={(e) =>
                update({ in_stock: e.target.checked ? "true" : "" })
              }
            />{" "}
            In stock only
          </label>
        </aside>
        <section style={{ minWidth: 0 }}>
          <div className="between">
            <h1 style={{ overflowWrap: "anywhere" }}>
              {q ? "“" + q + "”" : "All products"}
            </h1>
            <select
              aria-label="Sort results"
              value={get("sort_by") || "relevance"}
              onChange={(e) => update({ sort_by: e.target.value })}
            >
              {Object.entries(sorts).map(([v, label]) => (
                <option key={v} value={v}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <div className="row" style={{ margin: "12px 0" }}>
            {chips.map(([k, v]) => (
              <button className="chip" key={k + v} onClick={() => remove(k, v)}>
                {k.replace("_", " ")} · {v}
                <X size={14} />
              </button>
            ))}
          </div>
          <Status response={response} />
          {r && (
            <>
              {r.corrected_query && (
                <div className="notice">
                  Showing results for <b>{r.corrected_query}</b>{" "}
                  <button
                    className="plain good"
                    onClick={() => update({ enable_spellcheck: false })}
                  >
                    Search instead for “{q}”
                  </button>
                </div>
              )}
              <div className="between" style={{ marginBottom: 15 }}>
                <span>
                  {r.total_results.toLocaleString()} results ·{" "}
                  {r.execution_time_ms.toFixed(2)} ms engine time
                </span>
                {q && (
                  <a
                    href={
                      "#/lab?q=" + encodeURIComponent(r.corrected_query || q)
                    }
                  >
                    Explain search →
                  </a>
                )}
              </div>
              {r.results.length ? (
                <Grid products={r.results} from={"/search?" + params} />
              ) : (
                <div className="panel stack">
                  <h2>
                    {chips.length
                      ? "No products match these filters"
                      : "No products found"}
                  </h2>
                  <p>Try fewer words or check the spelling.</p>
                  {chips.length > 0 && (
                    <button onClick={clear}>Clear filters</button>
                  )}{" "}
                  <a href="#/search">Browse all products</a>
                </div>
              )}
              {r.total_pages > 1 && (
                <div className="between" style={{ marginTop: 22 }}>
                  <button
                    disabled={r.page <= 1}
                    onClick={() => update({ page: r.page - 1 })}
                  >
                    Previous
                  </button>{" "}
                  {r.page} / {r.total_pages}
                  <button
                    disabled={r.page >= r.total_pages}
                    onClick={() => update({ page: r.page + 1 })}
                  >
                    Next
                  </button>
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </>
  );
}
