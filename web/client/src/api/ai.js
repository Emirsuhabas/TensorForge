import api from "./axios.js";

function normalizeError(error, fallback) {
  return error.response?.data?.message || error.message || fallback;
}

export async function explainCalculation(calculationId, level = "student") {
  try {
    const response = await api.post("/ai/explain", { calculationId, level });
    return response.data.data;
  } catch (error) {
    throw new Error(normalizeError(error, "Bu hesaplama için AI açıklaması oluşturulamadı."));
  }
}

export async function validateMetricInput(payload) {
  try {
    const response = await api.post("/ai/validate-input", payload);
    return response.data.data;
  } catch (error) {
    throw new Error(normalizeError(error, "Metrik girdisi AI ile kontrol edilemedi."));
  }
}

export async function suggestMetric(payload) {
  try {
    const response = await api.post("/ai/suggest-metric", payload);
    return response.data.data;
  } catch (error) {
    throw new Error(normalizeError(error, "Metrik önerisi alınamadı."));
  }
}

export async function generateReportSummary(calculationId) {
  try {
    const response = await api.post("/ai/report-summary", { calculationId });
    return response.data.data;
  } catch (error) {
    throw new Error(normalizeError(error, "Rapor özeti oluşturulamadı."));
  }
}
