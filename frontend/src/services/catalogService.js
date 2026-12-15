import api from "./api";

export async function listMovies(params = {}, config = {}) {
  const { data } = await api.get("/api/v1/movies/", { params, ...config });
  return data;
}

export async function getMovie(slug, config = {}) {
  const { data } = await api.get(`/api/v1/movies/${slug}/`, config);
  return data;
}

export async function listSeries(params = {}, config = {}) {
  const { data } = await api.get("/api/v1/series/", { params, ...config });
  return data;
}

export async function getSeries(slug, config = {}) {
  const { data } = await api.get(`/api/v1/series/${slug}/`, config);
  return data;
}

export async function searchCatalog(q, config = {}) {
  const { data } = await api.get("/api/v1/search/", {
    params: { q },
    ...config,
  });
  return data;
}

export async function listMediaEndpoint(endpoint, params = {}, config = {}) {
  const { data } = await api.get(endpoint, { params, ...config });
  return data;
}

export async function searchMediaEndpoint(key, params = {}, config = {}) {
  const cleanKey = String(key).split("/").filter(Boolean).pop() || "";
  const { data } = await api.get(`/api/v1/search/${cleanKey}/`, { params, ...config });
  return data;
}

export async function listPeople(params = {}, config = {}) {
  const { data } = await api.get("/api/v1/people/", { params, ...config });
  return data;
}

export async function getPerson(slug, config = {}) {
  const { data } = await api.get(`/api/v1/people/${slug}/`, config);
  return data;
}

export async function listGenres(config = {}) {
  const { data } = await api.get("/api/v1/genres/", config);
  return Array.isArray(data) ? data : (data?.results ?? []);
}

export async function getGenre(slug, config = {}) {
  const { data } = await api.get(`/api/v1/genres/${slug}/`, config);
  return data;
}

export async function listCollections(params = {}, config = {}) {
  const { data } = await api.get("/api/v1/collections/", { params, ...config });
  return data;
}

export async function getCollection(slug, config = {}) {
  const { data } = await api.get(`/api/v1/collections/${slug}/`, config);
  return data;
}
