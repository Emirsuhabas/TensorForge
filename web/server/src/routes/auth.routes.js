import { Router } from "express";
import { body } from "express-validator";

import { login, logout, me, register } from "../controllers/auth.controller.js";
import { protect } from "../middleware/authMiddleware.js";

const router = Router();

router.post(
  "/register",
  body("name").trim().isLength({ min: 2 }).withMessage("Name must be at least 2 characters."),
  body("email").isEmail().normalizeEmail().withMessage("Valid email is required."),
  body("password").isLength({ min: 6 }).withMessage("Password must be at least 6 characters."),
  register
);

router.post(
  "/login",
  body("email").isEmail().normalizeEmail().withMessage("Valid email is required."),
  body("password").notEmpty().withMessage("Password is required."),
  login
);

router.post("/logout", protect, logout);
router.get("/me", protect, me);

export default router;
