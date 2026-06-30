import { Router } from "express";

import {
  deleteCalculation,
  getAIInteractions,
  getCalculations,
  getStats,
  getSystem,
  getUsers,
  updateUserRole,
} from "../controllers/admin.controller.js";
import { requireAdmin, requireAuth } from "../middleware/adminMiddleware.js";

const router = Router();

router.use(requireAuth, requireAdmin);

router.get("/stats", getStats);
router.get("/users", getUsers);
router.get("/calculations", getCalculations);
router.get("/ai-interactions", getAIInteractions);
router.get("/system", getSystem);
router.patch("/users/:id/role", updateUserRole);
router.delete("/calculations/:id", deleteCalculation);

export default router;
