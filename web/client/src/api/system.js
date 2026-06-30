import api from "./axios.js";

export async function getHealthStatus() {
  const response = await api.get("/health");
  return response.data;
}
