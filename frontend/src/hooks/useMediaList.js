import { useCallback, useEffect, useRef, useState } from "react";
import { listMediaEndpoint, searchMediaEndpoint } from "../services/catalogService";

const PAGE_SIZE = 20;

function extractList(data) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.results)) return data.results;
  if (Array.isArray(data?.data)) return data.data;
  return [];
}

function extractSearchList(data, key) {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.[key])) return data[key];
  return [];
}

export default function useMediaList(endpoint, mapper) {
  const [filters, setFiltersState] = useState({
    query: "",
    year: "",
    country: "",
    actor: "",
    director: "",
    genres: [],
  });

  const [media, setMedia] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);

  const [pagination, setPagination] = useState({
    count: 0,
    next: null,
    previous: null,
    totalPages: 1,
  });

  const timer = useRef(null);
  const searchKey = endpoint.split("/").filter(Boolean).pop() || "";

  const setFilters = useCallback((updater) => {
    setFiltersState(updater);
    setPage(1);
  }, []);

  const fetchMedia = useCallback(
    async (f, currentPage, signal) => {
      setLoading(true);
      setError(null);

      try {
        const isSearch = Boolean(f.query);
        const params = {
          q: f.query || undefined,
          page: currentPage,
          year: f.year || undefined,
          country: f.country || undefined,
          actor: f.actor || undefined,
          director: f.director || undefined,
          genre__in: f.genres.length ? f.genres.join(",") : undefined,
        };

        const data = isSearch
          ? await searchMediaEndpoint(searchKey, params, { signal })
          : await listMediaEndpoint(endpoint, params, { signal });

        let items;
        let count;
        let next = null;
        let previous = null;

        if (isSearch) {
          const raw = extractSearchList(data, searchKey);
          items = raw.map(mapper);
          count = items.length;
        } else {
          items = extractList(data).map(mapper);
          count = data?.count ?? items.length;
          next = data?.next ?? null;
          previous = data?.previous ?? null;
        }

        setMedia(items);
        setPagination({
          count,
          next,
          previous,
          totalPages: Math.max(1, Math.ceil(count / PAGE_SIZE)),
        });
      } catch (err) {
        if (
          err?.name === "CanceledError" ||
          err?.name === "AbortError" ||
          err?.code === "ERR_CANCELED"
        ) {
          return;
        }
        setError(err?.response?.data?.detail ?? "خطا در دریافت اطلاعات");
      } finally {
        if (!signal?.aborted) {
          setLoading(false);
        }
      }
    },
    [endpoint, mapper, searchKey]
  );

  useEffect(() => {
    const controller = new AbortController();
    clearTimeout(timer.current);

    timer.current = setTimeout(() => {
      fetchMedia(filters, page, controller.signal);
    }, 400);

    return () => {
      clearTimeout(timer.current);
      controller.abort();
    };
  }, [filters, page, fetchMedia]);

  return {
    media,
    filters,
    setFilters,
    loading,
    error,
    page,
    setPage,
    pagination,
  };
}
