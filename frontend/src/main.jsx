import React from "react";
import { createRoot } from "react-dom/client";
fetch("/api/health")
  .then((r) => r.json())
  .then((data) =>
    createRoot(document.querySelector("#root")).render(
      <h1>{data.application}</h1>
    )
  );
