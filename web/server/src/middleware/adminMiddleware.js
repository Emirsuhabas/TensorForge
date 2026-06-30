import { protect } from "./authMiddleware.js";

export const requireAuth = protect;

export function requireAdmin(req, res, next) {
  if (!req.user || req.user.role !== "admin") {
    return res.status(403).json({
      success: false,
      message: "Bu sayfaya erişim yetkiniz yok.",
    });
  }
  return next();
}
