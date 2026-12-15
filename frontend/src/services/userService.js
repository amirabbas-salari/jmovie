import api from "./api";

export const getCurrentUser = async (config = {}) => {
  const response = await api.get("/api/v1/auth/me/", config);
  return response.data;
};

export const updateProfile = async (payload, config = {}) => {
  const response = await api.patch("/api/v1/auth/me/", payload, config);
  return response.data;
};

export const getMyLists = async (config = {}) => {
  const response = await api.get("/api/v1/accounts/my-lists/", {
    skipCache: true,
    ...config,
  });
  return response.data;
};

export const getMyListIds = async (config = {}) => {
  const response = await api.get("/api/v1/accounts/my-lists/ids/", {
    skipCache: true,
    ...config,
  });
  return response.data;
};

export const toggleMyList = async ({ mediaType, mediaId, list }) => {
  const response = await api.post("/api/v1/accounts/my-lists/toggle/", {
    media_type: mediaType,
    media_id: mediaId,
    list,
  });
  return response.data;
};
