import { useCallback, useEffect, useRef, useState } from "react";

export const inputCls =
  "w-full rounded-xl border border-white/10 bg-white/5 px-3.5 py-2.5 text-sm text-zinc-100 placeholder:text-zinc-500 outline-none transition focus:border-red-500/50 focus:bg-white/[0.07] focus:ring-2 focus:ring-red-500/20";
export const labelCls = "mb-1.5 block text-xs font-medium text-zinc-400";
export const cardCls = "rounded-2xl border border-white/10 bg-white/[0.03]";

export function useDebounced(value, delay = 400) {
  const [debounced, setDebounced] = useState(value);
  const timer = useRef(null);
  useEffect(() => {
    clearTimeout(timer.current);
    timer.current = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(timer.current);
  }, [value, delay]);
  return debounced;
}

export function useAdminList(fetcher, deps = []) {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [resolvedKey, setResolvedKey] = useState(null);
  const [error, setError] = useState("");
  const [search, setSearchState] = useState("");
  const [page, setPage] = useState(1);
  const debounced = useDebounced(search);
  const pageSize = 24;

  const fetcherRef = useRef(fetcher);
  useEffect(() => {
    fetcherRef.current = fetcher;
  });

  const depsKey = JSON.stringify(deps);
  const [prevDepsKey, setPrevDepsKey] = useState(depsKey);
  if (prevDepsKey !== depsKey) {
    setPrevDepsKey(depsKey);
    setPage(1);
  }

  const setSearch = useCallback((value) => {
    setSearchState(value);
    setPage(1);
  }, []);

  const requestKey = `${debounced}|${page}|${depsKey}`;

  const load = useCallback(
    () => fetcherRef.current({ search: debounced || undefined, page }),
    [debounced, page]
  );

  useEffect(() => {
    let alive = true;
    fetcherRef
      .current({ search: debounced || undefined, page })
      .then((data) => {
        if (!alive) return;
        setItems(data.items);
        setTotal(data.total);
        setError("");
        setResolvedKey(requestKey);
      })
      .catch((e) => {
        if (!alive) return;
        setError(e?.response?.data?.detail || e?.message || "خطا در دریافت اطلاعات");
        setResolvedKey(requestKey);
      });
    return () => {
      alive = false;
    };
  }, [debounced, page, requestKey]);

  const loading = resolvedKey !== requestKey;

  return {
    items,
    setItems,
    total,
    setTotal,
    loading,
    error,
    search,
    setSearch,
    page,
    setPage,
    pageSize,
    reload: load,
  };
}

export const formatNumber = (n) => new Intl.NumberFormat("fa-IR").format(Number(n || 0));
export const thumbOf = (item) =>
  item?.poster_display ||
  item?.display_image ||
  item?.poster_url ||
  item?.profile_image_url ||
  null;
