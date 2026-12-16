import React from "react";
import { HashRouter, useLocation } from "react-router-dom";
import {
  ResponsiveContainer,
  BarChart,
  LineChart,
  Bar,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
} from "recharts";
import "./tailwind.css";

export const Router = HashRouter;
export function useRoute() {
  const { pathname, search } = useLocation();
  return pathname + search;
}
export function Chart({ data, fields, line }) {
  const Frame = line ? LineChart : BarChart;
  const Series = line ? Line : Bar;
  return (
    <ResponsiveContainer width="100%" height={260}>
      <Frame data={data}>
        <XAxis dataKey="name" fontSize={11} />
        <YAxis width={65} fontSize={11} />
        <Tooltip />
        <Legend />
        {fields.map((key, i) => (
          <Series
            key={key}
            dataKey={key}
            fill={i ? "#da8831" : "#0f766e"}
            stroke={i ? "#da8831" : "#0f766e"}
          />
        ))}
      </Frame>
    </ResponsiveContainer>
  );
}
