import { useCallback, useEffect, useState } from "react";
import { AuthContext } from "./contexts";
import { clearApiCache } from "../services/api";
import { logout as logoutRequest } from "../services/authService";
import { getCurrentUser } from "../services/userService";
import { clearTokens, getAccessToken, getRefreshToken } from "../utils/token";

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(() => Boolean(getAccessToken()));

  const fetchUser = useCallback(async () => {
    try {
      const token = getAccessToken();
      if (!token) {
        setUser(null);
        setLoading(false);
        return;
      }

      const data = await getCurrentUser();
      setUser(data);
    } catch (error) {
      console.error("Auth Error:", error);
      if (error.response?.status === 401) {
        clearTokens();
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!getAccessToken()) return undefined;
    let alive = true;
    getCurrentUser()
      .then((data) => {
        if (alive) setUser(data);
      })
      .catch((error) => {
        console.error("Auth Error:", error);
        if (alive && error.response?.status === 401) {
          clearTokens();
          setUser(null);
        }
      })
      .finally(() => {
        if (alive) setLoading(false);
      });
    return () => {
      alive = false;
    };
  }, []);

  const logout = useCallback(async () => {
    const refresh = getRefreshToken();
    await logoutRequest(refresh);
    clearTokens();
    clearApiCache();
    setUser(null);
  }, []);

  const value = {
    user,
    isAuth: !!user,
    loading,
    logout,
    refreshUser: fetchUser,
    setUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
