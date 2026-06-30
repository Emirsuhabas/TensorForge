import { Router } from "express";
import { body } from "express-validator";

import { createCalculation, deleteCalculation, getCalculation, listCalculations } from "../controllers/calculation.controller.js";
import { protect } from "../middleware/authMiddleware.js";

const router = Router();

router.use(protect);

router.post(
  "/",
  body("dimension").isInt({ min: 2, max: 6 }).withMessage("Dimension must be between 2 and 6."),
  body("coordinates").isArray({ min: 2 }).withMessage("Coordinates are required."),
  body("metricMatrix").isArray({ min: 2 }).withMessage("Metric matrix is required."),
  body("selectedOutputs").isArray({ min: 1 }).withMessage("Select at least one output."),
  createCalculation
);

router.get("/", listCalculations);
router.get("/:id", getCalculation);
router.delete("/:id", deleteCalculation);

export default router;
