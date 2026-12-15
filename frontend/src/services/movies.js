import api from "./api";

export async function fetchFilterOptions() {
  const { data } = await api.get("/api/v1/genres/");
  const genres = Array.isArray(data) ? data : (data?.results ?? []);
  return {
    genres,
  };
}
