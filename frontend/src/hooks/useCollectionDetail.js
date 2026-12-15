import { useEffect, useState } from "react";
import { getCollection } from "../services/catalogService";

export default function useCollectionDetail(slug) {
  const [collection, setCollection] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!slug) return undefined;

    const controller = new AbortController();

    const fetchCollection = async () => {
      try {
        setLoading(true);
        setError("");
        const data = await getCollection(slug, { signal: controller.signal });
        setCollection(data);
      } catch (err) {
        if (err.name !== "CanceledError" && err.name !== "AbortError") {
          setError("خطا در دریافت اطلاعات کالکشن");
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    };

    fetchCollection();

    return () => {
      controller.abort();
    };
  }, [slug]);

  return {
    collection,
    loading,
    error,
  };
}
