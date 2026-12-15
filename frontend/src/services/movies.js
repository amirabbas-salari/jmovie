import api from "./api";

export async function fetchFilterOptions() {
  const { data } = await api.get("/genres/");
  const genres = Array.isArray(data) ? data : (data?.results ?? []);
  return {
    genres,
  };
}
