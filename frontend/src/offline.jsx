import React, { useSyncExternalStore } from "react";
export const Router = React.Fragment;
function subscribe(callback) {
  window.addEventListener("hashchange", callback);
  return () => window.removeEventListener("hashchange", callback);
}
export function useRoute() {
  return useSyncExternalStore(subscribe, () => location.hash.slice(1) || "/");
}
export function Chart({ data, fields, line }) {
  const max = Math.max(...data.flatMap((d) => fields.map((k) => d[k]))) || 1;
  const x = (i) => 40 + ((i + 0.5) * 510) / data.length;
  const y = (v) => 190 - (155 * v) / max;
  const colors = ["#0f766e", "#da8831"];
  return (
    <>
      <div className="row">
        {fields.map((f, i) => (
          <b key={f} style={{ color: colors[i] }}>
            {f}
          </b>
        ))}
      </div>
      <svg viewBox="0 0 580 238" width="100%" aria-label={fields.join(" vs ")}>
        {[0, 0.5, 1].map((v) => (
          <g key={v}>
            <path d={"M42 " + y(v * max) + "h515"} stroke="#dae2e4" />
            <text y={y(v * max)} fontSize="11">
              {+(max * v).toPrecision(3)}
            </text>
          </g>
        ))}
        {data.map((d, i) => (
          <text
            key={i}
            x={x(i)}
            y={210 + (i % 2) * 17}
            textAnchor="middle"
            fontSize="12"
          >
            {String(d.name).slice(0, 12)}
          </text>
        ))}
        {fields.map((f, j) => (
          <g key={f} fill={colors[j]}>
            {line && (
              <polyline
                fill="none"
                stroke={colors[j]}
                strokeWidth="3"
                points={data.map((d, i) => x(i) + "," + y(d[f])).join(" ")}
              />
            )}
            {data.map((d, i) => (
              <g key={i}>
                <title>
                  {d.name} · {f} {d[f]}
                </title>
                {line ? (
                  <circle cx={x(i)} cy={y(d[f])} r="5" />
                ) : (
                  <rect
                    x={x(i) + j * 17 - 14}
                    y={y(d[f])}
                    width="15"
                    height={190 - y(d[f])}
                  />
                )}
              </g>
            ))}
          </g>
        ))}
      </svg>
    </>
  );
}
