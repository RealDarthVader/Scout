import Benchmarks from "./Benchmarks";
import Analytics from "./Analytics";
import Lab from "./Lab";
import Detail from "./Detail";
import React, { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { Compass, Search, X, ArrowRight } from "lucide-react";
import { Router, useRoute } from "@platform";
import { useApi, go, searchPath } from "./api";
import { Grid, Status, Recent } from "./shop";
import Results from "./Results";
import { art } from "./art";
import "./index.css";

function SearchBar({ initial, recent, save }) {
  const [q, set] = useState(initial);
  const [open, show] = useState(false);
  const [index, choose] = useState(-1);
  const { data, loading } = useApi(
    open && q.trim() ? "autocomplete?q=" + encodeURIComponent(q) : null,
    240
  );
  const items = q.trim() ? data || [] : recent;
  function submit(text) {
    if (!text.trim()) return;
    save([text.trim(), ...recent.filter((x) => x !== text.trim())].slice(0, 6));
    set(text.trim());
    show(false);
    choose(-1);
    go(searchPath(text.trim()));
  }
  function keys(e) {
    if (e.key === "Escape") show(false);
    if (["ArrowUp", "ArrowDown"].includes(e.key) && items.length) {
      e.preventDefault();
      show(true);
      choose(
        e.key === "ArrowUp"
          ? index <= 0
            ? items.length - 1
            : index - 1
          : (index + 1) % items.length
      );
    }
  }
  return (
    <form
      className="searchbar"
      onSubmit={(e) => {
        e.preventDefault();
        submit((open && items[index]) || q);
      }}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) show(false);
      }}
    >
      <Search size={19} />
      <input
        aria-label="Search products"
        placeholder="Search products, brands and more"
        value={q}
        maxLength={120}
        autoComplete="off"
        onFocus={() => show(true)}
        onKeyDown={keys}
        onChange={(e) => {
          set(e.target.value);
          choose(-1);
          show(true);
        }}
      />
      {q && (
        <button
          type="button"
          aria-label="Clear query"
          className="plain"
          onClick={(e) => {
            set("");
            choose(-1);
            e.currentTarget.form.querySelector("input").focus();
          }}
        >
          <X size={17} />
        </button>
      )}
      <button className="primary" aria-label="Submit search">
        <ArrowRight size={20} />
      </button>
      {open && (
        <div className="menu">
          <small>
            {loading
              ? "Searching…"
              : q.trim()
              ? items.length
                ? "Suggestions"
                : "Press Enter to search"
              : recent.length
              ? "Recent searches"
              : "No recent searches"}
          </small>
          {items.map((item, i) => (
            <button
              type="button"
              key={item}
              className={i === index ? "active" : ""}
              onClick={() => submit(item)}
            >
              <Search size={15} />
              {item}
            </button>
          ))}
          {!q && recent.length > 0 && (
            <button type="button" onClick={() => save([])}>
              Clear history
            </button>
          )}
        </div>
      )}
    </form>
  );
}

function Home({ recent, save }) {
  const featured = useApi("products?sort_by=reviews&page_size=6");
  const rated = useApi("products?sort_by=rating&page_size=6&in_stock=true");
  const categories = useApi("categories").data || [];
  const popular = useApi("analytics/popular-searches").data || [];
  return (
    <>
      <section className="hero relative overflow-hidden">
        <div>
          <span className="eyebrow">Audio collection</span>
          <h1>Wireless headphones</h1>
          <p>Explore over-ear, gaming and noise cancelling models.</p>
          <a className="button primary" href="#/search?q=wireless+headphones">
            Explore audio <ArrowRight size={17} />
          </a>
        </div>
        <img src={art("Headphones", 1)} alt="" />
      </section>
      <div className="row" style={{ marginTop: 17 }}>
        <b>{popular.length ? "Popular searches" : "Try searching"}</b>
        {(popular.length
          ? popular.slice(0, 5).map((x) => x.name)
          : ["gaming mouse", "laptop", "running shoes", "smartwatch"]
        ).map((q) => (
          <a className="chip" key={q} href={"#" + searchPath(q)}>
            {q}
          </a>
        ))}
      </div>
      <Recent recent={recent} save={save} />
      <h2>Browse by category</h2>
      <div className="strip flex gap-2">
        {categories.map(([c, s]) => (
          <a key={s} href={"#/search?subcategory=" + encodeURIComponent(s)}>
            <img width="44" loading="lazy" src={art(s)} alt="" />
            {s}
          </a>
        ))}
      </div>
      <div className="between">
        <h2>Featured products</h2>
        <a href="#/search">View all →</a>
      </div>
      <Status response={featured} />
      <Grid products={featured.data?.results} />
      <h2>Highly rated & in stock</h2>
      <Status response={rated} />
      <Grid products={rated.data?.results} />
    </>
  );
}
const pages = {
  "/": "Explore",
  "/lab": "Search Lab",
  "/benchmarks": "Benchmarks",
  "/analytics": "Analytics",
};
function App() {
  const route = useRoute();
  const [path, query = ""] = route.split("?");
  const params = new URLSearchParams(query);
  const [recent, set] = useState(() =>
    JSON.parse(localStorage.getItem("scout-recent") || "[]")
  );
  function save(list) {
    set(list);
    localStorage.setItem("scout-recent", JSON.stringify(list));
  }
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [route]);
  const q = params.get("q") || "";
  return (
    <>
      <header>
        <div>
          <a className="logo" href="#/">
            <Compass size={37} />
            Scout
          </a>
          <SearchBar key={route} initial={q} recent={recent} save={save} />
          <nav>
            {Object.entries(pages).map(([url, label]) => (
              <a
                key={url}
                aria-current={path === url ? "page" : undefined}
                href={"#" + url}
              >
                {label}
              </a>
            ))}
          </nav>
        </div>
      </header>
      <main>
        {path.startsWith("/product/") ? (
          <Detail key={route} path={path} params={params} />
        ) : path === "/lab" ? (
          <Lab key={route} params={params} />
        ) : path === "/analytics" ? (
          <Analytics />
        ) : path === "/benchmarks" ? (
          <Benchmarks />
        ) : path === "/search" ? (
          <Results params={params} />
        ) : (
          <Home recent={recent} save={save} />
        )}
      </main>
      <footer>
        Scout · Synthetic catalogue · Demo prices and ratings in INR · Searches
        stored locally
      </footer>
    </>
  );
}
createRoot(document.querySelector("#root")).render(
  <Router>
    <App />
  </Router>
);
