import React from "react";
import { art } from "./art";
import { searchPath } from "./api";

export function Recent({ recent, save }) {
  return recent.length ? (
    <div className="row" style={{ marginTop: 12 }}>
      <b>Recent</b>
      {recent.map((q) => (
        <a key={q} href={"#" + searchPath(q)}>
          {q}
        </a>
      ))}
      <button className="plain" onClick={() => save([])}>
        Clear history
      </button>
    </div>
  ) : null;
}
export function Status({ response }) {
  if (response.loading) return <p role="status">Loading…</p>;
  if (response.error)
    return (
      <p className="notice" role="alert">
        {response.error} · <a href="#/">Explore catalogue</a>
      </p>
    );
  return null;
}
export function Photo({ p }) {
  const fallback = art(p.subcategory, p.id);
  return (
    <img
      className="photo"
      loading="lazy"
      src={p.image_url || fallback}
      onError={(e) => {
        e.target.src = fallback;
      }}
      alt={p.subcategory}
    />
  );
}
export function Price({ p }) {
  const format = (n) => "₹" + n.toLocaleString("en-IN");
  const off = Math.floor(100 * (1 - p.price / p.original_price) + 1e-8);
  return (
    <>
      <div>
        <span className="stars">★ {p.rating.toFixed(1)}</span>{" "}
        <small>({p.review_count.toLocaleString("en-IN")} reviews)</small>
      </div>
      <div className="row">
        <b className="price">{format(p.price)}</b>
        {off > 0 && (
          <>
            <del>{format(p.original_price)}</del>
            <small className="good">{off}% off</small>
          </>
        )}
      </div>
      <small className={p.in_stock ? "good" : "bad"}>
        {p.in_stock ? "In stock" : "Out of stock"}
      </small>
    </>
  );
}
function Highlight({ p }) {
  return p.name
    .split(/([\p{L}\p{N}]+)/u)
    .map((part, i) =>
      p.matched_terms?.includes(part.toLowerCase()) ? (
        <mark key={i}>{part}</mark>
      ) : (
        part
      )
    );
}
export function Grid({ products = [], from = "/" }) {
  return (
    <div className="gridcards">
      {products.map((p) => (
        <a
          key={p.id}
          className="card"
          href={"#/product/" + p.id + "?from=" + encodeURIComponent(from)}
        >
          <Photo p={p} />
          <span className="eyebrow">{p.brand}</span>
          <h3>
            <Highlight p={p} />
          </h3>
          <Price p={p} />
        </a>
      ))}
    </div>
  );
}
