import { useCallback, useEffect, useMemo, useState } from "react";
import { AdminContext } from "./adminContextValue";
import { getAdminMe } from "../services/adminApi";

export const AdminProvider = ({ children }) => {
  const [me, setMe] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const reload = useCallback(async () => {
    setLoading(true);
    try {
      const data = await getAdminMe();
      setMe(data);
      setError("");
    } catch {
      setMe(null);
      setError("خطا در دریافت سطح دسترسی");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let alive = true;
    getAdminMe()
      .then((data) => {
        if (!alive) return;
        setMe(data);
        setError("");
      })
      .catch(() => {
        if (!alive) return;
        setMe(null);
        setError("خطا در دریافت سطح دسترسی");
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, []);

  const value = useMemo(() => {
    const permissions = me?.permissions ?? [];
    const isSuperAdmin = Boolean(me?.is_superuser);
    const can = (perm) => {
      if (!perm) return true;
      if (isSuperAdmin || permissions.includes("*")) return true;
      return permissions.includes(perm);
    };
    return { me, loading, error, reload, can, isSuperAdmin, permissions };
  }, [me, loading, error, reload]);

  return <AdminContext.Provider value={value}>{children}</AdminContext.Provider>;
};
