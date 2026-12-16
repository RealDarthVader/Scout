import React from "react";
import { Chart } from "@platform";
import { useApi } from "./api";
import { Status } from "./shop";
import { Metrics } from "./Analytics";

export default function Benchmarks() {
  const res = useApi("benchmarks");
  const d = res.data;
  if (!d)
    return (
      <>
        <Status response={res} />
        {d === null && <p>No benchmark results available.</p>}
        <code>python -m backend.scripts.benchmark</code>
      </>
    );
  const env = d.environment;
  const graphs = [
    ["Retrieval latency (ms)", d.overview, ["linear", "indexed", "sql"], true],
    ["Candidate retrieval (ms)", d.overview, ["linear", "indexed"]],
    [
      "Prefix “wire” (ms)",
      d.autocomplete
        .filter((r) => r.prefix === "wire")
        .map((r) => ({ ...r, name: r.size })),
      ["scan", "trie"],
    ],
    [
      "Best 20 candidates (ms)",
      d.top_k.filter((r) => r.k === 20).map((r) => ({ ...r, name: r.size })),
      ["sort", "heap"],
      true,
    ],
  ];
  return (
    <div className="stack">
      <span className="eyebrow">
        Measured locally · {env.repetitions} repetitions
      </span>
      <h1>Benchmarks</h1>
      <p>
        {env.os} · Python {env.python} · {env.cpu} · Seed {env.seed}
      </p>
      <section className="panel stack">
        <h3>Retrieval by catalogue size</h3>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {[
                  "Products",
                  "Scan ms",
                  "Index ms",
                  "LIKE ms",
                  "Paired speedup",
                  "Build ms",
                ].map((x) => (
                  <th key={x}>{x}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {d.overview.map((r) => (
                <tr key={r.name}>
                  <td>{r.name}</td>
                  <td>{r.linear.toFixed(5)}</td>
                  <td>{r.indexed.toFixed(5)}</td>
                  <td>{r.sql.toFixed(5)}</td>
                  <td>{r.speedup.toFixed(2)}×</td>
                  <td>{r.build.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <div className="split">
        {graphs.map(([title, data, fields, line]) => (
          <div className="panel" key={title}>
            <h3>{title}</h3>
            <small>
              Horizontal axis ·{" "}
              {title.startsWith("Best") ? "Candidates" : "Products"}
            </small>
            <Chart data={data} fields={fields} line={line} />
          </div>
        ))}
      </div>
      <section className="panel stack">
        <h3>Estimated storage (MiB)</h3>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                {Object.keys(d.memory[0]).map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {d.memory.map((r) => (
                <tr key={r.size}>
                  {Object.values(r).map((v, i) => (
                    <td key={i}>{v}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <small>
          Reachable objects per component. Shared objects can appear in several
          columns.
        </small>
      </section>
      <h2>Category relevance · {d.relevance.length} synthetic queries</h2>
      <Metrics
        values={{
          "Precision@5": d.quality.p5,
          "Precision@10": d.quality.p10,
          "Recall@10": d.quality.recall10,
          MRR: d.quality.rr,
        }}
      />
      <section className="panel stack">
        <h3>Methodology</h3>
        <p>
          One warm-up precedes each measurement. The table shows medians across
          seven query medians and the median of paired speedups. Both Python
          methods use tokenized documents and must return the same IDs as
          token-bounded SQLite LIKE.
        </p>
        <p>
          Build time covers postings and field counts. Retrieval produces
          candidate IDs. Ranking then scores and selects them. A full backend
          request also parses input, filters products, records the search and
          serializes JSON.
        </p>
        <p>
          Each query has one manually assigned relevant family. Precision
          measures the share of relevant slots, recall measures the fraction of
          the family found, and MRR rewards early hits.
        </p>
        <code>python -m backend.scripts.benchmark</code>
      </section>
    </div>
  );
}
