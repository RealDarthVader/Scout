import React from "react";
import { useApi } from "./api";
import { Status, Photo, Price, Grid } from "./shop";

export function Score({ p }) {
  if (!p) return null;
  const { rows, score, phrase_bonus } = p.explanation;
  return (
    <div className="stack">
      <h3>{p.name}</h3>
      <div>
        Matched {p.matched_terms.join(", ")} · Score <b>{score.toFixed(5)}</b>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                "Term",
                "Field",
                "TF",
                "DF",
                "IDF",
                "Weight",
                "Contribution",
              ].map((k) => (
                <th key={k}>{k}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.term + r.field}>
                <td>{r.term}</td>
                <td>{r.field}</td>
                <td>
                  {r.count}/{r.length}
                </td>
                <td>{r.df}</td>
                <td>{r.idf.toFixed(3)}</td>
                <td>{r.weight}</td>
                <td>{r.contribution.toFixed(5)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <small>
        Sum of TF × IDF × field weight. Phrase bonus = {phrase_bonus}.
      </small>
    </div>
  );
}

export default function Detail({ params, path }) {
  const from = params.get("from") || "/";
  const url = path.replace("/product/", "products/");
  const product = useApi(url);
  const related = useApi(url + "/related");
  const query = from.split("?")[1];
  const q = new URLSearchParams(query).get("q");
  const why = useApi(q ? "search/explain?" + query : null);
  const p = product.data;
  return (
    <div className="stack">
      <a href={"#" + from}>← Back to {from === "/" ? "Explore" : "results"}</a>
      <Status response={product} />
      {p && (
        <>
          <section className="panel split">
            <Photo p={p} />
            <div className="stack">
              <span className="eyebrow">
                {p.brand} / {p.category} / {p.subcategory}
              </span>
              <h1>{p.name}</h1>
              <Price p={p} />
              <p>{p.description}</p>
              <div className="row">
                {p.tags.map((t) => (
                  <span className="chip" key={t}>
                    {t}
                  </span>
                ))}
              </div>
            </div>
          </section>
          {q && (
            <details className="panel stack">
              <summary>Why did this product match?</summary>
              <p>Original search · {q}</p>
              <Status response={why} />
              <Score p={why.data?.results.find((x) => x.id === p.id)} />
            </details>
          )}
          <h2>Related products</h2>
          <Status response={related} />
          {related.data?.length === 0 ? (
            <p>No related products found.</p>
          ) : (
            <Grid products={related.data} from={from} />
          )}
        </>
      )}
    </div>
  );
}
