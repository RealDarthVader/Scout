import React, { useState } from "react";
import { useApi } from "./api";
import { Status } from "./shop";
import { Score } from "./Detail";

function Index({ q }) {
  const [mode, set] = useState("and");
  const res = useApi(
    "search-lab/index?q=" + encodeURIComponent(q) + "&mode=" + mode,
    250
  );
  const data = res.data;
  return (
    <>
      <div className="row">
        {["and", "or"].map((m) => (
          <button
            key={m}
            className={m === mode ? "active" : ""}
            onClick={() => set(m)}
          >
            {m.toUpperCase()}
          </button>
        ))}
        <small>Raw tokens · Spelling correction off</small>
      </div>
      <Status response={res} />
      {data && (
        <>
          {data.postings.map((p) => (
            <div className="notice" key={p.term}>
              <b>{p.term}</b> · {p.count} postings
              <div>
                {p.sample.map((id) => (
                  <span className="node" key={id}>
                    #{id}
                  </span>
                ))}
              </div>
            </div>
          ))}
          <h3>
            {mode === "and" ? "Intersection" : "Union"} ·{" "}
            {data.result.candidate_count} candidates
          </h3>
          {data.result.results.slice(0, 8).map((p) => (
            <p key={p.id}>
              #{p.id} · {p.name}
            </p>
          ))}
        </>
      )}
    </>
  );
}
function Trie() {
  const [prefix, set] = useState("wire");
  const res = useApi("search-lab/trie?q=" + encodeURIComponent(prefix), 220);
  const d = res.data;
  return (
    <>
      <label>
        Prefix{" "}
        <input
          maxLength={30}
          value={prefix}
          onChange={(e) => set(e.target.value)}
        />
      </label>
      <Status response={res} />
      {d && (
        <>
          <div className="row">
            <b>Root</b>
            {d.visited.map((n, i) => (
              <span key={i}>
                →{" "}
                <span
                  className={
                    "node " + (i === d.visited.length - 1 ? "current" : "")
                  }
                >
                  {n.letter}
                  {n.complete ? " ✓" : ""}
                </span>
              </span>
            ))}
          </div>
          <small>
            ✓ marks a complete word. Branches show the highest-frequency
            suffixes.
          </small>
          {d.suggestions.map((s) => (
            <div
              key={s}
              style={{ borderLeft: "2px solid #9dcfc4", paddingLeft: 14 }}
            >
              {" "}
              ├─ <b>{s.slice(0, d.visited.length)}</b>
              {s.slice(d.visited.length)} ✓
            </div>
          ))}
          {!d.found && <p>Path ends here. No matching prefix.</p>}
        </>
      )}
    </>
  );
}
function Distance() {
  const [a, left] = useState("wirless");
  const [b, right] = useState("wireless");
  const res = useApi(
    "search-lab/edit-distance?" + new URLSearchParams({ a, b }),
    220
  );
  const d = res.data;
  return (
    <>
      <div className="row">
        <input
          aria-label="Source"
          maxLength={16}
          value={a}
          onChange={(e) => left(e.target.value)}
        />{" "}
        →{" "}
        <input
          aria-label="Target"
          maxLength={16}
          value={b}
          onChange={(e) => right(e.target.value)}
        />
      </div>
      <Status response={res} />
      {d && (
        <>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th />
                  <th>∅</th>
                  {[...b].map((c, j) => (
                    <th key={j}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {d.matrix.map((row, i) => (
                  <tr key={i}>
                    <th>{[...a][i - 1] || "∅"}</th>
                    {row.map((v, j) => (
                      <td
                        key={j}
                        className={
                          d.path.find((x) => x.i === i && x.j === j)?.op
                        }
                      >
                        {v}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <b>Minimum edits · {d.distance}</b>
          <div className="row">
            {d.path.map((x, i) => (
              <span style={{ padding: 5 }} className={x.op} key={i}>
                {x.op} {x.source}
                {x.op === "replace" ? " → " : ""}
                {x.target}
              </span>
            ))}
          </div>
        </>
      )}
    </>
  );
}
function Ranking({ q }) {
  const res = useApi("search/explain?q=" + encodeURIComponent(q), 240);
  const rows = res.data?.results || [];
  const [ids, set] = useState([0, 1]);
  return (
    <>
      <Status response={res} />
      {rows.length ? (
        <>
          <p>
            Compare two matches. Larger weighted sums rank first. Ties use
            rating, review count, then lower ID.
          </p>
          {ids.map((v, i) => (
            <div className="panel stack" key={i}>
              <select
                style={{ maxWidth: "100%" }}
                aria-label={"Product " + (i + 1)}
                value={v}
                onChange={(e) =>
                  set(ids.map((x, j) => (j === i ? Number(e.target.value) : x)))
                }
              >
                {rows.map((p, j) => (
                  <option value={j} key={p.id}>
                    #{p.id} {p.name}
                  </option>
                ))}
              </select>
              <Score p={rows[v]} />
            </div>
          ))}
        </>
      ) : (
        <p>Choose a query with matching products.</p>
      )}
    </>
  );
}
function Heap({ q }) {
  const res = useApi("search-lab/heap?q=" + encodeURIComponent(q), 240);
  const [i, set] = useState(0);
  const d = res.data;
  const step = d?.steps[i];
  const item = (x) => "#" + -x[3] + " · " + x[0].toFixed(5);
  return (
    <>
      <Status response={res} />
      <p>
        Top three from up to nine ranked products, arriving in odd positions
        first. The weakest retained item sits at the root.
      </p>
      {step ? (
        <>
          <div className="row">
            <button disabled={!i} onClick={() => set(i - 1)}>
              Previous
            </button>{" "}
            {i + 1} / {d.steps.length}{" "}
            <button
              disabled={i + 1 === d.steps.length}
              onClick={() => set(i + 1)}
            >
              Next
            </button>
          </div>
          <h3>
            {item(step.item)} → {step.action}
          </h3>
          <div>
            {step.heap.map((x, j) => (
              <span className={"node " + (!j ? "current" : "")} key={j}>
                {item(x)}
              </span>
            ))}
          </div>
          {i + 1 === d.steps.length && (
            <p>Final order · {d.best.map(item).join(" / ")}</p>
          )}
        </>
      ) : (
        <p>No candidates</p>
      )}
    </>
  );
}
const labs = {
  "Inverted index": Index,
  Trie,
  "Edit distance": Distance,
  "TF-IDF": Ranking,
  "Top-K heap": Heap,
};
export default function Lab({ params }) {
  const [q, set] = useState(params.get("q") || "wireless headphones");
  const [tab, select] = useState("Inverted index");
  const Component = labs[tab];
  return (
    <div className="stack">
      <span className="eyebrow">Inside Scout</span>
      <h1>Search Lab</h1>
      <div className="row">
        {Object.keys(labs).map((t) => (
          <button
            key={t}
            className={tab === t ? "primary" : ""}
            onClick={() => select(t)}
          >
            {t}
          </button>
        ))}
      </div>
      <section className="panel stack">
        <h3>{tab}</h3>
        {![Trie, Distance].includes(Component) && (
          <label>
            Query{" "}
            <input
              maxLength={120}
              value={q}
              onChange={(e) => set(e.target.value)}
            />
          </label>
        )}
        <Component key={q} q={q} />
      </section>
    </div>
  );
}
