import api from "./api";

export async function sendSupportMessage(payload) {
  const { data } = await api.post("/support/messages/", payload);
  return data;
}
