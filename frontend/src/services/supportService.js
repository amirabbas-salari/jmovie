import api from "./api";

export async function sendSupportMessage(payload) {
  const { data } = await api.post("/api/v1/support/messages/", payload);
  return data;
}
