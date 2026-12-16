import React from "react";
import { Chart } from "@platform";
import { useApi } from "./api";
import { Status } from "./shop";
export function Metrics({ values }) {
  return (
    <div className="row">
      {Object.entries(values).map(([name, value]) => (
        <div className="metric" key={name}>
          <small>{name}</small>
          <b>
            {typeof value === "number"
              ? value.toLocaleString("en-IN", { maximumFractionDigits: 3 })
              : value ?? "—"}
          </b>
        </div>
      ))}
    </div>
  );
}
export default function Analytics() {
  const res = useApi("analytics/summary");
  const d = res.data;
  const charts = {
    volume: "Daily searches (UTC)",
    popular: "Popular searches",
    empty: "Zero-result queries",
    categories: "Category filters",
    distribution: "Products by category",
  };
  return (
    <div className="stack">
      <h1>Analytics</h1>
      <p>
        Local search requests, including filters and pagination. Autocomplete
        and Search Lab are excluded.
      </p>
      <Status response={res} />
      {d && (
        <>
          <Metrics
            values={{
              Products: d.product_count,
              Vocabulary: d.vocabulary_size,
              Postings: d.total_postings,
              "Index build (ms)": d.index_build_ms,
            }}
          />
          <Metrics
            values={{
              Searches: d.searches,
              Corrected: d.corrected,
              "Average (ms)": d.average_ms,
              "Median (ms)": d.median_ms,
            }}
          />
          {!d.searches && (
            <p className="notice">
              No recorded searches. <a href="#/search?q=mouse">Try a search</a>{" "}
              to start tracking.
            </p>
          )}
          <div className="split">
            {Object.entries(charts).map(([key, title]) => (
              <div className="panel" key={key}>
                <h3>{title}</h3>
                {d[key].length ? (
                  <>
                    <Chart data={d[key]} fields={["count"]} />
                    <details>
                      <summary>View counts</summary>
                      {d[key].map((x) => (
                        <p key={x.name}>
                          {x.name} · {x.count}
                        </p>
                      ))}
                    </details>
                  </>
                ) : (
                  <p>No data yet</p>
                )}
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
