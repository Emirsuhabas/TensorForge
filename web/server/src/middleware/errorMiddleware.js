export function errorMiddleware(error, _req, res, _next) {
  console.error(error);
  const status = error.statusCode || 500;
  res.status(status).json({
    message: error.message || "Internal server error",
    details: error.details || [],
  });
}
