import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { MyListsContext } from "./contexts";
import { useAuth } from "../hooks/useAuth";
import { getMyListIds, toggleMyList } from "../services/userService";

const EMPTY = {
  favorite: { movie: [], series: [] },
  watchlist: { movie: [], series: [] },
  watched: { movie: [], series: [] },
};

export function MyListsProvider({ children }) {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [lists, setLists] = useState(EMPTY);
  const [loaded, setLoaded] = useState(false);
  const pending = useRef(new Set());

  const refresh = useCallback(async () => {
    try {
      const data = await getMyListIds();
      setLists({
        favorite: data.favorite ?? EMPTY.favorite,
        watchlist: data.watchlist ?? EMPTY.watchlist,
        watched: data.watched ?? EMPTY.watched,
      });
    } catch {
      // کاربر لاگین نیست یا خطای شبکه؛ دکمه‌ها در وضعیت خالی می‌مانند
    } finally {
      setLoaded(true);
    }
  }, []);

  useEffect(() => {
    if (!user) return undefined;
    let alive = true;
    getMyListIds()
      .then((data) => {
        if (!alive) return;
        setLists({
          favorite: data.favorite ?? EMPTY.favorite,
          watchlist: data.watchlist ?? EMPTY.watchlist,
          watched: data.watched ?? EMPTY.watched,
        });
      })
      .catch(() => {})
      .finally(() => {
        if (alive) setLoaded(true);
      });
    return () => {
      alive = false;
    };
  }, [user]);

  const activeLists = user ? lists : EMPTY;
  const isLoaded = Boolean(user) && loaded;

  const isIn = useCallback(
    (list, mediaType, mediaId) =>
      Boolean(activeLists[list]?.[mediaType]?.includes(Number(mediaId))),
    [activeLists]
  );

  const toggle = useCallback(
    async (list, mediaType, mediaId) => {
      if (!user) {
        navigate("/login");
        return false;
      }
      if (mediaType !== "movie" && mediaType !== "series") return false;

      const id = Number(mediaId);
      const key = `${list}:${mediaType}:${id}`;
      if (pending.current.has(key)) return isIn(list, mediaType, id);
      pending.current.add(key);

      const wasIn = isIn(list, mediaType, id);
      setLists((prev) => {
        const current = prev[list][mediaType];
        return {
          ...prev,
          [list]: {
            ...prev[list],
            [mediaType]: wasIn ? current.filter((x) => x !== id) : [...current, id],
          },
        };
      });

      try {
        const data = await toggleMyList({ mediaType, mediaId: id, list });
        return Boolean(data.active);
      } catch (err) {
        setLists((prev) => {
          const current = prev[list][mediaType];
          return {
            ...prev,
            [list]: {
              ...prev[list],
              [mediaType]: wasIn ? [...current, id] : current.filter((x) => x !== id),
            },
          };
        });
        if (err.response?.status === 401) navigate("/login");
        return wasIn;
      } finally {
        pending.current.delete(key);
      }
    },
    [user, navigate, isIn]
  );

  return (
    <MyListsContext.Provider
      value={{ lists: activeLists, loaded: isLoaded, isIn, toggle, refresh }}
    >
      {children}
    </MyListsContext.Provider>
  );
}
