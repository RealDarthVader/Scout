import path from "node:path";

// A shared dependency folder lets an existing React/Vite environment run offline.
const shared = process.env.SCOUT_MODULES;
const alias = shared
  ? Object.fromEntries(
      ["react-dom", "react", "lucide-react"].map((name) => [
        name,
        path.resolve(shared, name),
      ])
    )
  : {};
alias["@platform"] = path.resolve(
  "src",
  shared ? "offline.jsx" : "platform.jsx"
);
export default {
  server: {
    proxy: { "/api": process.env.VITE_API || "http://127.0.0.1:8017" },
  },
  plugins: shared
    ? []
    : [(await import(["@tailwindcss", "vite"].join("/"))).default()],
  resolve: { alias },
};
