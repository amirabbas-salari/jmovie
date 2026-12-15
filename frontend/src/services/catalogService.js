import api from "./api";

export async function listMovies(params = {}, config = {}) {
  const { data } = await api.get("/movies/", { params, ...config });
  return data;
}

export async function getMovie(slug, config = {}) {
  const { data } = await api.get(`/movies/${slug}/`, config);
  return data;
}

export async function listSeries(params = {}, config = {}) {
  const { data } = await api.get("/series/", { params, ...config });
  return data;
}

export async function getSeries(slug, config = {}) {
  const { data } = await api.get(`/series/${slug}/`, config);
  return data;
}

export async function searchCatalog(q, config = {}) {
  const { data } = await api.get("/search/", {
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
  const cleanKey = String(key).replace(/\//g, "");
  const { data } = await api.get(`/search/${cleanKey}/`, { params, ...config });
  return data;
}

export async function listPeople(params = {}, config = {}) {
  const { data } = await api.get("/people/", { params, ...config });
  return data;
}

export async function getPerson(slug, config = {}) {
  const { data } = await api.get(`/people/${slug}/`, config);
  return data;
}

export async function listGenres(config = {}) {
  const { data } = await api.get("/genres/", config);
  return Array.isArray(data) ? data : (data?.results ?? []);
}

export async function getGenre(slug, config = {}) {
  const { data } = await api.get(`/genres/${slug}/`, config);
  return data;
}

export async function listCollections(params = {}, config = {}) {
  const { data } = await api.get("/collections/", { params, ...config });
  return data;
}

export async function getCollection(slug, config = {}) {
  const { data } = await api.get(`/collections/${slug}/`, config);
  return data;
}
