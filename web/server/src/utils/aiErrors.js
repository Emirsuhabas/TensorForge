export function aiError(message, statusCode = 503, code = "AI_SERVICE_ERROR") {
  const error = new Error(message);
  error.statusCode = statusCode;
  error.code = code;
  return error;
}

export function aiNotConfiguredError() {
  return aiError(
    "AI servisi yapılandırılmamış. Lütfen server/.env içinde GEMINI_API_KEY değerini güncelleyin.",
    503,
    "AI_NOT_CONFIGURED"
  );
}

export function aiTimeoutError() {
  return aiError("AI yanıtı beklenenden uzun sürdü.", 504, "AI_TIMEOUT");
}
