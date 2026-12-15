import api from "./api";

export async function listComments({ contentType, objectId, pageSize = 50, signal } = {}) {
  const { data } = await api.get("/api/v1/comments/", {
    signal,
    params: {
      content_type: contentType,
      object_id: objectId,
      page_size: pageSize,
    },
  });
  return Array.isArray(data) ? data : (data?.results ?? []);
}

export async function createComment({ contentType, objectId, text, parent = null }) {
  const payload = {
    content_type: contentType,
    object_id: objectId,
    text: text.trim(),
  };
  if (parent) {
    payload.parent = parent;
  }
  const { data } = await api.post("/api/v1/comments/", payload);
  return data;
}
