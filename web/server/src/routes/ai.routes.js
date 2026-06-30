import { Router } from "express";
import { body } from "express-validator";

import { explain, reportSummary, suggest, validateInput } from "../controllers/ai.controller.js";
import { protect } from "../middleware/authMiddleware.js";

const router = Router();

router.use(protect);
router.post("/explain", body("calculationId").notEmpty().withMessage("calculationId is required."), explain);
router.post("/validate-input", validateInput);
router.post(
  "/suggest-metric",
  body("topic").trim().isLength({ min: 3 }).withMessage("Topic is required."),
  body("dimension").isInt({ min: 2, max: 6 }).withMessage("Dimension must be between 2 and 6."),
  suggest
);
router.post("/report-summary", body("calculationId").notEmpty().withMessage("calculationId is required."), reportSummary);

export default router;
