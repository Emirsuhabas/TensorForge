import api from "./axios.js";

export async function getAdminStats() {
  const response = await api.get("/admin/stats");
  return response.data.data;
}

export async function getAdminUsers(params = {}) {
  const response = await api.get("/admin/users", { params });
  return response.data;
}

export async function getAdminCalculations(params = {}) {
  const response = await api.get("/admin/calculations", { params });
  return response.data;
}

export async function getAdminAILogs() {
  const response = await api.get("/admin/ai-interactions");
  return response.data;
}

export async function getAdminSystem() {
  const response = await api.get("/admin/system");
  return response.data.data;
}

export async function updateAdminUserRole(userId, role) {
  const response = await api.patch(`/admin/users/${userId}/role`, { role });
  return response.data;
}

export async function deleteAdminCalculation(calculationId) {
  const response = await api.delete(`/admin/calculations/${calculationId}`);
  return response.data;
}
