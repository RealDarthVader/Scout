import { useState, useEffect } from "react";

export function useApi(path, delay = 0) {
  const [response, set] = useState({});
  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        const r = await fetch("/api/" + path, { signal: controller.signal });
        if (!r.ok)
          throw Error(
            r.status === 404
              ? "Product unavailable"
              : r.status === 422
              ? "Check your search and filter values"
              : "Server error"
          );
        const data = await r.json();
        if (!controller.signal.aborted) set({ path, data });
      } catch (e) {
        if (!controller.signal.aborted)
          set({
            path,
            error:
              e instanceof TypeError || e instanceof SyntaxError
                ? "Scout is offline. Start the API and refresh."
                : e.message,
          });
      }
    }, delay);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [path, delay]);
  return response.path === path ? response : { loading: !!path };
}
export function go(path) {
  location.hash = path;
}
export function searchPath(q) {
  return "/search?q=" + encodeURIComponent(q);
}
